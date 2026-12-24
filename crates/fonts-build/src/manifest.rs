// SPDX-License-Identifier: MIT OR Apache-2.0
//! `fonts/manifest.txt`: one face per line, as
//! `family | style | file | scripts | licence | licence file | sha256 | source [| role]`.

use crate::{UI_ROLE, any_cjk, any_tag_matches};

/// One face of the manifest.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ManifestEntry {
    /// Family name.
    pub family: String,
    /// Style name, such as `Bold`.
    pub style: String,
    /// The font file, relative to the checkout.
    pub file: String,
    /// The face's index inside a collection, 0 otherwise.
    pub index: u32,
    /// Script tags the face is for.
    pub scripts: Vec<String>,
    /// SPDX licence name.
    pub licence: String,
    /// The licence text, relative to the checkout.
    pub licence_file: String,
    /// SHA-256 of the font file, in hexadecimal.
    pub sha256: String,
    /// Where the file came from.
    pub source: String,
    /// What the face is for, such as [`UI_ROLE`].
    pub role: Option<String>,
}

impl ManifestEntry {
    /// Whether the face is for `tag`, or for a more specific form of it.
    #[must_use]
    pub fn has_script(&self, tag: &str) -> bool {
        any_tag_matches(&self.scripts, tag)
    }

    /// Whether the face is meant for the interface.
    #[must_use]
    pub fn is_ui(&self) -> bool {
        self.role.as_deref() == Some(UI_ROLE)
    }

    /// Whether the face is for Chinese, Japanese or Korean.
    #[must_use]
    pub fn is_cjk(&self) -> bool {
        any_cjk(&self.scripts)
    }
}

/// What is wrong with a manifest.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ParseError {
    /// Line number, from 1.
    pub line: usize,
    /// What is wrong with the line.
    pub reason: String,
}

impl std::fmt::Display for ParseError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "manifest line {}: {}", self.line, self.reason)
    }
}

impl std::error::Error for ParseError {}

/// Parse a manifest. Blank lines and lines starting with `#` are skipped.
///
/// # Errors
///
/// The first line with fewer than eight fields, an empty required field or a bad face index.
pub fn parse_manifest(text: &str) -> Result<Vec<ManifestEntry>, ParseError> {
    let mut entries = Vec::new();
    for (number, line) in text.lines().enumerate() {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        entries.push(entry(line).map_err(|reason| ParseError { line: number + 1, reason })?);
    }
    Ok(entries)
}

fn entry(line: &str) -> Result<ManifestEntry, String> {
    let mut fields = [""; 9];
    let mut found = 0;
    for field in line.split(" | ") {
        if let Some(slot) = fields.get_mut(found) {
            *slot = field.trim();
        }
        found += 1;
    }
    if found < 8 {
        return Err(format!("expected 8 fields separated by \" | \", found {found}"));
    }
    let [family, style, file, scripts, licence, licence_file, sha256, source, role] = fields;
    let empty = |name: &str| format!("the {name} field is empty");
    if family.is_empty() {
        return Err(empty("family"));
    }
    if style.is_empty() {
        return Err(empty("style"));
    }
    let (file, index) = match file.rsplit_once('#') {
        Some((path, index)) => {
            let number = index.bytes().all(|b| b.is_ascii_digit()).then(|| index.parse().ok()).flatten();
            (path, number.ok_or_else(|| format!("bad face index in {file:?}"))?)
        }
        None => (file, 0),
    };
    if file.is_empty() {
        return Err(empty("file"));
    }
    let scripts: Vec<String> = scripts.split(',').map(str::trim).filter(|tag| !tag.is_empty()).map(str::to_owned).collect();
    if scripts.is_empty() {
        return Err(empty("scripts"));
    }
    Ok(ManifestEntry {
        family: family.to_owned(),
        style: style.to_owned(),
        file: file.to_owned(),
        index,
        scripts,
        licence: licence.to_owned(),
        licence_file: licence_file.to_owned(),
        sha256: sha256.to_owned(),
        source: source.to_owned(),
        role: (!role.is_empty()).then(|| role.to_owned()),
    })
}
