// SPDX-License-Identifier: MIT OR Apache-2.0
//! The index of large coverage sets, and when a served copy is rewritten.

use nodalia_fonts_build::coverage;

#[test]
fn indexed_sets_agree_with_a_linear_search() {
    let mut seed = 1u32;
    let mut random = |below: u32| {
        seed = seed.wrapping_mul(1_103_515_245).wrapping_add(12_345);
        (seed >> 8) % below
    };
    for count in [0, 1, 31, 32, 33, 64, 65, 1000] {
        let mut ranges = Vec::new();
        let mut at = random(3);
        for _ in 0..count {
            let last = at + random(5);
            ranges.push((at, last));
            at = last + 2 + random(200);
        }
        let encoded = coverage::encode(&ranges);
        for code in 0..at + 300 {
            let Some(c) = char::from_u32(code) else { continue };
            let expected = ranges.iter().any(|&(first, last)| (first..=last).contains(&code));
            assert_eq!(coverage::contains(&encoded, c), expected, "{count} ranges, {code:#x}");
        }
        for cut in 0..encoded.len().min(400) {
            let _ = coverage::contains(&encoded[..cut], '\u{10ffff}');
        }
    }
}

#[cfg(unix)]
#[test]
fn a_change_of_the_same_size_is_not_missed() {
    use std::fs;
    use std::path::Path;

    use nodalia_fonts_build::Embed;

    let dir = Path::new(env!("CARGO_TARGET_TMPDIR")).join("same-size");
    let _ = fs::remove_dir_all(&dir);
    let web = dir.join("web");
    fs::create_dir_all(dir.join("fonts")).expect("mkdir");
    let font = dir.join("fonts/a.ttf");
    fs::write(&font, b"first").expect("font");
    fs::write(dir.join("fonts/OFL.txt"), b"licence").expect("licence");
    let row = "F | Regular | fonts/a.ttf | Latn | OFL-1.1 | fonts/OFL.txt | x | s\n";
    fs::write(dir.join("fonts/manifest.txt"), row).expect("manifest");
    let serve = || Embed::new().dir(&dir).serve(&web, "f/").required(true).write(dir.join("t.rs")).expect("serve");
    let copy = web.join("a.ttf");
    let modified = |path: &Path| fs::metadata(path).and_then(|m| m.modified()).expect("time");
    serve();
    assert_eq!(modified(&copy), modified(&font));

    std::thread::sleep(std::time::Duration::from_millis(30));
    fs::write(&copy, b"wrong").expect("damage");
    serve();
    assert_eq!(fs::read(&copy).expect("copy"), b"first");

    // A new version of the font that keeps the old size and modification time.
    let time = modified(&font);
    std::thread::sleep(std::time::Duration::from_millis(30));
    fs::write(&font, b"other").expect("new version");
    fs::File::options().write(true).open(&font).and_then(|file| file.set_modified(time)).expect("keep time");
    serve();
    assert_eq!(fs::read(&copy).expect("copy"), b"other");
}
