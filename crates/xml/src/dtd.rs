// SPDX-License-Identifier: MIT OR Apache-2.0
//! A small DTD checker: element declarations, content models, required attributes, parameter
//! entities. Attribute types, IDs and defaults are not checked, and nothing external is read.

use std::collections::{HashMap, HashSet};
use std::fmt::Write as _;

use serde::Serialize;

use crate::chars::{is_blank, is_name, is_space};
use crate::reader::{Reader, Token, Want};
use crate::{Error, Options};

const MAX_SOURCE: usize = 1 << 20;
const MAX_EXPANSION: usize = 1 << 20;
const MAX_NESTING: usize = 64;
/// Automaton states visited while matching one document.
const MATCH_BUDGET: usize = 20_000_000;
const MAX_PROBLEMS: usize = 1_000;
const MAX_PROBLEM_BYTES: usize = 4 << 20;

#[derive(Clone, Debug)]
enum Particle {
    Name(String),
    Seq(Vec<(Particle, Option<char>)>),
    Choice(Vec<(Particle, Option<char>)>),
}

#[derive(Clone, Debug, Default)]
struct State {
    free: Vec<usize>,
    on: Option<(String, usize)>,
}

#[derive(Clone, Debug)]
struct Model {
    states: Vec<State>,
    start: usize,
    end: usize,
    shown: String,
}

#[derive(Clone, Debug)]
enum Content {
    Empty,
    Any,
    Mixed(HashSet<String>),
    Children(Model),
}

/// A parsed DTD.
#[derive(Clone, Debug, Default)]
pub struct Dtd {
    order: Vec<String>,
    elements: HashMap<String, Content>,
    required: HashMap<String, Vec<String>>,
}

impl Dtd {
    /// The declared elements, in declaration order.
    pub fn element_names(&self) -> impl Iterator<Item = &str> {
        self.order.iter().map(String::as_str)
    }
}

/// Something in a document that the DTD does not allow.
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Problem {
    /// The element: the root's name, then `/name[k]` for each step.
    pub path: String,
    /// What is wrong.
    pub message: String,
}

// ---------------------------------------------------------------------------------------------
// Reading the DTD.

/// The end of the declaration starting at the head of `s` (after `<!`): the `>` outside quotes.
fn declaration_end(s: &str) -> Option<usize> {
    let mut quote = None;
    for (i, b) in s.bytes().enumerate() {
        match quote {
            Some(q) if b == q => quote = None,
            Some(_) => {}
            None if b == b'"' || b == b'\'' => quote = Some(b),
            None if b == b'>' => return Some(i),
            None => {}
        }
    }
    None
}

/// The entity named at the head of `s`, which follows a `%`: a name and then `;`. The search
/// stops at the next delimiter, so that a run of `%` is not read over and over.
fn reference_name(s: &str) -> Option<&str> {
    let end = s.find(|c: char| c.is_whitespace() || ";%&()|,?*+<>\"'".contains(c))?;
    s.get(..end).filter(|name| s.get(end..).is_some_and(|rest| rest.starts_with(';')) && is_name(name))
}

#[derive(Default)]
struct Parser {
    dtd: Dtd,
    /// Which attributes are already listed as required.
    listed: HashSet<(String, String)>,
    entities: HashMap<String, String>,
    /// Entities being expanded.
    active: Vec<String>,
    spent: usize,
}

impl Parser {
    /// The replacement text of `%name;`, counted against the expansion budget.
    fn enter(&mut self, name: &str) -> Result<Option<String>, String> {
        let Some(value) = self.entities.get(name) else { return Ok(None) };
        if self.active.iter().any(|a| a == name) {
            return Err(format!("the parameter entity %{name}; refers to itself"));
        }
        if self.active.len() >= MAX_NESTING {
            return Err("parameter entities are nested too deeply".to_string());
        }
        self.spent = self.spent.saturating_add(value.len()).saturating_add(1);
        if self.spent > MAX_EXPANSION {
            return Err("parameter entities expand to too much text".to_string());
        }
        let value = value.clone();
        self.active.push(name.to_string());
        Ok(Some(value))
    }

    /// Replaces parameter entity references outside quotes.
    fn expand(&mut self, s: &str, out: &mut String) -> Result<(), String> {
        let mut rest = s;
        let mut quote = None;
        while let Some(c) = rest.chars().next() {
            let mut len = c.len_utf8();
            match quote {
                Some(q) if c == q => quote = None,
                None if c == '"' || c == '\'' => quote = Some(c),
                None if c == '%' => {
                    if let Some(name) = rest.get(1..).and_then(reference_name)
                        && let Some(value) = self.enter(name)?
                    {
                        out.push(' ');
                        self.expand(&value, out)?;
                        out.push(' ');
                        self.active.pop();
                        rest = rest.get(name.len() + 2..).unwrap_or_default();
                        continue;
                    }
                }
                _ => {}
            }
            out.push_str(rest.get(..len).unwrap_or_default());
            len = len.min(rest.len());
            rest = rest.get(len..).unwrap_or_default();
        }
        Ok(())
    }

    /// The declarations in `source`, which is the DTD or the text of an entity used between them.
    fn declarations(&mut self, source: &str) -> Result<(), String> {
        let mut rest = source;
        while !rest.is_empty() {
            if let Some(after) = rest.strip_prefix("<!--") {
                rest = after.split_once("-->").ok_or("a comment is not closed")?.1;
            } else if let Some(after) = rest.strip_prefix("<?") {
                rest = after.split_once("?>").ok_or("a processing instruction is not closed")?.1;
            } else if let Some(after) = rest.strip_prefix("<!") {
                let end = declaration_end(after).ok_or("a declaration is not closed")?;
                self.declaration(after.get(..end).unwrap_or_default())?;
                rest = after.get(end + 1..).unwrap_or_default();
            } else if let Some(name) = rest.strip_prefix('%').and_then(reference_name) {
                if let Some(value) = self.enter(name)? {
                    self.declarations(&value)?;
                    self.active.pop();
                }
                rest = rest.get(name.len() + 2..).unwrap_or_default();
            } else {
                let mut chars = rest.chars();
                chars.next();
                rest = chars.as_str();
            }
        }
        Ok(())
    }

    fn declaration(&mut self, body: &str) -> Result<(), String> {
        if let Some(entity) = body.strip_prefix("ENTITY") {
            self.entity(entity);
        } else if let Some(element) = body.strip_prefix("ELEMENT") {
            let mut text = String::new();
            self.expand(element, &mut text)?;
            self.element(&text)?;
        } else if let Some(list) = body.strip_prefix("ATTLIST") {
            let mut text = String::new();
            self.expand(list, &mut text)?;
            self.attlist(&text)?;
        }
        Ok(())
    }

    /// Internal parameter entities; everything else about entities is ignored.
    fn entity(&mut self, body: &str) {
        let Some(body) = body.trim_start().strip_prefix('%') else { return };
        let body = body.trim_start();
        let Some((name, value)) = body.split_once(|c: char| c.is_ascii() && is_space(c as u8)) else { return };
        let value = value.trim_start();
        let Some(quote) = value.chars().next().filter(|&q| q == '"' || q == '\'') else { return };
        if let Some((value, _)) = value.get(1..).and_then(|v| v.split_once(quote)) {
            // The first declaration of an entity is the one that counts.
            self.entities.entry(name.to_string()).or_insert_with(|| value.to_string());
        }
    }

    fn element(&mut self, body: &str) -> Result<(), String> {
        let mut words = Words(body);
        let name = words.name().ok_or("an ELEMENT declaration without a name")?;
        let content = if words.keyword("EMPTY") {
            Content::Empty
        } else if words.keyword("ANY") {
            Content::Any
        } else {
            if !words.eat('(') {
                return Err(format!("the content of `{name}` is not a model"));
            }
            if words.keyword("#PCDATA") {
                mixed(&mut words, &name)?
            } else {
                let group = group(&mut words, 1).map_err(|e| format!("in `{name}`: {e}"))?;
                let repeat = words.repeat();
                Content::Children(Model::new(&group, repeat))
            }
        };
        if !words.0.trim().is_empty() {
            return Err(format!("unexpected text after the content of `{name}`"));
        }
        if !self.dtd.elements.contains_key(&name) {
            self.dtd.order.push(name.clone());
            self.dtd.elements.insert(name, content);
        }
        Ok(())
    }

    fn attlist(&mut self, body: &str) -> Result<(), String> {
        let incomplete = || "an ATTLIST declaration is incomplete".to_string();
        let mut words = Words(body);
        let element = words.name().ok_or_else(incomplete)?;
        while !words.0.trim_start().is_empty() {
            let attribute = words.name().ok_or_else(incomplete)?;
            if words.eat('(') {
                words.until(')').ok_or_else(incomplete)?;
            } else {
                let kind = words.name().ok_or_else(incomplete)?;
                if kind == "NOTATION" && (!words.eat('(') || words.until(')').is_none()) {
                    return Err(incomplete());
                }
            }
            if words.keyword("#REQUIRED") {
                if self.listed.insert((element.clone(), attribute.clone())) {
                    self.dtd.required.entry(element.clone()).or_default().push(attribute);
                }
            } else if !words.keyword("#IMPLIED") {
                words.keyword("#FIXED");
                words.quoted().ok_or_else(incomplete)?;
            }
        }
        Ok(())
    }
}

/// The inside of a declaration.
struct Words<'a>(&'a str);

impl Words<'_> {
    fn trim(&mut self) {
        self.0 = self.0.trim_start();
    }

    fn eat(&mut self, c: char) -> bool {
        self.trim();
        match self.0.strip_prefix(c) {
            Some(rest) => {
                self.0 = rest;
                true
            }
            None => false,
        }
    }

    fn token_end(&self) -> usize {
        self.0.find(|c: char| c.is_whitespace() || "()|,?*+\"'".contains(c)).unwrap_or(self.0.len())
    }

    fn keyword(&mut self, word: &str) -> bool {
        self.trim();
        let found = self.0.get(..self.token_end()) == Some(word);
        if found {
            self.0 = self.0.get(word.len()..).unwrap_or_default();
        }
        found
    }

    fn name(&mut self) -> Option<String> {
        self.trim();
        let end = self.token_end();
        let name = self.0.get(..end).filter(|n| is_name(n))?.to_string();
        self.0 = self.0.get(end..).unwrap_or_default();
        Some(name)
    }

    fn repeat(&mut self) -> Option<char> {
        let c = self.0.chars().next().filter(|c| "?*+".contains(*c))?;
        self.0 = self.0.get(1..).unwrap_or_default();
        Some(c)
    }

    fn until(&mut self, c: char) -> Option<()> {
        self.0 = self.0.split_once(c)?.1;
        Some(())
    }

    fn quoted(&mut self) -> Option<()> {
        self.trim();
        let quote = self.0.chars().next().filter(|&q| q == '"' || q == '\'')?;
        self.0 = self.0.get(1..)?;
        self.until(quote)
    }
}

/// After `(#PCDATA`.
fn mixed(words: &mut Words<'_>, element: &str) -> Result<Content, String> {
    let mut names = HashSet::new();
    while words.eat('|') {
        let name = words.name().ok_or_else(|| format!("in `{element}`: a name is missing"))?;
        if !names.insert(name) {
            return Err(format!("in `{element}`: a name is repeated in mixed content"));
        }
    }
    if !words.eat(')') {
        return Err(format!("in `{element}`: the mixed content is not closed"));
    }
    if words.repeat() != Some('*') && !names.is_empty() {
        return Err(format!("in `{element}`: mixed content with elements must end in `*`"));
    }
    Ok(Content::Mixed(names))
}

/// After `(`.
fn group(words: &mut Words<'_>, depth: usize) -> Result<Particle, String> {
    if depth > MAX_NESTING {
        return Err("groups are nested too deeply".to_string());
    }
    let mut items = Vec::new();
    let mut separator = None;
    loop {
        let particle = if words.eat('(') { group(words, depth + 1)? } else { Particle::Name(words.name().ok_or("a name is missing")?) };
        items.push((particle, words.repeat()));
        if words.eat(')') {
            break;
        }
        let next = if words.eat(',') {
            ','
        } else if words.eat('|') {
            '|'
        } else {
            return Err("a group is not closed".to_string());
        };
        if separator.replace(next).is_some_and(|s| s != next) {
            return Err("`,` and `|` are mixed in one group".to_string());
        }
    }
    Ok(if separator == Some('|') { Particle::Choice(items) } else { Particle::Seq(items) })
}

fn show(particle: &Particle, out: &mut String) {
    let (items, separator) = match particle {
        Particle::Name(name) => return out.push_str(name),
        Particle::Seq(items) => (items, ", "),
        Particle::Choice(items) => (items, " | "),
    };
    out.push('(');
    for (i, (item, repeat)) in items.iter().enumerate() {
        if i > 0 {
            out.push_str(separator);
        }
        show(item, out);
        out.extend(*repeat);
    }
    out.push(')');
}

impl Model {
    /// Thompson's construction, so matching never backtracks. Depth is bounded by `MAX_NESTING`.
    fn new(particle: &Particle, repeat: Option<char>) -> Model {
        let mut model = Model { states: Vec::new(), start: 0, end: 0, shown: String::new() };
        (model.start, model.end) = model.build(particle, repeat);
        show(particle, &mut model.shown);
        model.shown.extend(repeat);
        model
    }

    fn state(&mut self) -> usize {
        self.states.push(State::default());
        self.states.len() - 1
    }

    fn link(&mut self, from: usize, to: usize) {
        if let Some(s) = self.states.get_mut(from) {
            s.free.push(to);
        }
    }

    fn build(&mut self, particle: &Particle, repeat: Option<char>) -> (usize, usize) {
        let (start, end) = match particle {
            Particle::Name(name) => {
                let (start, end) = (self.state(), self.state());
                if let Some(s) = self.states.get_mut(start) {
                    s.on = Some((name.clone(), end));
                }
                (start, end)
            }
            Particle::Seq(items) => {
                let start = self.state();
                let mut last = start;
                for (item, repeat) in items {
                    let (s, e) = self.build(item, *repeat);
                    self.link(last, s);
                    last = e;
                }
                (start, last)
            }
            Particle::Choice(items) => {
                let (start, end) = (self.state(), self.state());
                for (item, repeat) in items {
                    let (s, e) = self.build(item, *repeat);
                    self.link(start, s);
                    self.link(e, end);
                }
                (start, end)
            }
        };
        let Some(repeat) = repeat else { return (start, end) };
        let (outer_start, outer_end) = (self.state(), self.state());
        self.link(outer_start, start);
        self.link(end, outer_end);
        if repeat != '+' {
            self.link(outer_start, outer_end);
        }
        if repeat != '?' {
            self.link(end, start);
        }
        (outer_start, outer_end)
    }

    /// Whether the names are a sentence of the model; `None` when the budget runs out.
    fn matches(&self, names: &[String], scratch: &mut Scratch, budget: &mut usize) -> Option<bool> {
        let Scratch { seen, generation } = scratch;
        if seen.len() < self.states.len() {
            seen.resize(self.states.len(), 0);
        }
        let mut current = Vec::new();
        let mut todo = vec![self.start];
        for step in 0..=names.len() {
            current.clear();
            *generation += 1;
            while let Some(i) = todo.pop() {
                let (Some(mark), Some(state)) = (seen.get_mut(i), self.states.get(i)) else { continue };
                if *mark == *generation {
                    continue;
                }
                *mark = *generation;
                *budget = budget.checked_sub(1 + state.free.len())?;
                current.push(i);
                todo.extend_from_slice(&state.free);
            }
            let Some(name) = names.get(step) else { break };
            todo.extend(current.iter().filter_map(|&i| match self.states.get(i)?.on.as_ref() {
                Some((wanted, next)) if wanted == name => Some(*next),
                _ => None,
            }));
            if todo.is_empty() {
                return Some(false);
            }
        }
        Some(current.contains(&self.end))
    }
}

/// Parses a DTD (the text of an external subset).
pub fn parse(src: &str) -> Result<Dtd, String> {
    if src.len() > MAX_SOURCE {
        return Err("the DTD is larger than 1 MiB".to_string());
    }
    let mut parser = Parser::default();
    parser.declarations(src)?;
    if parser.dtd.order.is_empty() {
        return Err("the DTD declares no element".to_string());
    }
    Ok(parser.dtd)
}

// ---------------------------------------------------------------------------------------------
// Checking a document.

/// Which states the matcher has been in, shared by every element so it is allocated once.
#[derive(Default)]
struct Scratch {
    seen: Vec<usize>,
    generation: usize,
}

struct Element<'d> {
    name: String,
    /// Which child of that name this is, from 1; 0 for the root.
    index: usize,
    content: Option<&'d Content>,
    /// Child element names, kept for a content model.
    children: Vec<String>,
    /// How many children of each name there have been, for paths.
    counts: HashMap<String, usize>,
    text: bool,
    anything: bool,
}

struct Check<'d> {
    dtd: &'d Dtd,
    open: Vec<Element<'d>>,
    problems: Vec<Problem>,
    bytes: usize,
    budget: usize,
    exhausted: bool,
    scratch: Scratch,
}

impl<'d> Check<'d> {
    fn full(&self) -> bool {
        self.problems.len() >= MAX_PROBLEMS || self.bytes >= MAX_PROBLEM_BYTES
    }

    /// The root's name, then `/name[k]` for each step. Built only for a problem, since it can be
    /// long.
    fn path(&self) -> String {
        let mut path = String::new();
        for element in &self.open {
            if element.index == 0 {
                path.push_str(&element.name);
            } else {
                let _ = write!(path, "/{}[{}]", element.name, element.index);
            }
        }
        path
    }

    /// Records a problem of the innermost open element.
    fn report(&mut self, message: String) {
        if !self.full() {
            let path = self.path();
            self.bytes += path.len() + message.len();
            self.problems.push(Problem { path, message });
        }
    }

    /// Takes `cost` from the budget; when it runs out, says so once and stops matching.
    fn spend(&mut self, cost: usize) -> bool {
        if self.exhausted {
            return false;
        }
        match self.budget.checked_sub(cost) {
            Some(left) => {
                self.budget = left;
                true
            }
            None => {
                self.give_up();
                false
            }
        }
    }

    fn give_up(&mut self) {
        self.exhausted = true;
        let name = self.open.last().map(|e| e.name.clone()).unwrap_or_default();
        self.report(format!("`{name}` is too large to check against the DTD"));
    }

    fn start(&mut self, name: String, attrs: &[(String, String)]) {
        let mut index = 0;
        let mut misplaced = None;
        if let Some(parent) = self.open.last_mut() {
            parent.anything = true;
            let count = parent.counts.entry(name.clone()).or_default();
            *count += 1;
            index = *count;
            match parent.content {
                Some(Content::Mixed(allowed)) if !allowed.contains(&name) => {
                    misplaced = Some(format!("`{name}` isn't allowed in `{}`", parent.name));
                }
                Some(Content::Children(_)) => parent.children.push(name.clone()),
                _ => {}
            }
        }
        if let Some(message) = misplaced {
            self.report(message);
        }
        let dtd = self.dtd;
        let content = dtd.elements.get(&name);
        self.open.push(Element { name: name.clone(), index, content, children: Vec::new(), counts: HashMap::new(), text: false, anything: false });
        if content.is_none() {
            self.report(format!("`{name}` isn't declared in the DTD"));
        }
        let required = dtd.required.get(&name).map(Vec::as_slice).unwrap_or_default();
        if !required.is_empty() && self.spend(required.len().saturating_mul(attrs.len() + 1)) {
            for wanted in required {
                if self.full() {
                    break;
                }
                if !attrs.iter().any(|(k, _)| k == wanted) {
                    self.report(format!("`{name}` is missing the required attribute `{wanted}`"));
                }
            }
        }
    }

    fn content(&mut self, text: bool) {
        if let Some(element) = self.open.last_mut() {
            element.anything = true;
            element.text |= text;
        }
    }

    /// Judges the innermost element's content and closes it.
    fn end(&mut self) {
        let Some(element) = self.open.last_mut() else { return };
        let (content, text, anything) = (element.content, element.text, element.anything);
        let children = std::mem::take(&mut element.children);
        let name = element.name.clone();
        match content {
            Some(Content::Empty) if anything => self.report(format!("`{name}` should be empty")),
            Some(Content::Children(model)) => {
                if text {
                    self.report(format!("`{name}` can't contain text"));
                }
                if !self.exhausted {
                    match model.matches(&children, &mut self.scratch, &mut self.budget) {
                        Some(true) => {}
                        Some(false) => {
                            let found = if children.is_empty() { "nothing".to_string() } else { children.join(", ") };
                            self.report(format!("`{name}` contains {found}; the DTD asks for {}", model.shown));
                        }
                        None => self.give_up(),
                    }
                }
            }
            _ => {}
        }
        self.open.pop();
    }
}

fn read(check: &mut Check<'_>, xml: &str) -> Result<(), Error> {
    let mut opts = Options::default().strict();
    opts.limits.max_input = 16 << 20;
    opts.limits.max_elements = 100_000;
    opts.limits.max_attrs_total = 1_000_000;
    if xml.len() > opts.limits.max_input {
        return Err(Error::TooLarge(opts.limits.max_input));
    }
    let mut reader = Reader::new(opts, xml.as_bytes(), Some(xml), Want { comments: true, pis: true, outside: false, names: false });
    let mut elements = 0;
    while let Some(token) = reader.next()? {
        match token {
            Token::Start { name, attrs, empty } => {
                elements += 1;
                if elements > opts.limits.max_elements {
                    return Err(Error::TooManyElements(opts.limits.max_elements));
                }
                check.start(name, &attrs);
                if empty {
                    check.end();
                }
            }
            Token::End(_) => check.end(),
            Token::Text { text, had_ref } => check.content(had_ref || !is_blank(&text)),
            Token::CData(_) => check.content(true),
            Token::Comment(_) | Token::Pi { .. } => check.content(false),
        }
    }
    if elements == 0 {
        return Err(Error::NoRoot);
    }
    Ok(())
}

/// Checks a document against the DTD; no problems means it is valid.
pub fn validate(dtd: &Dtd, xml: &str) -> Vec<Problem> {
    let mut check =
        Check { dtd, open: Vec::new(), problems: Vec::new(), bytes: 0, budget: MATCH_BUDGET, exhausted: false, scratch: Scratch::default() };
    match read(&mut check, xml) {
        Ok(()) => check.problems,
        Err(e) => vec![Problem { path: String::new(), message: format!("not well-formed XML: {e}") }],
    }
}
