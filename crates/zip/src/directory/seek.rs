//! Random access for documents on disk. Keep only the directory and
//! stream a single bounded compressed range into the decoder.

use std::collections::HashMap;
use std::io::{BufReader, Read, Seek, SeekFrom};

use super::{Entry, Error, Layout, bad, footer, layout, locator, member, word};

fn io(error: std::io::Error) -> Error {
    Error::NotZip(error.to_string())
}

fn locate(source: &mut (impl Read + Seek), limit: u64) -> Result<Layout, Error> {
    let len = source.seek(SeekFrom::End(0)).map_err(io)?;
    // Include a potential locator even with the longest possible comment and tail.
    let bytes = len.min(22 + u64::from(u16::MAX) + super::MAX_TRAILING as u64 + 20);
    let offset = len - bytes;
    source.seek(SeekFrom::Start(offset)).map_err(io)?;
    let mut tail = vec![0; bytes as usize];
    source.read_exact(&mut tail).map_err(io)?;
    let (at, h) = footer(&tail)?;
    let mut block = [0; 56];
    let extension = if let Some(pos) = locator(&tail[..at])? {
        source.seek(SeekFrom::Start(pos)).map_err(io)?;
        source.read_exact(&mut block).map_err(io)?;
        Some((pos, block.as_slice()))
    } else {
        None
    };
    layout(h, offset + at as u64, extension, limit)
}

fn next_record(input: &mut impl Read, buffer: &mut Vec<u8>) -> Result<Entry<'static>, Error> {
    buffer.resize(46, 0);
    input.read_exact(buffer).map_err(io)?;
    let size = [28, 30, 32].iter().map(|&at| usize::from(word(buffer, at))).sum::<usize>();
    buffer.resize(46 + size, 0);
    input.read_exact(&mut buffer[46..]).map_err(io)?;
    let item = member(&mut buffer.as_slice())?;
    Ok(Entry {
        name: item.name.into_owned().into(),
        raw: item.raw.into_owned().into(),
        size: item.size,
        packed: item.packed,
        crc: item.crc,
        method: item.method,
        flags: item.flags,
        local: item.local,
    })
}

/// Index a seekable document without copying the entire archive into RAM.
/// Names must be unique. Each read is limited independently by the caller.
pub struct SeekArchive<R> {
    source: R,
    entries: Vec<Entry<'static>>,
    index: HashMap<String, usize>,
    start: u64,
    prefix: u64,
}

impl<R: Read + Seek> SeekArchive<R> {
    /// Check the footer and entry limit first. Only the tail and directory
    /// are needed to open. Limit directory metadata to 128 MiB.
    pub fn open(mut source: R, max_entries: u64) -> Result<Self, Error> {
        let dir = locate(&mut source, max_entries)?;
        let size = dir.end - dir.start;
        if size > 128 << 20 {
            return Err(Error::Limit);
        }
        source.seek(SeekFrom::Start(dir.start)).map_err(io)?;
        let mut input = BufReader::new((&mut source).take(size));
        let mut entries = Vec::new();
        let mut index = HashMap::new();
        let mut buffer = Vec::new();
        for _ in 0..dir.count {
            let item = next_record(&mut input, &mut buffer)?;
            if index.insert(item.name.to_string(), entries.len()).is_some() {
                return Err(Error::NotZip("duplicate ZIP member".into()));
            }
            entries.push(item);
        }
        if !input.buffer().is_empty() || input.get_ref().limit() != 0 {
            return Err(bad());
        }
        Ok(Self { source, entries, index, start: dir.start, prefix: dir.prefix })
    }

    /// Check an exact name without accessing its payload.
    pub fn contains(&self, name: &str) -> bool {
        self.index.contains_key(name)
    }

    /// Return names in central directory order.
    pub fn names(&self) -> Vec<String> {
        self.entries.iter().map(|item| item.name.to_string()).collect()
    }

    fn find(&self, name: &str) -> Option<&Entry<'static>> {
        self.entries.get(*self.index.get(name)?)
    }

    /// Size after decoding, as declared by the directory.
    pub fn declared_size(&self, name: &str) -> Option<u64> {
        Some(self.find(name)?.size)
    }

    /// Size of the compressed member on disk.
    pub fn compressed_size(&self, name: &str) -> Option<u64> {
        Some(self.find(name)?.packed)
    }

    /// Check the size cap before seeking. Validate the local header,
    /// confine reads to the selected member and check actual size and CRC.
    pub fn read(&mut self, name: &str, max_bytes: u64) -> Result<Option<Vec<u8>>, Error> {
        let Some(&index) = self.index.get(name) else { return Ok(None) };
        let item = &self.entries[index];
        if item.size > max_bytes {
            return Err(Error::EntryTooLarge { name: name.into(), limit: max_bytes });
        }
        let offset = self.prefix.checked_add(item.local).ok_or_else(bad)?;
        let room = self.start.checked_sub(offset).and_then(|n| n.checked_sub(30)).ok_or_else(bad)?;
        let source = &mut self.source;
        source.seek(SeekFrom::Start(offset)).map_err(io)?;
        let mut local = [0; 30];
        source.read_exact(&mut local).map_err(io)?;
        item.validate(&local)?;
        let len = word(&local, 26);
        let extra = word(&local, 28);
        let available = room.checked_sub(u64::from(len) + u64::from(extra)).ok_or_else(bad)?;
        if item.packed > available || usize::from(len) != item.raw.len() {
            return Err(bad());
        }
        let mut raw = vec![0; usize::from(len)];
        source.read_exact(&mut raw).map_err(io)?;
        if raw.as_slice() != item.raw.as_ref() {
            return Err(Error::Member("ZIP name disagreement"));
        }
        source.seek(SeekFrom::Current(extra.into())).map_err(io)?;
        let mut reader = source.take(item.packed);
        let bytes = match item.method {
            0 => {
                let mut data = Vec::new();
                reader.read_to_end(&mut data).map_err(io)?;
                if data.len() as u64 != item.size || nodalia_inflate::crc32(&data) != item.crc {
                    return Err(Error::Member("stored member length or CRC mismatch"));
                }
                data
            }
            8 => nodalia_inflate::read_zip_member(BufReader::new(reader), item.size, max_bytes, item.crc).map_err(Error::Inflate)?,
            _ => return Err(Error::Member("unsupported ZIP method")),
        };
        Ok(Some(bytes))
    }
}
