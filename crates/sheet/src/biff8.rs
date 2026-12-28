//! Excel BIFF8 record boundaries and saved cell payloads (MS-XLS).
use crate::{CellError, Value};

/// Continuation marker. Fragments stay separate as each may change string encoding.
pub const CONTINUE: u16 = 0x003c;

/// A logical BIFF record with borrowed payload fragments.
#[derive(Debug, PartialEq)]
pub struct Record<'a> {
    /// Record type from its opening header.
    pub id: u16,
    /// Payload slices, excluding headers.
    pub parts: Vec<&'a [u8]>,
}

/// A malformed BIFF record stream.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fault {
    /// Incomplete type or length field.
    Header,
    /// Declared data extends past the input.
    Payload,
    /// Too many continuations to retain.
    Fragments,
}

/// Pull reader for a Workbook stream or a worksheet substream.
pub struct Stream<'a>(&'a [u8]);

fn split(input: &[u8]) -> Result<(u16, &[u8], &[u8]), Fault> {
    let ([a, b, c, d], body) = input.split_first_chunk::<4>().ok_or(Fault::Header)?;
    let len = usize::from(u16::from_le_bytes([*c, *d]));
    let (data, rest) = body.split_at_checked(len).ok_or(Fault::Payload)?;
    Ok((u16::from_le_bytes([*a, *b]), data, rest))
}

impl<'a> Stream<'a> {
    /// Start at a sheet offset, treating positions past EOF as exhausted.
    pub fn new(input: &'a [u8], offset: usize) -> Self {
        Self(input.get(offset..).unwrap_or_default())
    }

    /// Consume a complete logical record or fail without advancing the cursor.
    pub fn read(&mut self) -> Result<Option<Record<'a>>, Fault> {
        if self.0.is_empty() {
            return Ok(None);
        }
        let (id, first, mut rest) = split(self.0)?;
        let mut parts = vec![first];
        while rest.starts_with(&CONTINUE.to_le_bytes()) {
            if parts.len() >= 65536 {
                return Err(Fault::Fragments);
            }
            let (_, body, next) = split(rest)?;
            parts.push(body);
            rest = next;
        }
        self.0 = rest;
        Ok(Some(Record { id, parts }))
    }
}

/// Decode the compressed numeric payload in RK or MULRK.
pub fn rk(word: u32) -> Value {
    let payload = word >> 2;
    let number = match word & 2 {
        0 => f64::from_bits(u64::from(payload) << 34),
        _ => f64::from((payload ^ (1 << 29)) as i32 - (1 << 29)),
    };
    match word & 1 {
        0 => Value::number(number),
        _ => Value::number(number / 100.0),
    }
}

/// BIFF error token. Unknown tokens remain distinguishable in parsed formulas.
pub fn error_code(byte: u8) -> Option<CellError> {
    const TOKENS: [u8; 8] = [0, 7, 15, 23, 29, 36, 42, 43];
    TOKENS.iter().position(|&id| byte == id).and_then(|i| CellError::ALL.get(i).copied())
}

/// Read a BoolErr record or the corresponding cached formula result.
pub fn bool_err(byte: u8, error: bool) -> Value {
    if error { Value::Error(error_code(byte).unwrap_or(CellError::NA)) } else { Value::Bool(byte != 0) }
}

/// Decode the eight-byte Formula result. None means that a STRING record follows.
/// An explicitly empty string is distinct from a missing result.
pub fn cached(bytes: [u8; 8]) -> Option<Value> {
    use Value::*;
    let [tag, _, data, _, _, _, 255, 255] = bytes else {
        return Some(Value::number(f64::from_le_bytes(bytes)));
    };
    match tag {
        0 => None,
        1 | 2 => Some(bool_err(data, tag == 2)),
        3 => Some(Value::text("")),
        _ => Some(Empty),
    }
}
