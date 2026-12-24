// SPDX-License-Identifier: MIT OR Apache-2.0
//! `window.<app>` as a page script sees it, against a fake control channel, under Node.
#![cfg(target_arch = "wasm32")]

use std::cell::{Cell, RefCell};
use std::future::{Future, pending, ready};
use std::pin::Pin;
use std::rc::Rc;

use js_sys::{Array, Function, Object, Promise, Reflect};
use nodalia_web_api::methods::Methods;
use nodalia_web_api::page::{PageApi, Request};
use serde_json::{Value, json};
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::JsFuture;
use wasm_bindgen_test::wasm_bindgen_test;

type Log = Rc<RefCell<Vec<(String, Value)>>>;

fn channel(reply: Value) -> (Request, Log) {
    let log: Log = Rc::default();
    let seen = log.clone();
    let request: Request = Rc::new(move |method, params| {
        seen.borrow_mut().push((method, params));
        Box::pin(ready(reply.clone())) as Pin<Box<dyn Future<Output = Value>>>
    });
    (request, log)
}

/// A request that never answers and counts how many of its futures were dropped.
fn silent() -> (Request, Rc<Cell<usize>>) {
    struct Guard(Rc<Cell<usize>>);
    impl Drop for Guard {
        fn drop(&mut self) {
            self.0.set(self.0.get() + 1);
        }
    }
    let dropped: Rc<Cell<usize>> = Rc::default();
    let count = dropped.clone();
    let request: Request = Rc::new(move |_, _| {
        let guard = Guard(count.clone());
        Box::pin(async move {
            let _guard = guard;
            pending::<Value>().await
        })
    });
    (request, dropped)
}

fn get(target: &JsValue, key: &str) -> JsValue {
    Reflect::get(target, &key.into()).unwrap_or(JsValue::UNDEFINED)
}

fn global(name: &str) -> JsValue {
    get(&js_sys::global(), name)
}

fn start(app: &str, name: &str, args: &[JsValue]) -> Promise {
    let api = global(app);
    let function: Function = get(&api, name).unchecked_into();
    function.apply(&api, &args.iter().collect::<Array>()).expect("no synchronous throw").unchecked_into()
}

async fn call(app: &str, name: &str, args: &[JsValue]) -> Result<JsValue, String> {
    JsFuture::from(start(app, name, args)).await.map_err(|error| {
        assert!(error.is_instance_of::<js_sys::Error>(), "rejections are Error objects");
        get(&error, "message").as_string().expect("a message")
    })
}

fn js(text: &str) -> JsValue {
    js_sys::JSON::parse(text).expect("JSON")
}

fn value(v: &JsValue) -> Value {
    serde_json::from_str(&js_sys::JSON::stringify(v).expect("stringify").as_string().expect("text")).expect("JSON")
}

fn names(app: &str) -> Vec<String> {
    let object: Object = global(app).unchecked_into();
    let keys: Array = Object::keys(&object).unchecked_into();
    let mut names: Vec<String> = keys.iter().filter_map(|k| k.as_string()).collect();
    names.sort();
    names
}

fn install(app: &str, methods: Methods, request: Request) {
    Rc::new(PageApi::new(app, methods, request)).install().expect("install");
}

const ALL: [&str; 6] = ["commands", "docInspect", "execute", "request", "screenshot", "uiInspect"];

#[wasm_bindgen_test]
fn the_table_decides_which_functions_exist() {
    let (request, _) = channel(json!({"ok": true}));
    install("all", Methods::default(), request.clone());
    assert_eq!(names("all"), ALL);
    install("bare", Methods::NONE, request.clone());
    assert_eq!(names("bare"), ["request"]);
    install("two", Methods { commands: Some("c"), screenshot: Some("s"), ..Methods::NONE }, request);
    assert_eq!(names("two"), ["commands", "request", "screenshot"]);
}

#[wasm_bindgen_test]
fn an_existing_object_keeps_what_it_has() {
    let own = Object::new();
    Reflect::set(&own, &"execute".into(), &"mine".into()).expect("set");
    Reflect::set(&own, &"extra".into(), &1.into()).expect("set");
    Reflect::set(&js_sys::global(), &"kept".into(), &own).expect("set");
    let (request, _) = channel(json!({"ok": true}));
    install("kept", Methods::default(), request.clone());
    assert!(Object::is(&global("kept"), &own), "the same object");
    assert_eq!(get(&own, "execute"), JsValue::from("mine"));
    assert_eq!(names("kept"), ["commands", "docInspect", "execute", "extra", "request", "screenshot", "uiInspect"]);
    // Installing again changes nothing.
    let first = get(&own, "request");
    install("kept", Methods::default(), request.clone());
    assert!(Object::is(&get(&own, "request"), &first));
    // A value that is not an object is replaced.
    Reflect::set(&js_sys::global(), &"taken".into(), &5.into()).expect("set");
    install("taken", Methods::NONE, request);
    assert_eq!(names("taken"), ["request"]);
}

#[wasm_bindgen_test]
async fn each_function_sends_its_method_and_params() {
    let (request, log) = channel(json!({"ok": true, "result": {"n": [1, "two"]}}));
    let methods = Methods {
        commands: Some("m.commands"),
        execute: Some("m.execute"),
        doc_inspect: Some("m.doc"),
        ui_inspect: Some("m.ui"),
        screenshot: Some("m.shot"),
    };
    install("sends", methods, request);
    let result = call("sends", "request", &["any.method".into(), js(r#"{"a":1}"#)]).await.expect("resolves");
    assert_eq!(value(&result), json!({"n": [1, "two"]}));
    call("sends", "request", &["no.params".into()]).await.expect("resolves");
    call("sends", "execute", &["file.new".into(), js(r#"{"w":2}"#)]).await.expect("resolves");
    call("sends", "execute", &["file.new".into()]).await.expect("resolves");
    call("sends", "commands", &[]).await.expect("resolves");
    call("sends", "docInspect", &[JsValue::NULL]).await.expect("resolves");
    call("sends", "uiInspect", &[js(r#"{"deep":{"x":[null,true]}}"#)]).await.expect("resolves");
    call("sends", "screenshot", &[]).await.expect("resolves");
    call("sends", "screenshot", &[js(r#"{"data":false,"path":"p"}"#)]).await.expect("resolves");
    call("sends", "screenshot", &["text".into()]).await.expect("resolves");
    let cyclic = Object::new();
    Reflect::set(&cyclic, &"me".into(), &cyclic).expect("set");
    call("sends", "docInspect", &[cyclic.into()]).await.expect("resolves");
    let expected = [
        ("any.method", json!({"a": 1})),
        ("no.params", json!({})),
        ("m.execute", json!({"command": "file.new", "params": {"w": 2}})),
        ("m.execute", json!({"command": "file.new", "params": {}})),
        ("m.commands", json!({})),
        ("m.doc", json!({})),
        ("m.ui", json!({"deep": {"x": [null, true]}})),
        ("m.shot", json!({"data": true})),
        ("m.shot", json!({"data": false, "path": "p"})),
        ("m.shot", json!({"data": true})),
        ("m.doc", json!({})),
    ];
    let log = log.borrow();
    assert_eq!(log.len(), expected.len());
    for ((method, params), (want_method, want_params)) in log.iter().zip(&expected) {
        assert_eq!((method.as_str(), params), (*want_method, want_params));
    }
}

#[wasm_bindgen_test]
async fn replies_resolve_or_reject() {
    for (i, (reply, expected)) in [
        (json!({"ok": true, "result": 3}), Ok(json!(3))),
        (json!({"ok": true}), Ok(json!(null))),
        (json!({"ok": false, "error": "no such command"}), Err("no such command")),
        (json!({"ok": false, "error": {"code": 7}}), Err(r#"{"code":7}"#)),
        (json!({"ok": false}), Err("error")),
        (json!({"result": 1}), Err("error")),
        (json!({"ok": "true", "result": 1}), Err("error")),
        (json!(null), Err("error")),
    ]
    .into_iter()
    .enumerate()
    {
        let app = format!("reply{i}");
        let (request, _) = channel(reply);
        install(&app, Methods::NONE, request);
        let got = call(&app, "request", &["m".into()]).await;
        assert_eq!(got.map(|v| value(&v)), expected.map_err(str::to_owned), "case {i}");
    }
}

#[wasm_bindgen_test]
async fn screenshot_adds_data() {
    let (request, _) = channel(json!({"ok": true, "result": {"png_base64": "UE5H"}}));
    install("shot", Methods::default(), request);
    let result = call("shot", "screenshot", &[]).await.expect("resolves");
    assert_eq!(value(&result), json!({"png_base64": "UE5H", "data": "UE5H"}));
    // Only `screenshot` does that.
    let result = call("shot", "request", &["ui.screenshot".into()]).await.expect("resolves");
    assert_eq!(value(&result), json!({"png_base64": "UE5H"}));
}

#[wasm_bindgen_test]
async fn a_silent_app_times_out_and_the_request_is_dropped() {
    let (request, dropped) = silent();
    Rc::new(PageApi::new("slow", Methods::default(), request).with_timeout(20)).install().expect("install");
    let error = call("slow", "commands", &[]).await.expect_err("times out");
    assert_eq!(error, "slow did not answer engine.commands within 0.02 s (a hidden tab answers when it is shown again)");
    assert_eq!(dropped.get(), 1);
}

#[wasm_bindgen_test]
async fn calls_over_the_limit_are_refused_and_slots_come_back() {
    let (request, dropped) = silent();
    Rc::new(PageApi::new("full", Methods::default(), request).with_timeout(30).with_max_in_flight(2)).install().expect("install");
    let first = start("full", "commands", &[]);
    let second = start("full", "commands", &[]);
    let error = call("full", "commands", &[]).await.expect_err("busy");
    assert_eq!(error, "full is busy: 2 calls are already waiting for an answer");
    assert!(JsFuture::from(first).await.is_err());
    assert!(JsFuture::from(second).await.is_err());
    assert_eq!(dropped.get(), 2, "the refused call never reached the app");
    let error = call("full", "commands", &[]).await.expect_err("times out again");
    assert!(error.contains("did not answer"), "{error}");
}

#[wasm_bindgen_test]
async fn the_default_limit_is_64() {
    let (request, dropped) = silent();
    Rc::new(PageApi::new("many", Methods::default(), request).with_timeout(20)).install().expect("install");
    let waiting: Vec<Promise> = (0..64).map(|_| start("many", "commands", &[])).collect();
    let error = call("many", "commands", &[]).await.expect_err("busy");
    assert!(error.starts_with("many is busy: 64 calls"), "{error}");
    for promise in waiting {
        assert!(JsFuture::from(promise).await.is_err());
    }
    assert_eq!(dropped.get(), 64);
}
