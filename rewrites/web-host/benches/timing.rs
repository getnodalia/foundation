// SPDX-License-Identifier: MIT OR Apache-2.0
//! The bridge under Node:
//! `cargo test --release --target wasm32-unknown-unknown --test timing -- --nocapture`
#![cfg(target_arch = "wasm32")]

use std::cell::Cell;
use std::rc::Rc;

use js_sys::Uint8Array;
use nodalia_web_host::web::Host;
use wasm_bindgen::JsValue;
use wasm_bindgen_test::{console_log, wasm_bindgen_test};

#[path = "../tests/support/dom.rs"]
mod dom;
use dom::*;

fn each_us(rounds: u32, mut work: impl FnMut(u32)) -> f64 {
    let start = js_sys::Date::now();
    for i in 0..rounds {
        work(i);
    }
    (js_sys::Date::now() - start) * 1000.0 / f64::from(rounds)
}

#[wasm_bindgen_test]
fn bridge() {
    browser("", true);
    let canvas = canvas(Some("page"));
    let host = Host::connect("bench", &canvas).expect("hosted");
    let count = Rc::new(Cell::new(0u32));
    let seen = count.clone();
    host.listen(move |_| seen.set(seen.get() + 1));
    let open = object(&[("name", "a.pdf".into()), ("bytes", JsValue::from(Uint8Array::new_with_length(1 << 20)))]);
    console_log!("deliver open, 1 MiB view: {:.2} us", each_us(20_000, |_| emit(&canvas, "bench:open", &open)));
    assert_eq!(count.get(), 20_000);
    console_log!("post_dirty, toggling: {:.2} us", each_us(20_000, |i| host.post_dirty(i % 2 == 0)));
    let bytes = vec![7u8; 8 << 20];
    console_log!("post_save, 8 MiB: {:.0} us", each_us(30, |_| host.post_save("out.bin", &bytes, None, false).expect("posted")));
}
