// SPDX-License-Identifier: MIT OR Apache-2.0
//! Runs the builder as an app's build script does, so the tests can compile what it writes.

#[path = "support/checkout.rs"]
mod checkout;
#[path = "support/sfnt.rs"]
mod sfnt;

use std::path::PathBuf;

use checkout::*;
use nodalia_fonts_build::Embed;

fn main() {
    println!("cargo::rerun-if-changed=build.rs");
    println!("cargo::rerun-if-changed=support");
    let out = PathBuf::from(std::env::var_os("OUT_DIR").expect("OUT_DIR"));
    let dir = out.join("checkout");
    let zero = "0".repeat(64);
    let abc = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
    let manifest = MANIFEST.replace("{arabic}", abc).replace("{pack}", &zero).replace("{ui}", "not a hash");
    put(&dir, "fonts/manifest.txt", manifest.as_bytes());
    put(&dir, "fonts/arabic/Arabic.ttf", &sfnt::cmap_only(&ARABIC_CHARS));
    put(&dir, "fonts/arabic/OFL.txt", b"licence a");
    put(&dir, "fonts/cjk/pack.ttc", &sfnt::collection(&PACK_FIRST, &PACK_SECOND));
    put(&dir, "fonts/cjk/LICENSE.html", b"licence b");
    put(&dir, "fonts/ui/UI.ttf", &sfnt::truetype(&UI_CHARS));
    put(&dir, "fonts/ui/OFL.txt", b"licence c");

    let embed = Embed::new().dir(&dir).required(true).write("embedded.rs").expect("embed");
    assert_eq!(embed.len(), 2, "the interface face's source is not embedded");
    Embed::documents(&["Test UI", "Noto Sans Arabic"])
        .dir(&dir)
        .required(true)
        .serve(out.join("served"), "fonts/")
        .write("served.rs")
        .expect("serve");
}
