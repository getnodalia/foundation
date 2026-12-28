//! ODF table-cell styles, independent of the XML reader.
//! A missing property inherits its parent's value. Explicit resets (normal,
//! transparent, no-wrap) override it. Resolution walks at most 64 named styles.

use crate::VAlign;
use std::collections::BTreeMap;

/// Horizontal alignment relative to the paragraph's writing direction.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Align {
    /// Leading edge.
    Start,
    /// Trailing edge.
    End,
    /// Center the text.
    Center,
    /// Justify the paragraph.
    Justify,
    /// Physical left edge.
    Left,
    /// Physical right edge.
    Right,
}

/// Background property, including an explicit reset.
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Background {
    /// Clear the inherited fill.
    Transparent,
    /// Opaque RGB value without an alpha channel.
    Rgb(u32),
}

/// Sparse table-cell properties. Unspecified fields remain absent.
#[derive(Clone, Copy, Default, PartialEq, Eq, Debug)]
pub struct Properties {
    /// Background fill.
    pub background: Option<Background>,
    /// Text RGB colour.
    pub color: Option<u32>,
    /// Bold text.
    pub bold: Option<bool>,
    /// Italic or oblique text.
    pub italic: Option<bool>,
    /// Wrap at the cell boundary.
    pub wrap: Option<bool>,
    /// Paragraph alignment.
    pub horizontal: Option<Align>,
    /// Cell content position.
    pub vertical: Option<VAlign>,
}

fn rgb(text: &str) -> Option<u32> {
    let digits = text.strip_prefix('#')?;
    if digits.len() != 6 || !digits.bytes().all(|b| b.is_ascii_hexdigit()) {
        return None;
    }
    u32::from_str_radix(digits, 16).ok()
}

impl Properties {
    /// Apply a canonicalized property attribute only in its appropriate group.
    pub fn apply(&mut self, group: &str, key: &str, value: &str) {
        match (group, key) {
            ("style:table-cell-properties", "fo:background-color") => {
                self.background = if value == "transparent" { Some(Background::Transparent) } else { rgb(value).map(Background::Rgb) };
            }
            ("style:table-cell-properties", "fo:wrap-option") => {
                self.wrap = match value {
                    "wrap" => Some(true),
                    "no-wrap" => Some(false),
                    _ => None,
                };
            }
            ("style:table-cell-properties", "style:vertical-align") => {
                self.vertical = match value {
                    "top" => Some(VAlign::Top),
                    "middle" => Some(VAlign::Center),
                    "bottom" => Some(VAlign::Bottom),
                    _ => None,
                };
            }
            ("style:paragraph-properties", "fo:text-align") => {
                self.horizontal = match value {
                    "start" => Some(Align::Start),
                    "end" => Some(Align::End),
                    "center" => Some(Align::Center),
                    "justify" => Some(Align::Justify),
                    "left" => Some(Align::Left),
                    "right" => Some(Align::Right),
                    _ => None,
                };
            }
            ("style:text-properties", "fo:color") => self.color = rgb(value),
            ("style:text-properties", "fo:font-weight") => {
                self.bold = match value {
                    "bold" | "600" | "700" | "800" | "900" => Some(true),
                    "normal" | "100" | "200" | "300" | "400" | "500" => Some(false),
                    _ => None,
                };
            }
            ("style:text-properties", "fo:font-style") => {
                self.italic = match value {
                    "normal" => Some(false),
                    "italic" | "oblique" => Some(true),
                    _ => None,
                };
            }
            _ => {}
        }
    }

    fn inherit(&mut self, other: Self) {
        self.background = self.background.or(other.background);
        self.color = self.color.or(other.color);
        self.bold = self.bold.or(other.bold);
        self.italic = self.italic.or(other.italic);
        self.wrap = self.wrap.or(other.wrap);
        self.horizontal = self.horizontal.or(other.horizontal);
        self.vertical = self.vertical.or(other.vertical);
    }
}

/// A common or automatic style with an optional named parent.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Definition {
    /// Name of the parent in the common style collection.
    pub parent: Option<String>,
    /// Properties set directly on this style.
    pub properties: Properties,
}

/// Styles for one workbook, kept separately from repeated cells.
#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub struct Catalog {
    /// Properties of the table-cell family default style.
    pub defaults: Properties,
    named: BTreeMap<String, Definition>,
    automatic: BTreeMap<String, Definition>,
}

/// Style data exceeds the name or collection budget.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct StyleLimit;

impl Catalog {
    /// Register a cell style. Keep the first definition in each scope and
    /// bound retained names separately from the cell text budget.
    pub fn insert(&mut self, name: String, automatic: bool, style: Definition) -> Result<(), StyleLimit> {
        if name.len() > 512 || style.parent.as_ref().is_some_and(|p| p.len() > 512) {
            return Err(StyleLimit);
        }
        let map = if automatic { &mut self.automatic } else { &mut self.named };
        if name.is_empty() || map.contains_key(&name) {
            return Ok(());
        }
        if map.len() >= 16384 {
            return Err(StyleLimit);
        }
        map.insert(name, style);
        Ok(())
    }

    /// Resolve a cell style. Unknown names use the family default. A cyclic
    /// or excessive chain retains the nearest overrides and stops at the cap.
    pub fn resolve(&self, name: Option<&str>) -> Properties {
        let mut props = Properties::default();
        let mut item = name.and_then(|key| self.automatic.get(key).or_else(|| self.named.get(key)));
        for _ in 0..64 {
            let Some(current) = item else {
                break;
            };
            props.inherit(current.properties);
            item = current.parent.as_deref().and_then(|parent| self.named.get(parent));
        }
        props.inherit(self.defaults);
        props
    }
}
