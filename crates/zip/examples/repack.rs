//! Interoperability probe. Recompress a bounded archive on stdin at the
//! requested effort level, without extracting names to the filesystem.

use std::io::{self, Read, Write};

use nodalia_zip::{Archive, Compression, DuplicatePolicy, Limits, Writer};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    const CAP: u64 = 16 << 20;
    let level: u8 = std::env::args().nth(1).ok_or("missing compression level")?.parse()?;
    let mut bytes = Vec::new();
    io::stdin().lock().take(CAP + 1).read_to_end(&mut bytes)?;
    if bytes.len() as u64 > CAP {
        return Err("input too large".into());
    }
    let limits = Limits { max_entries: 256, max_total_bytes: CAP };
    let index = Archive::open_with_policy(&bytes, limits, DuplicatePolicy::Reject)?;
    if index.has_overlapping_files()? {
        return Err("overlapping members".into());
    }
    let mut source = index.clone();
    let mut output = Writer::new();
    for name in index.names() {
        let data = source.read_cow(&name, CAP)?.ok_or("missing indexed member")?;
        output.add_with(&name, Compression::Level(level), |writer| {
            for part in data.chunks(8191) {
                writer.write_all(part)?;
            }
            Ok(())
        })?;
    }
    io::stdout().lock().write_all(&output.finish()?)?;
    Ok(())
}
