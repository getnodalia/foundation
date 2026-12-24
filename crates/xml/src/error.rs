// SPDX-License-Identifier: MIT OR Apache-2.0

use std::fmt;

/// Why a document was not read. Byte offsets refer to the text after [`to_utf8`](crate::to_utf8).
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Error {
    /// The input is longer than [`Limits::max_input`](crate::Limits::max_input).
    TooLarge(usize),
    /// Elements are nested deeper than [`Limits::max_depth`](crate::Limits::max_depth).
    TooDeep(usize),
    /// The tree would hold more than [`Limits::max_nodes`](crate::Limits::max_nodes) nodes.
    TooManyNodes(usize),
    /// More than [`Limits::max_elements`](crate::Limits::max_elements) elements.
    TooManyElements(usize),
    /// One element has more than [`Limits::max_attrs`](crate::Limits::max_attrs) attributes.
    TooManyAttrs(usize),
    /// More than [`Limits::max_attrs_total`](crate::Limits::max_attrs_total) attributes.
    TooManyAttrsTotal(usize),
    /// A document type declaration the options refuse.
    Doctype,
    /// A reference to an entity XML does not define.
    UnknownEntity {
        /// Where the `&` is.
        at: usize,
        /// What is between `&` and `;`.
        name: String,
    },
    /// Not UTF-8, at this byte (strict reads).
    Encoding(usize),
    /// Markup that cannot be read, or that a strict read does not accept.
    Syntax {
        /// Where.
        at: usize,
        /// What is wrong.
        msg: String,
    },
    /// There is no element.
    NoRoot,
}

impl Error {
    /// Whether the document was refused because it is over one of the [`Limits`](crate::Limits).
    pub fn is_limit(&self) -> bool {
        matches!(
            self,
            Error::TooLarge(_)
                | Error::TooDeep(_)
                | Error::TooManyNodes(_)
                | Error::TooManyElements(_)
                | Error::TooManyAttrs(_)
                | Error::TooManyAttrsTotal(_)
        )
    }
}

impl fmt::Display for Error {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Error::TooLarge(n) => write!(f, "the XML is larger than {n} bytes"),
            Error::TooDeep(n) => write!(f, "XML elements are nested deeper than {n} levels"),
            Error::TooManyNodes(n) => write!(f, "the XML holds more than {n} nodes"),
            Error::TooManyElements(n) => write!(f, "the XML holds more than {n} elements"),
            Error::TooManyAttrs(n) => write!(f, "an XML element has more than {n} attributes"),
            Error::TooManyAttrsTotal(n) => write!(f, "the XML holds more than {n} attributes"),
            Error::Doctype => f.write_str("the XML has a document type declaration, which is not accepted"),
            Error::UnknownEntity { at, name } => write!(f, "the entity `&{name};` at byte {at} is not defined"),
            Error::Encoding(at) => write!(f, "the XML is not valid UTF-8 at byte {at}"),
            Error::Syntax { at, msg } => write!(f, "malformed XML at byte {at}: {msg}"),
            Error::NoRoot => f.write_str("the XML has no root element"),
        }
    }
}

impl std::error::Error for Error {}
