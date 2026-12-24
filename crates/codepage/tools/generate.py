#!/usr/bin/env python3
# SPDX-License-Identifier: MIT OR Apache-2.0
"""Writes src/tables.rs from the codecs of the Python standard library, which are generated from
the Unicode Consortium's mapping files. Run from the crate: python3 -I tools/generate.py
"""
import pathlib

DOS = [437, 720, 737, 775, 850, 852, 855, 857, 860, 861, 863, 864, 865, 866, 869]
WINDOWS = [874, 1250, 1251, 1252, 1253, 1254, 1255, 1256, 1257, 1258]


def upper(codec, page):
    """The characters of bytes 0x80..=0xFF; U+FFFD where the page leaves a byte unassigned."""
    table = []
    for byte in range(0x80, 0x100):
        try:
            code = ord(bytes([byte]).decode(codec))
        except UnicodeDecodeError:
            code = 0xFFFD
        # Python's 720 has C1 controls where there is no character.
        if page == 720 and 0x80 <= code < 0xA0:
            code = 0xFFFD
        # The WHATWG Encoding Standard reads 1252's unassigned bytes as C1 controls.
        if page == 1252 and code == 0xFFFD:
            code = byte
        # In the WHATWG windows-1255 index, not in the Python codec.
        if page == 1255 and byte == 0xCA:
            code = 0x05BA
        table.append(code)
    return table


def literal(code):
    return f"'\\u{{{code:04X}}}'"


def emit(name, doc, table, public):
    lines = [f"/// {doc}", f"{'pub ' if public else 'pub(crate) '}const {name}: [char; 128] = ["]
    for start in range(0, 128, 8):
        lines.append("    " + " ".join(literal(c) + "," for c in table[start:start + 8]))
    lines.append("];")
    return "\n".join(lines) + "\n"


def main():
    head = (
        "// SPDX-License-Identifier: MIT OR Apache-2.0\n"
        "// Written by tools/generate.py; do not edit. The mappings are Unicode, Inc. data: see NOTICE.\n"
    )
    dos = [emit(f"DOS{p}", f"DOS code page {p}.", upper(f"cp{p}", p), True) for p in DOS]
    windows = [emit(f"WINDOWS{p}", f"Windows code page {p}.", upper(f"cp{p}", p), False) for p in WINDOWS]
    windows.append(emit("MAC_ROMAN", "Mac Roman.", upper("mac_roman", 10000), False))
    src = pathlib.Path(__file__).resolve().parent.parent / "src"
    (src / "dos.rs").write_text(
        head + "//! The upper halves of the DOS code pages: the characters of bytes 0x80..=0xFF, U+FFFD where a\n"
        "//! page leaves a byte unassigned.\n\n" + "\n".join(dos), encoding="utf-8")
    (src / "windows.rs").write_text(head + "\n" + "\n".join(windows), encoding="utf-8")


if __name__ == "__main__":
    main()
