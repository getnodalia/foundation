// SPDX-License-Identifier: MIT OR Apache-2.0

use crate::{Canonical, El, Error, Events, Names, Pat};

/// How much of a document is accepted. See each field.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Limits {
    /// Bytes of input. 256 MiB by default.
    pub max_input: usize,
    /// Nesting of elements, the root being 1. 256 by default.
    pub max_depth: usize,
    /// Nodes attached to the tree, the root included. 2 000 000 by default.
    pub max_nodes: usize,
    /// Start tags. No limit of its own by default.
    pub max_elements: usize,
    /// Attributes written on one tag. In strict and canonical reads also the number of namespace
    /// declarations in scope. 1024 by default.
    pub max_attrs: usize,
    /// Attributes kept. 4 000 000 by default.
    pub max_attrs_total: usize,
}

impl Limits {
    /// The defaults.
    pub const DEFAULT: Limits =
        Limits { max_input: 256 << 20, max_depth: 256, max_nodes: 2_000_000, max_elements: usize::MAX, max_attrs: 1024, max_attrs_total: 4_000_000 };
}

impl Default for Limits {
    fn default() -> Self {
        Limits::DEFAULT
    }
}

/// What a reference to an undefined entity becomes.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum UnknownEntity {
    /// Nothing.
    #[default]
    Drop,
    /// The reference as written.
    Literal,
    /// [`Error::UnknownEntity`].
    Error,
}

/// What a document type declaration does. It is never processed.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Doctype {
    /// It is skipped.
    #[default]
    Ignore,
    /// Refused if it has an internal subset.
    RejectInternalSubset,
    /// Refused.
    Reject,
}

/// How to read a document. The default is lenient and keeps names as written.
#[derive(Clone, Copy)]
pub struct Options<'a> {
    /// How much is accepted.
    pub limits: Limits,
    /// How element and attribute names are produced.
    pub names: Names<'a>,
    /// Whether `xmlns` attributes are kept.
    pub ns_decls: bool,
    /// Refuse everything a lenient read would repair.
    pub strict: bool,
    /// Refuse mismatched, stray and missing end tags only.
    pub strict_end_tags: bool,
    /// What undefined entities become.
    pub unknown_entity: UnknownEntity,
    /// What a document type declaration does.
    pub doctype: Doctype,
    /// Keep CDATA sections as [`Node::CData`](crate::Node::CData) instead of merging them into text.
    pub cdata: bool,
    /// Keep processing instructions inside the root.
    pub pis: bool,
    /// Keep comments inside the root.
    pub comments: bool,
    /// Remove white space between the children of an element that has element children and no
    /// other text.
    pub drop_blank_text: bool,
    /// How far below the root [`Options::parse_streaming`] looks for elements to hand out.
    pub split_depth: usize,
}

impl Default for Options<'_> {
    fn default() -> Self {
        Options {
            limits: Limits::DEFAULT,
            names: Names::AsWritten,
            ns_decls: true,
            strict: false,
            strict_end_tags: false,
            unknown_entity: UnknownEntity::Drop,
            doctype: Doctype::Ignore,
            cdata: false,
            pis: false,
            comments: false,
            drop_blank_text: false,
            split_depth: 2,
        }
    }
}

impl<'a> Options<'a> {
    /// Names without their prefixes, namespace declarations left out.
    pub fn local() -> Options<'static> {
        Options { names: Names::Local, ns_decls: false, ..Options::default() }
    }

    /// Names with the prefixes of `c`'s table, namespace declarations left out.
    pub fn canonical(c: &'a Canonical<'a>) -> Options<'a> {
        Options { names: Names::Canonical(c), ns_decls: false, ..Options::default() }
    }

    /// The same options, strict: nothing is repaired and unknown entities are errors.
    pub fn strict(self) -> Self {
        Options { strict: true, unknown_entity: UnknownEntity::Error, ..self }
    }

    /// The same options with other limits.
    pub fn with_limits(self, limits: Limits) -> Self {
        Options { limits, ..self }
    }

    /// Reads a document into a tree.
    pub fn parse(&self, bytes: &[u8]) -> Result<El, Error> {
        self.parse_streaming(bytes, &[], |_| Ok(()))
    }

    /// Reads a document, handing to `each`, one at a time, the elements whose name is in `split`
    /// and which are at most [`split_depth`](Options::split_depth) levels below the root. Those
    /// are left out of the returned tree and stop counting towards the limits.
    pub fn parse_streaming<E: From<Error>>(&self, bytes: &[u8], split: &[&str], each: impl FnMut(El) -> Result<(), E>) -> Result<El, E> {
        match self.parse_streaming_partial(bytes, split, each) {
            (Some(root), None) => Ok(root),
            (_, Some(e)) => Err(e),
            (None, None) => Err(Error::NoRoot.into()),
        }
    }

    /// [`Options::parse_streaming`], keeping what had been read when it failed.
    pub fn parse_streaming_partial<E: From<Error>>(
        &self,
        bytes: &[u8],
        split: &[&str],
        each: impl FnMut(El) -> Result<(), E>,
    ) -> (Option<El>, Option<E>) {
        crate::builder::read(*self, bytes, split, each)
    }

    /// The first start tag whose name matches `pat`, as an element without children. Nothing after
    /// it is read, and depth is not limited.
    pub fn first_start(&self, bytes: &[u8], pat: impl Pat) -> Option<El> {
        crate::builder::first_start(*self, bytes, pat)
    }

    /// A pull reader over UTF-8 text (see [`to_utf8`](crate::to_utf8)).
    pub fn events<'i>(&self, utf8: &'i [u8]) -> Events<'a, 'i> {
        Events::new(*self, utf8)
    }
}

/// Reads a document with the default options.
pub fn parse(bytes: &[u8]) -> Result<El, Error> {
    Options::default().parse(bytes)
}
