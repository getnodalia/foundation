// SPDX-License-Identifier: MIT OR Apache-2.0
//! The system's language and formats from the POSIX variables, each case in a process of its own.
#![cfg(all(unix, not(any(target_vendor = "apple", target_os = "android"))))]

mod fixture;
use fixture::*;
use nodalia_i18n::{Measurement, Paper, Region};

/// Run by [`in_a_child`]; does nothing on its own.
#[test]
fn print_system() {
    if std::env::var_os("REWRITE_PRINT").is_none() {
        return;
    }
    let t = i18n();
    let region = Region::system();
    println!("SYSTEM {} {} {} {:?} {:?}", t.code(t.system_lang()), region.numbers, region.time, region.measurement, region.paper);
}

fn in_a_child(vars: &[(&str, &str)]) -> String {
    let mut command = std::process::Command::new(std::env::current_exe().expect("exe"));
    command.args(["--exact", "print_system", "--nocapture", "--test-threads=1"]).env_clear().env("REWRITE_PRINT", "1");
    command.envs(vars.iter().copied());
    let out = command.output().expect("child runs");
    let text = String::from_utf8_lossy(&out.stdout);
    let line = text.lines().find_map(|l| l.split_once("SYSTEM ").map(|(_, rest)| rest.to_string()));
    line.unwrap_or_else(|| panic!("no answer: {text}"))
}

#[test]
fn language_variables_in_order() {
    let lang = |vars: &[(&str, &str)]| in_a_child(vars).split(' ').next().unwrap_or("").to_string();
    assert_eq!(lang(&[]), "en");
    assert_eq!(lang(&[("LANG", "es_ES.UTF-8")]), "es");
    assert_eq!(lang(&[("LANG", "es_ES"), ("LC_MESSAGES", "fr_FR")]), "fr");
    assert_eq!(lang(&[("LANG", "es_ES"), ("LC_MESSAGES", "fr_FR"), ("LC_ALL", "he_IL")]), "he");
    assert_eq!(lang(&[("LC_ALL", "he_IL"), ("LANGUAGE", "de:ru:es")]), "ru");
    assert_eq!(lang(&[("LANG", "sr_RS@latin")]), "sr-latn");
    assert_eq!(lang(&[("LANG", "C")]), "en");
    assert_eq!(lang(&[("LANGUAGE", ""), ("LC_ALL", ""), ("LANG", "pl_PL")]), "pl");
}

#[test]
fn format_variables() {
    assert_eq!(in_a_child(&[]).split_once(' ').map(|x| x.1.to_string()), Some("en-US en-US Us Letter".into()));
    let got =
        in_a_child(&[("LANG", "en_US.UTF-8"), ("LC_NUMERIC", "de_DE"), ("LC_TIME", "sv_SE"), ("LC_MEASUREMENT", "fr_FR"), ("LC_PAPER", "en_GB")]);
    assert_eq!(got.split_once(' ').map(|x| x.1), Some("de-DE sv-SE Metric A4"), "{got}");
    let got = in_a_child(&[("LANG", "de_DE"), ("LC_ALL", "en_US")]);
    assert_eq!(got.split_once(' ').map(|x| x.1), Some("en-US en-US Us Letter"), "{got}");
    let _ = (Measurement::Metric, Paper::A4);
}
