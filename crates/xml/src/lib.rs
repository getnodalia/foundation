// SPDX-License-Identifier: MIT OR Apache-2.0
//! XML for hostile input.
//!
//! An owned element tree ([`parse`], [`Options`], [`El`]), streaming of repeated elements
//! ([`Options::parse_streaming`]), a pull reader ([`Events`]), escaping and two writers
//! ([`El::to_xml`], [`Writer`]) and a small DTD checker ([`dtd`]).
//!
//! No DTD is processed and no entity is expanded beyond the five predefined ones and numeric
//! references, every dimension of a document is limited ([`Limits`]), and no input makes the
//! reader recurse or panic.
//!
//! References: XML 1.0, fifth edition (<https://www.w3.org/TR/xml/>), and Namespaces in XML
//! (<https://www.w3.org/TR/xml-names/>).

mod builder;
mod chars;
pub mod dtd;
mod encoding;
mod error;
mod events;
mod names;
mod options;
mod reader;
mod tree;
pub mod value;
mod write;

pub use chars::{entity, esc, esc_attr, is_name, is_xml_char, push_esc, push_esc_attr, unescape};
pub use encoding::to_utf8;
pub use error::Error;
pub use events::{Event, Events};
pub use names::{AttrValueHook, Canonical, ElementHook, Names, NsName, Scope, XML_NS};
pub use options::{Doctype, Limits, Options, UnknownEntity, parse};
pub use tree::{Descendants, El, Local, Node, Pat};
pub use write::{DECL, DECL_STANDALONE, Tag, Writer};
