// SPDX-License-Identifier: MIT OR Apache-2.0
//! The object on the page. Each function sends one method to the app and returns a `Promise` that
//! resolves with the reply's `result`, or rejects with an `Error`.
//!
//! Calls in flight are limited, and each has a timeout: a hidden tab does not run the app, so a
//! request to it can wait for a long time.

use std::cell::{Cell, RefCell};
use std::future::{Future, poll_fn};
use std::pin::Pin;
use std::rc::Rc;
use std::task::{Poll, Waker};

use js_sys::{Function, JsString, Object, Promise, Reflect, Uint8Array};
use serde_json::{Map, Value, json};
use wasm_bindgen::closure::Closure;
use wasm_bindgen::prelude::wasm_bindgen;
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::future_to_promise;

use crate::methods::Methods;
use crate::reply::screenshot_data;

#[wasm_bindgen]
extern "C" {
    type TextEncoder;

    #[wasm_bindgen(constructor, catch)]
    fn new() -> Result<TextEncoder, JsValue>;

    #[wasm_bindgen(method, catch)]
    fn encode(this: &TextEncoder, text: &JsString) -> Result<Uint8Array, JsValue>;
}

/// Sends a method and its parameters to the app and resolves to its reply,
/// `{"ok": bool, "result": ..., "error": ...}`.
pub type Request = Rc<dyn Fn(String, Value) -> Pin<Box<dyn Future<Output = Value>>>>;

/// `window.<app>`, before and after it is installed.
pub struct PageApi {
    app: String,
    methods: Methods,
    request: Request,
    timeout_ms: u32,
    max_in_flight: usize,
    in_flight: Cell<usize>,
}

/// One of the calls in flight, until it is dropped.
struct Slot(Rc<PageApi>);

impl Drop for Slot {
    fn drop(&mut self) {
        self.0.in_flight.set(self.0.in_flight.get().saturating_sub(1));
    }
}

impl PageApi {
    /// An object for `window.<app>` whose functions send `methods` through `request`.
    pub fn new(app: &str, methods: Methods, request: Request) -> Self {
        Self { app: app.to_owned(), methods, request, timeout_ms: 30_000, max_in_flight: 64, in_flight: Cell::new(0) }
    }

    /// How long a call waits for its reply. 30 seconds unless set.
    pub fn with_timeout(mut self, timeout_ms: u32) -> Self {
        self.timeout_ms = timeout_ms;
        self
    }

    /// How many calls may wait at once. 64 unless set; 0 refuses every call.
    pub fn with_max_in_flight(mut self, max: usize) -> Self {
        self.max_in_flight = max;
        self
    }

    /// Puts the functions on `window.<app>`. An object that is already there keeps every property
    /// it has; anything else there is replaced.
    pub fn install(self: Rc<Self>) -> Result<(), JsValue> {
        let global = js_sys::global();
        let name = JsValue::from_str(&self.app);
        let found = Reflect::get(&global, &name)?;
        let target = if found.is_object() || found.is_function() {
            found
        } else {
            let object: JsValue = Object::new().into();
            Reflect::set(&global, &name, &object)?;
            object
        };

        self.add(&target, "request", |api, method, params| match method.as_string() {
            Some(method) => api.call(method, move || to_json(&params)),
            None => rejected("the method name must be a string"),
        })?;
        if let Some(method) = self.methods.execute {
            self.add(&target, "execute", move |api, command, params| match command.as_string() {
                Some(command) => api.call(method.to_owned(), move || json!({"command": command, "params": to_json(&params)})),
                None => rejected("the command must be a string"),
            })?;
        }
        if let Some(method) = self.methods.commands {
            self.add(&target, "commands", move |api, _, _| api.call(method.to_owned(), || Value::Object(Map::new())))?;
        }
        for (function, method) in [("docInspect", self.methods.doc_inspect), ("uiInspect", self.methods.ui_inspect)] {
            if let Some(method) = method {
                self.add(&target, function, move |api, params, _| api.call(method.to_owned(), move || to_json(&params)))?;
            }
        }
        if let Some(method) = self.methods.screenshot {
            self.add(&target, "screenshot", move |api, params, _| {
                api.call_then(method.to_owned(), move || with_data(to_json(&params)), screenshot_data)
            })?;
        }
        Ok(())
    }

    /// Sets `target[name]` to a function of two arguments, unless the name is taken.
    fn add(
        self: &Rc<Self>,
        target: &JsValue,
        name: &str,
        function: impl Fn(&Rc<Self>, JsValue, JsValue) -> Promise + 'static,
    ) -> Result<(), JsValue> {
        let name = JsValue::from_str(name);
        if Reflect::has(target, &name)? {
            return Ok(());
        }
        let api = self.clone();
        let closure = Closure::<dyn Fn(JsValue, JsValue) -> Promise>::new(move |a, b| function(&api, a, b));
        Reflect::set(target, &name, &closure.into_js_value())?;
        Ok(())
    }

    fn call(self: &Rc<Self>, method: String, params: impl FnOnce() -> Value) -> Promise {
        self.call_then(method, params, |reply| reply)
    }

    /// Takes a slot, converts the parameters, and only then asks the app.
    fn call_then(self: &Rc<Self>, method: String, params: impl FnOnce() -> Value, shape: fn(Value) -> Value) -> Promise {
        let waiting = self.in_flight.get();
        if waiting >= self.max_in_flight {
            return rejected(&format!("{} is busy: {waiting} calls are already waiting for an answer", self.app));
        }
        self.in_flight.set(waiting + 1);
        let slot = Slot(self.clone());
        let params = params();
        future_to_promise(async move {
            let api = &slot.0;
            let timeout = Timeout::start(api.timeout_ms);
            let reply = timeout.limit((api.request)(method.clone(), params)).await;
            match reply {
                Some(reply) => settle(shape(reply)),
                None => {
                    let seconds = f64::from(api.timeout_ms) / 1000.0;
                    Err(error(&format!("{} did not answer {method} within {seconds} s (a hidden tab answers when it is shown again)", api.app)))
                }
            }
        })
    }
}

fn error(message: &str) -> JsValue {
    js_sys::Error::new(message).into()
}

fn rejected(message: &str) -> Promise {
    Promise::reject(&error(message))
}

/// A JavaScript value as JSON; `{}` for `undefined`, `null` and what JSON cannot hold.
fn to_json(value: &JsValue) -> Value {
    let text = if value.is_undefined() || value.is_null() { None } else { js_sys::JSON::stringify(value).ok() };
    // `JSON.stringify` gives `undefined`, not a string, for a function or a symbol.
    let parsed = text.filter(|text| text.is_string()).and_then(|text| serde_json::from_slice(&utf8(&text)).ok());
    match parsed {
        Some(Value::Null) | None => Value::Object(Map::new()),
        Some(value) => value,
    }
}

/// The bytes of a string of JSON. `TextEncoder` moves a long one several times faster than the
/// character by character copy the bindings make of a `String`.
fn utf8(text: &JsString) -> Vec<u8> {
    if text.length() > 4096
        && let Ok(bytes) = TextEncoder::new().and_then(|encoder| encoder.encode(text))
    {
        return bytes.to_vec();
    }
    text.as_string().unwrap_or_default().into_bytes()
}

/// A screenshot asks for the image inline unless the caller says otherwise.
fn with_data(params: Value) -> Value {
    let mut params = match params {
        Value::Object(map) => map,
        _ => Map::new(),
    };
    params.entry("data").or_insert(Value::Bool(true));
    Value::Object(params)
}

/// What the `Promise` settles to for a reply.
fn settle(mut reply: Value) -> Result<JsValue, JsValue> {
    if reply.get("ok") == Some(&Value::Bool(true)) {
        let result = reply.get_mut("result").map(Value::take).unwrap_or_default();
        return js_sys::JSON::parse(&result.to_string());
    }
    Err(match reply.get("error") {
        Some(Value::String(message)) => error(message),
        Some(other) => error(&other.to_string()),
        None => error("error"),
    })
}

/// What the timer's callback and the waiting future share.
#[derive(Default)]
struct Alarm {
    rang: Cell<bool>,
    waker: RefCell<Option<Waker>>,
}

/// A `setTimeout`, cancelled and freed when dropped.
struct Timeout {
    alarm: Rc<Alarm>,
    timer: Option<(JsValue, Closure<dyn FnMut()>)>,
}

fn global_function(name: &str) -> Option<Function> {
    Reflect::get(&js_sys::global(), &JsValue::from_str(name)).ok()?.dyn_into().ok()
}

impl Timeout {
    /// Without a `setTimeout` on the global object there is no limit.
    fn start(timeout_ms: u32) -> Self {
        let alarm = Rc::new(Alarm::default());
        let ring = alarm.clone();
        let callback = Closure::<dyn FnMut()>::new(move || {
            ring.rang.set(true);
            if let Some(waker) = ring.waker.take() {
                waker.wake();
            }
        });
        // A larger delay than a signed 32-bit number holds would fire at once.
        let delay = JsValue::from(i32::try_from(timeout_ms).unwrap_or(i32::MAX));
        let timer =
            global_function("setTimeout").and_then(|set| set.call2(&js_sys::global(), callback.as_ref(), &delay).ok()).map(|id| (id, callback));
        Self { alarm, timer }
    }

    /// The output of `future`, or `None` if the time runs out first. The future is dropped by the
    /// time this returns.
    async fn limit<T>(&self, mut future: Pin<Box<dyn Future<Output = T>>>) -> Option<T> {
        poll_fn(|context| {
            if let Poll::Ready(output) = future.as_mut().poll(context) {
                Poll::Ready(Some(output))
            } else if self.alarm.rang.get() {
                Poll::Ready(None)
            } else {
                *self.alarm.waker.borrow_mut() = Some(context.waker().clone());
                Poll::Pending
            }
        })
        .await
    }
}

impl Drop for Timeout {
    fn drop(&mut self) {
        // Cancelled before the callback is freed, so the timer can never call a freed one.
        if let Some((id, _callback)) = &self.timer
            && let Some(clear) = global_function("clearTimeout")
        {
            // Nothing to do if it throws.
            let _ = clear.call1(&js_sys::global(), id);
        }
    }
}
