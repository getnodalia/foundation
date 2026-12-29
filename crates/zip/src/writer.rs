use std::collections::HashSet;
use std::io::{self, Write};

use super::Error;
use nodalia_deflate::Encoder;

/// How to store one document part.
#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub enum Compression {
    /// Write uncompressed bytes (e.g. the first ODF mimetype part).
    Stored,
    /// DEFLATE using the default search effort.
    Deflated,
    /// DEFLATE effort, 0 to 9. Level zero writes uncompressed blocks.
    Level(u8),
}

/// Append-only builder with reproducible timestamps and entry order.
#[derive(Default, Debug)]
pub struct Writer {
    data: Vec<u8>,
    central: Vec<u8>,
    names: HashSet<String>,
}

fn word(out: &mut Vec<u8>, value: u16) {
    out.extend_from_slice(&value.to_le_bytes());
}

fn long(out: &mut Vec<u8>, value: u64) {
    out.extend_from_slice(&(value.min(u32::MAX.into()) as u32).to_le_bytes());
}

fn wide(out: &mut Vec<u8>, value: u64) {
    out.extend_from_slice(&value.to_le_bytes());
}

fn extra(out: &mut Vec<u8>, fields: &[u64]) {
    if !fields.is_empty() {
        word(out, 1);
        word(out, (fields.len() * 8) as u16);
        for &v in fields {
            wide(out, v);
        }
    }
}

fn extra_size(fields: usize) -> u16 {
    if fields == 0 { 0 } else { (4 + 8 * fields) as u16 }
}

struct Sink<'a> {
    output: &'a mut Vec<u8>,
    encoder: Option<Encoder>,
    crc: u32,
    size: u64,
}

impl Write for Sink<'_> {
    fn write(&mut self, data: &[u8]) -> io::Result<usize> {
        self.size = self.size.checked_add(data.len() as u64).ok_or_else(|| io::Error::other("ZIP member too long"))?;
        self.crc = nodalia_inflate::extend_crc32(self.crc, data);
        if let Some(encoder) = &mut self.encoder {
            encoder.push(self.output, data);
        } else {
            self.output.extend_from_slice(data);
        }
        Ok(data.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(())
    }
}

impl Writer {
    /// Start an empty archive.
    pub fn new() -> Self {
        Self::default()
    }

    /// Append a member. Input names must be distinct and fit in the ZIP name field.
    pub fn add(&mut self, name: &str, data: &[u8], compression: Compression) -> Result<(), Error> {
        self.append(name, compression, |out, encoder| {
            if let Some(encoder) = encoder {
                encoder.finish_with(out, data);
            } else {
                out.extend_from_slice(data);
            }
            Ok((data.len() as u64, nodalia_inflate::crc32(data)))
        })
    }

    /// Serialize a member in bounded chunks, rolling back all output and the
    /// reserved name if the producer fails.
    pub fn add_with(&mut self, name: &str, compression: Compression, produce: impl FnOnce(&mut dyn Write) -> io::Result<()>) -> Result<(), Error> {
        self.append(name, compression, |out, encoder| {
            let mut sink = Sink { output: out, encoder, crc: 0, size: 0 };
            produce(&mut sink)?;
            if let Some(encoder) = sink.encoder {
                encoder.finish(sink.output);
            }
            Ok((sink.size, sink.crc))
        })
    }

    fn append(
        &mut self,
        name: &str,
        compression: Compression,
        write: impl FnOnce(&mut Vec<u8>, Option<Encoder>) -> io::Result<(u64, u32)>,
    ) -> Result<(), Error> {
        if name.is_empty() || name.len() > usize::from(u16::MAX) || name.contains('\0') {
            return Err(Error::Write("invalid ZIP name".into()));
        }
        let (method, effort) = match compression {
            Compression::Stored => (0, 0),
            Compression::Deflated => (8, 6),
            Compression::Level(n) if n <= 9 => (8, n),
            Compression::Level(_) => return Err(Error::Write("invalid compression level".into())),
        };
        if !self.names.insert(name.to_owned()) {
            return Err(Error::Write("duplicate ZIP name".into()));
        }
        let local = self.data.len();
        let out = &mut self.data;
        out.resize(local + 30, 0);
        out.extend_from_slice(name.as_bytes());
        let start = out.len();
        let encoder = (method == 8).then(|| Encoder::new(effort));
        let (size, crc) = match write(out, encoder) {
            Ok(info) => info,
            Err(e) => {
                self.names.remove(name);
                out.truncate(local);
                return Err(Error::Write(e.to_string()));
            }
        };
        let packed = (out.len() - start) as u64;
        let large = size >= 1 << 31 || packed >= u64::from(u32::MAX);
        let far = local as u64 >= u64::from(u32::MAX);
        let version: u16 = if large || far { 45 } else { 20 };
        let h = &mut out[local..local + 30];
        h[..4].copy_from_slice(b"PK\x03\x04");
        h[4..6].copy_from_slice(&version.to_le_bytes());
        h[7] = 8; // UTF-8 flag, bit 11.
        h[8] = method;
        h[12] = 33; // First representable DOS date, 1980-01-01.
        h[14..18].copy_from_slice(&crc.to_le_bytes());
        h[26..28].copy_from_slice(&(name.len() as u16).to_le_bytes());
        if large {
            h[18..26].fill(0xff);
            h[28] = 20;
            let mut extension = Vec::new();
            extra(&mut extension, &[size, packed]);
            out.splice(start..start, extension);
        } else {
            h[18..22].copy_from_slice(&(packed as u32).to_le_bytes());
            h[22..26].copy_from_slice(&(size as u32).to_le_bytes());
        }
        let central = &mut self.central;
        central.extend_from_slice(b"PK\x01\x02");
        word(central, version);
        central.extend_from_slice(&out[local + 4..local + 28]);
        let fields = [size, packed, local as u64];
        let values = &fields[if large { 0 } else { 2 }..if far { 3 } else { 2 }];
        word(central, extra_size(values.len()));
        // Comment length, disk, internal attributes, external attributes.
        central.extend_from_slice(&[0; 10]);
        long(central, local as u64);
        central.extend_from_slice(name.as_bytes());
        extra(central, values);
        Ok(())
    }

    /// Write the directory in insertion order, with ZIP64 end records if required.
    pub fn finish(mut self) -> Result<Vec<u8>, Error> {
        let start = self.data.len() as u64;
        let size = self.central.len() as u64;
        let count = self.names.len() as u64;
        self.data.try_reserve(self.central.len().saturating_add(98)).map_err(|_| Error::Limit)?;
        self.data.append(&mut self.central);
        let extended = count >= u64::from(u16::MAX) || start.max(size) >= u64::from(u32::MAX);
        footer(&mut self.data, count, size, start, extended);
        Ok(self.data)
    }
}

pub(super) fn footer(out: &mut Vec<u8>, count: u64, size: u64, offset: u64, extended: bool) {
    if extended {
        let position = out.len() as u64;
        out.extend_from_slice(b"PK\x06\x06");
        wide(out, 44);
        word(out, 45);
        word(out, 45);
        wide(out, 0);
        wide(out, count);
        wide(out, count);
        wide(out, size);
        wide(out, offset);
        out.extend_from_slice(b"PK\x06\x07");
        long(out, 0);
        wide(out, position);
        long(out, 1);
    }
    out.extend_from_slice(b"PK\x05\x06");
    long(out, 0);
    let short = count.min(u16::MAX.into()) as u16;
    word(out, short);
    word(out, short);
    long(out, size);
    long(out, offset);
    word(out, 0);
}

#[cfg(feature = "test-support")]
pub(super) fn sample(count: u64) -> Vec<u8> {
    let mut w = Writer::new();
    if count > 0 && w.add("a", &[], Compression::Stored).is_err() {
        return Vec::new();
    }
    let mut data = w.data;
    let start = data.len();
    let copies = count.min((64 << 20) / (w.central.len().max(1) as u64));
    for _ in 0..copies {
        data.extend_from_slice(&w.central);
    }
    let size = (data.len() - start) as u64;
    footer(&mut data, count, size, start as u64, true);
    // Always exercise the ZIP64 count fields, even with a small fixture.
    let n = data.len();
    data[n - 14..n - 10].fill(0xff);
    data
}

#[cfg(test)]
mod tests {
    use super::{Compression, Error, Writer};

    #[test]
    fn borrowed_and_streamed_entries_build_the_same_archive() -> Result<(), Error> {
        let data = b"RGB".repeat(90000);
        let mut direct = Writer::new();
        let mut chunks = Writer::new();
        for (i, method) in [Compression::Stored, Compression::Level(0), Compression::Deflated, Compression::Level(9)].into_iter().enumerate() {
            for (j, bytes) in [b"".as_slice(), b"hello", data.as_slice()].into_iter().enumerate() {
                let name = format!("f/{i}/{j}");
                direct.add(&name, bytes, method)?;
                chunks.add_with(&name, method, |out| {
                    for chunk in bytes.chunks(8191) {
                        out.write_all(chunk)?;
                    }
                    Ok(())
                })?;
            }
        }
        assert!(direct.finish()? == chunks.finish()?);
        Ok(())
    }

    #[test]
    fn failed_stream_can_be_replaced_with_a_borrowed_entry() -> Result<(), Error> {
        let mut direct = Writer::new();
        let mut retry = Writer::new();
        let data = vec![0x78; nodalia_deflate::BLOCK_SIZE + 1];
        for writer in [&mut direct, &mut retry] {
            writer.add("first", b"prefix", Compression::Stored)?;
        }
        let failed = retry.add_with("second", Compression::Deflated, |out| {
            out.write_all(&data)?;
            Err(std::io::Error::other("cancelled"))
        });
        assert!(failed.is_err());
        for writer in [&mut direct, &mut retry] {
            writer.add("second", b"replacement", Compression::Deflated)?;
        }
        assert!(direct.finish()? == retry.finish()?);
        Ok(())
    }
}
