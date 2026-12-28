//! OpenFormula translation, local references and copy bounds.

use nodalia_sheet::formula::ods_to_a1;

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
