//! Proleptic Gregorian dates for spreadsheet functions and file import.
//! Day zero is 1970-01-01. Calendar arithmetic is independent of the host clock.

const ERA: i64 = 146_097;
const UNIX_ORDINAL: i64 = 719_162; // zero-based from 0001-01-01

const fn year_offsets() -> [u32; 400] {
    let mut starts = [0; 400];
    let mut i = 1;
    while i < 400 {
        let n = i as u32;
        starts[i] = 365 * n + n / 4 - n / 100;
        i += 1;
    }
    starts
}
const YEARS: [u32; 400] = year_offsets();
const MONTHS: [[u32; 13]; 2] =
    [[0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365], [0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335, 366]];

/// Gregorian leap rule, including year zero.
pub fn is_leap(year: i32) -> bool {
    year % 400 == 0 || (year % 4 == 0 && year % 100 != 0)
}

/// Days in a one-based month, or zero outside January through December.
pub fn days_in_month(year: i32, month: u32) -> u32 {
    if !(1..=12).contains(&month) {
        return 0;
    }
    let offsets = &MONTHS[usize::from(is_leap(year))];
    offsets[month as usize] - offsets[month as usize - 1]
}

/// Gregorian date to signed Unix day, rejecting invalid dates.
pub fn unix_day(year: i32, month: u32, day: u32) -> Option<i64> {
    if day == 0 || day > days_in_month(year, month) {
        return None;
    }
    let index = i64::from(year) - 1;
    let start = YEARS[index.rem_euclid(400) as usize];
    let within = MONTHS[usize::from(is_leap(year))][month as usize - 1] + day - 1;
    Some(index.div_euclid(400) * ERA + i64::from(start + within) - UNIX_ORDINAL)
}

/// Signed Unix day to Gregorian year, month and day. Only the returned year
/// saturates outside the i32 range. Month and day follow the actual cycle.
pub fn civil_from_days(days: i64) -> (i32, u32, u32) {
    // Split before adding the epoch to support both endpoints of i64.
    let shifted = days.rem_euclid(ERA) + UNIX_ORDINAL;
    let era = days.div_euclid(ERA) + shifted / ERA;
    let offset = (shifted % ERA) as u32;
    let year = YEARS.partition_point(|&start| start <= offset);
    let ordinal = offset - YEARS[year - 1];
    let months = &MONTHS[usize::from(is_leap(year as i32))];
    let month = months.partition_point(|&start| start <= ordinal);
    let absolute = era * 400 + year as i64;
    (absolute.clamp(i64::from(i32::MIN), i64::from(i32::MAX)) as i32, month as u32, ordinal - months[month - 1] + 1)
}

fn field(s: &str, width: usize) -> Option<u32> {
    (s.len() == width && s.bytes().all(|b| b.is_ascii_digit())).then(|| s.parse().ok()).flatten()
}

fn date_fields(date: &str) -> Option<(i32, u32, u32)> {
    let (year, rest) = date.split_once('-')?;
    let (month, day) = rest.split_once('-')?;
    Some((field(year, 4)? as i32, field(month, 2)?, field(day, 2)?))
}

fn serial_1900(year: i32, month: u32, day: u32) -> Option<f64> {
    if year < 1900 {
        return None;
    }
    let days = unix_day(year, month, day)? + 25_568;
    Some((days + i64::from(days >= 60)) as f64)
}

fn clock_fraction(clock: &str, require_seconds: bool) -> Option<f64> {
    let (h, rest) = clock.split_once(':')?;
    let (m, seconds) = match rest.split_once(':') {
        Some(parts) => parts,
        None if !require_seconds => (rest, "00"),
        None => return None,
    };
    let hours = field(h, 2)?;
    let minutes = field(m, 2)?;
    let whole = if let Some((whole, decimal)) = seconds.split_once('.') {
        if decimal.is_empty() || !decimal.bytes().all(|b| b.is_ascii_digit()) {
            return None;
        }
        whole
    } else {
        seconds
    };
    field(whole, 2)?;
    let seconds = seconds.parse::<f64>().ok()?;
    if hours > 23 || minutes > 59 || seconds >= 60.0 {
        return None;
    }
    Some((f64::from(hours * 3600 + minutes * 60) + seconds) / 86_400.0)
}

/// Read an unzoned ODS calendar value in the Excel 1900 system. The flag
/// distinguishes a date from an explicit time, including midnight. Serial 60
/// is reserved for Excel compatibility and cannot be expressed as a real date.
pub fn ods_date(input: &str) -> Option<(f64, bool)> {
    let (date, time) = input.split_once('T').map_or((input, None), |(d, t)| (d, Some(t)));
    let (year, month, day) = date_fields(date)?;
    let serial = serial_1900(year, month, day)?;
    match time {
        Some(t) => Some((serial + clock_fraction(t, true)?, true)),
        None => Some((serial, false)),
    }
}

// A worksheet serial holds wall time. Validate a zone suffix before dropping
// it, without applying the local machine's time zone.
fn without_zone(input: &str) -> Option<&str> {
    if let Some(bare) = input.strip_suffix('Z') {
        return Some(bare);
    }
    let Some((bare, offset)) = input.split_at_checked(input.len().saturating_sub(6)) else { return Some(input) };
    let Some(zone) = offset.strip_prefix(['+', '-']) else { return Some(input) };
    // A date alone also has a '-' six characters from the end.
    let Some((h, m)) = zone.split_once(':') else { return Some(input) };
    let (hours, minutes) = (field(h, 2)?, field(m, 2)?);
    (minutes < 60 && hours * 60 + minutes <= 14 * 60).then_some(bare)
}

/// Convert a SpreadsheetML ISO date, time or timestamp to a worksheet serial.
/// `date_1904` selects 1904-01-01 as day zero. Only the default Excel system
/// accepts its synthetic 1900-02-29. A valid Z or ±hh:mm suffix preserves
/// the displayed wall time. An absent seconds field means zero.
pub fn xlsx_date(input: &str, date_1904: bool) -> Option<f64> {
    let bare = without_zone(input.trim())?;
    let (date, time) = match bare.split_once('T') {
        Some((d, t)) => (d, Some(t)),
        None if bare.contains(':') => return clock_fraction(bare, false),
        None => (bare, None),
    };
    let (year, month, day) = date_fields(date)?;
    let serial = if date_1904 {
        if year < 1904 {
            return None;
        }
        (unix_day(year, month, day)? + 24_107) as f64
    } else if (year, month, day) == (1900, 2, 29) {
        60.0
    } else {
        serial_1900(year, month, day)?
    };
    match time {
        Some(t) => Some(serial + clock_fraction(t, false)?),
        None => Some(serial),
    }
}
