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
    // The tokenizer reuses its attribute buffer until the next start tag.
    attribute_count: usize,
    failed: bool,
}

impl<'o, 'i> Events<'o, 'i> {
    pub(crate) fn new(opts: Options<'o>, utf8: &'i [u8]) -> Self {
        let want = Want { comments: true, pis: true, outside: true, names: true };
        let reader = Reader::new(opts, utf8, std::str::from_utf8(utf8).ok(), want);
        Events { reader, pending: None, span: (0, 0), attribute_count: 0, failed: false }
    }

    /// The next event, or `None` at the end. No end is made up for elements still open there.
    /// After an error there are no more events.
    #[expect(clippy::should_implement_trait, reason = "fallible, so not an Iterator")]
    pub fn next(&mut self) -> Result<Option<Event>, Error> {
        self.attribute_count = 0;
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
                self.attribute_count = attrs.len();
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

    /// Original byte ranges in the same order as the attributes of the current
    /// [`Event::Start`]. Each range starts at the written name and includes the
    /// closing quote, preserving spacing, references and the choice of quotes.
    /// No ranges are returned for other events, after an error or at EOF.
    pub fn attribute_spans(&self) -> impl Iterator<Item = Range<usize>> {
        self.reader.attribute_spans().take(self.attribute_count)
    }

    /// The bytes of the input the last event came from.
    pub fn span(&self) -> Range<usize> {
        self.span.0..self.span.1
    }
}
