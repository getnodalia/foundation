//! A bounded SVG document walk that preserves geometric primitive kinds for CAD import.
//!
//! Besides geometry it resolves `<use>` references, `<style>` rules (type, class and id
//! selectors) into each shape's `stroke` and `fill`, rounded rectangles and `<text>`.
//!
//! Coordinates remain in SVG user units. Each shape carries the composed transform into
//! millimetres with the page Y axis pointing up; consumers map shapes into their own model.
use crate::path_data::{self, Point, Subpath};
use crate::simple_css::{self, StyleSheet};
use quick_xml::events::{BytesStart, Event as XmlEvent};
use quick_xml::{Reader, XmlVersion};
use std::collections::{BTreeMap, HashMap};

const MAX_DEPTH: usize = 64;
const MAX_SHAPES: usize = 500_000;
const MAX_POINTS: usize = 8_000_000;
const MAX_POLY_POINTS: usize = 100_001;
const MAX_USE_DEPTH: usize = 16;
const MAX_USES: usize = 100_000;
const MAX_TEXT_BYTES: usize = 65_536;
const SKIP: &[&[u8]] = &[
    b"defs",
    b"symbol",
    b"clipPath",
    b"mask",
    b"pattern",
    b"marker",
    b"linearGradient",
    b"radialGradient",
    b"filter",
    b"style",
    b"image",
    b"title",
    b"desc",
    b"metadata",
];
const CONTAINERS: &[&[u8]] = &[b"g", b"svg", b"a", b"switch"];

/// Input failure or resource bound.
#[derive(Debug, thiserror::Error)]
#[error("{0}")]
pub struct Error(pub String);
/// A shape's original geometry before its affine transform.
#[derive(Debug, Clone, PartialEq)]
pub enum Primitive {
    Rect {
        x: f64,
        y: f64,
        width: f64,
        height: f64,
    },
    Circle {
        center: Point,
        radius: f64,
    },
    Ellipse {
        center: Point,
        rx: f64,
        ry: f64,
    },
    Line {
        a: Point,
        b: Point,
    },
    Polyline {
        points: Vec<Point>,
        closed: bool,
    },
    Path(Vec<Subpath>),
    /// A `<text>` element: its baseline start, its content (spans joined, white space
    /// collapsed) and its font size in user units.
    Text {
        x: f64,
        y: f64,
        content: String,
        size: f64,
        anchor: Anchor,
    },
}
/// Where the text's `x` sits along its baseline (`text-anchor`).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum Anchor {
    #[default]
    Start,
    Middle,
    End,
}
/// A primitive with its layer and SVG affine matrix `[a,b,c,d,e,f]`.
#[derive(Debug, Clone, PartialEq)]
pub struct Shape {
    pub primitive: Primitive,
    pub transform: [f64; 6],
    pub layer: String,
    /// The `stroke` paint as written (`#ff0000`, `red`, `none`, `url(#g)`), after the cascade.
    pub stroke: Option<String>,
    /// The `fill` paint as written, after the cascade.
    pub fill: Option<String>,
}
/// The shapes, encountered layer names, and skipped-feature counts. `visit` streams shapes
/// to its sink, so its returned `shapes` is empty; `import` collects them.
#[derive(Debug, Default, PartialEq)]
pub struct Document {
    pub shapes: Vec<Shape>,
    pub layers: Vec<String>,
    pub skipped: BTreeMap<Skipped, usize>,
}
/// Features left out by this import. `Text` and `RoundedCorners` are read now and no longer
/// reported; they stay so callers that match every variant keep compiling.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Skipped {
    Text,
    Image,
    Use,
    Style,
    RoundedCorners,
}

fn attr(e: &BytesStart<'_>, name: &[u8]) -> Option<String> {
    for a in e.attributes() {
        let Ok(a) = a else { return None };
        if a.key.into_inner() == name {
            return a.normalized_value(XmlVersion::Explicit1_0).ok().map(|v| v.into_owned());
        }
    }
    None
}
fn hidden(e: &BytesStart<'_>) -> bool {
    attr(e, b"display").as_deref() == Some("none") || attr(e, b"style").is_some_and(|s| s.replace(' ', "").contains("display:none"))
}
fn length(s: &str) -> Option<f64> {
    let s = s.trim();
    let cut = s.find(|c: char| !(c.is_ascii_digit() || matches!(c, '.' | '-' | '+' | 'e' | 'E'))).unwrap_or(s.len());
    let (n, unit) = s.split_at(cut);
    let v: f64 = n.trim().parse().ok()?;
    if !v.is_finite() {
        return None;
    }
    Some(
        v * match unit.trim() {
            "" | "px" | "mm" => 1.0,
            "cm" => 10.0,
            "in" => 25.4,
            "pt" => 25.4 / 72.0,
            "pc" => 25.4 / 6.0,
            _ => 25.4 / 96.0,
        },
    )
}
fn num(e: &BytesStart<'_>, name: &[u8], default: f64) -> f64 {
    attr(e, name).as_deref().and_then(length).unwrap_or(default)
}
const ID: [f64; 6] = [1., 0., 0., 1., 0., 0.];
fn mul(a: [f64; 6], b: [f64; 6]) -> [f64; 6] {
    [
        a[0] * b[0] + a[2] * b[1],
        a[1] * b[0] + a[3] * b[1],
        a[0] * b[2] + a[2] * b[3],
        a[1] * b[2] + a[3] * b[3],
        a[0] * b[4] + a[2] * b[5] + a[4],
        a[1] * b[4] + a[3] * b[5] + a[5],
    ]
}
fn translate(x: f64, y: f64) -> [f64; 6] {
    [1., 0., 0., 1., x, y]
}
fn scale(x: f64, y: f64) -> [f64; 6] {
    [x, 0., 0., y, 0., 0.]
}
fn rotate(a: f64) -> [f64; 6] {
    let (s, c) = a.to_radians().sin_cos();
    [c, s, -s, c, 0., 0.]
}
fn numbers(s: &str) -> impl Iterator<Item = f64> + '_ {
    path_data::Numbers::new(s)
}
fn transform(s: &str) -> Option<[f64; 6]> {
    let mut out = None;
    let mut rest = s.trim();
    while !rest.is_empty() {
        let open = rest.find('(')?;
        let name = rest[..open].trim();
        let close = rest[open..].find(')')? + open;
        // No transform function accepts more than six arguments.
        let args: Vec<_> = numbers(&rest[open + 1..close]).take(7).collect();
        let m = match (name, args.as_slice()) {
            ("matrix", [a, b, c, d, e, f]) => [*a, *b, *c, *d, *e, *f],
            ("translate", [x]) => translate(*x, 0.),
            ("translate", [x, y]) => translate(*x, *y),
            ("scale", [x]) => scale(*x, *x),
            ("scale", [x, y]) => scale(*x, *y),
            ("rotate", [a]) => rotate(*a),
            ("rotate", [a, x, y]) => mul(mul(translate(*x, *y), rotate(*a)), translate(-x, -y)),
            ("skewX", [a]) => [1., 0., a.to_radians().tan(), 1., 0., 0.],
            ("skewY", [a]) => [1., a.to_radians().tan(), 0., 1., 0., 0.],
            _ => return None,
        };
        out = Some(out.map_or(m, |prev| mul(prev, m)));
        rest = rest[close + 1..].trim_start_matches(|c: char| c == ',' || c.is_whitespace());
    }
    out
}
fn viewport(e: &BytesStart<'_>) -> [f64; 6] {
    let vb = attr(e, b"viewBox").and_then(|raw| {
        let n: Vec<_> = numbers(&raw).take(5).collect();
        match n.as_slice() {
            [x, y, w, h] if *w > 0. && *h > 0. => Some((*x, *y, *w, *h)),
            _ => None,
        }
    });
    let root = |name: &[u8]| {
        let raw = attr(e, name)?;
        let mm = length(&raw)?;
        let unit = raw.trim().trim_start_matches(|c: char| c.is_ascii_digit() || matches!(c, '.' | '-' | '+' | 'e' | 'E')).trim();
        Some(if matches!(unit, "" | "px") { mm * 25.4 / 96. } else { mm })
    };
    let unit = match (vb, root(b"width"), root(b"height")) {
        (Some((_, _, w, _)), Some(x), _) if x > 0. => x / w,
        (Some((_, _, _, h)), _, Some(y)) if y > 0. => y / h,
        _ => 25.4 / 96.,
    };
    let (x, y, h) = vb.map_or((0., 0., 0.), |(x, y, _, h)| (x, y, h));
    [unit, 0., 0., -unit, -x * unit, (y + h) * unit]
}
fn layer_name(raw: &str) -> String {
    let s: String = raw.trim().chars().map(|c| if c.is_ascii_alphanumeric() || matches!(c, '-' | '_' | '$') { c } else { '_' }).take(128).collect();
    let s = s.trim_matches('_');
    if s.is_empty() { "SVG".into() } else { s.into() }
}
/// A layer declaration or a drawable primitive in document order.
pub enum Event {
    Layer(String),
    Shape(Shape),
}

/// The `stroke` and `fill` in force: what an element inherits from its ancestors.
#[derive(Clone, Default)]
struct Paint {
    stroke: Option<String>,
    fill: Option<String>,
    font_size: Option<f64>,
    anchor: Anchor,
}
/// A `font-size` in user units: plain numbers, `px` and `pt`; relative sizes are not resolved.
fn font_size(v: &str) -> Option<f64> {
    let v = v.trim();
    let cut = v.find(|c: char| !(c.is_ascii_digit() || matches!(c, '.' | '-' | '+' | 'e' | 'E'))).unwrap_or(v.len());
    let n: f64 = v[..cut].parse().ok().filter(|n: &f64| n.is_finite() && *n > 0.)?;
    match v[cut..].trim() {
        "" | "px" => Some(n),
        "pt" => Some(n * 4. / 3.),
        _ => None,
    }
}
/// The text being collected between `<text>` and its end tag.
struct TextRun {
    x: f64,
    y: f64,
    matrix: [f64; 6],
    paint: Paint,
    buf: String,
    depth: usize,
}
fn declare(paint: &mut Paint, key: &str, value: &str) {
    let value = value.trim();
    if value.is_empty() || value.eq_ignore_ascii_case("inherit") {
        return;
    }
    match key {
        "stroke" => paint.stroke = Some(value.into()),
        "fill" => paint.fill = Some(value.into()),
        "font-size" => paint.font_size = font_size(value).or(paint.font_size),
        "text-anchor" => {
            paint.anchor = match value {
                "middle" => Anchor::Middle,
                "end" => Anchor::End,
                "start" => Anchor::Start,
                _ => paint.anchor,
            }
        }
        _ => {}
    }
}

struct Walker<'a> {
    doc: Document,
    stack: Vec<[f64; 6]>,
    /// The paint of each open group, parallel to `stack`.
    paints: Vec<Paint>,
    sheet: Option<StyleSheet>,
    css_work: usize,
    text: Option<TextRun>,
    layer: String,
    skip: usize,
    points: usize,
    shapes: usize,
    /// The whole document, so a `<use>` can walk the slice of the element it names.
    src: &'a str,
    /// Byte range of every element that has an `id`.
    ids: HashMap<String, (usize, usize)>,
    use_depth: usize,
    /// The ranges of the elements being drawn through a `<use>`: naming one again is a cycle.
    active: Vec<(usize, usize)>,
    uses: usize,
    /// Inside a `<use>`, a `<symbol>` is drawn like a group instead of skipped.
    symbol_ok: bool,
    sink: &'a mut dyn FnMut(Event) -> Result<(), Error>,
}
impl Walker<'_> {
    fn current(&self) -> [f64; 6] {
        self.stack.last().copied().unwrap_or(ID)
    }
    fn push(&mut self, matrix: [f64; 6], paint: Paint) {
        self.stack.push(matrix);
        self.paints.push(paint);
    }
    fn pop(&mut self) {
        self.stack.pop();
        self.paints.pop();
    }
    /// The paint of an element: its parent's, then its attributes, the stylesheet rules that
    /// match it and its `style` attribute, in that order of precedence.
    fn cascade(&mut self, name: &[u8], e: &BytesStart<'_>) -> Result<Paint, Error> {
        let mut paint = self.paints.last().cloned().unwrap_or_default();
        for key in ["stroke", "fill", "font-size", "text-anchor"] {
            if let Some(v) = attr(e, key.as_bytes()) {
                declare(&mut paint, key, &v);
            }
        }
        if let Some(sheet) = &self.sheet {
            let mut matched = HashMap::new();
            let mut work = self.css_work;
            let class = attr(e, b"class").unwrap_or_default();
            let tag = String::from_utf8_lossy(name);
            sheet.apply(&tag, attr(e, b"id").as_deref(), &class, &mut matched, |n| {
                work = work.saturating_add(n);
                work <= simple_css::MAX_CSS_WORK
            });
            self.css_work = work;
            if work > simple_css::MAX_CSS_WORK {
                return Err(Error("SVG: stylesheet matching costs too much".into()));
            }
            for key in ["stroke", "fill", "font-size", "text-anchor"] {
                if let Some(v) = matched.get(key) {
                    declare(&mut paint, key, v);
                }
            }
        }
        if let Some(style) = attr(e, b"style") {
            for (k, v) in simple_css::declarations(&style) {
                declare(&mut paint, &k, &v);
            }
        }
        Ok(paint)
    }
    fn note(&mut self, what: Skipped) {
        *self.doc.skipped.entry(what).or_default() += 1;
    }
    fn skipped(name: &[u8]) -> Option<Skipped> {
        match name {
            b"image" => Some(Skipped::Image),
            _ => None,
        }
    }
    fn start(&mut self, name: &[u8], e: &BytesStart<'_>) -> Result<(), Error> {
        if self.skip > 0 {
            self.skip += 1;
            return Ok(());
        }
        if hidden(e) {
            self.skip = 1;
            return Ok(());
        }
        if name == b"text" {
            return self.begin_text(e);
        }
        let symbol = name == b"symbol" && self.symbol_ok;
        if SKIP.contains(&name) && !symbol {
            if let Some(s) = Self::skipped(name) {
                self.note(s);
            }
            self.skip = 1;
            return Ok(());
        }
        if !CONTAINERS.contains(&name) && !symbol {
            return self.element(name, e);
        }
        if name == b"svg"
            && self.stack.len() == 1
            && let Some(root) = self.stack.first_mut()
        {
            *root = viewport(e);
        }
        if name == b"g"
            && attr(e, b"inkscape:groupmode").as_deref() == Some("layer")
            && let Some(raw) = attr(e, b"inkscape:label").or_else(|| attr(e, b"id"))
        {
            let layer = layer_name(&raw);
            if layer == "0" || self.doc.layers.contains(&layer) {
                self.layer = layer;
            } else if self.doc.layers.len() < 255 {
                self.doc.layers.push(layer.clone());
                (self.sink)(Event::Layer(layer.clone()))?;
                self.layer = layer;
            }
        }
        if self.stack.len() >= MAX_DEPTH {
            return Err(Error(format!("SVG: more than {MAX_DEPTH} nested groups")));
        }
        let next = attr(e, b"transform").as_deref().and_then(transform).map_or(self.current(), |t| mul(self.current(), t));
        let paint = self.cascade(name, e)?;
        self.push(next, paint);
        Ok(())
    }
    fn begin_text(&mut self, e: &BytesStart<'_>) -> Result<(), Error> {
        let first =
            |name: &[u8]| attr(e, name).and_then(|v| v.split(|c: char| c == ',' || c.is_whitespace()).find(|t| !t.is_empty()).and_then(length));
        let matrix = attr(e, b"transform").as_deref().and_then(transform).map_or(self.current(), |t| mul(self.current(), t));
        let paint = self.cascade(b"text", e)?;
        self.text = Some(TextRun { x: first(b"x").unwrap_or(0.), y: first(b"y").unwrap_or(0.), matrix, paint, buf: String::new(), depth: 1 });
        Ok(())
    }
    /// One event while inside a `<text>`: collect its characters, count spans, emit at the end.
    fn text_event(&mut self, event: &XmlEvent<'_>) -> Result<(), Error> {
        let Some(run) = self.text.as_mut() else { return Ok(()) };
        let mut add = |piece: &str| {
            if run.buf.len() < MAX_TEXT_BYTES {
                run.buf.push_str(piece);
            }
        };
        match event {
            XmlEvent::Start(_) => run.depth += 1,
            XmlEvent::Text(t) => add(&t.decode().map_err(|e| Error(format!("SVG: {e}")))?),
            XmlEvent::CData(t) => add(&t.decode().map_err(|e| Error(format!("SVG: {e}")))?),
            XmlEvent::GeneralRef(r) => {
                let mut one = [0u8; 4];
                if let Ok(Some(c)) = r.resolve_char_ref() {
                    add(c.encode_utf8(&mut one));
                } else if let Ok(name) = r.decode() {
                    match name.as_ref() {
                        "amp" => add("&"),
                        "lt" => add("<"),
                        "gt" => add(">"),
                        "quot" => add("\""),
                        "apos" => add("'"),
                        _ => {}
                    }
                }
            }
            XmlEvent::End(_) => {
                run.depth -= 1;
                if run.depth == 0 {
                    return self.finish_text();
                }
            }
            _ => {}
        }
        Ok(())
    }
    fn finish_text(&mut self) -> Result<(), Error> {
        let Some(run) = self.text.take() else { return Ok(()) };
        let mut content = run.buf.split_whitespace().collect::<Vec<_>>().join(" ");
        if content.len() > MAX_TEXT_BYTES {
            let mut cut = MAX_TEXT_BYTES;
            while !content.is_char_boundary(cut) {
                cut -= 1;
            }
            content.truncate(cut);
        }
        if content.is_empty() {
            return Ok(());
        }
        if self.shapes >= MAX_SHAPES {
            return Err(Error(format!("SVG: more than {MAX_SHAPES} elements")));
        }
        self.shapes += 1;
        let primitive = Primitive::Text { x: run.x, y: run.y, content, size: run.paint.font_size.unwrap_or(16.), anchor: run.paint.anchor };
        (self.sink)(Event::Shape(Shape {
            primitive,
            transform: run.matrix,
            layer: self.layer.clone(),
            stroke: run.paint.stroke,
            fill: run.paint.fill,
        }))
    }
    /// Draw the element a `<use>` names, moved by the use's own transform and `x`/`y`.
    fn use_element(&mut self, e: &BytesStart<'_>) -> Result<(), Error> {
        let target = attr(e, b"href").or_else(|| attr(e, b"xlink:href"));
        let range = target.as_deref().and_then(|h| h.trim().strip_prefix('#')).and_then(|id| self.ids.get(id)).copied();
        let Some((from, to)) = range.filter(|r| self.use_depth < MAX_USE_DEPTH && !self.active.contains(r)) else {
            self.note(Skipped::Use);
            return Ok(());
        };
        self.uses += 1;
        if self.uses > MAX_USES {
            return Err(Error(format!("SVG: more than {MAX_USES} <use> expansions")));
        }
        let own = attr(e, b"transform").as_deref().and_then(transform).unwrap_or(ID);
        let at = translate(num(e, b"x", 0.), num(e, b"y", 0.));
        let paint = self.cascade(b"use", e)?;
        self.push(mul(mul(self.current(), own), at), paint);
        let (base, symbols, src) = (self.stack.len(), self.symbol_ok, self.src);
        self.use_depth += 1;
        self.active.push((from, to));
        self.symbol_ok = true;
        let result = src.get(from..to).map_or(Ok(()), |part| self.run(part, base));
        self.symbol_ok = symbols;
        self.use_depth -= 1;
        self.active.pop();
        self.stack.truncate(base - 1);
        self.paints.truncate(base - 1);
        result
    }
    /// Feed one XML fragment through the walker; groups opened inside it close back to `base`.
    fn run(&mut self, text: &str, base: usize) -> Result<(), Error> {
        let mut reader = Reader::from_str(text);
        loop {
            let event = reader.read_event().map_err(|e| Error(format!("SVG: {e}")))?;
            if self.text.is_some() && !matches!(event, XmlEvent::Eof) {
                self.text_event(&event)?;
                continue;
            }
            match event {
                XmlEvent::Start(e) => self.start(e.name().into_inner(), &e)?,
                XmlEvent::Empty(e) => self.element(e.name().into_inner(), &e)?,
                XmlEvent::End(e) => {
                    if self.skip > 0 {
                        self.skip -= 1;
                    } else if (CONTAINERS.contains(&e.name().into_inner()) || (e.name().into_inner() == b"symbol" && self.symbol_ok))
                        && self.stack.len() > base
                    {
                        self.pop();
                    }
                }
                XmlEvent::Eof => return Ok(()),
                _ => {}
            }
        }
    }
    fn element(&mut self, name: &[u8], e: &BytesStart<'_>) -> Result<(), Error> {
        if self.skip > 0 {
            return Ok(());
        }
        if SKIP.contains(&name) || hidden(e) {
            if !hidden(e)
                && let Some(s) = Self::skipped(name)
            {
                self.note(s);
            }
            return Ok(());
        }
        let p = |x, y| Point::new(num(e, x, 0.), num(e, y, 0.));
        let primitive = match name {
            b"use" => return self.use_element(e),
            b"rect" => {
                let (x, y, w, h) = (num(e, b"x", 0.), num(e, b"y", 0.), num(e, b"width", 0.), num(e, b"height", 0.));
                if w <= 0. || h <= 0. {
                    return Ok(());
                }
                let (rx, ry) = match (num(e, b"rx", 0.), num(e, b"ry", 0.)) {
                    (a, b) if a > 0. && b > 0. => (a, b),
                    (a, _) if a > 0. => (a, a),
                    (_, b) if b > 0. => (b, b),
                    _ => (0., 0.),
                };
                let (rx, ry) = (rx.min(w / 2.), ry.min(h / 2.));
                if rx > 0. && ry > 0. {
                    let d = format!(
                        "M{} {}H{}A{rx} {ry} 0 0 1 {} {}V{}A{rx} {ry} 0 0 1 {} {}H{}A{rx} {ry} 0 0 1 {} {}V{}A{rx} {ry} 0 0 1 {} {}Z",
                        x + rx,
                        y,
                        x + w - rx,
                        x + w,
                        y + ry,
                        y + h - ry,
                        x + w - rx,
                        y + h,
                        x + rx,
                        x,
                        y + h - ry,
                        y + ry,
                        x + rx,
                        y
                    );
                    Primitive::Path(path_data::parse_path(&d).map_err(|e| Error(e.to_string()))?)
                } else {
                    Primitive::Rect { x, y, width: w, height: h }
                }
            }
            b"circle" => {
                let r = num(e, b"r", 0.);
                if r <= 0. {
                    return Ok(());
                }
                Primitive::Circle { center: p(b"cx", b"cy"), radius: r }
            }
            b"ellipse" => {
                let (rx, ry) = (num(e, b"rx", 0.), num(e, b"ry", 0.));
                if rx <= 0. || ry <= 0. {
                    return Ok(());
                }
                Primitive::Ellipse { center: p(b"cx", b"cy"), rx, ry }
            }
            b"line" => Primitive::Line { a: p(b"x1", b"y1"), b: p(b"x2", b"y2") },
            b"polyline" | b"polygon" => {
                let Some(raw) = attr(e, b"points") else { return Ok(()) };
                let n: Vec<_> = numbers(&raw).take(MAX_POLY_POINTS * 2).collect();
                let pts: Vec<_> = n.as_chunks::<2>().0.iter().map(|[x, y]| Point::new(*x, *y)).collect();
                if pts.len() < 2 {
                    return Ok(());
                }
                Primitive::Polyline { points: pts, closed: name == b"polygon" }
            }
            b"path" => {
                let Some(raw) = attr(e, b"d") else { return Ok(()) };
                Primitive::Path(path_data::parse_path(&raw).map_err(|e| Error(e.to_string()))?)
            }
            _ => return Ok(()),
        };
        let cost = match &primitive {
            Primitive::Polyline { points, .. } => points.len(),
            Primitive::Path(paths) => paths.iter().map(|p| p.segs.len()).sum(),
            _ => 1,
        };
        self.points = self.points.checked_add(cost).filter(|n| *n <= MAX_POINTS).ok_or_else(|| Error("SVG: too much generated geometry".into()))?;
        if self.shapes >= MAX_SHAPES {
            return Err(Error(format!("SVG: more than {MAX_SHAPES} elements")));
        }
        let matrix = attr(e, b"transform").as_deref().and_then(transform).map_or(self.current(), |t| mul(self.current(), t));
        let paint = self.cascade(name, e)?;
        self.shapes += 1;
        (self.sink)(Event::Shape(Shape { primitive, transform: matrix, layer: self.layer.clone(), stroke: paint.stroke, fill: paint.fill }))
    }
}
/// Walk supported SVG geometry without retaining a second copy of the document's shapes.
/// The sink receives each layer before its first shape and each shape in input order.
pub fn visit(text: &str, sink: &mut dyn FnMut(Event) -> Result<(), Error>) -> Result<Document, Error> {
    let (ids, sheet, css_failed) = scan(text)?;
    let mut walker = Walker {
        doc: Document::default(),
        stack: vec![ID],
        paints: vec![Paint::default()],
        sheet,
        css_work: 0,
        text: None,
        layer: "0".into(),
        skip: 0,
        points: 0,
        shapes: 0,
        src: text,
        ids,
        use_depth: 0,
        active: Vec::new(),
        uses: 0,
        symbol_ok: false,
        sink,
    };
    if css_failed {
        walker.note(Skipped::Style);
    }
    walker.run(text, 1)?;
    Ok(walker.doc)
}
type Scan = (HashMap<String, (usize, usize)>, Option<StyleSheet>, bool);
/// One pass over the document before the walk: the byte range of every element carrying an `id`
/// (so `<use>` can find what it names) and the `<style>` sheets, which may follow what they style.
fn scan(text: &str) -> Result<Scan, Error> {
    let mut reader = Reader::from_str(text);
    reader.config_mut().trim_text(true);
    let mut ids = HashMap::new();
    let mut open: Vec<Option<(String, usize)>> = Vec::new();
    let (mut sheet, mut css, mut in_style, mut failed) = (StyleSheet::default(), String::new(), false, false);
    loop {
        let event = reader.read_event().map_err(|e| Error(format!("SVG: {e}")))?;
        let end = usize::try_from(reader.buffer_position()).unwrap_or(usize::MAX);
        let start = || text.get(..end).and_then(|t| t.rfind('<'));
        match event {
            XmlEvent::Start(e) => {
                if e.name().into_inner() == b"style" && attr(&e, b"type").is_none_or(|t| t.trim().is_empty() || t.trim() == "text/css") {
                    (in_style, css) = (true, String::new());
                }
                open.push(attr(&e, b"id").zip(start()));
            }
            XmlEvent::Empty(e) => {
                if let (Some(id), Some(from)) = (attr(&e, b"id"), start()) {
                    ids.entry(id).or_insert((from, end));
                }
            }
            XmlEvent::Text(t) if in_style => css.push_str(&t.decode().map_err(|e| Error(format!("SVG: {e}")))?),
            XmlEvent::CData(t) if in_style => css.push_str(&t.decode().map_err(|e| Error(format!("SVG: {e}")))?),
            XmlEvent::End(e) => {
                if in_style && e.name().into_inner() == b"style" {
                    in_style = false;
                    if !failed && simple_css::parse(&css, &mut sheet).is_err() {
                        (failed, sheet) = (true, StyleSheet::default());
                    }
                }
                if let Some(Some((id, from))) = open.pop() {
                    ids.entry(id).or_insert((from, end));
                }
            }
            XmlEvent::Eof => {
                sheet.index();
                return Ok((ids, (!failed).then_some(sheet), failed));
            }
            _ => {}
        }
    }
}
/// Read the supported geometry into an owned document.
pub fn import(text: &str) -> Result<Document, Error> {
    let mut shapes = Vec::new();
    let mut doc = visit(text, &mut |event| {
        if let Event::Shape(shape) = event {
            shapes.push(shape);
        }
        Ok(())
    })?;
    doc.shapes = shapes;
    Ok(doc)
}
#[cfg(test)]
mod tests {
    #![allow(clippy::unwrap_used)]
    use super::*;
    #[test]
    fn keeps_primitives_transform_layers_and_skips() {
        let svg = r##"<svg width="20mm" height="10mm" viewBox="0 0 20 10"><g inkscape:groupmode="layer" inkscape:label="cut" transform="translate(2,1)"><circle cx="3" cy="4" r="2"/><ellipse cx="1" cy="2" rx="3" ry="1"/><path d="M0 0 A1 1 0 011 1"/></g><text>x</text><use href="#x"/></svg>"##;
        let d = import(svg).unwrap();
        assert_eq!(d.layers, ["cut"]);
        assert_eq!(d.shapes.len(), 4, "the text is a shape now");
        assert_eq!(d.shapes[0].primitive, Primitive::Circle { center: Point::new(3., 4.), radius: 2. });
        assert_eq!(d.shapes[0].transform, [1., 0., 0., -1., 2., 9.]);
        assert!(matches!(d.shapes[1].primitive, Primitive::Ellipse { .. }));
        assert!(matches!(&d.shapes[2].primitive,Primitive::Path(p) if matches!(p[0].segs[0],path_data::Segment::Arc { .. })));
        assert!(matches!(&d.shapes[3].primitive, Primitive::Text { content, .. } if content == "x"));
        assert_eq!(d.skipped.get(&Skipped::Text), None);
        assert_eq!(d.skipped.get(&Skipped::Use), Some(&1));
    }
    #[test]
    fn streaming_delivers_layers_before_shapes_and_stops_on_error() {
        let s = r#"<svg><g inkscape:groupmode="layer" inkscape:label="cut"><circle r="1"/><circle r="2"/></g></svg>"#;
        let mut events = Vec::new();
        let result = visit(s, &mut |event| {
            match event {
                Event::Layer(name) => events.push(name),
                Event::Shape(_) => {
                    events.push("shape".into());
                    return Err(Error("stop".into()));
                }
            }
            Ok(())
        });
        assert!(result.is_err());
        assert_eq!(events, ["cut", "shape"]);
    }

    #[test]
    fn use_places_a_copy_of_the_referenced_element() {
        let svg = r##"<svg><defs><circle id="c" r="2"/></defs><use href="#c" x="5" y="3"/><use xlink:href="#c" transform="translate(1,1)"/></svg>"##;
        let d = import(svg).unwrap();
        assert_eq!(d.shapes.len(), 2, "one circle per use");
        assert_eq!(d.shapes[0].primitive, Primitive::Circle { center: Point::new(0., 0.), radius: 2. });
        let u = 25.4 / 96.;
        assert!((d.shapes[0].transform[4] - 5. * u).abs() < 1e-9 && (d.shapes[0].transform[5] + 3. * u).abs() < 1e-9);
        assert!((d.shapes[1].transform[4] - u).abs() < 1e-9);
        assert_eq!(d.skipped.get(&Skipped::Use), None);
    }
    #[test]
    fn use_of_a_group_symbol_or_missing_target() {
        let svg = r##"<svg><g id="a"><line x2="1"/><line x2="2"/></g><symbol id="s"><rect width="1" height="1"/></symbol><use href="#a"/><use href="#s"/><use href="#nope"/></svg>"##;
        let d = import(svg).unwrap();
        // the group is drawn once itself and once through its use; the symbol only through its use
        assert_eq!(d.shapes.len(), 2 + 2 + 1);
        assert_eq!(d.skipped.get(&Skipped::Use), Some(&1), "only the dangling reference is left out");
    }
    #[test]
    fn use_cycles_are_bounded() {
        let svg = r##"<svg><g id="a"><circle r="1"/><use href="#a"/></g><use href="#a"/></svg>"##;
        let d = import(svg).unwrap();
        assert!(d.shapes.len() < 1000);
        assert!(d.skipped.get(&Skipped::Use).is_some_and(|n| *n > 0));
    }
    #[test]
    fn rounded_rectangles_become_paths_with_four_arcs() {
        let svg =
            r#"<svg><rect x="1" y="2" width="10" height="6" rx="2"/><rect width="4" height="4" ry="1"/><rect width="4" height="4" rx="99"/></svg>"#;
        let d = import(svg).unwrap();
        assert_eq!(d.shapes.len(), 3);
        for s in &d.shapes {
            let Primitive::Path(sp) = &s.primitive else { panic!("expected a path, got {:?}", s.primitive) };
            let arcs = sp[0].segs.iter().filter(|g| matches!(g, path_data::Segment::Arc { .. })).count();
            assert_eq!(arcs, 4);
        }
        assert_eq!(d.skipped.get(&Skipped::RoundedCorners), None);
    }

    fn paints(svg: &str) -> Vec<(Option<String>, Option<String>)> {
        import(svg).unwrap().shapes.into_iter().map(|s| (s.stroke, s.fill)).collect()
    }
    fn some(a: &str, b: &str) -> (Option<String>, Option<String>) {
        (Some(a.into()), Some(b.into()))
    }
    #[test]
    fn class_rules_give_the_stroke_and_fill() {
        let svg = r#"<svg><style>.cut{stroke:#ff0000;fill:none}</style><rect class="cut" width="1" height="1"/></svg>"#;
        assert_eq!(paints(svg), [some("#ff0000", "none")]);
        assert!(!import(svg).unwrap().skipped.contains_key(&Skipped::Style));
    }
    #[test]
    fn paint_cascade_is_attribute_then_stylesheet_then_style_attribute_and_inherits() {
        let svg = r##"<svg><circle r="1" id="late" stroke="blue"/><g stroke="green" fill="#eee"><circle r="1" style="stroke:red"/><circle r="1"/><circle r="1" class="k" stroke="blue"/><circle r="1" fill="inherit"/></g>
            <style>circle#late{fill:#123} .k{stroke:orange}</style></svg>"##;
        assert_eq!(
            paints(svg),
            [
                (Some("blue".into()), Some("#123".into())),
                (Some("red".into()), Some("#eee".into())),
                some("green", "#eee"),
                some("orange", "#eee"),
                some("green", "#eee"),
            ]
        );
    }
    #[test]
    fn a_used_copy_takes_the_paint_of_its_use_and_of_its_own_rules() {
        let svg = r##"<svg><style>.c{fill:#abc}</style><defs><circle id="a" r="1" class="c"/><circle id="b" r="1"/></defs><use href="#a" stroke="green"/><use href="#b" stroke="green"/></svg>"##;
        assert_eq!(paints(svg), [some("green", "#abc"), (Some("green".into()), None)]);
    }
    #[test]
    fn a_broken_stylesheet_is_noted_and_does_not_stop_the_walk() {
        let svg = "<svg><style>{{{</style><circle r=\"1\"/></svg>";
        let d = import(svg).unwrap();
        assert_eq!(d.shapes.len(), 1);
        assert_eq!(d.shapes[0].stroke, None);
    }
    #[test]
    fn a_use_that_leads_back_to_itself_is_left_out_not_an_error() {
        let svg = r##"<svg><g id="a"><use href="#b"/><use href="#b"/><use href="#b"/></g><g id="b"><use href="#a"/><use href="#a"/><use href="#a"/><circle r="1"/></g><use href="#a"/><use href="#b"/></svg>"##;
        let d = import(svg).unwrap();
        assert!(d.shapes.len() < 100, "{}", d.shapes.len());
        assert!(d.skipped.get(&Skipped::Use).is_some_and(|n| *n > 0));
    }
    #[test]
    fn use_expansion_bombs_are_refused() {
        let mut s = String::from("<svg><g id=\"l0\"/>");
        for i in 1..12 {
            s += &format!("<g id=\"l{i}\">{}</g>", format!("<use href=\"#l{}\"/>", i - 1).repeat(10));
        }
        s += "<use href=\"#l11\"/></svg>";
        assert!(import(&s).is_err());
    }

    fn texts(svg: &str) -> Vec<(f64, f64, String, f64, Anchor)> {
        import(svg)
            .unwrap()
            .shapes
            .into_iter()
            .filter_map(|s| match s.primitive {
                Primitive::Text { x, y, content, size, anchor } => Some((x, y, content, size, anchor)),
                _ => None,
            })
            .collect()
    }
    #[test]
    fn text_is_read_with_position_size_and_joined_spans() {
        let svg = r#"<svg><text x="3 9" y="4" font-size="12">Hello <tspan>wor</tspan>ld &amp; co &#65;</text></svg>"#;
        assert_eq!(texts(svg), [(3., 4., "Hello world & co A".into(), 12., Anchor::Start)]);
        let d = import(svg).unwrap();
        assert_eq!(d.skipped.get(&Skipped::Text), None);
    }
    #[test]
    fn text_size_and_anchor_come_from_the_cascade() {
        let svg = r#"<svg><style>.t{font-size:8px;text-anchor:middle}</style><g font-size="20pt" text-anchor="end"><text class="t" y="1">a</text><text style="font-size:5">b</text><text>c</text></g><text x="1">   </text><text display="none">h</text><text/></svg>"#;
        assert_eq!(
            texts(svg),
            [(0., 1., "a".into(), 8., Anchor::Middle), (0., 0., "b".into(), 5., Anchor::End), (0., 0., "c".into(), 20. * 4. / 3., Anchor::End)]
        );
    }
    #[test]
    fn text_in_defs_is_not_drawn_and_a_used_text_is() {
        let svg = r##"<svg><defs><text id="t" x="1" y="2">in defs</text></defs><use href="#t" x="10"/></svg>"##;
        let d = import(svg).unwrap();
        assert_eq!(texts(svg).len(), 1);
        assert!((d.shapes[0].transform[4] - 10. * 25.4 / 96.).abs() < 1e-9);
    }
    #[test]
    fn text_content_is_bounded() {
        let big = "x".repeat(200_000);
        let svg = format!("<svg><text>{big}</text></svg>");
        let t = texts(&svg);
        assert_eq!(t.len(), 1);
        assert!(t[0].2.len() <= 65_536);
    }

    #[test]
    fn refuses_excessive_nesting() {
        let s = format!("<svg>{}{}</svg>", "<g>".repeat(100), "</g>".repeat(100));
        assert!(import(&s).is_err());
    }
}
