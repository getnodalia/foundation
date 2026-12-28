# File publication

Use `atomic_write` for bytes or `atomic_write_with` for a streaming producer such as
a ZIP writer. The producer receives a seekable file. Finish the encoder and
propagate its error inside the callback. Avoid keeping a writable clone of the
handle after the callback returns.

* Replacement follows the final symbolic link (up to 31 hops), stages next to
  the resolved target, syncs the file and renames. The parent directory flush
  on Unix is best effort. A failure before rename leaves the original alone.
  A concurrent change detected during this operation returns `WouldBlock`.
  Reload or ask the user to reconcile the document before retrying.
* Change detection compares the path and filesystem metadata before each
  rename attempt. It cannot catch edits before the operation starts, every
  change on coarse filesystems or a race between the check and rename.
  Applications requiring serialization must coordinate writers separately.
* `write_new` and `write_new_with` reject existing names including dangling
  links. If hard links are unavailable, the exclusive-create fallback copies
  into the reserved name. Readers may see that copy in progress.
* For settings and recovery select
  `WriteOptions::private()` to reject a final symlink and restrict Unix access
  on replacement too. Use `with_new_file_permissions` for creation alone.
  New documents use ordinary OS creation permissions. Private creation and
  stages for existing files request 0600 on Unix. Ordinary replacement restores the
  previous rwx bits. Ownership, special bits, extended metadata and ACLs
  do not transfer. Windows access depends on directory ACLs.
* Use a trusted directory. Cleanup runs on ordinary errors and unwinding.
  Process termination can leave a hidden `.craft_tmp` sibling or an incomplete
  exclusive fallback copy. Flush ordering alone cannot guarantee survival of
  a power failure.

The 1.0 implementation uses standard Rust I/O with a target-specific safe
fsync fallback on Apple volumes. It has no application dependencies.
