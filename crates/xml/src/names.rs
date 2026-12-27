// SPDX-License-Identifier: MIT OR Apache-2.0
//! How names are produced, and the namespace declarations in scope.

use std::collections::HashMap;

/// The namespace the `xml` prefix is always bound to.
pub const XML_NS: &str = "http://www.w3.org/XML/1998/namespace";

/// How element and attribute names are produced.
#[derive(Clone, Copy, Default)]
pub enum Names<'a> {
    /// As in the file.
    #[default]
    AsWritten,
    /// Without prefixes.
    Local,
    /// With fixed prefixes per namespace.
    Canonical(&'a Canonical<'a>),
}

/// An element name as it is resolved, for [`Canonical::element`].
pub struct NsName<'s> {
    /// The prefix assigned by [`Canonical::prefix`] to this URI, independent of the file’s spelling.
    pub prefix: &'s str,
    /// The namespace, or "".
    pub uri: &'s str,
    /// The name without its prefix.
    pub local: &'s str,
    /// The produced name of the enclosing element.
    pub parent: Option<&'s str>,
}

/// Chooses another prefix for an element.
pub type ElementHook<'a> = dyn Fn(&NsName<'_>) -> Option<&'static str> + 'a;

/// Replaces an attribute value, given the element name, the attribute name, the value and the
/// namespaces in scope.
pub type AttrValueHook<'a> = dyn Fn(&str, &str, &str, &Scope<'_>) -> Option<String> + 'a;

/// A table of prefixes: names in a listed namespace are written with the table's first prefix for
/// it, names in any other namespace with [`unknown`](Canonical::unknown).
#[derive(Clone, Copy)]
pub struct Canonical<'a> {
    /// `(prefix, uri)` pairs. An empty prefix gives bare names.
    pub namespaces: &'a [(&'a str, &'a str)],
    /// The prefix for namespaces that are not listed: "?".
    pub unknown: &'a str,
    /// May choose another prefix for an element.
    pub element: Option<&'a ElementHook<'a>>,
    /// May replace an attribute value.
    pub attr_value: Option<&'a AttrValueHook<'a>>,
}

impl<'a> Canonical<'a> {
    /// A table without hooks.
    pub const fn new(namespaces: &'a [(&'a str, &'a str)]) -> Canonical<'a> {
        Canonical { namespaces, unknown: "?", element: None, attr_value: None }
    }

    /// The prefix names in `uri` are written with.
    pub fn prefix(&self, uri: &str) -> &'a str {
        match self.namespaces.iter().find(|(_, u)| *u == uri) {
            Some((prefix, _)) => prefix,
            None if uri == XML_NS => "xml",
            None => self.unknown,
        }
    }
}

/// The namespaces in scope at an element.
pub struct Scope<'s> {
    pub(crate) ns: &'s Namespaces,
}

impl<'s> Scope<'s> {
    /// The namespace `prefix` is bound to; "" asks for the default namespace.
    pub fn uri(&self, prefix: &str) -> Option<&'s str> {
        self.ns.uri(prefix)
    }
}

/// Splits `prefix:local`; the prefix is "" when there is none.
pub(crate) fn split(name: &str) -> (&str, &str) {
    // A plain byte loop: names are a few bytes long.
    match name.bytes().position(|b| b == b':') {
        Some(at) => (name.get(..at).unwrap_or_default(), name.get(at + 1..).unwrap_or_default()),
        None => ("", name),
    }
}

/// The prefix an `xmlns` attribute declares.
pub(crate) fn declared_prefix(name: &str) -> Option<&str> {
    let rest = name.strip_prefix("xmlns")?;
    if rest.is_empty() { Some("") } else { rest.strip_prefix(':') }
}

pub(crate) fn join(prefix: &str, local: &str) -> String {
    if prefix.is_empty() {
        return local.to_string();
    }
    let mut out = String::with_capacity(prefix.len() + 1 + local.len());
    out.push_str(prefix);
    out.push(':');
    out.push_str(local);
    out
}

/// Above this many declarations in scope a lookup goes through a map.
const LINEAR: usize = 16;

#[derive(Default)]
pub(crate) struct Namespaces {
    /// Prefix, namespace and a number that is the same for equal namespaces.
    declarations: Vec<(String, String, usize)>,
    ids: HashMap<String, usize>,
    by_prefix: Option<HashMap<String, Vec<usize>>>,
}

impl Namespaces {
    pub(crate) fn len(&self) -> usize {
        self.declarations.len()
    }

    pub(crate) fn push(&mut self, prefix: &str, uri: String) {
        // 0 is the namespace of `xml`. A namespace is hashed once, when declared.
        let next = self.ids.len() + 1;
        let id = if uri == XML_NS { 0 } else { *self.ids.entry(uri.clone()).or_insert(next) };
        self.declarations.push((prefix.to_string(), uri, id));
        let last = self.declarations.len() - 1;
        match &mut self.by_prefix {
            Some(map) => map.entry(prefix.to_string()).or_default().push(last),
            None if self.declarations.len() > LINEAR => {
                let mut map: HashMap<String, Vec<usize>> = HashMap::new();
                for (i, (p, ..)) in self.declarations.iter().enumerate() {
                    map.entry(p.clone()).or_default().push(i);
                }
                self.by_prefix = Some(map);
            }
            None => {}
        }
    }

    pub(crate) fn truncate(&mut self, len: usize) {
        while self.declarations.len() > len {
            if let Some((prefix, ..)) = self.declarations.pop()
                && let Some(stack) = self.by_prefix.as_mut().and_then(|map| map.get_mut(&prefix))
            {
                stack.pop();
            }
        }
    }

    pub(crate) fn uri(&self, prefix: &str) -> Option<&str> {
        self.lookup(prefix).map(|(uri, _)| uri)
    }

    /// The namespace of `prefix` and its number.
    pub(crate) fn lookup(&self, prefix: &str) -> Option<(&str, usize)> {
        if prefix == "xml" {
            return Some((XML_NS, 0));
        }
        let found = match &self.by_prefix {
            Some(map) => map.get(prefix).and_then(|stack| stack.last()).and_then(|&i| self.declarations.get(i)),
            None => self.declarations.iter().rev().find(|(p, ..)| p == prefix),
        };
        found.map(|(_, uri, id)| (uri.as_str(), *id)).filter(|(uri, _)| !uri.is_empty())
    }
}
