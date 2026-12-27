//! The host owns I/O. Other front ends can call the same library.
use std::io::{self, Read};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut input = Vec::new();
    io::stdin()
        .take(app_core::MAX_BYTES as u64 + 1)
        .read_to_end(&mut input)?;
    let count = app_core::count(&input)?;
    println!("{count}");
    Ok(())
}
