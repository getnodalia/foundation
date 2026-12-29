//! Write a document in one pass. Asset names can be collected while the
//! model is serialized, so its JSON need not be materialized or parsed again.

use crate::{COMPRESSED_SINCE, EXTENSION, Image, LEGACY_EXTENSION, MIN_VERSION, VERSION};
use serde::Serialize;
use std::collections::{BTreeMap, HashSet};
use std::io::{self, Write};

/// Options and resources which precede the document.
pub struct FileHeader<'a> {
    /// Requested output revision.
    pub version: u32,
    /// Application and build identifier.
    pub generator: &'a str,
    /// Explicit PDF export preference.
    pub pdf_compatible: Option<bool>,
    /// Small raster preview.
    pub preview: Option<&'a Image>,
    /// Colour profiles sorted by name.
    pub profiles: &'a BTreeMap<&'a str, Image>,
    /// Optional companion document.
    pub pdf: Option<&'a Image>,
}

/// Write a model between its metadata and the table of resources it used.
/// The callback emits one JSON value and returns its referenced images.
pub fn write_file_json<'a>(
    mut out: impl Write,
    header: &FileHeader<'a>,
    pretty: bool,
    document: impl FnOnce(&mut dyn Write) -> io::Result<BTreeMap<&'a str, Image>>,
) -> io::Result<()> {
    let signature = match header.version {
        MIN_VERSION..=VERSION if header.version < COMPRESSED_SINCE => LEGACY_EXTENSION,
        MIN_VERSION..=VERSION => EXTENSION,
        _ => return Err(io::Error::new(io::ErrorKind::InvalidInput, "unsupported native file version")),
    };
    let mut json = Envelope::new(pretty);
    json.field(&mut out, "format", &signature)?;
    json.field(&mut out, "version", &header.version)?;
    json.field(&mut out, "generator", &header.generator)?;
    if let Some(flag) = header.pdf_compatible {
        json.field(&mut out, "pdfCompatible", &flag)?;
    }
    if let Some(item) = header.preview {
        json.field(&mut out, "preview", item)?;
    }
    if !header.profiles.is_empty() {
        json.field(&mut out, "profiles", header.profiles)?;
    }
    if let Some(item) = header.pdf {
        json.field(&mut out, "pdf", item)?;
    }
    json.key(&mut out, "document")?;
    let used = document(&mut Indent { on: pretty, inner: &mut out })?;
    json.field(&mut out, "images", &used)?;
    json.finish(&mut out)
}

/// Fold a nested JSON value into an enclosing object.
pub struct Indent<W: Write> {
    /// Destination.
    pub inner: W,
    /// Add one level after every newline when true.
    pub on: bool,
}
impl<W: Write> Write for Indent<W> {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        if !self.on {
            return self.inner.write(buf);
        }
        for line in buf.split_inclusive(|&c| c == b'\n') {
            self.inner.write_all(line)?;
            if line.ends_with(b"\n") {
                self.inner.write_all(b"  ")?;
            }
        }
        Ok(buf.len())
    }
    fn flush(&mut self) -> io::Result<()> {
        self.inner.flush()
    }
}

/// Builder for JSON objects with arbitrary streamed fields.
pub struct Envelope {
    pretty: bool,
    started: bool,
}
impl Envelope {
    /// Select compact output or two-space indentation.
    pub fn new(pretty: bool) -> Self {
        Self { pretty, started: false }
    }
    /// Emit the escaped field name. The caller must supply its complete value.
    pub fn key(&mut self, out: &mut impl Write, key: &str) -> io::Result<()> {
        out.write_all(if self.started { b"," } else { b"{" })?;
        self.started = true;
        if self.pretty {
            out.write_all(b"\n  ")?;
        }
        serde_json::to_writer(&mut *out, key)?;
        out.write_all(if self.pretty { b": " } else { b":" })
    }
    /// Serialize a single field through a bounded buffer. Never flush the outer
    /// compression stream between fields.
    pub fn field(&mut self, out: &mut impl Write, key: &str, value: &impl Serialize) -> io::Result<()> {
        self.key(out, key)?;
        let mut buffer = io::BufWriter::with_capacity(16384, out);
        let result = if self.pretty {
            serde_json::to_writer_pretty(Indent { inner: &mut buffer, on: true }, value)
        } else {
            serde_json::to_writer(&mut buffer, value)
        };
        if let Err(error) = result {
            // A drop-time write could duplicate a partially accepted field.
            let _ = buffer.into_parts();
            return Err(error.into());
        }
        buffer.into_inner().map(|_| ()).map_err(|err| err.into_error())
    }
    /// Emit the end of the object.
    pub fn finish(self, out: &mut impl Write) -> io::Result<()> {
        let suffix: &[u8] = match (self.started, self.pretty) {
            (false, _) => b"{}",
            (true, true) => b"\n}",
            _ => b"}",
        };
        out.write_all(suffix)
    }
}

#[derive(Clone, Copy)]
enum Scan {
    Outside,
    Name,
    Other,
    Colon,
    Value,
    Capture,
}

/// Pass through serialized JSON and collect string-valued "key" properties.
/// A candidate name uses at most 18 bytes (three Unicode escapes). Ordinary
/// strings, including inline image data, are skipped without buffering them.
pub struct KeyScan<W: Write> {
    /// Destination of the unchanged JSON.
    pub inner: W,
    /// Unique references seen in the model.
    pub keys: HashSet<String>,
    /// Set to false before writing models with no attachments.
    pub active: bool,
    phase: Scan,
    escaped: bool,
    token: Vec<u8>,
}
impl<W: Write> KeyScan<W> {
    /// Create an active scanner.
    pub fn new(inner: W) -> Self {
        Self { inner, keys: HashSet::new(), active: true, phase: Scan::Outside, escaped: false, token: Vec::new() }
    }
    fn scan(&mut self, bytes: &[u8]) {
        for &c in bytes {
            match self.phase {
                Scan::Outside | Scan::Colon | Scan::Value => {
                    if c.is_ascii_whitespace() {
                        continue;
                    }
                    self.phase = match (self.phase, c) {
                        (Scan::Colon, b':') => Scan::Value,
                        (phase, b'"') => {
                            self.token.clear();
                            self.token.push(c);
                            if matches!(phase, Scan::Value) { Scan::Capture } else { Scan::Name }
                        }
                        _ => Scan::Outside,
                    };
                }
                phase => {
                    if !matches!(phase, Scan::Other) {
                        self.token.push(c);
                    }
                    if self.escaped {
                        self.escaped = false;
                    } else if c == b'\\' {
                        self.escaped = true;
                    } else if c == b'"' {
                        self.phase = Scan::Outside;
                        match phase {
                            Scan::Name
                                if self.token == br#""key""#
                                    || (self.token.contains(&b'\\') && serde_json::from_slice::<String>(&self.token).is_ok_and(|s| s == "key")) =>
                            {
                                self.phase = Scan::Colon;
                            }
                            Scan::Capture => {
                                if let Ok(key) = serde_json::from_slice::<String>(&self.token) {
                                    self.keys.insert(key);
                                }
                            }
                            _ => {}
                        }
                    } else if matches!(phase, Scan::Name) && self.token.len() > 19 {
                        self.phase = Scan::Other;
                    }
                }
            }
        }
    }
}
impl<W: Write> Write for KeyScan<W> {
    fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
        let accepted = self.inner.write(bytes)?;
        if self.active {
            self.scan(&bytes[..accepted]);
        }
        Ok(accepted)
    }
    fn flush(&mut self) -> io::Result<()> {
        self.inner.flush()
    }
}
