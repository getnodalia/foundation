// SPDX-License-Identifier: MIT OR Apache-2.0
//! Lets an app's `build.rs` embed fonts from an optional local checkout of the shared Nodalia
//! font repository, without that repository being a Cargo dependency.
//!
//! [`Embed`] writes a table of [`EmbeddedFace`]s (or of [`ServedFace`]s, for web builds that
//! fetch fonts at run time) that the app compiles with `include!`:
//!
//! ```no_run
//! // build.rs
//! nodalia_fonts_build::Embed::new().scripts(&["Arab"]).write("fonts.rs")?;
//! # Ok::<(), nodalia_fonts_build::Error>(())
//! ```
//!
//! The checkout is named by `NODALIA_FONTS_DIR`; without it the table is empty and the app still
//! builds. The face types and [`coverage`] are also what the app uses at run time.

pub mod coverage;
mod embed;
mod error;
mod files;
mod manifest;
mod serve;
#[cfg(feature = "subset")]
mod subset;

pub use embed::Embed;
pub use error::Error;
pub use manifest::{ManifestEntry, ParseError, parse_manifest};

/// The manifest role of a face meant for the interface.
pub const UI_ROLE: &str = "ui";

/// The script tags of Chinese, Japanese and Korean faces.
pub const CJK_SCRIPTS: &[&str] = &["Hans", "Hant", "Jpan", "Kore", "Hani"];

/// Whether the build script is building for WebAssembly.
#[must_use]
pub fn target_is_wasm() -> bool {
    std::env::var("CARGO_CFG_TARGET_ARCH").is_ok_and(|arch| arch == "wasm32")
}

/// Whether `face_tag` is `tag` or a more specific form of it (`Hant-HK` is `Hant`).
fn tag_matches(face_tag: &str, tag: &str) -> bool {
    face_tag.strip_prefix(tag).is_some_and(|rest| rest.is_empty() || rest.starts_with('-'))
}

fn any_tag_matches<S: AsRef<str>>(tags: &[S], tag: &str) -> bool {
    tags.iter().any(|face_tag| tag_matches(face_tag.as_ref(), tag))
}

fn any_cjk<S: AsRef<str>>(tags: &[S]) -> bool {
    CJK_SCRIPTS.iter().any(|cjk| any_tag_matches(tags, cjk))
}

/// A face compiled into the app.
#[derive(Clone, Copy)]
pub struct EmbeddedFace {
    /// Family name.
    pub family: &'static str,
    /// Style name, such as `Bold`.
    pub style: &'static str,
    /// Script tags the face is for.
    pub scripts: &'static [&'static str],
    /// The face's index inside a collection, 0 otherwise.
    pub index: u32,
    /// The font file.
    pub bytes: &'static [u8],
}

impl std::fmt::Debug for EmbeddedFace {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("EmbeddedFace")
            .field("family", &self.family)
            .field("style", &self.style)
            .field("scripts", &self.scripts)
            .field("index", &self.index)
            .field("bytes", &format_args!("[{} bytes]", self.bytes.len()))
            .finish()
    }
}

impl EmbeddedFace {
    /// `"<family> <style>"`.
    #[must_use]
    pub fn name(&self) -> String {
        format!("{} {}", self.family, self.style)
    }

    /// Whether the face is for `tag`, or for a more specific form of it.
    #[must_use]
    pub fn has_script(&self, tag: &str) -> bool {
        any_tag_matches(self.scripts, tag)
    }

    /// Whether the face is for one of [`CJK_SCRIPTS`].
    #[must_use]
    pub fn is_cjk(&self) -> bool {
        any_cjk(self.scripts)
    }

    /// The CSS weight named by the style, 400 if it names none.
    #[must_use]
    pub fn weight(&self) -> u16 {
        // Order matters: "extralight" contains "light", "semibold" contains "bold".
        const WEIGHTS: [(&str, u16); 14] = [
            ("extralight", 200),
            ("ultralight", 200),
            ("semibold", 600),
            ("demibold", 600),
            ("extrabold", 800),
            ("ultrabold", 800),
            ("thin", 100),
            ("light", 300),
            ("medium", 500),
            ("bold", 700),
            ("black", 900),
            ("heavy", 900),
            ("regular", 400),
            ("book", 400),
        ];
        let style: String = self.style.chars().filter(|c| !matches!(c, ' ' | '-')).flat_map(char::to_lowercase).collect();
        WEIGHTS.iter().find(|(name, _)| style.contains(name)).map_or(400, |&(_, weight)| weight)
    }
}

/// A face the app fetches at run time.
#[derive(Clone, Copy, Debug)]
pub struct ServedFace {
    /// Family name.
    pub family: &'static str,
    /// Style name, such as `Bold`.
    pub style: &'static str,
    /// Script tags the face is for.
    pub scripts: &'static [&'static str],
    /// The face's index inside a collection, 0 otherwise.
    pub index: u32,
    /// Where the font file is served.
    pub url: &'static str,
    /// Size of the font file in bytes.
    pub size: u64,
    /// Subresource Integrity value of the file, or empty.
    pub integrity: &'static str,
    /// The characters the face maps, as [`coverage`] encodes them.
    pub coverage: &'static [u8],
}

impl ServedFace {
    /// `"<family> <style>"`.
    #[must_use]
    pub fn name(&self) -> String {
        format!("{} {}", self.family, self.style)
    }

    /// Whether the face is for `tag`, or for a more specific form of it.
    #[must_use]
    pub fn has_script(&self, tag: &str) -> bool {
        any_tag_matches(self.scripts, tag)
    }

    /// Whether the face is for one of [`CJK_SCRIPTS`].
    #[must_use]
    pub fn is_cjk(&self) -> bool {
        any_cjk(self.scripts)
    }

    /// Whether the face maps `c`.
    #[must_use]
    pub fn covers(&self, c: char) -> bool {
        coverage::contains(self.coverage, c)
    }
}
