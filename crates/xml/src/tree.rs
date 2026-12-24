// SPDX-License-Identifier: MIT OR Apache-2.0
//! The element tree. Nothing here but the derived `Drop`, `Clone`, `PartialEq` and `Debug`
//! recurses.

use std::borrow::Cow;
use std::fmt;

use crate::names::{declared_prefix, split};
use crate::value;

/// An element. Parsed trees are no deeper than [`Limits::max_depth`](crate::Limits::max_depth).
///
/// Dropping, cloning, comparing and `Debug` recurse, so a tree built in code some hundred
/// thousand levels deep overflows the stack there. Searching, counting and writing do not.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct El {
    /// The name, as [`Names`](crate::Names) produces it.
    pub name: String,
    /// Attributes in order, references replaced.
    pub attrs: Vec<(String, String)>,
    /// Children in order.
    pub children: Vec<Node>,
}

/// A child of an element.
#[derive(Clone, Debug, PartialEq)]
pub enum Node {
    /// An element.
    El(El),
    /// Text, references replaced.
    Text(String),
    /// A CDATA section, when the options keep them.
    CData(String),
    /// A processing instruction.
    Pi {
        /// Its target.
        target: String,
        /// The rest.
        data: String,
    },
    /// A comment.
    Comment(String),
}

impl From<El> for Node {
    fn from(el: El) -> Node {
        Node::El(el)
    }
}

impl From<&str> for Node {
    fn from(text: &str) -> Node {
        Node::Text(text.to_string())
    }
}

impl From<String> for Node {
    fn from(text: String) -> Node {
        Node::Text(text)
    }
}

/// A way of picking elements by name: a `&str` for the exact name, [`Local`] for any prefix.
pub trait Pat: Copy {
    /// Whether an element of this name is picked.
    fn matches(&self, name: &str) -> bool;
}

impl Pat for &str {
    fn matches(&self, name: &str) -> bool {
        *self == name
    }
}

impl Pat for &String {
    fn matches(&self, name: &str) -> bool {
        self.as_str() == name
    }
}

/// Picks elements by their name without the prefix.
#[derive(Clone, Copy, Debug)]
pub struct Local<'a>(pub &'a str);

impl Pat for Local<'_> {
    fn matches(&self, name: &str) -> bool {
        split(name).1 == self.0
    }
}

/// Every element below one, depth first, from [`El::descendants`].
#[derive(Clone)]
pub struct Descendants<'a> {
    stack: Vec<std::slice::Iter<'a, Node>>,
}

impl fmt::Debug for Descendants<'_> {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.debug_struct("Descendants").field("depth", &self.stack.len()).finish()
    }
}

impl<'a> Iterator for Descendants<'a> {
    type Item = &'a El;

    fn next(&mut self) -> Option<&'a El> {
        while let Some(level) = self.stack.last_mut() {
            match level.next() {
                Some(Node::El(el)) => {
                    self.stack.push(el.children.iter());
                    return Some(el);
                }
                Some(_) => {}
                None => {
                    self.stack.pop();
                }
            }
        }
        None
    }
}

impl El {
    /// An element with no attributes and no children.
    pub fn new(name: impl Into<String>) -> El {
        El { name: name.into(), ..El::default() }
    }

    /// With the attribute set.
    pub fn with_attr(mut self, name: &str, value: impl ToString) -> El {
        self.set_attr(name, value);
        self
    }

    /// With the element appended.
    pub fn with_child(mut self, child: El) -> El {
        self.children.push(Node::El(child));
        self
    }

    /// With the text appended.
    pub fn with_text(mut self, text: impl Into<String>) -> El {
        self.children.push(Node::Text(text.into()));
        self
    }

    /// With the node appended.
    pub fn with_node(mut self, node: impl Into<Node>) -> El {
        self.children.push(node.into());
        self
    }

    /// Replaces the first attribute of that name, or appends one.
    pub fn set_attr(&mut self, name: &str, value: impl ToString) {
        let value = value.to_string();
        match self.attrs.iter_mut().find(|(k, _)| k == name) {
            Some(attr) => attr.1 = value,
            None => self.attrs.push((name.to_string(), value)),
        }
    }

    /// Removes every attribute of that name and returns the first one's value.
    pub fn remove_attr(&mut self, name: &str) -> Option<String> {
        let at = self.attrs.iter().position(|(k, _)| k == name)?;
        let (_, value) = self.attrs.remove(at);
        self.attrs.retain(|(k, _)| k != name);
        Some(value)
    }

    /// Appends a node.
    pub fn push(&mut self, node: impl Into<Node>) {
        self.children.push(node.into());
    }

    /// The child elements, to change.
    pub fn elements_mut(&mut self) -> impl Iterator<Item = &mut El> {
        self.children.iter_mut().filter_map(|n| match n {
            Node::El(el) => Some(el),
            _ => None,
        })
    }

    /// The first child element picked by `pat`, to change.
    pub fn child_mut(&mut self, pat: impl Pat) -> Option<&mut El> {
        self.elements_mut().find(|el| pat.matches(&el.name))
    }

    /// The name without its prefix.
    pub fn local(&self) -> &str {
        split(&self.name).1
    }

    /// The prefix, or "".
    pub fn prefix(&self) -> &str {
        split(&self.name).0
    }

    /// Whether `pat` picks this element.
    pub fn is(&self, pat: impl Pat) -> bool {
        pat.matches(&self.name)
    }

    /// The namespace declarations kept on this element, as `(prefix, uri)`.
    pub fn ns_decls(&self) -> impl Iterator<Item = (&str, &str)> {
        self.attrs.iter().filter_map(|(k, v)| Some((declared_prefix(k)?, v.as_str())))
    }

    /// The value of the first attribute of exactly this name.
    pub fn attr(&self, name: &str) -> Option<&str> {
        self.attrs.iter().find(|(k, _)| k == name).map(|(_, v)| v.as_str())
    }

    /// [`El::attr`], falling back to the name without its prefix.
    pub fn attr_or_plain(&self, name: &str) -> Option<&str> {
        self.attr(name).or_else(|| match split(name) {
            ("", _) => None,
            (_, local) => self.attr(local),
        })
    }

    /// Without a prefix: the attribute of exactly this name, else the first with this local part
    /// under any prefix. With a prefix: the first prefixed attribute with that local part.
    /// Namespace declarations never match.
    pub fn attr_local(&self, name: &str) -> Option<&str> {
        let (prefix, local) = split(name);
        let attrs = || self.attrs.iter().filter(|(k, _)| declared_prefix(k).is_none());
        let exact = if prefix.is_empty() { attrs().find(|(k, _)| k == local) } else { None };
        exact
            .or_else(|| {
                attrs().find(|(k, _)| {
                    let (p, l) = split(k);
                    !p.is_empty() && l == local
                })
            })
            .map(|(_, v)| v.as_str())
    }

    /// Whether there is an attribute of exactly this name.
    pub fn has_attr(&self, name: &str) -> bool {
        self.attr(name).is_some()
    }

    /// The attribute as an unsigned integer.
    pub fn attr_u32(&self, name: &str) -> Option<u32> {
        self.attr(name).and_then(value::to_u32)
    }

    /// The attribute as a signed integer.
    pub fn attr_i32(&self, name: &str) -> Option<i32> {
        self.attr(name).and_then(value::to_i32)
    }

    /// The attribute as a signed integer.
    pub fn attr_i64(&self, name: &str) -> Option<i64> {
        self.attr(name).and_then(value::to_i64)
    }

    /// The attribute as a finite number.
    pub fn attr_f64(&self, name: &str) -> Option<f64> {
        self.attr(name).and_then(value::to_f64)
    }

    /// The attribute as a boolean.
    pub fn attr_bool(&self, name: &str) -> Option<bool> {
        self.attr(name).and_then(value::to_bool)
    }

    /// The attribute as a boolean, or `default` if it is missing or not one.
    pub fn flag(&self, name: &str, default: bool) -> bool {
        self.attr_bool(name).unwrap_or(default)
    }

    /// The child elements.
    pub fn elements(&self) -> impl Iterator<Item = &El> {
        self.children.iter().filter_map(|n| match n {
            Node::El(el) => Some(el),
            _ => None,
        })
    }

    /// The first child element picked by `pat`.
    pub fn child(&self, pat: impl Pat) -> Option<&El> {
        self.elements().find(|el| pat.matches(&el.name))
    }

    /// The child elements picked by `pat`.
    pub fn children<'a, P: Pat + 'a>(&'a self, pat: P) -> impl Iterator<Item = &'a El> + 'a {
        self.elements().filter(move |el| pat.matches(&el.name))
    }

    /// Follows a chain of children; an empty chain is this element.
    pub fn path<P: Pat>(&self, names: &[P]) -> Option<&El> {
        names.iter().try_fold(self, |el, &pat| el.child(pat))
    }

    /// An attribute of the first child picked by `pat`.
    pub fn child_attr(&self, pat: impl Pat, attr: &str) -> Option<&str> {
        self.child(pat).and_then(|el| el.attr(attr))
    }

    /// The text of the first child picked by `pat`.
    pub fn child_text(&self, pat: impl Pat) -> Option<Cow<'_, str>> {
        self.child(pat).map(El::text)
    }

    /// This element and every node below it.
    pub fn node_count(&self) -> usize {
        1 + self.children.len() + self.descendants().map(|el| el.children.len()).sum::<usize>()
    }

    /// Every element below this one, depth first.
    pub fn descendants(&self) -> Descendants<'_> {
        Descendants { stack: vec![self.children.iter()] }
    }

    /// The first element below this one picked by `pat`.
    pub fn find(&self, pat: impl Pat) -> Option<&El> {
        self.descendants().find(|el| pat.matches(&el.name))
    }

    /// Every element below this one picked by `pat`.
    pub fn find_all<'a, P: Pat + 'a>(&'a self, pat: P) -> impl Iterator<Item = &'a El> + 'a {
        self.descendants().filter(move |el| pat.matches(&el.name))
    }

    /// The element's own text and CDATA, joined.
    pub fn text(&self) -> Cow<'_, str> {
        let mut pieces = self.children.iter().filter_map(|n| match n {
            Node::Text(s) | Node::CData(s) => Some(s.as_str()),
            _ => None,
        });
        let Some(first) = pieces.next() else { return Cow::Borrowed("") };
        let Some(second) = pieces.next() else { return Cow::Borrowed(first) };
        Cow::Owned([first, second].into_iter().chain(pieces).collect())
    }

    /// The text and CDATA of this element and everything below it, in document order.
    pub fn deep_text(&self) -> String {
        let mut out = String::new();
        let mut stack = vec![self.children.iter()];
        while let Some(level) = stack.last_mut() {
            match level.next() {
                Some(Node::El(el)) => stack.push(el.children.iter()),
                Some(Node::Text(s) | Node::CData(s)) => out.push_str(s),
                Some(_) => {}
                None => {
                    stack.pop();
                }
            }
        }
        out
    }
}
