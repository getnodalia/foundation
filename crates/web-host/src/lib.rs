// SPDX-License-Identifier: MIT OR Apache-2.0
//! The message bridge between a web build of an app and the page that embeds it, such as a file
//! manager. The host gives the app a file; the app reports unsaved changes and hands saved bytes
//! back.
//!
//! This is a wire contract: host pages depend on the exact names. Every message type is
//! `<app>:<kind>`. A page is hosted in one of two ways ([`Mode`]): in a frame, where messages go
//! through `postMessage` between windows of one origin, or inside the host's own page, where they
//! are `CustomEvent`s on the app's canvas.
//!
//! This part builds everywhere; `web`, the bridge itself, only on `wasm32`.

/// The version of this contract, sent with `ready`.
pub const VERSION: &str = "1";

/// The longest file name, in characters, that [`file_name`] returns from what a host sends.
pub const MAX_NAME_CHARS: usize = 255;

/// How the app is hosted.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Mode {
    /// In a frame of the host's page.
    Parent,
    /// In the host's own page.
    Page,
}

impl Mode {
    /// The mode asked for by the page's query string (`host=parent`) or by the canvas's
    /// `data-host` attribute (`page`).
    pub fn detect(query: &str, data_host: Option<&str>) -> Option<Self> {
        let query = query.strip_prefix('?').unwrap_or(query);
        if query.split('&').any(|pair| pair == "host=parent") {
            Some(Mode::Parent)
        } else if data_host == Some("page") {
            Some(Mode::Page)
        } else {
            None
        }
    }
}

/// A message from the app to the host.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Outgoing {
    /// The app is listening.
    Ready,
    /// Store these bytes.
    Save,
    /// Whether there are unsaved changes.
    Dirty,
    /// Something could not be done.
    Failed,
    /// Pass this file to another app.
    Handoff,
}

impl Outgoing {
    /// The name after `<app>:`.
    pub const fn kind(self) -> &'static str {
        match self {
            Outgoing::Ready => "ready",
            Outgoing::Save => "save",
            Outgoing::Dirty => "dirty",
            Outgoing::Failed => "failed",
            Outgoing::Handoff => "handoff",
        }
    }
}

/// A message from the host to the app.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Incoming {
    /// What the host can do.
    Host,
    /// Open this file.
    Open,
    /// Attach this PDF to the document.
    AttachPdf,
    /// A save was stored.
    Saved,
    /// A handoff was carried out.
    HandoffDone,
}

impl Incoming {
    /// Every kind.
    pub const ALL: [Self; 5] = [Incoming::Host, Incoming::Open, Incoming::AttachPdf, Incoming::Saved, Incoming::HandoffDone];

    /// The name after `<app>:`.
    pub const fn kind(self) -> &'static str {
        match self {
            Incoming::Host => "host",
            Incoming::Open => "open",
            Incoming::AttachPdf => "attach-pdf",
            Incoming::Saved => "saved",
            Incoming::HandoffDone => "handoff-done",
        }
    }

    /// The kind of a message of type `message_type`, if it is exactly `<app>:<kind>`.
    pub fn parse(app: &str, message_type: &str) -> Option<Self> {
        let kind = message_type.strip_prefix(app)?.strip_prefix(':')?;
        Self::ALL.into_iter().find(|incoming| incoming.kind() == kind)
    }
}

/// `<app>:<kind>`.
pub fn message_type(app: &str, kind: &str) -> String {
    format!("{app}:{kind}")
}

/// A plain file name from what a host sends: the last component, without control characters,
/// trimmed, and no longer than [`MAX_NAME_CHARS`]. `fallback`, as given, if nothing usable is left.
pub fn file_name(raw: Option<&str>, fallback: &str) -> String {
    let raw = raw.unwrap_or_default();
    // Both separators are ASCII, so the byte after one starts a character.
    let start = raw.bytes().rposition(|b| b == b'/' || b == b'\\').map_or(0, |at| at + 1);
    let mut chars = raw.get(start..).unwrap_or_default().chars().filter(|c| !c.is_control()).skip_while(|c| c.is_whitespace());

    let mut name = String::new();
    name.extend(chars.by_ref().take(MAX_NAME_CHARS));
    // Spaces at the end of the first characters stay only if something follows them.
    if !chars.any(|c| !c.is_whitespace()) {
        name.truncate(name.trim_end().len());
    }
    if matches!(name.as_str(), "" | "." | "..") { fallback.to_owned() } else { name }
}

#[cfg(target_arch = "wasm32")]
pub mod web;
