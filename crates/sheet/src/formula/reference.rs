//! Anchors for formula printing, filling cells, moving blocks and resolving names.

use std::fmt::Write;

use super::{Anchor, RefKind};
use crate::{CellRef, MAX_COLS, MAX_ROWS, push_col};

/// Which coordinates move and how to handle the edge of the grid.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Shift {
    /// Copy or fill. An out-of-grid endpoint invalidates the reference.
    Copy,
    /// Resolve a name relative to its host, wrapping relative axes at the edges.
    DefinedName,
    /// Follow a moved block, including its fixed axes. Keep all dollar markers.
    Move,
}

impl Shift {
    fn axis(self, index: u32, fixed: bool, delta: i64, size: u32) -> Option<u32> {
        if index >= size {
            return None;
        }
        if fixed && self != Self::Move {
            return Some(index);
        }
        let base = i64::from(index);
        let limit = i64::from(size);
        if self == Self::DefinedName {
            // Reduce before adding so even i64::MAX is safe.
            return Some(((base + delta.rem_euclid(limit)) % limit) as u32);
        }
        let target = base.checked_add(delta)?;
        (0..limit).contains(&target).then_some(target as u32)
    }
}

impl Anchor {
    /// Translate a single endpoint without losing its fixed-axis flags.
    pub fn shifted(self, rows: i64, cols: i64, mode: Shift) -> Option<Self> {
        let row = mode.axis(self.row, self.row_abs, rows, MAX_ROWS)?;
        let col = mode.axis(self.col, self.col_abs, cols, MAX_COLS)?;
        Some(Self { row, col, ..self })
    }

    /// Append the A1 spelling to an existing formula buffer.
    pub fn push_a1(self, out: &mut String) {
        push_axis(out, 'C', self.col, self.col_abs, None);
        push_axis(out, 'R', self.row, self.row_abs, None);
    }

    fn append(self, out: &mut String, origin: Option<CellRef>) {
        if let Some(at) = origin {
            push_axis(out, 'R', self.row, self.row_abs, Some(at.row));
            push_axis(out, 'C', self.col, self.col_abs, Some(at.col));
        } else {
            self.push_a1(out);
        }
    }
}

fn push_axis(out: &mut String, axis: char, index: u32, fixed: bool, origin: Option<u32>) {
    if let Some(base) = origin {
        out.push(axis);
        if fixed {
            let _ = write!(out, "{}", u64::from(index) + 1);
        } else if index != base {
            let _ = write!(out, "[{}]", i64::from(index) - i64::from(base));
        }
    } else {
        if fixed {
            out.push('$');
        }
        if axis == 'C' {
            push_col(out, index);
        } else {
            let _ = write!(out, "{}", u64::from(index) + 1);
        }
    }
}

impl RefKind {
    /// Translate all endpoints in their original order, or reject the entire reference.
    pub fn shifted(&self, rows: i64, cols: i64, mode: Shift) -> Option<Self> {
        let row = |v, fixed| mode.axis(v, fixed, rows, MAX_ROWS);
        let col = |v, fixed| mode.axis(v, fixed, cols, MAX_COLS);
        Some(match *self {
            Self::Cell(a) => Self::Cell(a.shifted(rows, cols, mode)?),
            Self::Range(a, b) => Self::Range(a.shifted(rows, cols, mode)?, b.shifted(rows, cols, mode)?),
            Self::Rows(a, x, b, y) => Self::Rows(row(a, x)?, x, row(b, y)?, y),
            Self::Cols(a, x, b, y) => Self::Cols(col(a, x)?, x, col(b, y)?, y),
        })
    }

    /// Append a reference in A1 notation. Preserve repeated endpoints and trim operators.
    pub fn push_a1(&self, out: &mut String, separator: &str) {
        self.append(out, separator, None);
    }

    /// Append R1C1 notation relative to a host. Only a plain, repeated whole-axis
    /// reference collapses to a single term. A trim operator always needs both ends.
    pub fn push_r1c1(&self, out: &mut String, separator: &str, host: CellRef) {
        self.append(out, separator, Some(host));
    }

    fn append(&self, out: &mut String, sep: &str, origin: Option<CellRef>) {
        match *self {
            Self::Cell(a) => a.append(out, origin),
            Self::Range(a, b) => {
                a.append(out, origin);
                out.push_str(sep);
                b.append(out, origin);
            }
            Self::Rows(a, x, b, y) | Self::Cols(a, x, b, y) => {
                let (axis, base) = if matches!(self, Self::Rows(..)) {
                    ('R', origin.map(|at| at.row))
                } else {
                    ('C', origin.map(|at| at.col))
                };
                push_axis(out, axis, a, x, base);
                if base.is_none() || sep != ":" || (a, x) != (b, y) {
                    out.push_str(sep);
                    push_axis(out, axis, b, y, base);
                }
            }
        }
    }
}
