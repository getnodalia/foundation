// SPDX-License-Identifier: MIT OR Apache-2.0
//! Links that start like a URL.

use crate::Refused;
use crate::form::{is_device_name, is_separator};

/// Schemes that stay URLs where a colon is legal in a file name.
const URL_SCHEMES: &[&str] = &[
    "about",
    "blob",
    "data",
    "file",
    "ftp",
    "ftps",
    "http",
    "https",
    "jar",
    "javascript",
    "mailto",
    "news",
    "nntp",
    "search-ms",
    "sftp",
    "shell",
    "smb",
    "sms",
    "ssh",
    "tel",
    "vbscript",
    "view-source",
    "webdav",
    "ws",
    "wss",
];

/// Refuses a link that starts with a scheme (RFC 3986 syntax, two characters or more, so that a
/// drive letter is never one). Names that only look like it are accepted where the platform allows
/// a colon in a file name.
pub(crate) fn check(path: &str) -> Result<(), Refused> {
    let Some(end) = path.bytes().position(|b| !(b.is_ascii_alphanumeric() || matches!(b, b'+' | b'-' | b'.'))) else {
        return Ok(());
    };
    let Some((scheme, rest)) = path.split_at_checked(end) else { return Ok(()) };
    if !rest.starts_with(':') {
        return Ok(());
    }
    if is_device_name(scheme) {
        return Err(Refused::Device);
    }
    if scheme.len() < 2 || !scheme.starts_with(|c: char| c.is_ascii_alphabetic()) {
        return Ok(());
    }
    if cfg!(windows) || rest.split(is_separator).next().is_some_and(|first| first.ends_with(':')) || is_known(scheme) {
        return Err(Refused::Url);
    }
    Ok(())
}

fn is_known(scheme: &str) -> bool {
    std::iter::once(scheme).chain(scheme.split('+')).any(|part| {
        part.get(..3).is_some_and(|start| start.eq_ignore_ascii_case("ms-")) || URL_SCHEMES.iter().any(|known| part.eq_ignore_ascii_case(known))
    })
}
