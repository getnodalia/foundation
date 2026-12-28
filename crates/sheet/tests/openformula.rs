//! OpenFormula translation, local references and copy bounds.

use nodalia_sheet::formula::{OdsFormula, ods_to_a1};

#[test]
fn arithmetic_arguments_and_strings() {
    for (raw, expected) in [
        ("of:=sum( [.A1:.B2] ; average(3;4) ; -.5E+3 )/ 2", "SUM(A1:B2,AVERAGE(3,4),-.5E+3)/2"),
        ("oooc:=(+2.25-1)*[.a12]%", "(+2.25-1)*A12%"),
        ("=MAX(1;MIN([.A2];COUNT([.A3:.A5])))", "MAX(1,MIN(A2,COUNT(A3:A5)))"),
        (r#"of:="é; ""[.B1]""" & [.A1]"#, r#""é; ""[.B1]"""&A1"#),
        ("of:=[.A1]+[.B3]*-4.1e-2", "A1+B3*-4.1e-2"),
    ] {
        assert_eq!(ods_to_a1(raw, 0, 0).as_deref(), Some(expected), "{raw}");
    }
}

#[test]
fn each_endpoint_has_independent_copy_rules() {
    let raw = "of:=SUM([.$A1:.B$2];[.$C$3];[.D4])";
    assert_eq!(ods_to_a1(raw, 4, 25).as_deref(), Some("SUM($A5:AA$2,$C$3,AC8)"));
    assert_eq!(ods_to_a1("of:=[.$XFD$1048576]", u32::MAX, u32::MAX).as_deref(), Some("$XFD$1048576"));
    assert!(ods_to_a1("of:=[.XFD1]", 0, 1).is_none());
    assert!(ods_to_a1("of:=[.A1048576]", 1, 0).is_none());
    assert!(ods_to_a1("of:=[.B2]", u32::MAX, 0).is_none());
    assert!(ods_to_a1("of:=[.B2]", 0, u32::MAX).is_none());
}

#[test]
fn no_partial_translation_or_external_names() {
    for raw in [
        "of:=",
        "of:=3+",
        "of:=1+2 garbage",
        "other:=1",
        "of:=[.A1]+[Data.A3]",
        "of:=[.A1:.B4]",
        "of:=SUM([.A1:.B2]+4)",
        "of:=SUM(4*[.A1:.B2])",
        "of:=SUM(-[.A1:.A2])",
        "of:=SUM()",
        "of:=SUM(1;;2)",
        "of:=SUM(2;)",
        "of:=1;2",
        "of:=SUM(1,2)",
        "of:=1 2",
        "of:=1e-",
        "of:=1.2.3",
        "of:=1e9999",
        "of:=[.A0]",
        "of:=[.XFE1]",
        "of:=[.A2",
        "of:=2^3",
        "of:=(4+2",
        "of:=()",
        "of:=2(3)",
        "of:=1%%",
        "of:=1&\"unclosed",
        "of:=WEBSERVICE(\"https://example.invalid\")",
        "of:=[file:///x#Sheet1.A1]",
        "of:=Δ(3)",
    ] {
        assert!(ods_to_a1(raw, 0, 0).is_none(), "{raw}");
    }
}

#[test]
fn bounds_apply_to_both_input_and_output() {
    let nested = format!("of:={}1{}", "(".repeat(33), ")".repeat(33));
    assert!(ods_to_a1(&nested, 0, 0).is_none());
    assert!(ods_to_a1(&format!("of:={}1", " ".repeat(8192)), 0, 0).is_none());
    let expanding = format!("of:={}0", "[.A1]+".repeat(1000));
    assert!(ods_to_a1(&expanding, 0, 0).is_some());
    assert!(ods_to_a1(&expanding, 1048575, 16383).is_none());
    let too_many = format!("of:=SUM({}1)", "1;".repeat(255));
    assert!(ods_to_a1(&too_many, 0, 0).is_none());
}

#[test]
fn conditions_are_scalar_and_complete() {
    for (input, a1) in [
        ("of:=if(and([.A1]>0;[.A1]<=10);sum([.B1:.D1]);0)", "IF(AND(A1>0,A1<=10),SUM(B1:D1),0)"),
        (r#"=IF(OR([.A1]<>"";NOT([.B1]=3));"sí";"no")"#, r#"IF(OR(A1<>"",NOT(B1=3)),"sí","no")"#),
        ("=IF(1+2*3>=7;IF(2<3;1;2);3)", "IF(1+2*3>=7,IF(2<3,1,2),3)"),
    ] {
        assert_eq!(ods_to_a1(input, 0, 0).as_deref(), Some(a1));
        assert_eq!(OdsFormula::parse(input).and_then(|f| f.to_a1(0, 0)).as_deref(), Some(a1));
    }
    for raw in [
        "=IF(1;2)",
        "=IF(1;2;3;4)",
        "=IF(1;;2)",
        "=IF(1;2;[.A1:.B1])",
        "=IF([.A1:.B2];1;0)",
        "=NOT(1;2)",
        "=AND()",
        "=OR([.A1:.B2])",
        "=1=2=3",
        "=1<2>3",
        "=1==2",
        "=1=>2",
        "=3!=",
        "=2<",
        "=IF(1;2;[Other.A1])",
        "=IF(1;2;INDIRECT(\"A1\"))",
        "=IF(1;2;WEBSERVICE(\"https://example.invalid\"))",
    ] {
        assert!(ods_to_a1(raw, 0, 0).is_none(), "{raw}");
        assert!(OdsFormula::parse(raw).is_none(), "{raw}");
    }
}

#[test]
fn repeated_formulas_track_only_axes_that_move() -> Result<(), &'static str> {
    for (src, rows, columns, fixed) in [
        ("=3+4", 999, 99, true),
        ("=[.$A$1]", 2, 2, true),
        ("=[.A$1]", 2, 1, true),
        ("=[.A$1]", 1, 2, false),
        ("=[.$A1]", 1, 2, true),
        ("=[.$A1]", 2, 1, false),
        ("=MIN([.$A$1:.$C2])", 2, 1, false),
        (r#"="[.A1]"&[.$B$2]"#, 7, 7, true),
    ] {
        let f = OdsFormula::parse(src).ok_or("parse")?;
        assert_eq!(f.is_invariant(rows, columns), fixed, "{src}");
    }
    let raw = r#"=IF([.$A1]>=1;"é;""[.B1]"""&[.B$1];MAX([.C3:.D$4]))"#;
    let f = OdsFormula::parse(raw).ok_or("parse")?;
    for r in [0, 1, 99, 1048574, u32::MAX] {
        for c in [0, 25, 26, 16381, u32::MAX] {
            assert_eq!(f.to_a1(r, c), ods_to_a1(raw, r, c));
        }
    }
    assert!(f.to_a1(0, u32::MAX).is_none());
    assert!(f.to_a1(0, 0).is_some());
    let expanding = OdsFormula::parse(&format!("={}0", "[.A1]+".repeat(1000))).ok_or("parse")?;
    assert!(expanding.to_a1(1048575, 16383).is_none());
    Ok(())
}

#[test]
fn mixed_ranges_charge_the_exact_area_even_after_crossing() -> Result<(), &'static str> {
    for mask in 0u32..16 {
        let fixed = |bit| mask & (1u32 << bit) != 0u32;
        let mark = |bit| if fixed(bit) { "$" } else { "" };
        let raw = format!(r#"=SUM([.{}C{}2:.{}A{}5];[.A1];"[.A1:.B8]")"#, mark(0), mark(1), mark(2), mark(3));
        let f = OdsFormula::parse(&raw).ok_or("parse")?;
        for rows in 0..=7 {
            for cols in 0..=7 {
                let mut expected = 0u64;
                for y in 0..rows {
                    for x in 0..cols {
                        let shift = |v: u32, offset: u32, bit| v + if fixed(bit) { 0 } else { offset };
                        let width = shift(2, x, 0).abs_diff(shift(0, x, 2)) + 1;
                        let height = shift(1, y, 1).abs_diff(shift(4, y, 3)) + 1;
                        expected += u64::from(width * height + 1);
                    }
                }
                assert_eq!(f.reference_cost(rows, cols), expected, "{raw} {rows}x{cols}");
            }
        }
    }
    assert_eq!(OdsFormula::parse("=SUM([.$A$1:.XFD1048576])").ok_or("range")?.reference_cost(u32::MAX, u32::MAX), u64::MAX);
    Ok(())
}
