use std::io::{self, Write};
use std::process::{Command, Output, Stdio};

fn run(input: &[u8]) -> io::Result<Output> {
    let mut child = Command::new(env!("CARGO_BIN_EXE_@binary@"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()?;
    let mut stdin = child
        .stdin
        .take()
        .ok_or_else(|| io::Error::other("stdin"))?;
    stdin.write_all(input)?;
    drop(stdin);
    child.wait_with_output()
}

#[test]
fn cli_reports_the_core_result_and_refuses_truncation() -> io::Result<()> {
    let output = run(b"img/map.png\r\n\nimg/icon.png\n")?;
    assert!(output.status.success());
    assert_eq!(output.stdout, b"2\n");

    let oversized = run(&vec![b'a'; app_core::MAX_BYTES + 1])?;
    assert!(!oversized.status.success());
    assert!(oversized.stdout.is_empty());
    Ok(())
}
