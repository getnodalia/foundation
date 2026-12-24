// SPDX-License-Identifier: MIT OR Apache-2.0
//! Languages, lookups with their fallbacks, and what a bad catalog does.

mod fixture;
use fixture::*;
use nodalia_i18n::{Embedded, I18n, Lang};

#[test]
fn languages() {
    let t = i18n();
    assert_eq!(t.check_all(), Vec::<String>::new());
    let codes: Vec<&str> = t.languages().into_iter().map(|l| t.code(l)).collect();
    assert_eq!(codes, ["en", "ar", "es", "fr", "he", "ja", "pl", "pt", "pt-br", "ru", "sr", "sr-latn", "zh-hans", "zh-hant", "zh-hant-hk"]);
    assert_eq!(t.code(Lang::EN), "en");
    assert_eq!(t.code(Lang::PSEUDO), "pseudo");
    assert_eq!(t.from_code("EN"), Some(Lang::EN));
    assert_eq!(t.from_code("Zh-HANT"), Some(lang(&t, "zh-hant")));
    assert_eq!(t.from_code("de"), None, "embedded but not offered");
    assert_eq!(t.from_code("xx"), None);
    assert_eq!(t.from_code(""), None);
    assert_eq!(t.from_code("pseudo").is_some(), cfg!(debug_assertions));
    assert_eq!(t.name(Lang::EN), "English");
    assert_eq!(t.name(lang(&t, "es")), "español");
    assert_eq!(t.name(lang(&t, "fr")), "français");
    assert_eq!(t.name(lang(&t, "ja")), "ja", "no name row: the code");
    assert!(t.rtl(lang(&t, "ar")) && t.rtl(lang(&t, "he")));
    assert!(!t.rtl(lang(&t, "ja")) && !t.rtl(Lang::EN) && !t.rtl(lang(&t, "sr")));
}

#[test]
fn lookups() {
    let t = i18n();
    let es = lang(&t, "es");
    assert_eq!(t.t(es, "Open"), "Abrir");
    assert_eq!(t.t(es, "Cancel"), "Anular", "the app's row beats the shared one");
    assert_eq!(t.t(es, "Missing"), "Missing");
    assert_eq!(t.t(Lang::EN, "Open"), "Open");
    assert_eq!(t.t(es, "open"), "open", "keys are exact");
    assert_eq!(t.tc(es, "menu", "Open"), "Abrir menú");
    assert_eq!(t.tc(es, "dialog", "Open"), "Abrir", "an unknown context falls back to none");
    assert_eq!(t.tc(es, "menu", "Cancel"), "Anular");
    assert_eq!(t.tc(es, "menu", "Missing"), "Missing");
    assert_eq!(t.get(es, "", "Open"), Some("Abrir"));
    assert_eq!(t.get(es, "menu", "Open"), Some("Abrir menú"));
    assert_eq!(t.get(es, "menu", "Cancel"), None, "no plain fallback");
    assert_eq!(t.get(Lang::EN, "", "Open"), None);
    assert_eq!(t.tid(es, "cmd.open", "Open"), "Abrir documento");
    assert_eq!(t.tid(es, "cmd.other", "Open"), "Abrir");
    assert_eq!(t.tid(es, "cmd.other", "Nothing"), "Nothing");
    assert_eq!(t.t(es, "Two\nlines\tand \\"), "Dos\nlíneas\ty \\");
    assert_eq!(t.t(es, "Save…"), "Guardar…");
}

#[test]
fn a_region_falls_back_to_its_parent() {
    let t = i18n();
    assert_eq!(t.t(lang(&t, "pt-br"), "Only Portugal"), "Só em Portugal");
    assert_eq!(t.t(lang(&t, "pt-br"), "Open"), "Abrir");
    assert_eq!(t.t(lang(&t, "pt"), "Only Brazil"), "Only Brazil");
    let hk = lang(&t, "zh-hant-hk");
    assert_eq!(t.t(hk, "Open"), "打開");
    assert_eq!(t.t(hk, "Close"), "關閉");
    // A script does not: that would show another alphabet.
    assert_eq!(t.t(lang(&t, "sr-latn"), "Close"), "Close");
    // The parent serves even when the app does not offer it.
    static C: &Embedded = &[("de", "\tOpen\tÖffnen\n", ""), ("de-ch", "\tClose\tSchliessen\n", "")];
    let (t, _) = I18n::new(C, &["de-ch"]);
    assert_eq!(t.t(lang(&t, "de-ch"), "Open"), "Öffnen");
    assert_eq!(t.from_code("de"), None);
}

#[test]
fn locales_that_cannot_be_used() {
    static C: &Embedded = &[("en", "\tOpen\tX\n", ""), ("es", "\tOpen\tAbrir\n", ""), ("ES", "\tOpen\tOtro\n", ""), ("pseudo", "", "")];
    let (t, problems) = I18n::new(C, &["es", "en"]);
    assert_eq!(problems.len(), 3, "{problems:?}");
    assert!(problems.iter().all(|p| p.ends_with("reserved or embedded twice; skipped")), "{problems:?}");
    assert_eq!(t.t(lang(&t, "es"), "Open"), "Abrir");
    assert_eq!(t.t(Lang::EN, "Open"), "Open");
    static NONE: &Embedded = &[];
    let (t, problems) = I18n::new(NONE, &["es"]);
    assert!(problems.is_empty());
    assert_eq!(t.languages(), [Lang::EN]);
    assert_eq!(t.from_code("es"), None);
}

#[test]
fn bad_rows_are_skipped_and_listed() {
    static C: &Embedded = &[(
        "es",
        concat!(
            "only two\tcolumns\n",
            "a\tb\tc\td\n",
            "\tbad \\q escape\tx\n",
            "\ttrailing\\\tx\n",
            "\t\tempty source\n",
            "\tempty translation\t\n",
            "@other\ta\tb\n",
            "\tHas {a} and {b}\tSolo {a}\n",
            "\tWait…\tEspera\n",
            "\tcontrol\u{1}\tx\n",
            "\tmid\u{feff}dle\tx\n",
            "@plural\tone form\tuna\n",
            "@plural\t{n} a|{n} b\tsolo\n",
            "@plural\t{n} c|{n} d\t{n} x|{m} y\n",
            "# a comment\n",
            "\n",
            "\tGood\tBueno\n",
            "\tGood\tMalo\n",
        ),
        "nonsense\n",
    )];
    let (t, problems) = I18n::new(C, &["es"]);
    assert!(problems.is_empty(), "rows are not read until used: {problems:?}");
    let all = t.check_all();
    assert!(all.iter().all(|p| p.starts_with("es/common: line ") || p.starts_with("es/app: line ")), "{all:#?}");
    let lines: Vec<usize> = all.iter().filter_map(|p| p.strip_prefix("es/common: line ")?.split(':').next()?.parse().ok()).collect();
    for line in [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14] {
        assert!(lines.contains(&line), "line {line}: {all:#?}");
    }
    assert!(!lines.contains(&15) && !lines.contains(&16) && !lines.contains(&17), "{all:#?}");
    assert!(all.iter().any(|p| p.starts_with("es/app: line 1:")), "{all:#?}");
    let es = lang(&t, "es");
    assert_eq!(t.t(es, "Good"), "Bueno", "the first of two rows");
    assert_eq!(t.t(es, "Wait…"), "Wait…");
    assert_eq!(t.t(es, "Has {a} and {b}"), "Has {a} and {b}");
}

#[test]
fn the_pseudo_locale() {
    let t = i18n();
    let p = Lang::PSEUDO;
    assert_eq!(t.t(p, "Open"), "⟦Open⟧");
    assert_eq!(t.t(p, "a\nb"), "⟦a⟧\n⟦b⟧");
    assert_eq!(t.tc(p, "menu", "File"), "⟦File⟧");
    assert_eq!(t.trn(p, 2, "{n} file", "{n} files"), "⟦2 files⟧");
    let seen: Vec<String> = t.looked_up().into_iter().collect();
    assert_eq!(seen, ["File", "Open", "a\nb"]);
}

#[test]
fn lookups_from_many_threads() {
    let t = std::sync::Arc::new(i18n());
    let threads: Vec<_> = (0..8)
        .map(|_| {
            let t = t.clone();
            std::thread::spawn(move || {
                for code in ["es", "fr", "zh-hant-hk", "he"] {
                    assert_ne!(t.t(lang(&t, code), "Open"), "Open");
                }
                assert_eq!(t.t(Lang::PSEUDO, "x"), "⟦x⟧");
            })
        })
        .collect();
    for thread in threads {
        thread.join().expect("thread");
    }
}

/// Apps keep one `I18n` in a `static`, and hand formats and collators to worker threads.
#[test]
fn values_can_be_shared_between_threads() {
    fn check<T: Send + Sync + 'static>() {}
    check::<I18n>();
    check::<nodalia_i18n::Format>();
    check::<nodalia_i18n::Folder>();
    check::<nodalia_i18n::Folded>();
    check::<nodalia_i18n::Collator>();
    check::<nodalia_i18n::Region>();
}
