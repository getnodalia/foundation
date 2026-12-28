//! ODS family defaults, parent chains and explicit resets.
use nodalia_sheet::{VAlign, ods_style::*};

#[test]
fn explicit_resets_win_over_parent_and_family() -> Result<(), StyleLimit> {
    let mut book = Catalog::default();
    book.defaults.italic = Some(true);
    book.defaults.bold = Some(true);
    let mut base = Definition::default();
    base.properties.apply("style:table-cell-properties", "fo:background-color", "#cCdDee");
    base.properties.apply("style:table-cell-properties", "fo:wrap-option", "wrap");
    base.properties.apply("style:paragraph-properties", "fo:text-align", "end");
    book.insert("default".into(), false, base)?;
    let mut cell = Definition { parent: Some("default".into()), ..Definition::default() };
    cell.properties.apply("style:text-properties", "fo:font-weight", "normal");
    cell.properties.apply("style:table-cell-properties", "fo:background-color", "transparent");
    cell.properties.apply("style:table-cell-properties", "fo:wrap-option", "no-wrap");
    book.insert("ce1".into(), true, cell)?;
    let p = book.resolve(Some("ce1"));
    assert_eq!(p.background, Some(Background::Transparent));
    assert_eq!(p.bold, Some(false));
    assert_eq!(p.italic, Some(true));
    assert_eq!(p.horizontal, Some(Align::End));
    assert_eq!(p.wrap, Some(false));
    assert_eq!(book.resolve(Some("default")).background, Some(Background::Rgb(0xccddee)));
    assert_eq!(book.resolve(Some("missing")), book.defaults);
    Ok(())
}

#[test]
fn scopes_cycles_and_limits() -> Result<(), StyleLimit> {
    let mut book = Catalog::default();
    for (name, parent) in [("A", "B"), ("B", "A")] {
        let mut d = Definition { parent: Some(parent.into()), ..Definition::default() };
        d.properties.bold = Some(name == "B");
        book.insert(name.into(), false, d)?;
    }
    assert_eq!(book.resolve(Some("A")).bold, Some(false));
    assert_eq!(book.resolve(Some("B")).bold, Some(true));
    let mut local = Definition { parent: Some("B".into()), ..Definition::default() };
    local.properties.apply("style:table-cell-properties", "style:vertical-align", "middle");
    book.insert("A".into(), true, local)?;
    book.insert("A".into(), true, Definition::default())?;
    let p = book.resolve(Some("A"));
    assert_eq!(p.bold, Some(true));
    assert_eq!(p.vertical, Some(VAlign::Center));
    assert_eq!(book.insert("x".repeat(513), true, Definition::default()), Err(StyleLimit));
    Ok(())
}

#[test]
fn ignore_unknown_and_misplaced_properties() {
    let mut p = Properties::default();
    p.apply("style:paragraph-properties", "fo:color", "#123456");
    p.apply("style:text-properties", "fo:color", "#+12345");
    p.apply("style:text-properties", "fo:font-weight", "unknown");
    p.apply("style:table-cell-properties", "fo:background-color", "#11223344");
    assert_eq!(p, Properties::default());
    p.apply("style:text-properties", "fo:color", "#aBcD10");
    p.apply("style:text-properties", "fo:font-weight", "700");
    p.apply("style:text-properties", "fo:font-style", "oblique");
    assert_eq!(p.color, Some(0xabcd10));
    assert_eq!((p.bold, p.italic), (Some(true), Some(true)));
}
