//! Public import contract, including the sample used with Ánima.
use nodalia_palette::{MAX_BYTES, MAX_COLORS, parse_gpl};

#[test]
fn three_swatches_from_the_editor_sample() -> Result<(), String> {
    let result = parse_gpl(include_str!("data/brisa.gpl"))?;
    assert_eq!(result.name, " Brisa de Ánima");
    let rows: Vec<_> = result.colors.iter().map(|c| (c.name.as_str(), c.rgb)).collect();
    assert_eq!(rows, [("Azul noche", [3, 29, 53]), ("Miel", [255, 201, 107]), ("Turquesa", [19, 183, 170])]);
    Ok(())
}

#[test]
fn keep_duplicate_colours_and_literal_labels() -> Result<(), String> {
    let input = "\u{feff}\u{feff} GIMP Palette \r\nName: old\r\n1 2 3\r\n1 2 3 Untitled\r\nName:  Río \r\n1 2 3 # azul\r\n";
    let p = parse_gpl(input)?;
    assert_eq!(p.name, "  Río");
    assert_eq!(p.colors.len(), 3);
    assert_eq!(p.colors[0].name, "");
    assert_eq!(p.colors[1].name, "Untitled");
    assert_eq!(p.colors[2].name, "# azul");
    Ok(())
}

#[test]
fn whitespace_has_the_same_meaning_in_both_paths() -> Result<(), String> {
    for space in [" ", "\t", "\u{b}", "\u{c}", "\u{a0}", "\u{2003}", "\u{3000}"] {
        let line = ["+00255", "00", "1", "Blue", "sky"].join(&space.repeat(2));
        let p = parse_gpl(&format!("GIMP Palette\n{line}\n"))?;
        assert_eq!(p.colors[0].rgb, [255, 0, 1]);
        assert_eq!(p.colors[0].name, "Blue sky");
    }
    Ok(())
}

#[test]
fn invalid_channels_do_not_consume_a_slot() -> Result<(), String> {
    let text = "GIMP Palette\nChannels: RGB\n+ 1 1\n-0 0 0\n0 -1 0\n0 0 256\n０ 1 2\n0 1.0 0\n0 0\n1 2 3 ok";
    let result = parse_gpl(text)?;
    assert_eq!(result.colors.len(), 1);
    assert_eq!(result.colors[0].name, "ok");
    Ok(())
}

#[test]
fn bound_colours_and_check_bytes_even_after_the_last_one() -> Result<(), String> {
    let mut text = format!("GIMP Palette\nName:A\n{}Name:B\n4 5 6\n#é", "1 2 3\n".repeat(1024));
    assert_eq!(MAX_BYTES, 1_048_576);
    assert_eq!(MAX_COLORS, 1024);
    text.push_str(&" ".repeat(MAX_BYTES - text.len()));
    let p = parse_gpl(&text)?;
    assert_eq!(p.colors.len(), MAX_COLORS);
    assert_eq!(p.name, "A");
    text.push(' ');
    assert_eq!(parse_gpl(&text), Err("the palette file is too large".into()));
    Ok(())
}

#[test]
fn exact_format_errors() {
    for input in ["", "gimp palette", " \u{feff}GIMP Palette\n1 2 3"] {
        assert_eq!(parse_gpl(input), Err("this isn't a GIMP palette (its first line must be \"GIMP Palette\")".into()));
    }
    assert_eq!(parse_gpl("GIMP Palette\n# empty"), Err("the palette has no colours in it".into()));
}
