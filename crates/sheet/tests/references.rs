//! Synthetic grid and formula reference checks.
use nodalia_sheet::formula::{Anchor, RefKind, Shift, ods_to_a1};
use nodalia_sheet::{CellRef, MAX_COLS, MAX_ROWS};

#[test]
fn all_columns_keep_both_markers_and_the_utf8_suffix() -> Result<(), &'static str> {
    let mut buffer = String::with_capacity(32);
    for col in 0..MAX_COLS {
        for (row_abs, col_abs) in [(true, true), (true, false), (false, true), (false, false)] {
            let a = Anchor { row: MAX_ROWS - 1, col, row_abs, col_abs };
            buffer.clear();
            a.push_a1(&mut buffer);
            assert_eq!(CellRef::parse(&buffer), Some(CellRef::new(a.row, a.col)));
            buffer.push_str("×π");
            let (read, tail) = Anchor::parse_prefix(&buffer).ok_or("lost endpoint")?;
            assert_eq!((read, tail), (a, "×π"));
            assert!(Anchor::parse(&buffer).is_none());
        }
    }
    for bad in ["$$A1", "A$$1", "A0", "XFE1", "$XFD$1048577", "AA00000001", "Α1", "A１"] {
        assert!(Anchor::parse_prefix(bad).is_none(), "{bad}");
    }
    Ok(())
}

#[test]
fn copies_moves_and_repeated_ods_cells_agree_on_fixed_axes() -> Result<(), &'static str> {
    let a = Anchor::parse("$b3").ok_or("column")?;
    let b = Anchor::parse("A$1").ok_or("row")?;
    let reference = RefKind::Range(a, b);
    let mut out = String::from("SUM(");
    reference.shifted(1, 2, Shift::Copy).ok_or("fill")?.push_a1(&mut out, ":");
    out.push(')');
    assert_eq!(out, "SUM($B4:C$1)");
    assert_eq!(ods_to_a1("of:=SUM([.$B3:.A$1])", 1, 2), Some(out));
    let mut moved = String::new();
    reference.shifted(1, 2, Shift::Move).ok_or("move")?.push_a1(&mut moved, ":");
    assert_eq!(moved, "$D4:C$2");
    assert!(reference.shifted(0, -1, Shift::Copy).is_none());
    Ok(())
}

#[test]
fn extreme_deltas_never_overflow_or_turn_a_fill_into_a_name() -> Result<(), &'static str> {
    let cell = Anchor::parse("B2").ok_or("input")?;
    assert_eq!(cell.shifted(i64::MAX, i64::MIN, Shift::Copy), None);
    assert_eq!(cell.shifted(i64::MIN, i64::MAX, Shift::Move), None);
    assert_eq!(cell.shifted(i64::MAX, i64::MIN, Shift::DefinedName), Anchor::parse("B1"));
    assert_eq!(cell.shifted(-2, -2, Shift::DefinedName), Anchor::parse("XFD1048576"));
    let fixed = Anchor::parse("$A$1").ok_or("fixed")?;
    assert_eq!(fixed.shifted(i64::MIN, i64::MAX, Shift::Copy), Some(fixed));
    let rows = RefKind::Rows(1, false, 4, true);
    assert!(rows.shifted(i64::MAX, 0, Shift::Copy).is_none());
    assert_eq!(rows.shifted(-2, 0, Shift::DefinedName), Some(RefKind::Rows(MAX_ROWS - 1, false, 4, true)));
    let last = RefKind::Cols(0, true, MAX_COLS - 1, false);
    assert_eq!(last.shifted(0, 1, Shift::DefinedName), Some(RefKind::Cols(0, true, 0, false)));
    Ok(())
}

#[test]
fn r1c1_keeps_endpoint_order_and_trim_operators() -> Result<(), &'static str> {
    let origin = CellRef::new(1, 1);
    let a = Anchor::parse("$B3").ok_or("first")?;
    let b = Anchor::parse("A$1").ok_or("last")?;
    let mut out = String::from("Sheet!");
    RefKind::Range(a, b).push_r1c1(&mut out, ".:.", origin);
    assert_eq!(out, "Sheet!R[1]C2.:.R1C[-1]");
    let cols = RefKind::Cols(1, false, 1, false);
    out.clear();
    cols.push_r1c1(&mut out, ":", origin);
    cols.push_r1c1(&mut out, ":.", origin);
    assert_eq!(out, "CC:.C");
    out.clear();
    RefKind::Rows(1, true, 1, false).push_r1c1(&mut out, ":", origin);
    assert_eq!(out, "R2:R");
    Ok(())
}
