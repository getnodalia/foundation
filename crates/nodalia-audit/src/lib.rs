//! An append-only audit log whose entries are chained by SHA-256.
//!
//! Each entry commits to the one before it, so changing, removing or reordering an entry in the
//! middle of a log is found by [`verify`]. The log holds **metadata only**: who did what to which
//! object and how it ended. It has no field for message or task text, and every field is short.
//!
//! What this does and does not give:
//!
//! - It detects edits, deletions and reordering **inside** a stored log.
//! - It does **not** detect that the newest entries were cut off, or that the whole log was
//!   replaced by a consistent forgery, unless the caller keeps the [`Checkpoint`] returned by an
//!   earlier verification somewhere the log's writer cannot change (another machine, a printout,
//!   a signed message) and passes it back to [`verify`].
//! - It does not sign entries and does not prove who wrote them. Someone who can write the store
//!   can rebuild a whole new chain.

use std::fmt::Write as _;

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

/// A SHA-256 digest.
pub type Hash = [u8; 32];

/// The hash a log starts from, before its first entry.
pub const GENESIS: Hash = [0; 32];

/// The longest any text field may be, in bytes.
pub const FIELD_MAX: usize = 256;

/// The longest line [`import_jsonl`] accepts, in bytes.
pub const LINE_MAX: usize = 4096;

const DOMAIN: &[u8] = b"nodalia-audit/v1\0";

/// How the audited action ended.
#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Outcome {
    Success,
    Denied,
    Failed,
}

impl Outcome {
    fn tag(self) -> u8 {
        match self {
            Outcome::Success => 1,
            Outcome::Denied => 2,
            Outcome::Failed => 3,
        }
    }
}

/// What happened, without any content. `actor` and `target` are identifiers, not names or text.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Record {
    /// When it happened, in milliseconds since the Unix epoch.
    pub at_ms: i64,
    /// Who did it (an account id, a token id, `system`).
    pub actor: String,
    /// What was done (`member.removed`, `webhook.created`).
    pub action: String,
    /// What it was done to, as an identifier.
    pub target: Option<String>,
    pub outcome: Outcome,
}

/// A record placed in the chain.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Entry {
    /// Position in the log, starting at 1.
    pub seq: u64,
    pub record: Record,
    /// The hash of the entry before, as 64 hex digits (all zeros for the first).
    pub prev: String,
    /// This entry's hash, as 64 hex digits.
    pub hash: String,
}

/// A position in a log: the sequence number and hash of its newest entry. Keep one outside the
/// log's own store to notice truncation.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Checkpoint {
    pub seq: u64,
    pub hash: Hash,
}

impl Checkpoint {
    /// Before the first entry.
    pub const START: Checkpoint = Checkpoint {
        seq: 0,
        hash: GENESIS,
    };
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum AppendError {
    /// A field is longer than [`FIELD_MAX`] bytes or contains a control character.
    BadField(&'static str),
    /// The sequence number would overflow.
    Full,
}

impl std::fmt::Display for AppendError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            AppendError::BadField(name) => write!(
                f,
                "audit field `{name}` is empty, longer than {FIELD_MAX} bytes or has a control character"
            ),
            AppendError::Full => f.write_str("the audit log is full"),
        }
    }
}

impl std::error::Error for AppendError {}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum VerifyError {
    /// The entry numbered `found` came where `expected` should be.
    Sequence { expected: u64, found: u64 },
    /// The entry does not point at the hash of the one before it.
    BrokenLink { seq: u64 },
    /// The entry's content does not match its hash.
    BadHash { seq: u64 },
    /// A hash is not 64 hex digits, or a field is not allowed.
    Malformed { seq: u64 },
}

impl std::fmt::Display for VerifyError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            VerifyError::Sequence { expected, found } => {
                write!(f, "entry {found} found where {expected} was expected")
            }
            VerifyError::BrokenLink { seq } => {
                write!(f, "entry {seq} does not follow the one before")
            }
            VerifyError::BadHash { seq } => write!(f, "entry {seq} was changed"),
            VerifyError::Malformed { seq } => write!(f, "entry {seq} is malformed"),
        }
    }
}

impl std::error::Error for VerifyError {}

/// The writing end of a log: remembers where the chain stands.
#[derive(Clone, Copy, Debug)]
pub struct Log {
    head: Checkpoint,
}

impl Default for Log {
    fn default() -> Self {
        Log::new()
    }
}

impl Log {
    /// An empty log.
    pub fn new() -> Log {
        Log {
            head: Checkpoint::START,
        }
    }

    /// Continue a log whose newest entry is `head`.
    pub fn resume(head: Checkpoint) -> Log {
        Log { head }
    }

    pub fn head(&self) -> Checkpoint {
        self.head
    }

    /// Chain `record` after the newest entry. The log advances only when this succeeds.
    pub fn append(&mut self, record: Record) -> Result<Entry, AppendError> {
        check_text("actor", &record.actor)?;
        check_text("action", &record.action)?;
        if let Some(target) = &record.target {
            check_text("target", target)?;
        }
        let seq = self.head.seq.checked_add(1).ok_or(AppendError::Full)?;
        let hash = entry_hash(seq, &self.head.hash, &record);
        let entry = Entry {
            seq,
            prev: hex(&self.head.hash),
            hash: hex(&hash),
            record,
        };
        self.head = Checkpoint { seq, hash };
        Ok(entry)
    }
}

fn check_text(name: &'static str, text: &str) -> Result<(), AppendError> {
    if text.is_empty() || text.len() > FIELD_MAX || text.chars().any(char::is_control) {
        return Err(AppendError::BadField(name));
    }
    Ok(())
}

fn put(hasher: &mut Sha256, bytes: &[u8]) {
    // A length prefix keeps ("ab", "c") apart from ("a", "bc").
    let len = u32::try_from(bytes.len()).unwrap_or(u32::MAX);
    hasher.update(len.to_be_bytes());
    hasher.update(bytes);
}

fn entry_hash(seq: u64, prev: &Hash, record: &Record) -> Hash {
    let mut h = Sha256::new();
    h.update(DOMAIN);
    h.update(seq.to_be_bytes());
    h.update(prev);
    h.update(record.at_ms.to_be_bytes());
    put(&mut h, record.actor.as_bytes());
    put(&mut h, record.action.as_bytes());
    match &record.target {
        Some(t) => {
            h.update([1u8]);
            put(&mut h, t.as_bytes());
        }
        None => h.update([0u8]),
    }
    h.update([record.outcome.tag()]);
    h.finalize().into()
}

fn hex(bytes: &[u8]) -> String {
    let mut out = String::with_capacity(bytes.len() * 2);
    for b in bytes {
        // Writing to a String cannot fail.
        let _ = write!(out, "{b:02x}");
    }
    out
}

fn unhex(text: &str) -> Option<Hash> {
    if text.len() != 64 || !text.is_ascii() {
        return None;
    }
    let mut out = [0u8; 32];
    for (i, slot) in out.iter_mut().enumerate() {
        let pair = text.get(i * 2..i * 2 + 2)?;
        *slot = u8::from_str_radix(pair, 16).ok()?;
    }
    Some(out)
}

/// Check that `entries` form an unbroken chain continuing from `start`, and return the checkpoint
/// of the last one (or `start` when there are none).
///
/// Pass the checkpoint you kept from an earlier check as `start` together with the entries after
/// it, or [`Checkpoint::START`] with the whole log. To notice truncation, compare the returned
/// checkpoint with one kept outside the log.
pub fn verify(start: Checkpoint, entries: &[Entry]) -> Result<Checkpoint, VerifyError> {
    let mut at = start;
    for entry in entries {
        let expected = at
            .seq
            .checked_add(1)
            .ok_or(VerifyError::Malformed { seq: entry.seq })?;
        if entry.seq != expected {
            return Err(VerifyError::Sequence {
                expected,
                found: entry.seq,
            });
        }
        let (Some(prev), Some(stored)) = (unhex(&entry.prev), unhex(&entry.hash)) else {
            return Err(VerifyError::Malformed { seq: entry.seq });
        };
        let fields_ok = check_text("actor", &entry.record.actor).is_ok()
            && check_text("action", &entry.record.action).is_ok()
            && entry
                .record
                .target
                .as_deref()
                .is_none_or(|t| check_text("target", t).is_ok());
        if !fields_ok {
            return Err(VerifyError::Malformed { seq: entry.seq });
        }
        if prev != at.hash {
            return Err(VerifyError::BrokenLink { seq: entry.seq });
        }
        if entry_hash(entry.seq, &prev, &entry.record) != stored {
            return Err(VerifyError::BadHash { seq: entry.seq });
        }
        at = Checkpoint {
            seq: entry.seq,
            hash: stored,
        };
    }
    Ok(at)
}

/// One JSON object per line, in order, each ending with a newline.
pub fn export_jsonl(entries: &[Entry]) -> String {
    let mut out = String::new();
    for entry in entries {
        // An entry holds only strings, numbers and an enum, which always serialise.
        if let Ok(line) = serde_json::to_string(entry) {
            out.push_str(&line);
            out.push('\n');
        }
    }
    out
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ImportError {
    /// Line `line` (from 1) is longer than [`LINE_MAX`] bytes.
    LineTooLong { line: usize },
    /// Line `line` is not an entry.
    BadLine { line: usize },
}

impl std::fmt::Display for ImportError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            ImportError::LineTooLong { line } => {
                write!(f, "line {line} is longer than {LINE_MAX} bytes")
            }
            ImportError::BadLine { line } => write!(f, "line {line} is not an audit entry"),
        }
    }
}

impl std::error::Error for ImportError {}

/// Read what [`export_jsonl`] wrote. Blank lines are skipped. The chain is **not** checked here:
/// pass the result to [`verify`].
pub fn import_jsonl(text: &str) -> Result<Vec<Entry>, ImportError> {
    let mut out = Vec::new();
    for (i, line) in text.lines().enumerate() {
        let line_no = i + 1;
        if line.len() > LINE_MAX {
            return Err(ImportError::LineTooLong { line: line_no });
        }
        if line.trim().is_empty() {
            continue;
        }
        let entry: Entry =
            serde_json::from_str(line).map_err(|_| ImportError::BadLine { line: line_no })?;
        out.push(entry);
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn record(n: i64, action: &str) -> Record {
        Record {
            at_ms: 1_000 + n,
            actor: format!("user:{n}"),
            action: action.to_owned(),
            target: Some(format!("project:{n}")),
            outcome: Outcome::Success,
        }
    }

    fn chain(n: i64) -> (Log, Vec<Entry>) {
        let mut log = Log::new();
        let entries = (1..=n)
            .map(|i| log.append(record(i, "task.deleted")).unwrap())
            .collect();
        (log, entries)
    }

    #[test]
    fn a_fresh_chain_verifies_and_reports_its_head() {
        let (log, entries) = chain(5);
        let head = verify(Checkpoint::START, &entries).unwrap();
        assert_eq!(head, log.head());
        assert_eq!(head.seq, 5);
        assert_eq!(entries[0].prev, "0".repeat(64));
        assert_eq!(verify(Checkpoint::START, &[]).unwrap(), Checkpoint::START);
    }

    #[test]
    fn verification_can_continue_from_a_checkpoint() {
        let (_, entries) = chain(6);
        let mid = verify(Checkpoint::START, &entries[..3]).unwrap();
        assert!(verify(mid, &entries[3..]).is_ok());
        // The wrong starting point does not fit.
        assert_eq!(
            verify(Checkpoint::START, &entries[3..]),
            Err(VerifyError::Sequence {
                expected: 1,
                found: 4
            })
        );
    }

    #[test]
    fn a_changed_entry_is_found() {
        for field in 0..4 {
            let (_, mut entries) = chain(4);
            let r = &mut entries[1].record;
            match field {
                0 => r.actor = "user:99".into(),
                1 => r.action = "task.created".into(),
                2 => r.outcome = Outcome::Denied,
                _ => r.target = None,
            }
            assert_eq!(
                verify(Checkpoint::START, &entries),
                Err(VerifyError::BadHash { seq: 2 }),
                "field {field}"
            );
        }
        let (_, mut entries) = chain(4);
        entries[2].record.at_ms += 1;
        assert_eq!(
            verify(Checkpoint::START, &entries),
            Err(VerifyError::BadHash { seq: 3 })
        );
    }

    #[test]
    fn a_removed_or_reordered_entry_is_found() {
        let (_, mut entries) = chain(5);
        entries.remove(2);
        assert_eq!(
            verify(Checkpoint::START, &entries),
            Err(VerifyError::Sequence {
                expected: 3,
                found: 4
            })
        );
        let (_, mut entries) = chain(5);
        entries.swap(1, 2);
        assert!(matches!(
            verify(Checkpoint::START, &entries),
            Err(VerifyError::Sequence { .. })
        ));
    }

    #[test]
    fn a_renumbered_gap_still_breaks_the_link() {
        let (_, mut entries) = chain(4);
        entries.remove(1);
        for (i, e) in entries.iter_mut().enumerate() {
            e.seq = i as u64 + 1;
        }
        // The numbers are tidy again, but entry 2 now points at an entry that is not before it.
        assert!(verify(Checkpoint::START, &entries).is_err());
    }

    #[test]
    fn cutting_off_the_newest_entries_is_only_found_against_a_kept_checkpoint() {
        let (log, entries) = chain(5);
        let kept = log.head();
        let cut = &entries[..3];
        let seen = verify(Checkpoint::START, cut).unwrap();
        // The shortened log is internally fine; only the kept checkpoint shows it is behind.
        assert_ne!(seen, kept);
        assert_eq!(seen.seq, 3);
    }

    #[test]
    fn appending_resumes_from_a_checkpoint() {
        let (log, mut entries) = chain(3);
        let mut resumed = Log::resume(log.head());
        entries.push(resumed.append(record(4, "member.removed")).unwrap());
        assert_eq!(verify(Checkpoint::START, &entries).unwrap().seq, 4);
    }

    #[test]
    fn bad_fields_are_refused_and_do_not_advance_the_log() {
        let mut log = Log::new();
        let mut r = record(1, "x");
        r.actor = "a".repeat(FIELD_MAX + 1);
        assert_eq!(log.append(r), Err(AppendError::BadField("actor")));
        let mut r = record(1, "x");
        r.action = "line\nbreak".into();
        assert_eq!(log.append(r), Err(AppendError::BadField("action")));
        let mut r = record(1, "x");
        r.action.clear();
        assert_eq!(log.append(r), Err(AppendError::BadField("action")));
        let mut r = record(1, "x");
        r.target = Some("\u{7}".into());
        assert_eq!(log.append(r), Err(AppendError::BadField("target")));
        assert_eq!(log.head(), Checkpoint::START);
        assert_eq!(log.append(record(1, "x")).unwrap().seq, 1);
    }

    #[test]
    fn the_largest_sequence_number_is_a_clean_error() {
        let mut log = Log::resume(Checkpoint {
            seq: u64::MAX,
            hash: [7; 32],
        });
        assert_eq!(log.append(record(1, "x")), Err(AppendError::Full));
    }

    #[test]
    fn malformed_hashes_never_panic() {
        let (_, entries) = chain(2);
        for bad in ["", "zz", &"g".repeat(64), &"é".repeat(32), &"0".repeat(63)] {
            let mut e = entries.clone();
            e[0].hash = bad.to_owned();
            assert_eq!(
                verify(Checkpoint::START, &e),
                Err(VerifyError::Malformed { seq: 1 })
            );
            let mut e = entries.clone();
            e[1].prev = bad.to_owned();
            assert_eq!(
                verify(Checkpoint::START, &e),
                Err(VerifyError::Malformed { seq: 2 })
            );
        }
    }

    #[test]
    fn fields_are_not_confusable_across_boundaries() {
        let mut a = Log::new();
        let mut b = Log::new();
        let mut ra = record(1, "ab");
        ra.actor = "c".into();
        let mut rb = record(1, "b");
        rb.actor = "ca".into();
        assert_ne!(a.append(ra).unwrap().hash, b.append(rb).unwrap().hash);
    }

    #[test]
    fn jsonl_round_trips_and_still_verifies() {
        let (log, entries) = chain(4);
        let text = export_jsonl(&entries);
        assert_eq!(text.lines().count(), 4);
        let back = import_jsonl(&text).unwrap();
        assert_eq!(back, entries);
        assert_eq!(verify(Checkpoint::START, &back).unwrap(), log.head());
        assert_eq!(import_jsonl("\n\n").unwrap(), Vec::new());
    }

    #[test]
    fn import_refuses_garbage_and_long_lines() {
        assert_eq!(
            import_jsonl("{\"seq\":1}\n"),
            Err(ImportError::BadLine { line: 1 })
        );
        let long = format!("\n{}\n", "x".repeat(LINE_MAX + 1));
        assert_eq!(
            import_jsonl(&long),
            Err(ImportError::LineTooLong { line: 2 })
        );
    }
}
