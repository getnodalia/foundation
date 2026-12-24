// SPDX-License-Identifier: MIT OR Apache-2.0
//! Gives a web build of an app a JavaScript object, `window.<app>`, through which an agent or a
//! host page calls the same commands the desktop control channel offers.
//!
//! [`methods`] and [`reply`] build everywhere; `page` only on `wasm32`.
//!
//! ```ignore
//! let request: page::Request = Rc::new(move |method, params| {
//!     let app = app.clone();
//!     Box::pin(async move { app.answer(&method, params).await })
//! });
//! Rc::new(page::PageApi::new("myapp", methods::Methods::default(), request)).install()?;
//! ```

pub mod methods {
    //! Which command each function of the JavaScript object sends.

    /// The method name behind each function; a function whose name is `None` is not created.
    #[derive(Clone, Copy, Debug, PartialEq, Eq)]
    pub struct Methods {
        /// `commands()`
        pub commands: Option<&'static str>,
        /// `execute(command, params)`
        pub execute: Option<&'static str>,
        /// `docInspect(params)`
        pub doc_inspect: Option<&'static str>,
        /// `uiInspect(params)`
        pub ui_inspect: Option<&'static str>,
        /// `screenshot(params)`
        pub screenshot: Option<&'static str>,
    }

    impl Methods {
        /// No function but `request`.
        pub const NONE: Self = Self { commands: None, execute: None, doc_inspect: None, ui_inspect: None, screenshot: None };
    }

    /// The method names of the desktop control channel.
    impl Default for Methods {
        fn default() -> Self {
            Self {
                commands: Some("engine.commands"),
                execute: Some("engine.execute"),
                doc_inspect: Some("document.inspect"),
                ui_inspect: Some("ui.inspect"),
                screenshot: Some("ui.screenshot"),
            }
        }
    }
}

pub mod reply {
    //! Shaping of replies, `{"ok": bool, "result": ..., "error": ...}`.

    use serde_json::Value;

    /// The names under which an app may send an inline PNG, in order of preference.
    const IMAGE_KEYS: [&str; 4] = ["pngBase64", "png_base64", "png", "base64"];

    /// Puts a screenshot reply's image under `result.data` as well, unless the reply is a failure,
    /// its result is not an object, or it already has `data`.
    pub fn screenshot_data(mut reply: Value) -> Value {
        if reply.get("ok") == Some(&Value::Bool(false)) {
            return reply;
        }
        if let Some(Value::Object(result)) = reply.get_mut("result")
            && !result.contains_key("data")
            && let Some(image) = IMAGE_KEYS.iter().find_map(|&key| result.get(key).and_then(Value::as_str))
        {
            let data = Value::String(image.to_owned());
            result.insert("data".to_owned(), data);
        }
        reply
    }
}

#[cfg(target_arch = "wasm32")]
pub mod page;
