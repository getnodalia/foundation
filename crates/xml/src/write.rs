// SPDX-License-Identifier: MIT OR Apache-2.0
//! Writing a tree, and writing as you go.

use std::fmt::{self, Write as _};

use crate::chars::{is_blank, is_name, is_xml_char, push_esc, push_esc_attr};
use crate::{El, Node};

/// The XML declaration and a newline.
pub const DECL: &str = "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n";
/// [`DECL`] for a standalone document.
pub const DECL_STANDALONE: &str = "<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>\n";

/// Appends `s` without the characters XML cannot carry.
fn push_clean(out: &mut String, s: &str) {
    out.extend(s.chars().filter(|&c| is_xml_char(c)));
}

fn clean(s: &str) -> std::borrow::Cow<'_, str> {
    if s.chars().all(is_xml_char) { s.into() } else { s.chars().filter(|&c| is_xml_char(c)).collect::<String>().into() }
}

fn comment_fits(text: &str) -> bool {
    let text = clean(text);
    !text.contains("--") && !text.ends_with('-')
}

fn pi_fits(target: &str, data: &str) -> bool {
    is_name(target) && !target.eq_ignore_ascii_case("xml") && !clean(data).contains("?>")
}

/// Whether writing the node would add anything.
fn writable(node: &Node) -> bool {
    match node {
        Node::El(el) => is_name(&el.name),
        Node::Text(s) => s.chars().any(is_xml_char),
        Node::CData(_) => true,
        Node::Comment(s) => comment_fits(s),
        Node::Pi { target, data } => pi_fits(target, data),
    }
}

fn push_pi(out: &mut String, target: &str, data: &str) {
    out.push_str("<?");
    out.push_str(target);
    if !data.is_empty() {
        out.push(' ');
        push_clean(out, data);
    }
    out.push_str("?>");
}

fn push_cdata(out: &mut String, text: &str) {
    let text = clean(text);
    out.push_str("<![CDATA[");
    let mut pieces = text.split("]]>");
    out.push_str(pieces.next().unwrap_or_default());
    for piece in pieces {
        out.push_str("]]]]><![CDATA[>");
        out.push_str(piece);
    }
    out.push_str("]]>");
}

fn push_leaf(out: &mut String, node: &Node) {
    match node {
        Node::El(_) => {}
        Node::Text(s) => push_esc(out, s),
        Node::CData(s) => push_cdata(out, s),
        Node::Comment(s) => {
            out.push_str("<!--");
            push_clean(out, s);
            out.push_str("-->");
        }
        Node::Pi { target, data } => push_pi(out, target, data),
    }
}

fn push_attr(out: &mut String, name: &str, value: &str) {
    out.push(' ');
    out.push_str(name);
    out.push_str("=\"");
    push_esc_attr(out, value);
    out.push('"');
}

fn newline(out: &mut String, indent: &str, depth: usize) {
    out.push('\n');
    for _ in 0..depth {
        out.push_str(indent);
    }
}

struct Level<'a> {
    el: &'a El,
    next: std::slice::Iter<'a, Node>,
    /// The children go one per indented line.
    lines: bool,
}

/// Writes `root` at `depth`; with an indent, elements that hold only elements are laid out.
fn write_tree(out: &mut String, root: &El, indent: Option<&str>, depth: usize) {
    if !is_name(&root.name) {
        return;
    }
    let mut stack: Vec<Level<'_>> = Vec::new();
    let mut open = Some(root);
    loop {
        if let Some(el) = open.take() {
            out.push('<');
            out.push_str(&el.name);
            for (name, value) in &el.attrs {
                if is_name(name) {
                    push_attr(out, name, value);
                }
            }
            if el.children.iter().any(writable) {
                out.push('>');
                let inline_above = stack.last().is_some_and(|l| !l.lines);
                let lines = indent.is_some()
                    && !inline_above
                    && el.children.iter().any(|n| matches!(n, Node::El(e) if is_name(&e.name)))
                    && el.children.iter().all(|n| matches!(n, Node::El(_)) || matches!(n, Node::Text(s) if is_blank(s)));
                stack.push(Level { el, next: el.children.iter(), lines });
            } else {
                out.push_str("/>");
            }
        }
        let level = stack.len();
        let Some(top) = stack.last_mut() else { break };
        match top.next.next() {
            Some(node) if top.lines => {
                if let Node::El(el) = node
                    && is_name(&el.name)
                {
                    newline(out, indent.unwrap_or_default(), depth + level);
                    open = Some(el);
                }
            }
            Some(Node::El(el)) => open = is_name(&el.name).then_some(el),
            Some(node) => {
                if writable(node) {
                    push_leaf(out, node);
                }
            }
            None => {
                if top.lines {
                    newline(out, indent.unwrap_or_default(), depth + level - 1);
                }
                out.push_str("</");
                out.push_str(&top.el.name);
                out.push('>');
                stack.pop();
            }
        }
    }
}

impl El {
    /// The element as XML on one line. What XML cannot express is left out.
    pub fn to_xml(&self) -> String {
        let mut out = String::new();
        self.write_xml(&mut out);
        out
    }

    /// [`El::to_xml`], appended to `out`.
    pub fn write_xml(&self, out: &mut String) {
        write_tree(out, self, None, 0);
    }

    /// The element as indented XML. Elements with text stay on one line.
    pub fn to_xml_pretty(&self, indent: &str) -> String {
        let mut out = String::new();
        self.write_xml_pretty(&mut out, indent);
        out
    }

    /// [`El::to_xml_pretty`], appended to `out`.
    pub fn write_xml_pretty(&self, out: &mut String, indent: &str) {
        let before = out.len();
        write_tree(out, self, Some(indent), 0);
        if out.len() > before {
            out.push('\n');
        }
    }
}

#[derive(Clone, Debug)]
struct Open {
    name: String,
    elements: bool,
    text: bool,
}

/// Writes a document piece by piece. Names are written as given; text and values are escaped.
#[derive(Clone, Debug, Default)]
pub struct Writer {
    out: String,
    open: Vec<Open>,
    indent: Option<String>,
}

impl Writer {
    /// An empty writer.
    pub fn new() -> Writer {
        Writer::default()
    }

    /// A writer that starts with [`DECL_STANDALONE`].
    pub fn document() -> Writer {
        Writer { out: DECL_STANDALONE.to_string(), ..Writer::default() }
    }

    /// A writer that puts elements on indented lines.
    pub fn pretty(indent: &str) -> Writer {
        Writer { indent: Some(indent.to_string()), ..Writer::default() }
    }

    /// The XML declaration.
    pub fn decl(&mut self, standalone: bool) {
        self.out.push_str(if standalone { DECL_STANDALONE } else { DECL });
    }

    /// `<!DOCTYPE name>`, if `name` is a name.
    pub fn doctype(&mut self, name: &str) {
        if is_name(name) {
            self.out.push_str("<!DOCTYPE ");
            self.out.push_str(name);
            self.out.push_str(">\n");
        }
    }

    /// A processing instruction. Data containing `?>` is not written.
    pub fn pi(&mut self, target: &str, data: &str) {
        if clean(data).contains("?>") {
            return;
        }
        push_pi(&mut self.out, target, data);
        if self.open.is_empty() {
            self.out.push('\n');
        }
    }

    /// Starts a new line for an element in the pretty form.
    fn before_element(&mut self) {
        let Some(indent) = &self.indent else { return };
        let depth = self.open.len();
        match self.open.last_mut() {
            Some(parent) if !parent.text => {
                parent.elements = true;
                newline(&mut self.out, indent, depth);
            }
            Some(_) => {}
            None => {
                if !self.out.is_empty() && !self.out.ends_with('\n') {
                    self.out.push('\n');
                }
            }
        }
    }

    /// Begins an element; finish it with [`Tag::open`], [`Tag::empty`] or [`Tag::text`].
    pub fn tag<'w>(&'w mut self, name: &'w str) -> Tag<'w> {
        let start = self.out.len();
        self.before_element();
        self.out.push('<');
        self.out.push_str(name);
        Tag { writer: self, name, start, done: false }
    }

    /// An element to be closed with [`Writer::close`].
    pub fn open(&mut self, name: &str, attrs: &[(&str, &str)]) {
        self.tag(name).attrs(attrs).open();
    }

    /// An element with no content.
    pub fn empty(&mut self, name: &str, attrs: &[(&str, &str)]) {
        self.tag(name).attrs(attrs).empty();
    }

    /// An element holding text.
    pub fn leaf(&mut self, name: &str, attrs: &[(&str, &str)], text: &str) {
        self.tag(name).attrs(attrs).text(text);
    }

    /// Closes the innermost open element, if any.
    pub fn close(&mut self) {
        let Some(open) = self.open.pop() else { return };
        if let Some(indent) = &self.indent
            && open.elements
            && !open.text
        {
            newline(&mut self.out, indent, self.open.len());
        }
        self.out.push_str("</");
        self.out.push_str(&open.name);
        self.out.push('>');
    }

    fn has_text(&mut self) {
        if let Some(open) = self.open.last_mut() {
            open.text = true;
        }
    }

    /// Text, escaped.
    pub fn text(&mut self, text: &str) {
        self.has_text();
        push_esc(&mut self.out, text);
    }

    /// A CDATA section, split where the text holds `]]>`.
    pub fn cdata(&mut self, text: &str) {
        self.has_text();
        push_cdata(&mut self.out, text);
    }

    /// Markup, inserted as it is.
    pub fn raw(&mut self, xml: &str) {
        self.out.push_str(xml);
    }

    /// A whole element.
    pub fn tree(&mut self, el: &El) {
        if !is_name(&el.name) {
            return;
        }
        self.before_element();
        let inline = self.open.last().is_some_and(|o| o.text);
        let indent = if inline { None } else { self.indent.as_deref() };
        write_tree(&mut self.out, el, indent, self.open.len());
    }

    /// What has been written so far.
    pub fn as_str(&self) -> &str {
        &self.out
    }

    /// Closes what is open and returns the document.
    pub fn finish(mut self) -> String {
        while !self.open.is_empty() {
            self.close();
        }
        if self.indent.is_some() && !self.out.is_empty() && !self.out.ends_with('\n') {
            self.out.push('\n');
        }
        self.out
    }

    /// [`Writer::finish`] as bytes.
    pub fn into_bytes(self) -> Vec<u8> {
        self.finish().into_bytes()
    }
}

/// Escapes what a [`Display`](fmt::Display) writes into an attribute value.
struct AttrValue<'a>(&'a mut String);

impl fmt::Write for AttrValue<'_> {
    fn write_str(&mut self, s: &str) -> fmt::Result {
        push_esc_attr(self.0, s);
        Ok(())
    }
}

/// An element being written, from [`Writer::tag`]. Dropped unfinished, it writes nothing.
#[must_use]
pub struct Tag<'w> {
    writer: &'w mut Writer,
    name: &'w str,
    start: usize,
    done: bool,
}

impl Tag<'_> {
    /// An attribute.
    pub fn attr(self, name: &str, value: impl fmt::Display) -> Self {
        let out = &mut self.writer.out;
        out.push(' ');
        out.push_str(name);
        out.push_str("=\"");
        // Writing to a String does not fail; a Display that reports an error keeps what it wrote.
        let _ = write!(AttrValue(out), "{value}");
        out.push('"');
        self
    }

    /// An attribute if there is a value.
    pub fn attr_opt(self, name: &str, value: Option<impl fmt::Display>) -> Self {
        match value {
            Some(value) => self.attr(name, value),
            None => self,
        }
    }

    /// Several attributes.
    pub fn attrs(self, attrs: &[(&str, &str)]) -> Self {
        for (name, value) in attrs {
            push_attr(&mut self.writer.out, name, value);
        }
        self
    }

    /// Leaves the element open for content.
    pub fn open(mut self) {
        self.done = true;
        self.writer.out.push('>');
        self.writer.open.push(Open { name: self.name.to_string(), elements: false, text: false });
    }

    /// Finishes it with no content.
    pub fn empty(mut self) {
        self.done = true;
        self.writer.out.push_str("/>");
    }

    /// Finishes it with text.
    pub fn text(mut self, text: &str) {
        self.done = true;
        let out = &mut self.writer.out;
        out.push('>');
        push_esc(out, text);
        out.push_str("</");
        out.push_str(self.name);
        out.push('>');
    }
}

impl Drop for Tag<'_> {
    fn drop(&mut self) {
        if !self.done {
            self.writer.out.truncate(self.start);
        }
    }
}
