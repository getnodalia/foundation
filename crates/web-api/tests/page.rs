// SPDX-License-Identifier: MIT OR Apache-2.0
//! What the black-box tests do not reach: long parameters and arguments of the wrong type.
#![cfg(target_arch = "wasm32")]
// `wasm_bindgen_test` functions are not `#[test]` to Clippy.
#![allow(clippy::expect_used)]

use std::cell::RefCell;
use std::future::{Future, ready};
use std::pin::Pin;
use std::rc::Rc;

use js_sys::{Array, Function, Promise, Reflect};
use nodalia_web_api::methods::Methods;
use nodalia_web_api::page::{PageApi, Request};
use serde_json::{Value, json};
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::JsFuture;
use wasm_bindgen_test::wasm_bindgen_test;

fn install(app: &str) -> Rc<RefCell<Vec<Value>>> {
    let seen: Rc<RefCell<Vec<Value>>> = Rc::default();
    let log = seen.clone();
    let request: Request = Rc::new(move |_, params| {
        log.borrow_mut().push(params);
        Box::pin(ready(json!({"ok": true}))) as Pin<Box<dyn Future<Output = Value>>>
    });
    Rc::new(PageApi::new(app, Methods::default(), request)).install().expect("install");
    seen
}

fn call(app: &str, name: &str, args: &[JsValue]) -> JsFuture {
    let api = Reflect::get(&js_sys::global(), &app.into()).expect("installed");
    let function: Function = Reflect::get(&api, &name.into()).expect("function").unchecked_into();
    let promise: Promise = function.apply(&api, &args.iter().collect::<Array>()).expect("a promise").unchecked_into();
    JsFuture::from(promise)
}

#[wasm_bindgen_test]
async fn long_parameters_arrive_whole() {
    let seen = install("long");
    let text = "añ 📄 \"\\\n".repeat(5000);
    let params = js_sys::Object::new();
    Reflect::set(&params, &"text".into(), &text.as_str().into()).expect("set");
    call("long", "docInspect", &[params.into()]).await.expect("resolves");
    assert_eq!(seen.borrow()[0], json!({"text": text}));
}

#[wasm_bindgen_test]
async fn names_must_be_strings() {
    let seen = install("typed");
    for function in ["request", "execute"] {
        let error = call("typed", function, &[5.into()]).await.expect_err("refused");
        assert!(error.is_instance_of::<js_sys::Error>());
    }
    assert!(seen.borrow().is_empty());
}
