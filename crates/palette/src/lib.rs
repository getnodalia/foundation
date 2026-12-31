//! Import GIMP palette text without assigning editor-specific default names.

/// Maximum UTF-8 input length, including any comments and byte order mark.
pub const MAX_BYTES: usize = 1 << 20;
/// Maximum number of usable swatches returned in one import.
pub const MAX_COLORS: usize = 1024;

/// A single named or unnamed RGB swatch.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Color {
    /// Label with words separated by single spaces.
    pub name: String,
    /// Red, green and blue components in file order.
    pub rgb: [u8; 3],
}

/// Palette metadata and colours in source order.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Palette {
    /// The text after the last applicable Name header.
    pub name: String,
    /// Valid entries, including intentional duplicates.
    pub colors: Vec<Color>,
}

fn swatch<'a>(mut words: impl Iterator<Item = &'a str>) -> Option<Color> {
    let mut rgb = [0; 3];
    for component in &mut rgb {
        *component = words.next()?.parse().ok()?;
    }
    // Reserve room for common multi-word names without allocating for
    // unnamed swatches or retaining all the whitespace of a padded row.
    let mut name = String::new();
    if let Some(first) = words.next() {
        name.reserve(first.len().max(16));
        name.push_str(first);
        for word in words {
            name.push(' ');
            name.push_str(word);
        }
    }
    Some(Color { name, rgb })
}

/// Read a UTF-8 GPL palette. Malformed colour rows are ignored. The first
/// usable 1,024 entries are retained, even if the input has additional rows.
/// Oversize input, a bad signature and an empty result are distinct errors.
pub fn parse_gpl(text: &str) -> Result<Palette, String> {
    if text.len() > MAX_BYTES {
        return Err("the palette file is too large".into());
    }
    let mut lines = text.trim_start_matches('\u{feff}').lines().map(str::trim);
    if lines.next() != Some("GIMP Palette") {
        return Err("this isn't a GIMP palette (its first line must be \"GIMP Palette\")".into());
    }
    let mut title = "";
    let mut colors = Vec::new();
    for line in lines {
        if let Some(value) = line.strip_prefix("Name:") {
            title = value;
            continue;
        }
        // Only a digit or a positive sign can start a valid channel.
        if !matches!(line.as_bytes().first(), Some(b'0'..=b'9' | b'+')) {
            continue;
        }
        // Unicode whitespace also includes vertical tab, unlike split_ascii_whitespace.
        let entry =
            if line.is_ascii() && !line.as_bytes().contains(&0x0b) { swatch(line.split_ascii_whitespace()) } else { swatch(line.split_whitespace()) };
        if let Some(entry) = entry {
            colors.push(entry);
            if colors.len() == MAX_COLORS {
                break;
            }
        }
    }
    if colors.is_empty() {
        return Err("the palette has no colours in it".into());
    }
    Ok(Palette { name: title.to_owned(), colors })
}
