// SPDX-License-Identifier: MIT OR Apache-2.0
//! The shapes a path can have (relative, rooted, drive, share, verbatim) and the checks on its
//! components. Both `/` and `\` separate, except in the verbatim form, where only `\` does.

use crate::Refused;

pub(crate) fn is_separator(c: char) -> bool {
    matches!(c, '/' | '\\')
}

fn is_backslash(c: char) -> bool {
    c == '\\'
}

/// The text before the first separator, and the text after it.
pub(crate) fn split_first(text: &str, separator: fn(char) -> bool) -> Option<(&str, &str)> {
    let at = text.find(separator)?;
    Some((text.get(..at)?, text.get(at + 1..)?))
}

/// Where a path starts.
#[derive(Debug, Clone, Copy)]
pub(crate) enum Root<'a> {
    Relative,
    /// `\a`
    Rooted,
    /// `C:a`
    DriveRelative(char),
    /// `C:\a`
    Drive(char),
    /// `\\?\C:\a`
    VerbatimDrive(char),
    /// `\\host\share\a`, or `\\?\UNC\host\share\a` when `verbatim`.
    Share {
        host: &'a str,
        share: &'a str,
        verbatim: bool,
    },
}

impl Root<'_> {
    /// Whether nothing can climb above it.
    pub(crate) fn is_absolute(&self) -> bool {
        !matches!(self, Root::Relative | Root::DriveRelative(_))
    }

    pub(crate) fn drive(&self) -> Option<char> {
        match self {
            Root::DriveRelative(letter) | Root::Drive(letter) | Root::VerbatimDrive(letter) => Some(*letter),
            _ => None,
        }
    }
}

/// A path cut into its root and the text after it.
#[derive(Debug, Clone, Copy)]
pub(crate) struct Form<'a> {
    pub(crate) root: Root<'a>,
    rest: &'a str,
    verbatim: bool,
}

impl<'a> Form<'a> {
    /// The non-empty components after the root.
    #[inline]
    pub(crate) fn components(&self) -> Components<'a> {
        Components { rest: self.rest, slash: !self.verbatim }
    }

    /// The length of the text after the root: with one byte more, room for every component.
    pub(crate) fn len(&self) -> usize {
        self.rest.len()
    }
}

/// The non-empty parts of a path between its separators.
#[derive(Debug, Clone)]
pub(crate) struct Components<'a> {
    rest: &'a str,
    /// Whether `/` separates as well as `\`.
    slash: bool,
}

impl<'a> Iterator for Components<'a> {
    type Item = &'a str;

    #[inline]
    fn next(&mut self) -> Option<&'a str> {
        let slash = self.slash;
        // Both separators are ASCII, so a byte search is enough.
        let is_part = |b: u8| b != b'\\' && (b != b'/' || !slash);
        let start = self.rest.bytes().position(is_part)?;
        let rest = self.rest.get(start..)?;
        let end = rest.bytes().position(|b| !is_part(b)).unwrap_or(rest.len());
        let (part, after) = rest.split_at_checked(end)?;
        self.rest = after;
        Some(part)
    }
}

/// Reads the root of a path. The components are not checked.
pub(crate) fn parse(path: &str) -> Result<Form<'_>, Refused> {
    let form = |root, rest| Ok(Form { root, rest, verbatim: false });
    let mut chars = path.chars();
    let first = chars.next();
    let second = chars.next();
    if first.is_some_and(is_separator) {
        if second.is_some_and(is_separator) {
            return parse_double(path);
        }
        let rest = path.get(1..).unwrap_or_default();
        // `\??\` is the namespace of the Windows object manager.
        if rest.split(is_separator).next() == Some("??") {
            return Err(Refused::Device);
        }
        return form(Root::Rooted, rest);
    }
    if let Some(letter) = first.filter(char::is_ascii_alphabetic)
        && second == Some(':')
    {
        return match chars.next() {
            Some(c) if is_separator(c) => form(Root::Drive(letter), path.get(3..).unwrap_or_default()),
            _ => form(Root::DriveRelative(letter), path.get(2..).unwrap_or_default()),
        };
    }
    form(Root::Relative, path)
}

/// Paths that start with two separators.
fn parse_double(path: &str) -> Result<Form<'_>, Refused> {
    let after = path.get(2..).unwrap_or_default();
    let (host, tail) = split_first(after, is_separator).unwrap_or((after, ""));
    if !matches!(host, "?" | ".") {
        return parse_share(tail, host, is_separator, false);
    }
    let verbatim = path.starts_with(r"\\?\");
    let separator: fn(char) -> bool = if verbatim { is_backslash } else { is_separator };
    if verbatim && let &[letter, b':', b'\\', ..] = tail.as_bytes() {
        if !letter.is_ascii_alphabetic() {
            return Err(Refused::Device);
        }
        let rest = tail.get(3..).unwrap_or_default();
        return Ok(Form { root: Root::VerbatimDrive(char::from(letter)), rest, verbatim });
    }
    match split_first(tail, separator) {
        Some((unc, rest)) if unc.eq_ignore_ascii_case("UNC") => {
            let (host, rest) = split_first(rest, separator).unwrap_or((rest, ""));
            // Written back without the prefix, such a host would name a device.
            if matches!(host, "?" | ".") && !verbatim {
                return Err(Refused::Device);
            }
            parse_share(rest, host, separator, verbatim)
        }
        _ => Err(Refused::Device),
    }
}

fn parse_share<'a>(tail: &'a str, host: &'a str, separator: fn(char) -> bool, verbatim: bool) -> Result<Form<'a>, Refused> {
    let (share, rest) = split_first(tail, separator).unwrap_or((tail, ""));
    if host.is_empty() || share.is_empty() {
        return Err(Refused::Network);
    }
    if verbatim && (host.contains('/') || share.contains('/')) {
        return Err(Refused::Invalid);
    }
    Ok(Form { root: Root::Share { host, share, verbatim }, rest, verbatim })
}

/// [`parse`] for the link, not for the document's path. [`check_component`] still has to see every
/// component; the join does that as it folds them.
pub(crate) fn parse_link(path: &str) -> Result<Form<'_>, Refused> {
    let form = parse(path)?;
    if form.verbatim {
        // Nothing is normalised in a verbatim path, so nothing that would need it is allowed.
        let mut parts = form.rest.split('\\').peekable();
        while let Some(part) = parts.next() {
            if (part.is_empty() && parts.peek().is_some()) || part == "." || part == ".." || part.contains('/') {
                return Err(Refused::Invalid);
            }
        }
    }
    Ok(form)
}

/// The checks on one component of a link.
#[inline]
pub(crate) fn check_component(part: &str) -> Result<(), Refused> {
    if is_device_name(part) {
        return Err(Refused::Device);
    }
    let dots_and_spaces = part.bytes().all(|b| b == b'.' || b == b' ');
    if dots_and_spaces && part != "." && part != ".." {
        return Err(Refused::Invalid);
    }
    // An alternate data stream.
    if cfg!(windows) && part.contains(':') {
        return Err(Refused::Invalid);
    }
    Ok(())
}

/// The first refusal among the components of a link.
pub(crate) fn check_components(link: &Form<'_>) -> Result<(), Refused> {
    link.components().try_for_each(check_component)
}

/// Whether DOS would open a device for this name: the part before the first `.` or `:`, without
/// trailing spaces, in any case.
pub(crate) fn is_device_name(name: &str) -> bool {
    // Every device name starts with one of these letters.
    if !name.bytes().next().is_some_and(|b| matches!(b | 0x20, b'a' | b'c' | b'l' | b'n' | b'p')) {
        return false;
    }
    let end = name.bytes().position(|b| b == b'.' || b == b':').unwrap_or(name.len());
    let base = name.get(..end).unwrap_or(name).trim_end_matches(' ');
    let is = |other: &str| base.eq_ignore_ascii_case(other);
    match base.len() {
        3 => is("CON") || is("PRN") || is("AUX") || is("NUL"),
        4 | 5 => base.split_at_checked(3).is_some_and(|(port, number)| {
            (port.eq_ignore_ascii_case("COM") || port.eq_ignore_ascii_case("LPT"))
                && matches!(number, "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" | "¹" | "²" | "³")
        }),
        6 => is("CONIN$"),
        7 => is("CONOUT$"),
        _ => false,
    }
}
