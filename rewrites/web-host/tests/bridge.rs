// SPDX-License-Identifier: MIT OR Apache-2.0
//! The bridge under Node: a stand-in for the browser's `window`, its parent and the canvas, then
//! the public API as an app's web shell calls it.
#![cfg(target_arch = "wasm32")]

use std::cell::RefCell;
use std::rc::Rc;

use js_sys::{Array, Function, Object, Reflect, Uint8Array};
use nodalia_web_host::Mode;
use nodalia_web_host::web::{FileData, Host, Message};
use wasm_bindgen::{JsCast, JsValue};
use wasm_bindgen_test::wasm_bindgen_test;

#[path = "support/dom.rs"]
mod dom;
use dom::*;

/// What a handler received, as text.
type Seen = Rc<RefCell<Vec<String>>>;

fn describe(message: Message) -> String {
    let file = |data: &FileData| match data {
        FileData::Bytes(b) => format!("bytes {:?} size {}", b.to_vec(), data.size()),
        FileData::Blob(_) => format!("blob size {}", data.size()),
    };
    match message {
        Message::Host { version, handoff } => format!("host {version} {handoff}"),
        Message::Open { name, data } => format!("open {name} {}", file(&data)),
        Message::AttachPdf { name, bytes, page, insertion, width, height } => {
            format!("attach {name} {:?} {page} {insertion:?} {width}x{height}", bytes.to_vec())
        }
        Message::Saved { id } => format!("saved {id}"),
        Message::HandoffDone { name, app } => format!("handoff-done {name} {app}"),
    }
}

fn listen(host: &Host) -> Seen {
    let seen: Seen = Rc::default();
    let log = seen.clone();
    host.listen(move |m| log.borrow_mut().push(describe(m)));
    seen
}

fn bytes(of: &[u8]) -> JsValue {
    Uint8Array::from(of).into()
}

#[wasm_bindgen_test]
fn not_hosted() {
    browser("", true);
    assert!(Host::connect("none", &canvas(None)).is_none());
    assert!(Host::connect("none", &canvas(Some("frame"))).is_none());
    browser("?host=parent", false);
    assert!(Host::connect("none", &canvas(None)).is_none(), "a parent on another origin");
    browser("?host=parent", true);
    js("globalThis.parent = globalThis");
    assert!(Host::connect("none", &canvas(None)).is_none(), "not framed");
    // As across origins: the location object is there, reading its origin throws.
    js("globalThis.parent = { location: { get origin() { throw new Error('cross-origin') } } }");
    assert!(Host::connect("none", &canvas(None)).is_none(), "an unreadable parent");
}

#[wasm_bindgen_test]
fn parent_mode_posts_to_the_parent_origin() {
    browser("?host=parent", true);
    let host = Host::connect("par", &canvas(Some("page"))).expect("hosted");
    assert_eq!(host.mode(), Mode::Parent);
    host.post_ready("1.2.3", true).expect("posted");
    host.post_save("../dir/out.pdf", &[1, 2, 3], Some("s1"), true).expect("posted");
    host.post_save("", &[], None, false).expect("posted");
    host.post_failed("too large", None).expect("posted");
    host.post_failed("not stored", Some("s1")).expect("posted");
    host.post_handoff("a\\b.xlsx", &[9]).expect("posted");
    let sent = posted();
    assert_eq!(
        sent,
        [
            r#"{"type":"par:ready","version":"1","appVersion":"1.2.3","file":true} https://app.test []"#,
            r#"{"type":"par:save","name":"out.pdf","bytes":[1,2,3],"saveAs":true,"id":"s1"} https://app.test [transfer 3]"#,
            r#"{"type":"par:save","name":"document","bytes":[],"saveAs":false} https://app.test [transfer 0]"#,
            r#"{"type":"par:failed","error":"too large"} https://app.test []"#,
            r#"{"type":"par:failed","error":"not stored","id":"s1"} https://app.test []"#,
            r#"{"type":"par:handoff","name":"b.xlsx","bytes":[9]} https://app.test [transfer 1]"#,
        ]
    );
}

#[wasm_bindgen_test]
fn dirty_is_sent_on_change_and_a_failed_send_is_forgotten() {
    browser("?host=parent", true);
    let host = Host::connect("dirt", &canvas(None)).expect("hosted");
    for dirty in [false, false, true, true, false] {
        host.post_dirty(dirty);
    }
    let sent = posted();
    assert_eq!(sent.len(), 3, "{sent:?}");
    assert!(sent[0].contains(r#""dirty":false"#) && sent[1].contains(r#""dirty":true"#) && sent[2].contains(r#""dirty":false"#));
    js("globalThis.__fail = true");
    host.post_dirty(true);
    assert!(host.post_ready("1", false).is_err(), "a throwing postMessage is an error");
    js("globalThis.__fail = false");
    host.post_dirty(true);
    assert_eq!(posted().len(), 4);
}

#[wasm_bindgen_test]
fn parent_mode_hears_only_the_parent_on_its_origin() {
    browser("?host=parent", true);
    let host = Host::connect("hear", &canvas(None)).expect("hosted");
    let seen = listen(&host);
    let open = object(&[("type", "hear:open".into()), ("name", "a.pdf".into()), ("bytes", bytes(&[1]))]);
    send("https://other.test", Who::Parent, &open);
    send("https://app.test", Who::Stranger, &open);
    send("https://app.test", Who::Nobody, &open);
    send("https://app.test", Who::Parent, &object(&[("type", "else:open".into()), ("bytes", bytes(&[1]))]));
    send("https://app.test", Who::Parent, &object(&[("type", "hear:save".into())]));
    send("https://app.test", Who::Parent, &JsValue::from("hear:open"));
    send("https://app.test", Who::Parent, &JsValue::NULL);
    assert!(seen.borrow().is_empty(), "{:?}", seen.borrow());
    send("https://app.test", Who::Parent, &open);
    assert_eq!(*seen.borrow(), ["open a.pdf bytes [1] size 1"]);
}

#[wasm_bindgen_test]
fn page_mode_uses_events_on_the_canvas() {
    browser("", true);
    let canvas = canvas(Some("page"));
    let host = Host::connect("page", &canvas).expect("hosted");
    assert_eq!(host.mode(), Mode::Page);
    record_events(&canvas, &["page:ready", "page:dirty", "page:save", "page:failed", "page:handoff"]);
    host.post_ready("2", false).expect("dispatched");
    host.post_dirty(true);
    host.post_save("n.txt", b"hi", None, false).expect("dispatched");
    assert_eq!(
        posted(),
        [
            r#"page:ready {"version":"1","appVersion":"2","file":false}"#,
            r#"page:dirty {"dirty":true}"#,
            r#"page:save {"name":"n.txt","bytes":[104,105],"saveAs":false}"#,
        ]
    );
    let seen = listen(&host);
    emit(&canvas, "page:open", &object(&[("name", "x".into()), ("bytes", bytes(&[2, 3]))]));
    emit(&canvas, "other:open", &object(&[("name", "x".into()), ("bytes", bytes(&[2, 3]))]));
    assert_eq!(*seen.borrow(), ["open x bytes [2, 3] size 2"]);
}

#[wasm_bindgen_test]
fn every_incoming_message_is_parsed_and_checked() {
    browser("", true);
    let canvas = canvas(Some("page"));
    let host = Host::connect("in", &canvas).expect("hosted");
    let seen = listen(&host);
    let take = || std::mem::take(&mut *seen.borrow_mut());

    emit(&canvas, "in:host", &object(&[("version", "1".into()), ("handoff", true.into())]));
    emit(&canvas, "in:host", &object(&[("handoff", "true".into())]));
    emit(&canvas, "in:host", &JsValue::NULL);
    assert_eq!(take(), ["host 1 true", "host 1 false", "host 1 false"]);

    let buffer = Uint8Array::from(&[7u8, 8][..]).buffer();
    emit(&canvas, "in:open", &object(&[("name", "../../a.pdf".into()), ("bytes", buffer.into()), ("size", 1e12.into())]));
    emit(&canvas, "in:open", &object(&[("bytes", bytes(&[1])), ("name", 5.into())]));
    emit(&canvas, "in:open", &object(&[("file", blob("hello")), ("size", 1.into()), ("bytes", bytes(&[1]))]));
    emit(&canvas, "in:open", &object(&[("file", "no".into()), ("bytes", bytes(&[4]))]));
    for bad in [object(&[("name", "a".into())]), object(&[("bytes", "text".into())]), object(&[("bytes", Array::new().into())]), JsValue::NULL] {
        emit(&canvas, "in:open", &bad);
    }
    assert_eq!(
        take(),
        ["open a.pdf bytes [7, 8] size 2", "open document bytes [1] size 1", "open document blob size 5", "open document bytes [4] size 1"]
    );

    emit(&canvas, "in:saved", &object(&[("id", "s9".into())]));
    emit(&canvas, "in:saved", &object(&[("id", 9.into())]));
    emit(&canvas, "in:saved", &object(&[]));
    emit(&canvas, "in:handoff-done", &object(&[("name", "../x".into()), ("app", "other".into())]));
    emit(&canvas, "in:handoff-done", &JsValue::NULL);
    assert_eq!(take(), ["saved s9", "handoff-done ../x other", "handoff-done  "]);

    let attach = || {
        object(&[
            ("name", "dir/p.pdf".into()),
            ("bytes", bytes(&[1, 2])),
            ("page", 3.into()),
            ("insertion", Array::of3(&1.into(), &(-2.5).into(), &0.into()).into()),
            ("width", 10.into()),
            ("height", 0.5.into()),
        ])
    };
    emit(&canvas, "in:attach-pdf", &attach());
    assert_eq!(take(), ["attach p.pdf [1, 2] 3 [1.0, -2.5, 0.0] 10x0.5"]);
    let wrong: [(&str, JsValue); 14] = [
        ("bytes", JsValue::NULL),
        ("bytes", "x".into()),
        ("page", 0.into()),
        ("page", 1.5.into()),
        ("page", f64::NAN.into()),
        ("page", 4_294_967_296.0.into()),
        ("page", "1".into()),
        ("insertion", Array::of2(&0.into(), &0.into()).into()),
        ("insertion", Array::of3(&0.into(), &f64::INFINITY.into(), &0.into()).into()),
        ("insertion", "0,0,0".into()),
        ("width", 0.into()),
        ("width", f64::INFINITY.into()),
        ("height", (-1).into()),
        ("height", JsValue::UNDEFINED),
    ];
    for (key, value) in wrong {
        let data = attach();
        Reflect::set(&data, &key.into(), &value).expect("set");
        emit(&canvas, "in:attach-pdf", &data);
        assert!(seen.borrow().is_empty(), "{key} = {value:?}");
    }
}

#[wasm_bindgen_test]
fn a_reply_dispatched_while_the_handler_runs_waits_its_turn() {
    browser("", true);
    let canvas = canvas(Some("page"));
    let host = Rc::new(Host::connect("again", &canvas).expect("hosted"));
    // The page answers a save while the app is still posting it.
    let answer = Function::new_with_args(
        "canvas",
        "canvas.addEventListener('again:save', e => canvas.dispatchEvent(new CustomEvent('again:saved', { detail: { id: e.detail.id } })))",
    );
    answer.call1(&JsValue::NULL, &canvas).expect("listener");
    let seen: Seen = Rc::default();
    let (log, sender) = (seen.clone(), host.clone());
    host.listen(move |message| {
        let text = describe(message);
        log.borrow_mut().push(format!("start {text}"));
        if text.starts_with("open") {
            sender.post_save("a", &[1], Some("k"), false).expect("posted");
        }
        log.borrow_mut().push("end".into());
    });
    emit(&canvas, "again:open", &object(&[("name", "a".into()), ("bytes", bytes(&[1]))]));
    assert_eq!(*seen.borrow(), ["start open a bytes [1] size 1", "end", "start saved k", "end"]);
}

#[wasm_bindgen_test]
fn bytes_are_viewed_not_copied() {
    browser("", true);
    let canvas = canvas(Some("page"));
    let host = Host::connect("view", &canvas).expect("hosted");
    let got: Rc<RefCell<Option<Uint8Array>>> = Rc::default();
    let slot = got.clone();
    host.listen(move |m| {
        if let Message::Open { data: FileData::Bytes(b), .. } = m {
            *slot.borrow_mut() = Some(b);
        }
    });
    let buffer = js_sys::ArrayBuffer::new(16 << 20);
    emit(&canvas, "view:open", &object(&[("bytes", buffer.clone().into())]));
    let view = got.borrow_mut().take().expect("opened");
    assert!(Object::is(&view.buffer(), &buffer));
}

#[wasm_bindgen_test]
fn the_message_object_has_no_other_fields() {
    browser("?host=parent", true);
    let host = Host::connect("keys", &canvas(None)).expect("hosted");
    host.post_dirty(true);
    let keys = js("Object.keys(globalThis.__posted[0].m).join()").unchecked_into::<js_sys::JsString>();
    assert_eq!(String::from(keys), "type,dirty");
}
