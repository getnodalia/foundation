// ECMA-376 Part 1 §18.8.30 and MS-XLS §2.4.126. The gap between
// the two blocks contains localized formats with no universal spelling.
const COMMON: [&str; 23] = [
    "General",
    "0",
    "0.00",
    "#,##0",
    "#,##0.00",
    r###""$"#,##0_);\("$"#,##0\)"###,
    r###""$"#,##0_);[Red]\("$"#,##0\)"###,
    r###""$"#,##0.00_);\("$"#,##0.00\)"###,
    r###""$"#,##0.00_);[Red]\("$"#,##0.00\)"###,
    "0%",
    "0.00%",
    "0.00E+00",
    "# ?/?",
    "# ??/??",
    "m/d/yyyy",
    "d-mmm-yy",
    "d-mmm",
    "mmm-yy",
    "h:mm AM/PM",
    "h:mm:ss AM/PM",
    "h:mm",
    "h:mm:ss",
    "m/d/yyyy h:mm",
];
const EXTRA_START: u32 = 37;
const EXTRA: [&str; 13] = [
    "#,##0 ;(#,##0)",
    "#,##0 ;[Red](#,##0)",
    "#,##0.00;(#,##0.00)",
    "#,##0.00;[Red](#,##0.00)",
    r#"_(* #,##0_);_(* \(#,##0\);_(* "-"_);_(@_)"#,
    r#"_("$"* #,##0_);_("$"* \(#,##0\);_("$"* "-"_);_(@_)"#,
    r#"_(* #,##0.00_);_(* \(#,##0.00\);_(* "-"??_);_(@_)"#,
    r#"_("$"* #,##0.00_);_("$"* \(#,##0.00\);_("$"* "-"??_);_(@_)"#,
    "mm:ss",
    "[h]:mm:ss",
    "mmss.0",
    "##0.0E+0",
    "@",
];

/// Resolve an invariant number format, leaving local or custom IDs to the caller.
pub fn builtin_format(id: u32) -> Option<&'static str> {
    let (block, offset): (&[&str], u32) = if id < EXTRA_START {
        (&COMMON, id)
    } else {
        (&EXTRA, id - EXTRA_START)
    };
    block.get(offset as usize).copied()
}

/// Find an exact code. Currency patterns are deliberately
/// import-only so a writer retains their explicit currency and padding.
pub fn builtin_format_id(code: &str) -> Option<u32> {
    (0..=4)
        .chain(9..=22)
        .chain(37..=41)
        .chain([43])
        .chain(45..=49)
        .find(|&id| builtin_format(id) == Some(code))
}

/// Indexed RGB colours in workbook order (ECMA-376 §18.8.27, MS-XLS §2.4.188).
/// The duplicated first eight entries preserve the file's numeric indices.
pub const DEFAULT_PALETTE: [u32; 64] = [
    0x000000, 0xffffff, 0xff0000, 0x00ff00, 0x0000ff, 0xffff00, 0xff00ff, 0x00ffff, 0x000000,
    0xffffff, 0xff0000, 0x00ff00, 0x0000ff, 0xffff00, 0xff00ff, 0x00ffff, 0x800000, 0x008000,
    0x000080, 0x808000, 0x800080, 0x008080, 0xc0c0c0, 0x808080, 0x9999ff, 0x993366, 0xffffcc,
    0xccffff, 0x660066, 0xff8080, 0x0066cc, 0xccccff, 0x000080, 0xff00ff, 0xffff00, 0x00ffff,
    0x800080, 0x800000, 0x008080, 0x0000ff, 0x00ccff, 0xccffff, 0xccffcc, 0xffff99, 0x99ccff,
    0xff99cc, 0xcc99ff, 0xffcc99, 0x3366ff, 0x33cccc, 0x99cc00, 0xffcc00, 0xff9900, 0xff6600,
    0x666699, 0x969696, 0x003366, 0x339966, 0x003300, 0x333300, 0x993300, 0x993366, 0x333399,
    0x333333,
];
