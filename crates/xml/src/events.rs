// SPDX-License-Identifier: MIT OR Apache-2.0

use std::ops::Range;

use crate::reader::{Reader, Token, Want};
use crate::{Error, Options};

/// One piece of a document.
#[derive(Clone, Debug, PartialEq)]
pub enum Event {
    /// A start tag. `<a/>` gives this and then [`Event::End`].
    Start {
        /// The element name.
        name: String,
        /// Its attributes.
        attrs: Vec<(String, String)>,
    },
    /// The end of an element.
    End {
        /// The name of the element being closed.
        name: String,
    },
    /// Text, possibly in several pieces.
    Text(String),
    /// A CDATA section.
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

/// A pull reader, from [`Options::events`]. Comments, instructions and CDATA sections are always
/// reported. Depth and attribute limits apply; `max_input` and `max_nodes` do not.
pub struct Events<'o, 'i> {
    reader: Reader<'o, 'i>,
    /// The name of an empty element whose end is still to be reported.
    pending: Option<String>,
    span: (usize, usize),
    failed: bool,
}

impl<'o, 'i> Events<'o, 'i> {
    pub(crate) fn new(opts: Options<'o>, utf8: &'i [u8]) -> Self {
        let want = Want { comments: true, pis: true, outside: true, names: true };
        let reader = Reader::new(opts, utf8, std::str::from_utf8(utf8).ok(), want);
        Events { reader, pending: None, span: (0, 0), failed: false }
    }

    /// The next event, or `None` at the end. No end is made up for elements still open there.
    /// After an error there are no more events.
    #[expect(clippy::should_implement_trait, reason = "fallible, so not an Iterator")]
    pub fn next(&mut self) -> Result<Option<Event>, Error> {
        if let Some(name) = self.pending.take() {
            return Ok(Some(Event::End { name }));
        }
        if self.failed {
            return Ok(None);
        }
        let token = self.reader.next().inspect_err(|_| self.failed = true)?;
        let Some(token) = token else { return Ok(None) };
        self.span = (self.reader.start, self.reader.pos);
        Ok(Some(match token {
            Token::Start { name, attrs, empty } => {
                if empty {
                    self.pending = Some(name.clone());
                }
                Event::Start { name, attrs }
            }
            Token::End(name) => Event::End { name: name.unwrap_or_default() },
            Token::Text { text, .. } => Event::Text(text),
            Token::CData(text) => Event::CData(text),
            Token::Comment(text) => Event::Comment(text),
            Token::Pi { target, data } => Event::Pi { target, data },
        }))
    }

    /// The bytes of the input the last event came from.
    pub fn span(&self) -> Range<usize> {
        self.span.0..self.span.1
    }
}
