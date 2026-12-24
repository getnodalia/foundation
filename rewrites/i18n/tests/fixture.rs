// SPDX-License-Identifier: MIT OR Apache-2.0
//! Catalogs shared by the tests, written for them.
#![allow(dead_code)]

use nodalia_i18n::{Embedded, I18n, Lang};

pub static CATALOGS: &Embedded = &[
    (
        "es",
        concat!(
            "\u{feff}# common\r\n",
            "@id\tlanguage.name\tespañol\r\n",
            "\tOpen\tAbrir\r\n",
            "\tCancel\tCancelar\r\n",
            "menu\tOpen\tAbrir menú\r\n",
            "unit\t{n} KB\t{n} kB\r\n",
            "unit\t{n} MB\t{n} MB\r\n",
            "unit\t{n} px\t{n} píxeles\r\n",
            "@plural\t{n} byte|{n} bytes\t{n} byte|{n} bytes\r\n",
        ),
        concat!(
            "\tCancel\tAnular\n",
            "\tFile “{name}” saved\tArchivo «{name}» guardado\n",
            "\tSave…\tGuardar…\n",
            "\tTwo\\nlines\\tand \\\\\tDos\\nlíneas\\ty \\\\\n",
            "@plural\t{n} file|{n} files\t{n} archivo|{n} archivos\n",
            "@id\tcmd.open\tAbrir documento\n",
            "@msg\tgreeting\tHola\n",
        ),
    ),
    ("fr", "@id\tlanguage.name\tfrançais\n\tOpen\tOuvrir\n@plural\t{n} file|{n} files\t{n} fichier|{n} fichiers\n", ""),
    ("ru", "@plural\t{n} file|{n} files\t{n} файл|{n} файла|{n} файлов\n", ""),
    ("ar", "@plural\t{n} file|{n} files\tz {n}|o {n}|t {n}|f {n}|m {n}|x {n}\n\tOpen\tفتح\n", ""),
    ("ja", "", "@plural\t{n} file|{n} files\t{n} ファイル\n\tOpen\t開く\n"),
    ("pl", "@plural\t{n} file|{n} files\t{n} plik|{n} pliki|{n} plików\n", ""),
    ("pt-br", "\tOpen\tAbrir\n\tOnly Brazil\tSó no Brasil\n", ""),
    ("pt", "\tOpen\tAbrir (pt)\n\tOnly Portugal\tSó em Portugal\n", ""),
    ("zh-hans", "\tOpen\t打开\n", ""),
    ("zh-hant", "\tOpen\t開啟\n\tClose\t關閉\n", ""),
    ("zh-hant-hk", "\tOpen\t打開\n", ""),
    ("sr", "\tOpen\tОтвори\n", ""),
    ("sr-latn", "\tOpen\tOtvori\n", ""),
    ("he", "\tOpen\tפתח\n\tSaved {name}\tנשמר {name}\n", ""),
    ("de", "\tOpen\tÖffnen\n", ""),
];

pub const OFFERED: &[&str] = &["es", "FR", "ru", "ar", "ja", "pl", "pt-br", "pt", "zh-hans", "zh-hant", "zh-hant-hk", "sr", "sr-latn", "he"];

pub fn i18n() -> I18n {
    let (i18n, problems) = I18n::new(CATALOGS, OFFERED);
    assert_eq!(problems, Vec::<String>::new());
    i18n
}

pub fn lang(i18n: &I18n, code: &str) -> Lang {
    i18n.from_code(code).unwrap_or_else(|| panic!("{code} is offered"))
}
