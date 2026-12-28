//! BIFF12 framing for an extracted XLSB part. Every field borrows the part.
use super::Error;

type Result<T> = std::result::Result<T, Error>;

pub(super) struct Fields<'a> {
    rest: &'a [u8],
    offset: usize,
}

impl<'a> Fields<'a> {
    pub(super) fn invalid(&self, reason: &'static str) -> Error {
        Error { offset: self.offset, reason, limit: false }
    }

    pub(super) fn limit(&self, reason: &'static str) -> Error {
        Error { limit: true, ..self.invalid(reason) }
    }

    fn take(&mut self, n: usize) -> Result<&'a [u8]> {
        let (part, tail) = self.rest.split_at_checked(n).ok_or_else(|| self.invalid("truncated record or field"))?;
        self.rest = tail;
        Ok(part)
    }

    fn array<const N: usize>(&mut self) -> Result<[u8; N]> {
        let (bytes, tail) = self.rest.split_first_chunk::<N>().ok_or_else(|| self.invalid("truncated field"))?;
        self.rest = tail;
        Ok(*bytes)
    }

    pub(super) fn byte(&mut self) -> Result<u8> {
        let [v] = self.array()?;
        Ok(v)
    }

    pub(super) fn word(&mut self) -> Result<u32> {
        self.array().map(u32::from_le_bytes)
    }

    pub(super) fn number(&mut self) -> Result<f64> {
        let n = f64::from_le_bytes(self.array()?);
        n.is_finite().then_some(n).ok_or_else(|| self.invalid("nonfinite numeric value"))
    }

    pub(super) fn skip(&mut self, count: u32, width: usize) -> Result<()> {
        let n = (count as usize).checked_mul(width).ok_or_else(|| self.invalid("field size overflow"))?;
        self.take(n).map(|_| ())
    }

    pub(super) fn finish(&self) -> Result<()> {
        if self.rest.is_empty() { Ok(()) } else { Err(self.invalid("unexpected bytes after record payload")) }
    }

    fn units(&mut self, count: u32, max: u32) -> Result<&'a [u8]> {
        if count > max {
            return Err(self.limit("string length exceeds its limit"));
        }
        let size = (count as usize).checked_mul(2).ok_or_else(|| self.invalid("string length overflow"))?;
        self.take(size)
    }

    pub(super) fn relation(&mut self) -> Result<Option<String>> {
        match self.word()? {
            u32::MAX => Ok(None),
            n => {
                let bytes = self.units(n, 255)?;
                self.decode(bytes, usize::MAX).map(Some)
            }
        }
    }

    pub(super) fn wide(&mut self, max: u32) -> Result<&'a [u8]> {
        let count = self.word()?;
        self.units(count, max)
    }

    fn chars(&self, bytes: &'a [u8]) -> impl Iterator<Item = Result<char>> + 'a {
        let error = self.invalid("invalid UTF-16 string");
        let units = bytes.as_chunks::<2>().0.iter().copied().map(u16::from_le_bytes);
        char::decode_utf16(units).map(move |ch| ch.map_err(|_| error))
    }

    pub(super) fn decode(&self, bytes: &'a [u8], allowance: usize) -> Result<String> {
        let units = bytes.len() / 2;
        if units > allowance {
            return Err(self.limit("decoded text exceeds its limit"));
        }
        let mut out = String::with_capacity(units);
        for ch in self.chars(bytes) {
            let ch = ch?;
            if ch.len_utf8() > allowance - out.len() {
                return Err(self.limit("decoded text exceeds its limit"));
            }
            out.push(ch);
        }
        Ok(out)
    }

    fn runs(&mut self, width: usize) -> Result<()> {
        let count = self.word()?;
        if count > 32767 {
            return Err(self.invalid("too many string runs"));
        }
        self.skip(count, width)
    }

    pub(super) fn rich(&mut self) -> Result<&'a [u8]> {
        let flags = self.byte()?;
        let text = self.wide(32767)?;
        if flags & 1 != 0 {
            self.runs(4)?;
        }
        if flags & 2 != 0 {
            // Validate phonetic text without constructing a discarded String.
            let phonetic = self.wide(32767)?;
            for ch in self.chars(phonetic) {
                ch?;
            }
            self.runs(10)?;
            // PhRun can have trailing padding. RichStr ends both supported records.
            self.rest = &[];
        }
        Ok(text)
    }

    pub(super) fn formula_tail(&mut self) -> Result<()> {
        self.take(2)?;
        let tokens = self.word()?;
        if !(1..=16384).contains(&tokens) {
            return Err(self.invalid("invalid formula token length"));
        }
        self.skip(tokens, 1)?;
        let extra = self.word()?;
        self.skip(extra, 1)
    }
}

pub(super) struct Part<'a> {
    input: Fields<'a>,
    length: usize,
    remaining: usize,
    pub(super) skipped: bool,
}

impl<'a> Part<'a> {
    pub(super) fn new(data: &'a [u8], records: usize) -> Self {
        let input = Fields { rest: data, offset: 0 };
        Self { input, length: data.len(), remaining: records, skipped: false }
    }

    fn frame(&mut self) -> Result<(u16, Fields<'a>)> {
        let src = &mut self.input;
        src.offset = self.length - src.rest.len();
        self.remaining = self.remaining.checked_sub(1).ok_or_else(|| src.limit("part contains too many records"))?;
        let tag = src.byte()?;
        let mut id = u16::from(tag & 127);
        if tag >= 128 {
            let upper = src.byte()? & 127;
            if upper == 0 {
                return Err(src.invalid("invalid two-byte record type"));
            }
            id |= u16::from(upper) << 7;
        }
        let mut len = 0;
        for shift in [0, 7, 14, 21] {
            let group = src.byte()?;
            len |= usize::from(group & 127) << shift;
            if group < 128 {
                break;
            }
        }
        let rest = src.take(len)?;
        Ok((id, Fields { rest, offset: src.offset }))
    }

    pub(super) fn read(&mut self) -> Result<Option<(u16, Fields<'a>)>> {
        // One bit per open block. No stack allocation proportional to the input.
        let mut kinds = 0u64;
        let mut depth = 0;
        while !self.input.rest.is_empty() {
            let (id, mut body) = self.frame()?;
            match id {
                35 | 37 => {
                    if depth == 64 {
                        return Err(body.invalid("extension blocks nested too deeply"));
                    }
                    if id == 35 {
                        body.take(4)?;
                    } else {
                        let count = u16::from_le_bytes(body.array()?);
                        if count == 0 {
                            return Err(body.invalid("empty alternate-content version list"));
                        }
                        body.skip(u32::from(count), 4)?;
                    }
                    body.finish()?;
                    kinds = (kinds << 1) | u64::from(id == 37);
                    depth += 1;
                    self.skipped = true;
                }
                36 | 38 => {
                    if depth == 0 || (kinds & 1 != 0) != (id == 38) {
                        return Err(body.invalid("mismatched extension block end"));
                    }
                    body.finish()?;
                    kinds >>= 1;
                    depth -= 1;
                }
                _ if depth == 0 => return Ok(Some((id, body))),
                _ => {}
            }
        }
        if depth != 0 {
            return Err(self.eof("unterminated extension block"));
        }
        Ok(None)
    }

    pub(super) fn eof(&self, reason: &'static str) -> Error {
        Error { offset: self.length, reason, limit: false }
    }

    pub(super) fn start(&mut self, expected: u16) -> Result<()> {
        let (id, body) = self.read()?.ok_or_else(|| self.eof("missing part begin record"))?;
        if id != expected {
            return Err(body.invalid("wrong part begin record"));
        }
        body.finish()
    }

    pub(super) fn end(&mut self, body: Fields<'_>) -> Result<()> {
        body.finish()?;
        if let Some((_, extra)) = self.read()? {
            return Err(extra.invalid("records after part end"));
        }
        Ok(())
    }
}
