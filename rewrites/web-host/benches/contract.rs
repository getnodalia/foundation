// SPDX-License-Identifier: MIT OR Apache-2.0
//! The native half: message types and file names from a host.

#[path = "../../support/bench.rs"]
mod bench;

fn main() {
    #[cfg(not(target_arch = "wasm32"))]
    {
        use std::hint::black_box;

        use nodalia_web_host::{Incoming, Mode, file_name};

        bench::run("parse/open", || Incoming::parse("pdfcraft", black_box("pdfcraft:open")));
        bench::run("parse/another app", || Incoming::parse("pdfcraft", black_box("cadcraft:open")));
        bench::run("detect/long query", || Mode::detect(black_box("?a=1&b=2&c=3&d=4&host=parent"), None));
        bench::run("file_name/plain", || file_name(Some(black_box("Informe anual 2024.pdf")), "x"));
        let long = "é/".repeat(1 << 15) + &"é".repeat(1 << 15);
        bench::throughput("file_name/128 KiB hostile", long.len(), || file_name(Some(black_box(&long)), "x"));
    }
}
