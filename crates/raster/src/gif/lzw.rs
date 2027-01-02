//! GIF codes are packed low bits first, across sub-block boundaries.
use super::{Error, Input};

const CAPACITY: usize = 4096;

#[derive(Default)]
struct Bits {
    block_left: u8,
    packed: u32,
    available: u8,
}

impl Bits {
    fn code(&mut self, input: &mut Input, width: u8) -> Result<Option<usize>, Error> {
        while self.available < width {
            if self.block_left == 0 {
                self.block_left = input.byte()?;
                if self.block_left == 0 {
                    return Ok(None);
                }
            }
            self.packed |= u32::from(input.byte()?) << self.available;
            self.available += 8;
            self.block_left -= 1;
        }
        let value = self.packed & ((1 << width) - 1);
        self.packed >>= width;
        self.available -= width;
        Ok(Some(value as usize))
    }
}

pub(super) fn decode(input: &mut Input, mut remaining: usize, mut emit: impl FnMut(u8) -> Result<(), Error>) -> Result<(), Error> {
    let minimum = input.byte()?;
    if !(2..=8).contains(&minimum) {
        return Err(Error::Invalid);
    }
    let clear = 1usize << minimum;
    let end = clear + 1;
    let mut width = minimum + 1;
    let mut next = end + 1;
    let mut previous = None;
    let mut bits = Bits::default();
    // Each entry packs an earlier code above its low byte. Expand backwards without
    // recursion. A clear code makes all earlier dictionary slots inaccessible.
    let mut dictionary = [0u32; CAPACITY];
    let mut scratch = [0u8; CAPACITY];
    while let Some(code) = bits.code(input, width)? {
        if code == clear {
            width = minimum + 1;
            next = end + 1;
            previous = None;
            continue;
        }
        if code == end {
            input.take(usize::from(bits.block_left))?;
            input.skip_blocks()?;
            break;
        }
        if code > next {
            return Err(Error::Invalid);
        }
        // The encoder can refer to the entry we are just about to add.
        // In that case the new phrase is the previous one plus its first byte.
        let mut cursor = if code == next { previous.ok_or(Error::Invalid)? } else { code };
        let mut length = 0;
        while cursor > end {
            let &entry = dictionary.get(cursor).ok_or(Error::Invalid)?;
            *scratch.get_mut(length).ok_or(Error::Invalid)? = entry as u8;
            length += 1;
            cursor = (entry >> 8) as usize;
        }
        let first = cursor as u8;
        remaining = remaining.checked_sub(1 + length + usize::from(code == next)).ok_or(Error::Invalid)?;
        emit(first)?;
        for &index in scratch.get(..length).ok_or(Error::Invalid)?.iter().rev() {
            emit(index)?
        }
        if code == next {
            emit(first)?
        }
        if let Some(prefix) = previous
            && let Some(entry) = dictionary.get_mut(next)
        {
            *entry = ((prefix as u32) << 8) | u32::from(first);
            next += 1;
            if next == 1 << width && width < 12 {
                width += 1;
            }
        }
        previous = Some(code);
    }
    // Some encoders omit the end code. A terminated stream must still
    // produce the exact rectangle, with no incomplete or excess phrases.
    if remaining != 0 {
        return Err(Error::Invalid);
    }
    Ok(())
}
