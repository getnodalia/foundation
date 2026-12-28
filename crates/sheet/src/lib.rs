//! Common types for transferring spreadsheet data between Nodalia applications.
//!
//! Grid positions start at zero. Text input is validated against the workbook
//! limits, while the formatter also accepts positions outside that grid.
//!
//! ```
//! use nodalia_sheet::{Range, quote_sheet};
//! let selection = Range::parse("$C$7:B4").unwrap();
//! assert_eq!(format!("{}!{selection}", quote_sheet("May '26")), "'May ''26'!B4:C7");
//! assert_eq!(selection.count(), 8);
//! ```
mod cells;
mod formats;
mod grid;

pub use cells::*;
pub use formats::*;
pub use grid::*;

pub mod arithmetic;
pub mod biff8;
pub mod calendar;
pub mod container;
pub mod formula;
pub mod ods;
pub mod ods_style;
pub mod recalc;
pub mod styles;
pub mod xlsb;
pub mod xlsx;
