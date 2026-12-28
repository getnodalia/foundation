//! SpreadsheetML attribute names and BIFF8 style codes share a single mapping.
//! Unknown XML tokens stay distinguishable from explicit defaults, as required by differential formats.

use crate::{BorderStyle, HAlign, Pattern, Script, Underline, VAlign};

macro_rules! style {
    ($ty:ident, $($id:literal => $variant:ident = $text:literal),+ $(,)?) => {
        impl $ty {
            /// Read a legacy Excel field without truncating unrecognized codes.
            pub fn from_biff(code: u32) -> Self {
                match code { $($id => Self::$variant,)+ _ => Self::default() }
            }
            /// Parse the case-sensitive SpreadsheetML attribute.
            pub fn from_xml(value: &str) -> Option<Self> {
                match value { $($text => Some(Self::$variant),)+ _ => None }
            }
            /// Write an explicit SpreadsheetML setting.
            pub fn xml_name(self) -> &'static str {
                match self { $(Self::$variant => $text,)+ }
            }
        }
    };
}

style!(Underline,
    0 => None = "none", 1 => Single = "single", 2 => Double = "double",
    33 => SingleAccounting = "singleAccounting", 34 => DoubleAccounting = "doubleAccounting",
);
style!(Script, 0 => Baseline = "baseline", 1 => Superscript = "superscript", 2 => Subscript = "subscript");
style!(HAlign,
    0 => General = "general", 1 => Left = "left", 2 => Center = "center", 3 => Right = "right",
    4 => Fill = "fill", 5 => Justify = "justify", 6 => CenterAcross = "centerContinuous", 7 => Distributed = "distributed",
);
style!(VAlign, 0 => Top = "top", 1 => Center = "center", 2 => Bottom = "bottom", 3 => Justify = "justify", 4 => Distributed = "distributed");
style!(BorderStyle,
    0 => None = "none", 1 => Thin = "thin", 2 => Medium = "medium",
    3 => Dashed = "dashed", 4 => Dotted = "dotted", 5 => Thick = "thick", 6 => Double = "double",
    7 => Hair = "hair", 8 => MediumDashed = "mediumDashed", 9 => DashDot = "dashDot",
    10 => MediumDashDot = "mediumDashDot", 11 => DashDotDot = "dashDotDot",
    12 => MediumDashDotDot = "mediumDashDotDot", 13 => SlantDashDot = "slantDashDot",
);
style!(Pattern,
    0 => None = "none", 1 => Solid = "solid", 2 => Gray50 = "mediumGray", 3 => Gray75 = "darkGray", 4 => Gray25 = "lightGray",
    5 => DarkHorizontal = "darkHorizontal", 6 => DarkVertical = "darkVertical", 7 => DarkDown = "darkDown", 8 => DarkUp = "darkUp",
    9 => DarkGrid = "darkGrid", 10 => DarkTrellis = "darkTrellis", 11 => LightHorizontal = "lightHorizontal", 12 => LightVertical = "lightVertical",
    13 => LightDown = "lightDown", 14 => LightUp = "lightUp", 15 => LightGrid = "lightGrid", 16 => LightTrellis = "lightTrellis",
    17 => Gray125 = "gray125", 18 => Gray0625 = "gray0625",
);

/// Six RGB digits imply full opacity. Eight digits include the alpha channel.
pub fn argb(input: &str) -> Option<u32> {
    let digits = input.trim().trim_start_matches('#');
    let alpha = match digits.len() {
        6 => 0xff00_0000,
        8 => 0,
        _ => return None,
    };
    if !digits.bytes().all(|b| b.is_ascii_hexdigit()) {
        return None;
    }
    u32::from_str_radix(digits, 16).ok().map(|value| value | alpha)
}

/// Decode the orientation byte of an Excel cell. Stacked text retains its sentinel.
pub fn rotation(code: u8) -> i16 {
    match code {
        91..=180 => 90 - i16::from(code),
        181..=254 => 0,
        other => i16::from(other),
    }
}
