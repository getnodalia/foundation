// SPDX-License-Identifier: MIT
//! Exact matching of a single extended grapheme cluster. Segment the input
//! first and send the whole cluster to one COLR-capable shaper.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Face {
    Nodalia,
}

static SEQUENCES: &[(&str, Face)] = include!("sequences.in");

/// Recognize all test forms, including unqualified text-default symbols.
/// Keep the document's original bytes intact. None lets the caller fall back.
#[must_use]
pub fn emoji_face(cluster: &str) -> Option<Face> {
    let i = SEQUENCES
        .binary_search_by(|(seq, _)| seq.cmp(&cluster))
        .ok()?;
    Some(SEQUENCES[i].1)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn exact_match_only() {
        for text in [
            "",
            "9",
            "Nodalia",
            "A\u{301}",
            "🇪",
            "👍🏽👍",
            "❤\u{fe0e}",
            "👩\u{200d}",
        ] {
            assert_eq!(emoji_face(text), None);
        }
        for text in ["👩🏿‍🚀", "❤️", "👍🏽", "🧑🏻‍🤝‍🧑🏿", "👨‍👨‍👧‍👦", "🫫"]
        {
            assert_eq!(emoji_face(text), Some(Face::Nodalia));
        }
        for text in ["🫪", "🇪🇸", "1️⃣", "🏳️‍🌈", "🐦‍🔥", "🐻‍❄️"]
        {
            assert_eq!(emoji_face(text), Some(Face::Nodalia));
        }
    }
    #[test]
    fn every_form_resolves() {
        assert_eq!(SEQUENCES.len(), include!("count.in"));
        assert!(SEQUENCES.windows(2).all(|a| a[0].0 < a[1].0));
        for &(seq, face) in SEQUENCES {
            assert_eq!(emoji_face(seq), Some(face));
        }
    }
}
