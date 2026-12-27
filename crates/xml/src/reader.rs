// SPDX-License-Identifier: MIT OR Apache-2.0
//! The tokenizer under the tree builder, the pull reader and the DTD checker: one token at a
//! time, with names resolved, references replaced and the lenient or strict rules applied. It
//! never recurses and every scan goes forward.

use std::borrow::Cow;
use std::collections::HashSet;

use memchr::{memchr, memchr2, memmem};

use crate::chars::{entity, is_space, reference};
use crate::names::{Namespaces, declared_prefix, join, split};
use crate::{Doctype, Error, Names, NsName, Options, Scope, UnknownEntity};

pub(crate) enum Token {
    /// `empty` for `<a/>`, which is not followed by [`Token::End`].
    Start {
        name: String,
        attrs: Vec<(String, String)>,
        empty: bool,
    },
    /// The name of the closed element, if names are kept.
    End(Option<String>),
    Text {
        text: String,
        had_ref: bool,
    },
    CData(String),
    Comment(String),
    Pi {
        target: String,
        data: String,
    },
}

/// What the caller wants to hear about.
#[derive(Clone, Copy, Default)]
pub(crate) struct Want {
    pub comments: bool,
    pub pis: bool,
    /// Text outside the root element.
    pub outside: bool,
    /// The names of open elements, to report them at their end.
    pub names: bool,
}

struct Open {
    name: (usize, usize),
    declarations: usize,
}

#[derive(Clone, Copy)]
struct RawAttr {
    name: (usize, usize),
    value: (usize, usize),
}

pub(crate) struct Reader<'a, 'i> {
    src: &'i [u8],
    /// The whole input when it is known to be UTF-8, so pieces need no second check.
    valid: Option<&'i str>,
    pub pos: usize,
    /// Where the current token starts.
    pub start: usize,
    opts: Options<'a>,
    want: Want,
    open: Vec<Open>,
    names: Vec<String>,
    ns: Namespaces,
    raw: Vec<RawAttr>,
    /// The canonical prefix of the default namespace, kept because most names ask for it.
    default_prefix: Option<&'a str>,
    root_seen: bool,
    /// Attributes kept so far.
    pub attrs_total: usize,
}

/// Up to this many attributes are compared with each other rather than hashed.
const FEW: usize = 8;

/// The bytes that can end an attribute name; `/` only before `>`.
const STOPS_NAME: [bool; 256] = {
    let mut table = [false; 256];
    let stops = b" \t\r\n=\"'>/";
    let mut i = 0;
    while i < stops.len() {
        table[stops[i] as usize] = true;
        i += 1;
    }
    table
};

/// The bytes of an attribute value that do not stand for themselves.
const SPECIAL_IN_ATTR: [bool; 256] = {
    let mut table = [false; 256];
    table[b'&' as usize] = true;
    table[b'\r' as usize] = true;
    table[b'\n' as usize] = true;
    table[b'\t' as usize] = true;
    table
};

fn syntax(at: usize, msg: &str) -> Error {
    Error::Syntax { at, msg: msg.to_string() }
}

impl<'a, 'i> Reader<'a, 'i> {
    pub fn new(opts: Options<'a>, src: &'i [u8], valid: Option<&'i str>, want: Want) -> Self {
        let pos = if src.starts_with(&[0xef, 0xbb, 0xbf]) { 3 } else { 0 };
        Reader {
            src,
            valid,
            pos,
            start: pos,
            opts,
            want,
            open: Vec::new(),
            names: Vec::new(),
            ns: Namespaces::default(),
            raw: Vec::new(),
            default_prefix: None,
            root_seen: false,
            attrs_total: 0,
        }
    }

    /// Open elements.
    pub fn depth(&self) -> usize {
        self.open.len()
    }

    fn byte(&self, i: usize) -> Option<u8> {
        self.src.get(i).copied()
    }

    fn bytes(&self, from: usize, to: usize) -> &'i [u8] {
        self.src.get(from..to).unwrap_or_default()
    }

    /// The text between two ASCII delimiters.
    fn str(&self, from: usize, to: usize) -> Cow<'i, str> {
        match self.valid.and_then(|s| s.get(from..to)) {
            Some(s) => Cow::Borrowed(s),
            None => String::from_utf8_lossy(self.bytes(from, to)),
        }
    }

    fn strict_ends(&self) -> bool {
        self.opts.strict || self.opts.strict_end_tags
    }

    fn keeps_namespaces(&self) -> bool {
        self.opts.strict || matches!(self.opts.names, Names::Canonical(_))
    }

    /// A strict read refuses the first byte that is not UTF-8.
    fn check_encoding(&self) -> Result<(), Error> {
        if self.opts.strict
            && self.valid.is_none()
            && let Err(e) = std::str::from_utf8(self.bytes(self.start, self.pos))
        {
            return Err(Error::Encoding(self.start + e.valid_up_to()));
        }
        Ok(())
    }

    pub fn next(&mut self) -> Result<Option<Token>, Error> {
        loop {
            self.start = self.pos;
            if self.pos >= self.src.len() {
                if !self.open.is_empty() && self.strict_ends() {
                    return Err(syntax(self.pos, "an element is not closed"));
                }
                return Ok(None);
            }
            if self.byte(self.pos) != Some(b'<') {
                if let Some(token) = self.text()? {
                    return Ok(Some(token));
                }
                continue;
            }
            let token = match self.byte(self.pos + 1) {
                Some(b'/') => self.end_tag()?,
                Some(b'!') => self.declaration()?,
                Some(b'?') => self.instruction()?,
                _ => self.start_tag()?,
            };
            if token.is_some() {
                return Ok(token);
            }
        }
    }

    fn text(&mut self) -> Result<Option<Token>, Error> {
        let rest = self.bytes(self.pos, self.src.len());
        self.pos = memchr(b'<', rest).map_or(self.src.len(), |i| self.pos + i);
        self.check_encoding()?;
        if self.open.is_empty() {
            if self.opts.strict
                && let Some(i) = self.bytes(self.start, self.pos).iter().position(|&b| !is_space(b))
            {
                return Err(syntax(self.start + i, "text outside the root element"));
            }
            if !self.want.outside {
                return Ok(None);
            }
        }
        let (text, had_ref) = self.cook(self.start, self.pos, false)?;
        Ok((!text.is_empty()).then_some(Token::Text { text, had_ref }))
    }

    /// Line ends and references; in attribute values white space becomes spaces.
    fn cook(&self, from: usize, to: usize, attr: bool) -> Result<(String, bool), Error> {
        let raw = self.str(from, to);
        let plain = |b: &u8| if attr { SPECIAL_IN_ATTR[usize::from(*b)] } else { matches!(b, b'&' | b'\r') };
        let bytes = raw.as_bytes();
        let first = if attr { bytes.iter().position(plain) } else { memchr2(b'&', b'\r', bytes) };
        let Some(first) = first else {
            return Ok((raw.into_owned(), false));
        };
        let mut out = String::with_capacity(raw.len());
        let mut had_ref = false;
        let mut done = 0;
        let mut at = first;
        loop {
            out.push_str(raw.get(done..at).unwrap_or_default());
            let tail = raw.get(at..).unwrap_or_default();
            let len = match tail.as_bytes().first() {
                Some(b'&') => match reference(tail) {
                    Some(len) => {
                        had_ref = true;
                        let name = tail.get(1..len + 1).unwrap_or_default();
                        match (entity(name), self.opts.unknown_entity) {
                            (Some(c), _) => out.push(c),
                            (None, UnknownEntity::Drop) => {}
                            (None, UnknownEntity::Literal) => out.push_str(tail.get(..len + 2).unwrap_or_default()),
                            (None, UnknownEntity::Error) => return Err(Error::UnknownEntity { at: from + at, name: name.to_string() }),
                        }
                        len + 2
                    }
                    None => {
                        out.push('&');
                        1
                    }
                },
                Some(b'\r') => {
                    out.push(if attr { ' ' } else { '\n' });
                    if tail.as_bytes().get(1) == Some(&b'\n') { 2 } else { 1 }
                }
                _ => {
                    out.push(' ');
                    1
                }
            };
            done = at + len;
            match raw.as_bytes().get(done..).and_then(|rest| rest.iter().position(plain)) {
                Some(i) => at = done + i,
                None => break,
            }
        }
        out.push_str(raw.get(done..).unwrap_or_default());
        Ok((out, had_ref))
    }

    fn end_tag(&mut self) -> Result<Option<Token>, Error> {
        let from = self.pos + 2;
        let Some(len) = memchr(b'>', self.bytes(from, self.src.len())) else {
            return Err(syntax(self.start, "an end tag is not closed"));
        };
        let mut to = from + len;
        self.pos = to + 1;
        self.check_encoding()?;
        while to > from && self.byte(to - 1).is_some_and(is_space) {
            to -= 1;
        }
        let Some(open) = self.open.pop() else {
            if self.strict_ends() {
                return Err(syntax(self.start, "an end tag without a start tag"));
            }
            return Ok(None);
        };
        if self.strict_ends() && self.bytes(open.name.0, open.name.1) != self.bytes(from, to) {
            return Err(syntax(self.start, "an end tag does not match its start tag"));
        }
        self.leave_scope(open.declarations);
        Ok(Some(Token::End(self.names.pop())))
    }

    /// The end of a section closed by `end`, searching from `from`.
    fn find(&self, from: usize, end: &[u8], what: &str) -> Result<usize, Error> {
        memmem::find(self.bytes(from, self.src.len()), end).map(|i| from + i).ok_or_else(|| syntax(self.start, what))
    }

    fn declaration(&mut self) -> Result<Option<Token>, Error> {
        let rest = self.bytes(self.pos, self.src.len());
        if rest.starts_with(b"<!--") {
            let from = self.pos + 4;
            let to = self.find(from, b"-->", "a comment is not closed")?;
            self.pos = to + 3;
            self.check_encoding()?;
            return Ok(self.want.comments.then(|| Token::Comment(self.str(from, to).into_owned())));
        }
        if rest.starts_with(b"<![CDATA[") {
            let from = self.pos + 9;
            let to = self.find(from, b"]]>", "a CDATA section is not closed")?;
            self.pos = to + 3;
            self.check_encoding()?;
            if self.open.is_empty() && self.opts.strict {
                return Err(syntax(self.start, "a CDATA section outside the root element"));
            }
            let text = self.str(from, to);
            let text = if text.contains('\r') { text.replace("\r\n", "\n").replace('\r', "\n") } else { text.into_owned() };
            return Ok(Some(Token::CData(text)));
        }
        if rest.get(..9).is_some_and(|head| head.eq_ignore_ascii_case(b"<!DOCTYPE")) {
            self.doctype()?;
            return Ok(None);
        }
        Err(syntax(self.start, "unknown markup declaration"))
    }

    /// Skips a document type declaration, or refuses it. Nothing in it is used.
    fn doctype(&mut self) -> Result<(), Error> {
        if self.opts.doctype == Doctype::Reject {
            return Err(Error::Doctype);
        }
        let open = || syntax(self.start, "a document type declaration is not closed");
        let mut i = self.pos + 9;
        let mut subset = false;
        loop {
            match self.byte(i).ok_or_else(open)? {
                q @ (b'"' | b'\'') => i += 1 + memchr(q, self.bytes(i + 1, self.src.len())).ok_or_else(open)?,
                b'[' if self.opts.doctype == Doctype::RejectInternalSubset => return Err(Error::Doctype),
                b'[' => subset = true,
                b']' => subset = false,
                b'<' if subset && self.bytes(i, self.src.len()).starts_with(b"<!--") => {
                    i = self.find(i + 4, b"-->", "a comment is not closed")? + 2;
                }
                b'<' if subset && self.byte(i + 1) == Some(b'?') => {
                    i = self.find(i + 2, b"?>", "a processing instruction is not closed")? + 1;
                }
                b'>' if !subset => break,
                _ => {}
            }
            i += 1;
        }
        self.pos = i + 1;
        self.check_encoding()
    }

    fn instruction(&mut self) -> Result<Option<Token>, Error> {
        let from = self.pos + 2;
        let to = self.find(from, b"?>", "a processing instruction is not closed")?;
        self.pos = to + 2;
        self.check_encoding()?;
        let target_end = self.bytes(from, to).iter().position(|&b| is_space(b)).map_or(to, |i| from + i);
        // The XML declaration is not an instruction.
        if !self.want.pis || self.bytes(from, target_end) == b"xml" {
            return Ok(None);
        }
        let mut data = target_end;
        while data < to && self.byte(data).is_some_and(is_space) {
            data += 1;
        }
        Ok(Some(Token::Pi { target: self.str(from, target_end).into_owned(), data: self.str(data, to).into_owned() }))
    }

    fn skip_space(&self, mut i: usize) -> usize {
        while self.byte(i).is_some_and(is_space) {
            i += 1;
        }
        i
    }

    fn ends_tag(&self, i: usize) -> bool {
        match self.byte(i) {
            Some(b'>') => true,
            Some(b'/') => self.byte(i + 1) == Some(b'>'),
            _ => false,
        }
    }

    /// Passes over something that is not an attribute. Quotes keep what is between them together.
    fn skip_junk(&self, mut i: usize) -> Result<usize, Error> {
        while let Some(b) = self.byte(i) {
            if is_space(b) || self.ends_tag(i) {
                break;
            }
            if matches!(b, b'"' | b'\'') {
                let close = memchr(b, self.bytes(i + 1, self.src.len())).ok_or_else(|| syntax(self.start, "a tag is not closed"))?;
                i += close + 1;
            }
            i += 1;
        }
        Ok(i)
    }

    /// Reads the attributes of the tag into `raw` and leaves `pos` after the tag. True for `/>`.
    fn attributes(&mut self, mut i: usize) -> Result<bool, Error> {
        self.raw.clear();
        let mut written = 0;
        let empty = loop {
            let separator = i;
            i = self.skip_space(i);
            match self.byte(i) {
                None => return Err(syntax(self.start, "a tag is not closed")),
                Some(b'>') => break false,
                Some(b'/') if self.byte(i + 1) == Some(b'>') => {
                    i += 1;
                    break true;
                }
                Some(_) => {}
            }
            if self.opts.strict && i == separator {
                return Err(syntax(i, "missing space before an attribute"));
            }
            written += 1;
            if written > self.opts.limits.max_attrs {
                return Err(Error::TooManyAttrs(self.opts.limits.max_attrs));
            }
            let at = i;
            while self.byte(i).is_some_and(|b| !STOPS_NAME[usize::from(b)] || (b == b'/' && !self.ends_tag(i))) {
                i += 1;
            }
            let name = (at, i);
            let mut j = self.skip_space(i);
            let mut value = None;
            if self.byte(j) == Some(b'=') && name.1 > name.0 {
                j = self.skip_space(j + 1);
                if let Some(q @ (b'"' | b'\'')) = self.byte(j) {
                    let len = memchr(q, self.bytes(j + 1, self.src.len())).ok_or_else(|| syntax(self.start, "a tag is not closed"))?;
                    value = Some((j + 1, j + 1 + len));
                    i = j + len + 2;
                } else {
                    i = self.skip_junk(j)?;
                }
            } else if name.1 == name.0 {
                i = self.skip_junk(i)?;
            }
            match value {
                Some(value) => self.raw.push(RawAttr { name, value }),
                None if self.opts.strict => return Err(syntax(at, "a malformed attribute")),
                None => {}
            }
        };
        self.pos = i + 1;
        Ok(empty)
    }

    fn start_tag(&mut self) -> Result<Option<Token>, Error> {
        let from = self.pos + 1;
        let mut to = from;
        while self.byte(to).is_some_and(|b| !is_space(b) && !matches!(b, b'/' | b'>' | b'"' | b'\'')) {
            to += 1;
        }
        let empty = self.attributes(to)?;
        self.check_encoding()?;
        if to == from {
            if self.opts.strict {
                return Err(syntax(self.start, "a tag without a name"));
            }
            return Ok(None);
        }
        if self.open.is_empty() {
            if self.root_seen && self.opts.strict {
                return Err(syntax(self.start, "a second root element"));
            }
            self.root_seen = true;
        }
        if self.open.len() >= self.opts.limits.max_depth {
            return Err(Error::TooDeep(self.opts.limits.max_depth));
        }
        let declarations = self.ns.len();
        if self.keeps_namespaces() {
            self.declare()?;
        }
        if self.opts.strict {
            self.check_unique()?;
        }
        let name = self.element_name(&self.str(from, to));
        let attrs = self.resolve_attrs(&name)?;
        self.attrs_total = self.attrs_total.saturating_add(attrs.len());
        if self.attrs_total > self.opts.limits.max_attrs_total {
            return Err(Error::TooManyAttrsTotal(self.opts.limits.max_attrs_total));
        }
        if empty {
            self.leave_scope(declarations);
        } else {
            self.open.push(Open { name: (from, to), declarations });
            if self.want.names {
                self.names.push(name.clone());
            }
        }
        Ok(Some(Token::Start { name, attrs, empty }))
    }

    fn declare(&mut self) -> Result<(), Error> {
        for i in 0..self.raw.len() {
            let Some(&attr) = self.raw.get(i) else { break };
            let name = self.str(attr.name.0, attr.name.1);
            if let Some(prefix) = declared_prefix(&name) {
                let (uri, _) = self.cook(attr.value.0, attr.value.1, true)?;
                self.ns.push(prefix, uri);
                if self.ns.len() > self.opts.limits.max_attrs {
                    return Err(Error::TooManyAttrs(self.opts.limits.max_attrs));
                }
                self.scope_changed();
            }
        }
        Ok(())
    }

    /// Forgets the declarations made after the first `declarations`.
    fn leave_scope(&mut self, declarations: usize) {
        if self.ns.len() > declarations {
            self.ns.truncate(declarations);
            self.scope_changed();
        }
    }

    fn scope_changed(&mut self) {
        if let Names::Canonical(canonical) = self.opts.names {
            self.default_prefix = self.ns.uri("").map(|uri| canonical.prefix(uri));
        }
    }

    /// No attribute twice, by written name or by namespace and local name.
    fn check_unique(&self) -> Result<(), Error> {
        if self.raw.len() < 2 {
            return Ok(());
        }
        // Tags with many attributes are hashed, so that no tag costs the square of its size.
        let mut written = (self.raw.len() > FEW).then(|| HashSet::with_capacity(self.raw.len()));
        let mut expanded = HashSet::new();
        for (i, attr) in self.raw.iter().enumerate() {
            let bytes = self.bytes(attr.name.0, attr.name.1);
            let repeated = match &mut written {
                Some(set) => !set.insert(bytes),
                None => self.raw.iter().take(i).any(|other| self.bytes(other.name.0, other.name.1) == bytes),
            };
            if repeated {
                return Err(syntax(attr.name.0, "an attribute is repeated"));
            }
            if !bytes.contains(&b':') {
                continue;
            }
            let name = self.str(attr.name.0, attr.name.1);
            let (prefix, local) = split(&name);
            if !prefix.is_empty()
                && prefix != "xmlns"
                && let Some((_, namespace)) = self.ns.lookup(prefix)
                && !expanded.insert((namespace, local.to_string()))
            {
                return Err(syntax(attr.name.0, "an attribute is repeated under two prefixes"));
            }
        }
        Ok(())
    }

    fn element_name(&self, written: &str) -> String {
        match self.opts.names {
            Names::AsWritten => written.to_string(),
            Names::Local => local_name(written).to_string(),
            Names::Canonical(canonical) => {
                if canonical.element.is_none() && !written.as_bytes().contains(&b':') {
                    return match self.default_prefix {
                        Some(prefix) => join(prefix, written),
                        None => written.to_string(),
                    };
                }
                let (alias, local) = split(written);
                let Some(uri) = self.ns.uri(alias) else { return local.to_string() };
                let prefix = canonical.prefix(uri);
                let name = NsName { prefix, uri, local, parent: self.names.last().map(String::as_str) };
                join(canonical.element.and_then(|hook| hook(&name)).unwrap_or(prefix), local)
            }
        }
    }

    fn attr_name(&self, written: &str) -> String {
        match self.opts.names {
            Names::AsWritten => written.to_string(),
            _ if declared_prefix(written).is_some() => written.to_string(),
            Names::Local => local_name(written).to_string(),
            Names::Canonical(canonical) => {
                let (prefix, local) = split(written);
                match prefix {
                    "" | "xml" => written.to_string(),
                    _ => match self.ns.uri(prefix) {
                        Some(uri) => join(canonical.prefix(uri), local),
                        None => local.to_string(),
                    },
                }
            }
        }
    }

    // Keep source ranges and resolved attributes in lockstep even when a caller
    // drops namespace declarations. Values in RawAttr exclude both delimiters.
    fn visible_attrs(&self) -> impl Iterator<Item = &RawAttr> {
        self.raw.iter().filter(|a| self.opts.ns_decls || declared_prefix(&self.str(a.name.0, a.name.1)).is_none())
    }

    pub fn attribute_spans(&self) -> impl Iterator<Item = std::ops::Range<usize>> {
        self.visible_attrs().map(|a| a.name.0..a.value.1 + 1)
    }

    fn resolve_attrs(&self, element: &str) -> Result<Vec<(String, String)>, Error> {
        let mut attrs = Vec::with_capacity(self.raw.len());
        for attr in self.visible_attrs() {
            let written = self.str(attr.name.0, attr.name.1);
            let name = self.attr_name(&written);
            let (mut value, _) = self.cook(attr.value.0, attr.value.1, true)?;
            if let Names::Canonical(canonical) = self.opts.names
                && let Some(hook) = canonical.attr_value
                && let Some(replaced) = hook(element, &name, &value, &Scope { ns: &self.ns })
            {
                value = replaced;
            }
            attrs.push((name, value));
        }
        Ok(attrs)
    }
}

/// The part after the prefix, or the whole name if that would leave nothing.
fn local_name(written: &str) -> &str {
    match split(written).1 {
        "" => written,
        local => local,
    }
}
