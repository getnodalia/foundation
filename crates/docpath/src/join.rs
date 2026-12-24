// SPDX-License-Identifier: MIT OR Apache-2.0
//! Joining a link to the document that holds it, folding `.` and `..`, and writing the result.
//! The result is written as the components are folded, so a link costs one allocation.

use std::ffi::OsStr;
use std::path::{Component, MAIN_SEPARATOR, Path, PathBuf};

use crate::Refused;
use crate::form::{self, Form, Root};

pub(crate) fn join(link: &Form<'_>, document: Option<&Path>) -> Result<PathBuf, Refused> {
    // A refused component says more than anything the join finds, wherever it is in the link.
    join_checked(link, document).map_err(|refused| form::check_components(link).err().unwrap_or(refused))
}

fn join_checked(link: &Form<'_>, document: Option<&Path>) -> Result<PathBuf, Refused> {
    let Some(document) = document else { return Ok(build(link, None)?.finish()) };
    if let Some(text) = document.to_str() {
        return Ok(build(link, Some(form::parse(text)))?.finish());
    }
    // A document path that is not UTF-8 only matters to a relative link.
    if !matches!(link.root, Root::Relative) {
        return Ok(build(link, None)?.finish());
    }
    let lossy = document.to_string_lossy();
    let expected = build(link, Some(form::parse(&lossy)))?;
    keep_bytes(&expected, link, document)
}

/// The joined and folded path, written as it is folded.
struct Writer<'a> {
    root: Root<'a>,
    out: String,
    /// Where the first component starts.
    start: usize,
    separator: char,
    /// How many components at the end of `out` a `..` can remove. Leading `..` are not counted.
    removable: usize,
}

impl<'a> Writer<'a> {
    fn new(root: Root<'a>, length: usize) -> Self {
        use std::fmt::Write as _;

        let prefix = match root {
            Root::Share { host, share, .. } => host.len() + share.len() + 12,
            _ => 8,
        };
        let mut out = String::with_capacity(length + prefix);
        let separator = if matches!(root, Root::Relative | Root::Rooted) { MAIN_SEPARATOR } else { '\\' };
        // Writing to a `String` cannot fail.
        let _ = match root {
            Root::Relative => Ok(()),
            Root::Rooted => out.write_char(separator),
            Root::DriveRelative(letter) => write!(out, "{letter}:"),
            Root::Drive(letter) => write!(out, r"{letter}:\"),
            Root::VerbatimDrive(letter) => write!(out, r"\\?\{letter}:\"),
            Root::Share { host, share, verbatim } => {
                let start = if verbatim { r"\\?\UNC\" } else { r"\\" };
                write!(out, r"{start}{host}\{share}\")
            }
        };
        let start = out.len();
        Writer { root, out, start, separator, removable: 0 }
    }

    #[inline]
    fn append(&mut self, part: &str) {
        if self.out.len() > self.start {
            self.out.push(self.separator);
        }
        self.out.push_str(part);
    }

    /// Applies one component. `false` when it climbs above an absolute root.
    #[inline]
    fn fold(&mut self, part: &str) -> bool {
        match part {
            "." => {}
            ".." if self.removable > 0 => {
                let components = self.out.get(self.start..).unwrap_or_default();
                let keep = components.bytes().rposition(|b| char::from(b) == self.separator).unwrap_or(0);
                self.out.truncate(self.start + keep);
                self.removable -= 1;
            }
            ".." if self.root.is_absolute() => return false,
            ".." => self.append(part),
            _ => {
                self.append(part);
                self.removable += 1;
            }
        }
        true
    }

    /// The components written so far.
    fn components(&self) -> impl Iterator<Item = &str> {
        self.out.get(self.start..).unwrap_or_default().split(self.separator).filter(|part| !part.is_empty())
    }

    fn finish(mut self) -> PathBuf {
        match self.root {
            Root::Relative if self.out.is_empty() => self.out.push('.'),
            // A share with nothing under it has no separator after its name.
            Root::Share { .. } if self.out.len() == self.start => {
                self.out.pop();
            }
            _ => {}
        }
        PathBuf::from(self.out)
    }
}

/// The document's folder: its components without `.` and without the last one.
fn folder(document: Form<'_>) -> impl Iterator<Item = &str> {
    let mut parts = document.components().filter(|&part| part != ".").peekable();
    std::iter::from_fn(move || {
        let part = parts.next()?;
        parts.peek().map(|_| part)
    })
}

fn build<'a>(link: &Form<'a>, document: Option<Result<Form<'a>, Refused>>) -> Result<Writer<'a>, Refused> {
    let mut root = link.root;
    let mut base = None;
    match (link.root, document) {
        (Root::Relative, Some(Ok(doc))) => (root, base) = (doc.root, Some(doc)),
        (Root::Relative, Some(Err(refused))) => return Err(refused),
        (Root::Rooted, Some(Ok(doc))) if doc.root.is_absolute() => root = doc.root,
        (Root::DriveRelative(letter), Some(Ok(doc))) if doc.root.drive().is_some_and(|d| d.eq_ignore_ascii_case(&letter)) => {
            (root, base) = (doc.root, Some(doc));
        }
        _ => {}
    }

    let mut writer = Writer::new(root, link.len() + base.as_ref().map_or(0, Form::len) + 1);
    if let Some(document) = base
        && !folder(document).all(|part| writer.fold(part))
    {
        return Err(Refused::Invalid);
    }
    for part in link.components() {
        form::check_component(part)?;
        if !writer.fold(part) {
            return Err(Refused::Invalid);
        }
    }

    // What `form::parse` refuses at the start of a rooted link is refused at the start of the result.
    if matches!(root, Root::Rooted) && writer.components().next() == Some("??") {
        return Err(Refused::Device);
    }
    // A share is only as local as the document that already lives on it.
    if let Root::Share { host, share, .. } = root {
        let same = matches!(
            document,
            Some(Ok(Form { root: Root::Share { host: h, share: s, .. }, .. }))
                if h.eq_ignore_ascii_case(host) && s.eq_ignore_ascii_case(share)
        );
        if !same {
            return Err(Refused::Network);
        }
    }
    Ok(writer)
}

/// The same join on the document's own path, so that names which are not UTF-8 keep their bytes.
/// Refused unless it names the same components as the join on the lossy text.
fn keep_bytes(expected: &Writer<'_>, link: &Form<'_>, document: &Path) -> Result<PathBuf, Refused> {
    let mut start = PathBuf::new();
    let mut parts: Vec<&OsStr> = Vec::new();
    let mut rooted = false;
    let folder = document.parent().unwrap_or(Path::new("")).components();
    let link = link.components().map(|part| match part {
        "." => Component::CurDir,
        ".." => Component::ParentDir,
        name => Component::Normal(OsStr::new(name)),
    });
    for component in folder.chain(link) {
        match component {
            Component::Prefix(prefix) => start.push(prefix.as_os_str()),
            Component::RootDir => {
                start.push(component.as_os_str());
                rooted = true;
            }
            Component::CurDir => {}
            Component::ParentDir if parts.last().is_some_and(|&last| last != "..") => {
                parts.pop();
            }
            Component::ParentDir if rooted => return Err(Refused::Invalid),
            Component::ParentDir | Component::Normal(_) => parts.push(component.as_os_str()),
        }
    }
    let mut native = start;
    native.extend(parts);
    if native.as_os_str().is_empty() {
        native.push(".");
    }

    let lossy = native.to_string_lossy();
    let found = form::parse(&lossy)?;
    let names = found.components().filter(|&part| part != ".");
    if same_root(found.root, expected.root) && names.eq(expected.components()) { Ok(native) } else { Err(Refused::Invalid) }
}

fn same_root(a: Root<'_>, b: Root<'_>) -> bool {
    match (a, b) {
        (Root::Relative, Root::Relative) | (Root::Rooted, Root::Rooted) => true,
        (Root::DriveRelative(a), Root::DriveRelative(b)) | (Root::Drive(a), Root::Drive(b)) => a == b,
        (Root::VerbatimDrive(a), Root::VerbatimDrive(b)) => a == b,
        (Root::Share { host, share, verbatim }, Root::Share { host: h, share: s, verbatim: v }) => host == h && share == s && verbatim == v,
        _ => false,
    }
}
