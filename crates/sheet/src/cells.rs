use std::{fmt, sync::Arc};

// Keep the public enumeration, its spellings and the reverse mapping together.
macro_rules! errors {
    ($($kind:ident => $text:literal),+ $(,)?) => {
        /// Error carried in a cell, including asynchronous calculation states.
        #[derive(Debug, Clone, Copy, Hash, Eq, PartialEq)]
        #[non_exhaustive]
        pub enum CellError {
            $(#[doc = concat!("Spreadsheet error `", $text, "`.")] $kind,)+
        }
        impl CellError {
            /// Supported errors in stable interchange order.
            pub const ALL: [Self; 14] = [$(Self::$kind,)+];

            /// Literal used by the spreadsheet file.
            pub const fn as_str(&self) -> &'static str {
                match self { $(Self::$kind => $text,)+ }
            }

            /// Match a complete error literal irrespective of letter case.
            pub fn parse(s: &str) -> Option<Self> {
                $(if s.eq_ignore_ascii_case($text) { return Some(Self::$kind); })+
                None
            }
        }
    };
}

errors! {
    Null => "#NULL!", Div0 => "#DIV/0!", Value => "#VALUE!", Ref => "#REF!",
    Name => "#NAME?", Num => "#NUM!", NA => "#N/A", GettingData => "#GETTING_DATA",
    Spill => "#SPILL!", Calc => "#CALC!", Blocked => "#BLOCKED!", Python => "#PYTHON!",
    Busy => "#BUSY!", Timeout => "#TIMEOUT!",
}

impl fmt::Display for CellError {
    fn fmt(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
        out.write_str(self.as_str())
    }
}

/// Cell payload independent of its presentation and formula.
#[derive(Debug, Clone, Default, PartialEq)]
pub enum Value {
    /// No payload.
    #[default]
    Empty,
    /// Numeric payload. Use [Value::number] when importing floating point data.
    Number(f64),
    /// Shared string, possibly zero length.
    Text(Arc<str>),
    /// Logical value.
    Bool(bool),
    /// Calculation failure or pending result.
    Error(CellError),
}

impl Value {
    /// Convert non-finite numbers to a numeric error and canonicalize signed zero.
    pub fn number(v: f64) -> Self {
        match v {
            0.0 => Self::Number(0.0),
            x if x.is_finite() => Self::Number(x),
            _ => Self::Error(CellError::Num),
        }
    }

    /// Retain a shared string or convert owned or borrowed text.
    pub fn text(s: impl Into<Arc<str>>) -> Self {
        Self::Text(s.into())
    }

    /// A zero-length string is still a value.
    pub fn is_empty(&self) -> bool {
        matches!(self, Self::Empty)
    }
}

macro_rules! choices {
    ($name:ident, $description:literal, $default:ident, $($item:ident),+ $(,)?) => {
        #[doc = $description]
        #[derive(Debug, Clone, Copy, Hash, Eq, PartialEq)]
        pub enum $name {
            $(#[doc = concat!(stringify!($name), " setting: ", stringify!($item), ".")] $item,)+
        }
        impl Default for $name {
            fn default() -> Self { Self::$default }
        }
    };
}

choices!(
    Visibility,
    "Sheet tab visibility.",
    Visible,
    Visible,
    Hidden,
    VeryHidden
);
choices!(
    Underline,
    "Underline stroke and accounting mode.",
    None,
    None,
    Single,
    Double,
    SingleAccounting,
    DoubleAccounting
);
choices!(
    Script,
    "Baseline position of a text run.",
    Baseline,
    Baseline,
    Superscript,
    Subscript
);
choices!(
    HAlign,
    "Horizontal placement within the cell.",
    General,
    General,
    Left,
    Center,
    Right,
    Fill,
    Justify,
    CenterAcross,
    Distributed
);
choices!(
    VAlign,
    "Vertical placement within the cell.",
    Bottom,
    Top,
    Center,
    Bottom,
    Justify,
    Distributed
);
choices!(
    BorderStyle,
    "Stroke used for a single cell edge.",
    None,
    None,
    Thin,
    Medium,
    Dashed,
    Dotted,
    Thick,
    Double,
    Hair,
    MediumDashed,
    DashDot,
    MediumDashDot,
    DashDotDot,
    MediumDashDotDot,
    SlantDashDot
);
choices!(
    Pattern,
    "Fill pattern in workbook index order.",
    None,
    None,
    Solid,
    Gray50,
    Gray75,
    Gray25,
    DarkHorizontal,
    DarkVertical,
    DarkDown,
    DarkUp,
    DarkGrid,
    DarkTrellis,
    LightHorizontal,
    LightVertical,
    LightDown,
    LightUp,
    LightGrid,
    LightTrellis,
    Gray125,
    Gray0625
);
