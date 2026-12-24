// SPDX-License-Identifier: MIT OR Apache-2.0
//! The bridge in the browser.

use std::cell::{Cell, RefCell};
use std::collections::VecDeque;
use std::rc::Rc;

use js_sys::{Array, ArrayBuffer, Object, Reflect, Uint8Array};
use wasm_bindgen::closure::Closure;
use wasm_bindgen::prelude::wasm_bindgen;
use wasm_bindgen::{JsCast, JsValue};
use web_sys::{Blob, CustomEvent, CustomEventInit, Element, Event, MessageEvent, Window};

use crate::{Incoming, Mode, Outgoing, VERSION, file_name, message_type};

// The fields of the contract, read and written as plain properties: naming a property through
// `Reflect` would copy its name into JavaScript on every access. Reading one of `null` throws.
#[wasm_bindgen]
extern "C" {
    type Fields;

    #[wasm_bindgen(method, getter, catch, js_name = type)]
    fn kind(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn version(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn handoff(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn name(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn file(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn bytes(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn page(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn insertion(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn width(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn height(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn id(this: &Fields) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(method, getter, catch)]
    fn app(this: &Fields) -> Result<JsValue, JsValue>;
}

/// The content of a file to open.
#[derive(Clone, Debug)]
pub enum FileData {
    /// A view of the bytes the host sent, not a copy.
    Bytes(Uint8Array),
    /// A file or blob, still to be read.
    Blob(Blob),
}

impl FileData {
    /// The number of bytes.
    pub fn size(&self) -> f64 {
        match self {
            FileData::Bytes(bytes) => f64::from(bytes.length()),
            FileData::Blob(blob) => blob.size(),
        }
    }
}

/// A valid message from the host.
#[derive(Clone, Debug)]
pub enum Message {
    /// What the host can do.
    Host {
        /// The host's version of the contract.
        version: String,
        /// Whether it takes [`Host::post_handoff`].
        handoff: bool,
    },
    /// Open this file.
    Open {
        /// A plain file name.
        name: String,
        /// The content.
        data: FileData,
    },
    /// Attach a PDF to a page of the document.
    AttachPdf {
        /// A plain file name.
        name: String,
        /// The PDF.
        bytes: Uint8Array,
        /// The page, from 1.
        page: u32,
        /// Where on the page.
        insertion: [f64; 3],
        /// The width it takes, above 0.
        width: f64,
        /// The height it takes, above 0.
        height: f64,
    },
    /// The save with this id was stored.
    Saved {
        /// The id the app sent with the save.
        id: String,
    },
    /// A handoff was carried out.
    HandoffDone {
        /// The file's name, as the host sent it.
        name: String,
        /// The app that took it.
        app: String,
    },
}

/// Where messages go.
enum Link {
    Parent { window: Window, parent: Window, origin: String },
    Page,
}

/// The connection to the page that hosts the app.
pub struct Host {
    app: &'static str,
    canvas: Element,
    link: Link,
    /// The last value of `dirty` that was sent.
    dirty: Cell<Option<bool>>,
}

impl Host {
    /// Connects if the page is hosted. In a frame, the parent must be another window of the same
    /// origin.
    pub fn connect(app: &'static str, canvas: &Element) -> Option<Self> {
        let window = web_sys::window()?;
        let query = window.location().search().unwrap_or_default();
        let link = match Mode::detect(&query, canvas.get_attribute("data-host").as_deref())? {
            Mode::Page => Link::Page,
            Mode::Parent => {
                let parent = window.parent().ok()??;
                if Object::is(&parent, &window) {
                    return None;
                }
                let origin = window.location().origin().ok()?;
                if parent.location().origin().ok()? != origin {
                    return None;
                }
                Link::Parent { window, parent, origin }
            }
        };
        Some(Self { app, canvas: canvas.clone(), link, dirty: Cell::new(None) })
    }

    /// How the app is hosted.
    pub fn mode(&self) -> Mode {
        match self.link {
            Link::Parent { .. } => Mode::Parent,
            Link::Page => Mode::Page,
        }
    }

    /// Calls `handler` with each valid message, for as long as the page lives. It is never
    /// re-entered: what arrives while it runs is delivered after it returns, in order.
    pub fn listen(&self, handler: impl FnMut(Message) + 'static) {
        let inbox = Rc::new(Inbox { waiting: RefCell::default(), handler: RefCell::new(Box::new(handler)) });
        let app = self.app;
        match &self.link {
            Link::Parent { window, parent, origin } => {
                let (parent, origin) = (parent.clone(), origin.clone());
                // `Fn`, not `FnMut`: the bindings refuse to re-enter an `FnMut`.
                let listener = Closure::<dyn Fn(Event)>::new(move |event: Event| {
                    let event: &MessageEvent = event.unchecked_ref();
                    if event.origin() != origin || !event.source().is_some_and(|source| Object::is(&source, &parent)) {
                        return;
                    }
                    let data = event.data();
                    let data: &Fields = data.unchecked_ref();
                    let Some(kind) = value(data.kind()).as_string().and_then(|t| Incoming::parse(app, &t)) else { return };
                    inbox.deliver(read(kind, data));
                });
                // Adding a listener for a valid type cannot fail.
                let _ = window.add_event_listener_with_callback("message", listener.as_ref().unchecked_ref());
                listener.forget();
            }
            Link::Page => {
                for kind in Incoming::ALL {
                    let inbox = inbox.clone();
                    let listener = Closure::<dyn Fn(Event)>::new(move |event: Event| {
                        let event: &CustomEvent = event.unchecked_ref();
                        inbox.deliver(read(kind, event.detail().unchecked_ref()));
                    });
                    let name = message_type(app, kind.kind());
                    // As above.
                    let _ = self.canvas.add_event_listener_with_callback(&name, listener.as_ref().unchecked_ref());
                    listener.forget();
                }
            }
        }
    }

    /// Says the app is listening. `reads_files` tells the host it may send a file as a `Blob`.
    pub fn post_ready(&self, app_version: &str, reads_files: bool) -> Result<(), String> {
        let fields = [("version", VERSION.into()), ("appVersion", app_version.into()), ("file", reads_files.into())];
        self.post(Outgoing::Ready, &fields, None)
    }

    /// Says whether there are unsaved changes, if that is news to the host.
    pub fn post_dirty(&self, dirty: bool) {
        let previous = self.dirty.get();
        if previous == Some(dirty) {
            return;
        }
        // Recorded first: the host may change it while the message is dispatched.
        self.dirty.set(Some(dirty));
        if self.post(Outgoing::Dirty, &[("dirty", dirty.into())], None).is_err() && self.dirty.get() == Some(dirty) {
            self.dirty.set(previous);
        }
    }

    /// Asks the host to store `bytes`. With an `id`, the host answers [`Message::Saved`].
    pub fn post_save(&self, name: &str, bytes: &[u8], id: Option<&str>, save_as: bool) -> Result<(), String> {
        let name = file_name(Some(name), "document");
        let buffer = Uint8Array::from(bytes).buffer();
        let mut fields = vec![("name", name.into()), ("bytes", buffer.clone().into()), ("saveAs", save_as.into())];
        fields.extend(id.map(|id| ("id", id.into())));
        self.post(Outgoing::Save, &fields, Some(&buffer))
    }

    /// Says that something could not be done, such as the save with this `id`.
    pub fn post_failed(&self, error: &str, id: Option<&str>) -> Result<(), String> {
        let mut fields = vec![("error", error.into())];
        fields.extend(id.map(|id| ("id", id.into())));
        self.post(Outgoing::Failed, &fields, None)
    }

    /// Asks the host to pass a file to another app.
    pub fn post_handoff(&self, name: &str, bytes: &[u8]) -> Result<(), String> {
        let name = file_name(Some(name), "document");
        let buffer = Uint8Array::from(bytes).buffer();
        self.post(Outgoing::Handoff, &[("name", name.into()), ("bytes", buffer.clone().into())], Some(&buffer))
    }

    /// Sends a message with the fields in order. `transfer` is moved to the parent window, not
    /// copied.
    fn post(&self, kind: Outgoing, fields: &[(&str, JsValue)], transfer: Option<&ArrayBuffer>) -> Result<(), String> {
        self.send(&message_type(self.app, kind.kind()), fields, transfer).map_err(|error| text(&error))
    }

    fn send(&self, kind: &str, fields: &[(&str, JsValue)], transfer: Option<&ArrayBuffer>) -> Result<(), JsValue> {
        let message = Object::new();
        let set = |name: &str, value: &JsValue| Reflect::set(&message, &name.into(), value);
        if matches!(self.link, Link::Parent { .. }) {
            set("type", &kind.into())?;
        }
        for (name, value) in fields {
            set(name, value)?;
        }
        match &self.link {
            Link::Parent { parent, origin, .. } => match transfer {
                Some(buffer) => parent.post_message_with_transfer(&message, origin, &Array::of1(buffer)),
                None => parent.post_message(&message, origin),
            },
            Link::Page => {
                let init = CustomEventInit::new();
                init.set_detail(&message);
                let event = CustomEvent::new_with_event_init_dict(kind, &init)?;
                self.canvas.dispatch_event(&event).map(|_| ())
            }
        }
    }
}

/// The handler of one [`Host::listen`], and what waits for it.
struct Inbox {
    waiting: RefCell<VecDeque<Message>>,
    handler: RefCell<Box<dyn FnMut(Message)>>,
}

impl Inbox {
    /// Queues the message, and empties the queue unless a call further up the stack is doing so.
    fn deliver(&self, message: Option<Message>) {
        let Some(message) = message else { return };
        self.waiting.borrow_mut().push_back(message);
        // The handler is borrowed exactly while the queue is being emptied.
        let Ok(mut handler) = self.handler.try_borrow_mut() else { return };
        loop {
            // The queue is released before the handler runs, so it can take more.
            let next = self.waiting.borrow_mut().pop_front();
            let Some(next) = next else { break };
            handler(next);
        }
    }
}

/// A field that was read; `undefined` if there was nothing to read it from.
fn value(field: Result<JsValue, JsValue>) -> JsValue {
    field.unwrap_or(JsValue::UNDEFINED)
}

/// A `Uint8Array`, or a view of the whole of an `ArrayBuffer`.
fn byte_view(value: JsValue) -> Option<Uint8Array> {
    match value.dyn_into::<Uint8Array>() {
        Ok(view) => Some(view),
        Err(other) => other.dyn_ref::<ArrayBuffer>().map(|buffer| Uint8Array::new(buffer)),
    }
}

/// The message in `data`, or `None` if a field it needs is missing or wrong.
fn read(kind: Incoming, data: &Fields) -> Option<Message> {
    let string = |field| value(field).as_string();
    let positive = |field| value(field).as_f64().filter(|n| n.is_finite() && *n > 0.0);
    Some(match kind {
        Incoming::Host => Message::Host {
            version: string(data.version()).unwrap_or_else(|| VERSION.to_owned()),
            handoff: value(data.handoff()).as_bool() == Some(true),
        },
        Incoming::Open => {
            let content = match value(data.file()).dyn_into::<Blob>() {
                Ok(blob) => FileData::Blob(blob),
                Err(_) => FileData::Bytes(byte_view(value(data.bytes()))?),
            };
            Message::Open { name: file_name(string(data.name()).as_deref(), "document"), data: content }
        }
        Incoming::AttachPdf => {
            let page = value(data.page()).as_f64().filter(|n| n.fract() == 0.0 && *n >= 1.0 && *n <= f64::from(u32::MAX))?;
            let insertion = value(data.insertion()).dyn_into::<Array>().ok().filter(|a| a.length() == 3)?;
            let coordinate = |i: u32| insertion.get(i).as_f64().filter(|n| n.is_finite());
            Message::AttachPdf {
                name: file_name(string(data.name()).as_deref(), "document.pdf"),
                bytes: byte_view(value(data.bytes()))?,
                // A whole number in range, so the cast is exact.
                page: page as u32,
                insertion: [coordinate(0)?, coordinate(1)?, coordinate(2)?],
                width: positive(data.width())?,
                height: positive(data.height())?,
            }
        }
        Incoming::Saved => Message::Saved { id: string(data.id())? },
        Incoming::HandoffDone => Message::HandoffDone { name: string(data.name()).unwrap_or_default(), app: string(data.app()).unwrap_or_default() },
    })
}

/// A thrown value as text.
fn text(error: &JsValue) -> String {
    error.as_string().or_else(|| error.dyn_ref::<Object>().map(|object| String::from(object.to_string()))).unwrap_or_else(|| format!("{error:?}"))
}
