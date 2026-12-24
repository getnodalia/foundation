// SPDX-License-Identifier: MIT OR Apache-2.0
//! Tokens to trees.

use crate::chars::is_blank;
use crate::reader::{Reader, Token, Want};
use crate::{El, Error, Names, Node, Options, Pat, to_utf8};

struct Frame {
    el: El,
    /// Where this element's children start in the shared list.
    first: usize,
    has_elements: bool,
    /// For an element to be handed out: the node, element and attribute counts before it.
    split: Option<(usize, usize, usize)>,
}

#[derive(Default)]
struct Tree {
    frames: Vec<Frame>,
    /// The children of every open element, so each element's list is allocated once.
    children: Vec<Node>,
    nodes: usize,
    elements: usize,
    root: Option<El>,
}

impl Tree {
    fn add(&mut self, node: Node, max: usize) -> Result<(), Error> {
        self.nodes = self.nodes.saturating_add(1);
        if self.nodes > max {
            return Err(Error::TooManyNodes(max));
        }
        self.children.push(node);
        Ok(())
    }

    /// Appends to the last child if it is text, else adds a text node.
    fn text(&mut self, text: String, max: usize) -> Result<(), Error> {
        let Some(frame) = self.frames.last() else { return Ok(()) };
        if self.children.len() > frame.first
            && let Some(Node::Text(last)) = self.children.last_mut()
        {
            last.push_str(&text);
            return Ok(());
        }
        self.add(Node::Text(text), max)
    }

    /// Closes the innermost element, returning it if it is one to hand out.
    fn close(&mut self, reader_attrs: &mut usize, drop_blank: bool) -> Option<El> {
        let Frame { mut el, first, has_elements, split } = self.frames.pop()?;
        el.children = self.children.drain(first.min(self.children.len())..).collect();
        if drop_blank && has_elements && el.children.iter().all(|n| !matches!(n, Node::Text(t) if !is_blank(t))) {
            let before = el.children.len();
            el.children.retain(|n| !matches!(n, Node::Text(_)));
            self.nodes = self.nodes.saturating_sub(before - el.children.len());
        }
        if let Some((nodes, elements, attrs)) = split {
            (self.nodes, self.elements, *reader_attrs) = (nodes, elements, attrs);
            return Some(el);
        }
        if self.frames.is_empty() {
            self.root = Some(el);
        } else {
            self.children.push(Node::El(el));
        }
        None
    }

    /// What there is after a failure: open elements are attached to their parents as they are.
    fn salvage(mut self) -> Option<El> {
        while let Some(frame) = self.frames.last_mut() {
            frame.split = None;
            self.close(&mut 0, false);
        }
        self.root
    }
}

fn step<E: From<Error>>(
    tree: &mut Tree,
    reader: &mut Reader<'_, '_>,
    opts: &Options<'_>,
    split: &[&str],
    each: &mut impl FnMut(El) -> Result<(), E>,
) -> Result<bool, E> {
    let limits = opts.limits;
    let Some(token) = reader.next()? else { return Ok(false) };
    let inside = !tree.frames.is_empty();
    let closing = match token {
        Token::Start { name, attrs, empty } => {
            let depth = tree.frames.len();
            let wanted = depth >= 1
                && depth <= opts.split_depth
                && !split.is_empty()
                && split.contains(&name.as_str())
                && tree.frames.iter().all(|f| f.split.is_none());
            let before = wanted.then(|| (tree.nodes, tree.elements, reader.attrs_total.saturating_sub(attrs.len())));
            tree.elements = tree.elements.saturating_add(1);
            if tree.elements > limits.max_elements {
                return Err(Error::TooManyElements(limits.max_elements).into());
            }
            tree.nodes = tree.nodes.saturating_add(1);
            if tree.nodes > limits.max_nodes {
                return Err(Error::TooManyNodes(limits.max_nodes).into());
            }
            if let Some(parent) = tree.frames.last_mut() {
                parent.has_elements = true;
            }
            tree.frames.push(Frame { el: El { name, attrs, children: Vec::new() }, first: tree.children.len(), has_elements: false, split: before });
            empty
        }
        Token::End(_) => true,
        Token::Text { text, .. } => {
            tree.text(text, limits.max_nodes)?;
            false
        }
        Token::CData(text) => {
            if inside {
                if opts.cdata {
                    tree.add(Node::CData(text), limits.max_nodes)?;
                } else if !text.is_empty() {
                    tree.text(text, limits.max_nodes)?;
                }
            }
            false
        }
        Token::Comment(text) => {
            if inside {
                tree.add(Node::Comment(text), limits.max_nodes)?;
            }
            false
        }
        Token::Pi { target, data } => {
            if inside {
                tree.add(Node::Pi { target, data }, limits.max_nodes)?;
            }
            false
        }
    };
    if closing {
        if let Some(el) = tree.close(&mut reader.attrs_total, opts.drop_blank_text) {
            each(el)?;
        }
        // A lenient read is over when the root closes.
        if tree.frames.is_empty() && !opts.strict {
            return Ok(false);
        }
    }
    Ok(true)
}

pub(crate) fn read<E: From<Error>>(
    opts: Options<'_>,
    bytes: &[u8],
    split: &[&str],
    mut each: impl FnMut(El) -> Result<(), E>,
) -> (Option<El>, Option<E>) {
    if bytes.len() > opts.limits.max_input {
        return (None, Some(Error::TooLarge(opts.limits.max_input).into()));
    }
    let text = to_utf8(bytes);
    let want = Want { comments: opts.comments, pis: opts.pis, outside: false, names: canonical_hook(&opts) };
    let mut reader = Reader::new(opts, &text, std::str::from_utf8(&text).ok(), want);
    let mut tree = Tree::default();
    loop {
        match step(&mut tree, &mut reader, &opts, split, &mut each) {
            Ok(true) => {}
            Ok(false) => break,
            Err(e) => return (tree.salvage(), Some(e)),
        }
    }
    // A lenient read closes what the input left open.
    while !tree.frames.is_empty() {
        if let Some(el) = tree.close(&mut reader.attrs_total, opts.drop_blank_text)
            && let Err(e) = each(el)
        {
            return (tree.salvage(), Some(e));
        }
    }
    match tree.root {
        Some(root) => (Some(root), None),
        None => (None, Some(Error::NoRoot.into())),
    }
}

/// An element hook is told the parent's name, so names have to be remembered.
fn canonical_hook(opts: &Options<'_>) -> bool {
    matches!(opts.names, Names::Canonical(c) if c.element.is_some())
}

pub(crate) fn first_start(mut opts: Options<'_>, bytes: &[u8], pat: impl Pat) -> Option<El> {
    if bytes.len() > opts.limits.max_input {
        return None;
    }
    opts.limits.max_depth = usize::MAX;
    opts.limits.max_attrs_total = usize::MAX;
    let text = to_utf8(bytes);
    // Not validated as a whole: only what comes before the tag is read.
    let mut reader = Reader::new(opts, &text, None, Want { names: canonical_hook(&opts), ..Want::default() });
    loop {
        match reader.next().ok()?? {
            Token::Start { name, attrs, .. } if pat.matches(&name) => return Some(El { name, attrs, children: Vec::new() }),
            Token::Start { empty: true, .. } | Token::End(_) if reader.depth() == 0 && !opts.strict => return None,
            _ => {}
        }
    }
}
