// SPDX-License-Identifier: MIT OR Apache-2.0
//! A stand-in for the few browser objects the bridge touches, built on Node's own `EventTarget`,
//! `Event`, `CustomEvent` and `Blob`.

#![allow(dead_code)]

use js_sys::{Function, Object, Reflect};
use wasm_bindgen::{JsCast, JsValue};

pub fn js(code: &str) -> JsValue {
    Function::new_no_args(&format!("return ({code})")).call0(&JsValue::NULL).expect("script runs")
}

/// Make the global object a `window` with the given query string and a parent on the same origin
/// or another one. Posted messages are recorded.
pub fn browser(search: &str, same_origin: bool) {
    let parent_origin = if same_origin { "https://app.test" } else { "https://other.test" };
    Function::new_with_args(
        "search, parentOrigin",
        "const g = globalThis;
         g.__posted = [];
         g.__fail = false;
         g.Window = class Window { static [Symbol.hasInstance](x) { return x === g; } };
         g.location = { search, origin: 'https://app.test' };
         g.parent = {
           location: { origin: parentOrigin },
           postMessage(m, origin, transfer) {
             if (g.__fail) throw new Error('refused');
             g.__posted.push({ m, origin, transfer });
           },
         };
         if (!g.__bus) {
           g.__bus = new EventTarget();
           g.addEventListener = (t, f) => g.__bus.addEventListener(t, f);
         }",
    )
    .call2(&JsValue::NULL, &search.into(), &parent_origin.into())
    .expect("browser stand-in");
}

/// The app's canvas, with `data-host` set or not.
pub fn canvas(data_host: Option<&str>) -> web_sys::Element {
    Function::new_with_args("value", "return Object.assign(new EventTarget(), { getAttribute: n => n === 'data-host' ? value : null })")
        .call1(&JsValue::NULL, &data_host.map_or(JsValue::NULL, JsValue::from))
        .expect("canvas")
        .unchecked_into()
}

/// What was posted so far, one line per message.
pub fn posted() -> Vec<String> {
    js_sys::Array::from(&js("globalThis.__posted.map(p => {
           if (typeof p === 'string') return p;
           const text = JSON.stringify(p.m, (k, v) => v instanceof ArrayBuffer ? Array.from(new Uint8Array(v)) : v);
           const transfer = p.transfer ? `[transfer ${p.transfer.map(b => b.byteLength)}]` : '[]';
           return `${text} ${p.origin} ${transfer}`;
         })"))
    .iter()
    .filter_map(|v| v.as_string())
    .collect()
}

/// Record the app's `CustomEvent`s among the posted messages.
pub fn record_events(canvas: &web_sys::Element, names: &[&str]) {
    let listen = Function::new_with_args(
        "canvas, name",
        "canvas.addEventListener(name, e => globalThis.__posted.push(name + ' ' +
           JSON.stringify(e.detail, (k, v) => v instanceof ArrayBuffer ? Array.from(new Uint8Array(v)) : v)))",
    );
    for name in names {
        listen.call2(&JsValue::NULL, canvas, &(*name).into()).expect("listen");
    }
}

pub fn object(fields: &[(&str, JsValue)]) -> JsValue {
    let object = Object::new();
    for (key, value) in fields {
        Reflect::set(&object, &(*key).into(), value).expect("set");
    }
    object.into()
}

pub fn blob(text: &str) -> JsValue {
    Function::new_with_args("t", "return new Blob([t])").call1(&JsValue::NULL, &text.into()).expect("Blob")
}

pub enum Who {
    Parent,
    Stranger,
    Nobody,
}

/// A `message` event on the window.
pub fn send(origin: &str, who: Who, data: &JsValue) {
    let source = match who {
        Who::Parent => js("globalThis.parent"),
        Who::Stranger => js("({})"),
        Who::Nobody => JsValue::NULL,
    };
    Function::new_with_args(
        "origin, source, data",
        "const e = new Event('message');
         Object.defineProperties(e, { origin: { value: origin }, source: { value: source }, data: { value: data } });
         globalThis.__bus.dispatchEvent(e);",
    )
    .call3(&JsValue::NULL, &origin.into(), &source, data)
    .expect("dispatch");
}

/// A `CustomEvent` on the canvas, as a page host dispatches it.
pub fn emit(canvas: &web_sys::Element, name: &str, detail: &JsValue) {
    Function::new_with_args("canvas, name, detail", "canvas.dispatchEvent(new CustomEvent(name, { detail }))")
        .call3(&JsValue::NULL, canvas, &name.into(), detail)
        .expect("dispatch");
}
