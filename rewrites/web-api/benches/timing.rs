// SPDX-License-Identifier: MIT OR Apache-2.0
//! Round trips through `window.<app>` under Node, against a channel that answers at once:
//! `cargo test --release --target wasm32-unknown-unknown --test timing -- --nocapture`
#![cfg(target_arch = "wasm32")]

use std::future::{Future, ready};
use std::pin::Pin;
use std::rc::Rc;

use js_sys::{Function, Promise, Reflect};
use nodalia_web_api::methods::Methods;
use nodalia_web_api::page::{PageApi, Request};
use serde_json::{Value, json};
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_futures::JsFuture;
use wasm_bindgen_test::{console_log, wasm_bindgen_test};

#[wasm_bindgen_test]
async fn round_trips() {
    let request: Request = Rc::new(|_, _| Box::pin(ready(json!({"ok": true, "result": {"n": 1}}))) as Pin<Box<dyn Future<Output = Value>>>);
    Rc::new(PageApi::new("bench", Methods::default(), request)).install().expect("install");
    let api = Reflect::get(&js_sys::global(), &"bench".into()).expect("window.bench");
    let call: Function = Reflect::get(&api, &"request".into()).expect("request").unchecked_into();
    let small = js_sys::JSON::parse(r#"{"x":1,"y":2}"#).expect("JSON");
    let large: JsValue = js_sys::JSON::parse(&format!(r#"{{"data":"{}"}}"#, "A".repeat(1 << 20))).expect("JSON");
    for (label, params, rounds) in [("small params", small, 5000u32), ("1 MiB params", large, 50)] {
        let start = js_sys::Date::now();
        for _ in 0..rounds {
            let promise: Promise = call.call2(&api, &"m".into(), &params).expect("call").unchecked_into();
            JsFuture::from(promise).await.expect("resolves");
        }
        let each = (js_sys::Date::now() - start) * 1000.0 / f64::from(rounds);
        console_log!("round trip, {label}: {each:.1} us");
    }
}
