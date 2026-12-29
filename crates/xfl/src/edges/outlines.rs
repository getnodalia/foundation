//! Ordered XFL contour assembly. The index borrows edge runs, even when
//! two fills and a stroke share one sequence of points.

use std::collections::HashMap;

use super::{Point, Segment};

/// A drawing operation in pixel coordinates.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Command {
    /// Start a contour.
    Move(Point),
    /// Draw to the given endpoint.
    Line(Point),
    /// Draw a quadratic with one control point and an endpoint.
    Quad(Point, Point),
    /// Close the current fill contour.
    Close,
}

type Run<'a, T> = (&'a [T], bool);

/// Groups the edges of one shape by style number in source order.
/// The caller controls paint order by requesting one style at a time.
pub struct StyleIndex<'a, T> {
    fills: HashMap<u32, Vec<Run<'a, T>>>,
    strokes: HashMap<u32, Vec<&'a [T]>>,
}

impl<T> Default for StyleIndex<'_, T> {
    fn default() -> Self {
        Self { fills: HashMap::new(), strokes: HashMap::new() }
    }
}

fn key(p: Point) -> (i64, i64) {
    // Match XFL endpoints on a hundredth-pixel grid, keeping original
    // coordinates for drawing and the original control point on reversal.
    ((p.x * 100.0).round() as i64, (p.y * 100.0).round() as i64)
}

fn draw(s: Segment) -> Command {
    match s.control {
        Some(q) => Command::Quad(q, s.to),
        None => Command::Line(s.to),
    }
}

impl<'a, T: Copy + Into<Segment>> StyleIndex<'a, T> {
    /// Register a run. Right-hand fills follow its original direction.
    /// Left-hand fills walk backwards, with each segment reversed.
    pub fn add(&mut self, segments: &'a [T], left: u32, right: u32, stroke: u32) {
        if !segments.is_empty() {
            self.fills.entry(right).or_default().push((segments, false));
            self.fills.entry(left).or_default().push((segments, true));
            self.strokes.entry(stroke).or_default().push(segments);
        }
    }

    /// Emit stroke runs in drawing order, moving only at discontinuities.
    pub fn stroke(&self, style: u32, mut emit: impl FnMut(Command)) {
        let Some(runs) = self.strokes.get(&style) else { return };
        let mut last = None;
        for &run in runs {
            for &item in run {
                let s = item.into();
                if last != Some(key(s.from)) {
                    emit(Command::Move(s.from));
                }
                emit(draw(s));
                last = Some(key(s.to));
            }
        }
    }

    /// Emit closed contours in first-seen order. When several segments
    /// start at the same vertex the earliest unused one wins. Broken
    /// outlines close at the last available point.
    pub fn fill(&self, style: u32, mut emit: impl FnMut(Command)) {
        let Some(runs) = self.fills.get(&style) else { return };
        // Neither sentinel can be a valid index in a vector of segments.
        const END: usize = usize::MAX;
        const USED: usize = END - 1;
        let capacity = runs.len().min(4096);
        let mut entries = Vec::with_capacity(capacity);
        let mut heads = HashMap::with_capacity(capacity.min(1024));
        // Prepend in reverse order. A vertex needs one head regardless
        // of fan-out. Each pop consumes a single link, with no rescanning.
        let mut prepend = |s: Segment| {
            let from = key(s.from);
            if from != key(s.to) {
                let next = heads.insert(from, entries.len()).unwrap_or(END);
                entries.push((s, next));
            }
        };
        for &(run, reverse) in runs.iter().rev() {
            if reverse {
                for &item in run {
                    let s = item.into();
                    prepend(Segment { from: s.to, to: s.from, control: s.control });
                }
            } else {
                for &item in run.iter().rev() {
                    prepend(item.into());
                }
            }
        }
        for i in (0..entries.len()).rev() {
            let Some(&(seed, link)) = entries.get(i) else { continue };
            if link == USED {
                continue;
            }
            let start = key(seed.from);
            emit(Command::Move(seed.from));
            let mut at = start;
            while let Some(head) = heads.get_mut(&at) {
                let Some((segment, next)) = entries.get_mut(*head) else { break };
                *head = std::mem::replace(next, USED);
                emit(draw(*segment));
                at = key(segment.to);
                if at == start {
                    break;
                }
            }
            emit(Command::Close);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::{Command, Point, StyleIndex};
    use crate::edges::parse_edge_segments;

    #[test]
    fn reversed_curve_and_disconnected_strokes() {
        let a = parse_edge_segments("!0 0[20 20 40 0");
        let b = parse_edge_segments("!40 0|0 0!60 0|80 0");
        let mut index = StyleIndex::default();
        index.add(&a, 2, 1, 7);
        index.add(&b, 0, 1, 7);
        let mut steps = Vec::new();
        index.fill(2, |c| steps.push(c));
        assert_eq!(steps, [Command::Move(Point { x: 2., y: 0. }), Command::Quad(Point { x: 1., y: 1. }, Point::default()), Command::Close]);
        steps.clear();
        index.stroke(7, |c| steps.push(c));
        assert_eq!(steps.iter().filter(|s| matches!(s, Command::Move(_))).count(), 2);
        steps.clear();
        index.fill(1, |c| steps.push(c));
        assert_eq!(steps.iter().filter(|s| **s == Command::Close).count(), 2);
    }

    #[test]
    fn coincident_endpoints_are_drained_in_source_order() {
        let a = parse_edge_segments("!0 0|20 0|0 0|0 0|40 0|0 0");
        let mut index = StyleIndex::default();
        for _ in 0..4096 {
            index.add(&a, 0, 1, 2);
        }
        let mut lines = Vec::new();
        index.fill(1, |c| {
            if let Command::Line(p) = c {
                lines.push(p.x)
            }
        });
        assert_eq!(lines, [1., 0., 2., 0.].repeat(4096));
    }
}
