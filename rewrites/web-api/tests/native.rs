// SPDX-License-Identifier: MIT OR Apache-2.0
//! The parts that need no browser: the method table and the screenshot reply shaping.
#![cfg(not(target_arch = "wasm32"))]

use nodalia_web_api::methods::Methods;
use nodalia_web_api::reply::screenshot_data;
use serde_json::json;

#[test]
fn the_default_table_names_the_desktop_control_methods() {
    let Methods { commands, execute, doc_inspect, ui_inspect, screenshot } = Methods::default();
    assert_eq!(commands, Some("engine.commands"));
    assert_eq!(execute, Some("engine.execute"));
    assert_eq!(doc_inspect, Some("document.inspect"));
    assert_eq!(ui_inspect, Some("ui.inspect"));
    assert_eq!(screenshot, Some("ui.screenshot"));
}

#[test]
fn the_empty_table_and_struct_update() {
    const NONE: Methods = Methods::NONE;
    assert_eq!(NONE, Methods { commands: None, execute: None, doc_inspect: None, ui_inspect: None, screenshot: None });
    let some = Methods { execute: Some("run"), ..Methods::NONE };
    let copy = some;
    assert_eq!(copy, some);
    assert_ne!(some, Methods::NONE);
    assert!(format!("{some:?}").contains("run"));
}

#[test]
fn an_inline_png_is_also_under_data() {
    for field in ["pngBase64", "png_base64", "png", "base64"] {
        for ok in [Some(true), None] {
            let mut reply = json!({"result": {field: "UE5H", "width": 2}});
            if let Some(ok) = ok {
                reply["ok"] = json!(ok);
            }
            let mut expected = reply.clone();
            expected["result"]["data"] = json!("UE5H");
            assert_eq!(screenshot_data(reply), expected, "{field}");
        }
    }
    // The first of the four names that holds a string wins.
    let reply = json!({"ok": true, "result": {"base64": "d", "png": "c", "png_base64": "b", "pngBase64": 1}});
    assert_eq!(screenshot_data(reply)["result"]["data"], "b");
}

#[test]
fn other_replies_are_left_alone() {
    for reply in [
        json!({"ok": true, "result": {"data": "own", "png": "other"}}),
        json!({"ok": true, "result": {"data": null, "png": "UE5H"}}),
        json!({"ok": true, "result": {"path": "/tmp/a.png"}}),
        json!({"ok": true, "result": {"png": 7}}),
        json!({"ok": true, "result": "UE5H"}),
        json!({"ok": true, "result": [{"png": "UE5H"}]}),
        json!({"ok": true}),
        json!({"ok": false, "error": "no", "result": {"png": "UE5H"}}),
        json!(null),
        json!("text"),
        json!([1]),
    ] {
        assert_eq!(screenshot_data(reply.clone()), reply);
    }
}
