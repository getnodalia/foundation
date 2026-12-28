//! SYLK placement, forward formula resolution and damaged record cases.

#![cfg(feature = "sylk")]

use nodalia_csv::sylk::{Error, Value, r1c1_formula_to_a1, read};

#[test]
fn rewrite_ranges_and_skip_names_and_literals() {
    for (input, expected) in [
        ("SUM(R1:R[1])+C[-1]", "SUM($1:3)+A:A"),
        ("R1C1:RC[-1]", "$A$1:A2"),
        ("'R1''C2'!RC+\"R2C4\"", "'R1''C2'!B2+\"R2C4\""),
        ("R1C1!RC+ROUND(RC,0)+R2D2", "R1C1!B2+ROUND(B2,0)+R2D2"),
        ("R[-9223372036854775808]C", "#REF!"),
        ("R[9223372036854775807]C", "#REF!"),
        ("R1048576C16384", "$XFD$1048576"),
        ("R1048577C1", "#REF!"),
        ("SUM(C1:C3)+R4", "SUM($A:$C)+$4:$4"),
    ] {
        assert_eq!(r1c1_formula_to_a1(input, (1, 1)), expected);
    }
}

#[test]
fn forward_shared_formula_and_independent_styles() -> Result<(), Error> {
    let data = b"ID;Ptest\rP;P0.0\rF;W1 2 15\rF;P0;X3;Y2\rC;X3;Y2;K3;S;R1;C3\rC;X3;Y1;K9;ERC[-1]*3\rC;X2;K\"a;;b\"\rE\r";
    let sheet = read(data)?;
    assert_eq!(sheet.cells[&(1, 2)].formula.as_deref(), Some("B2*3"));
    assert_eq!(sheet.cells[&(1, 2)].format.as_deref(), Some("0.0"));
    assert_eq!(sheet.cells[&(0, 1)].value, Value::Text("a;b".into()));
    assert_eq!(sheet.column_widths.len(), 1);
    assert_eq!(sheet.skipped, 0);
    Ok(())
}

#[test]
fn malformed_coordinates_do_not_redirect_later_records() -> Result<(), Error> {
    assert!(read(b"IDont;P").is_err());
    let data = b"ID;Ptest\nC;X0;Y3;K5\nC;X99;Y99999999;K8\nC;X2;Y1;KTRUE\nC;X1;KINF\nE\nC;X5;K7";
    let sheet = read(data)?;
    assert_eq!(sheet.skipped, 2);
    assert_eq!(sheet.cells.len(), 2);
    assert_eq!(sheet.cells[&(0, 1)].value, Value::Bool(true));
    assert_eq!(sheet.cells[&(0, 0)].value, Value::Text("INF".into()));
    Ok(())
}
