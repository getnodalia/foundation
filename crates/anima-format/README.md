# Ánima project envelopes

The reference is the 0.1.0 package at Foundation revision
`7d584fd1c6d974f2728edf467a9582f923c1cf13`. Keep the signature `anicraft`
and revision 3 for the standard writer. Emit format, version, generator,
paths and document in that order. Use two-space pretty JSON below 1 MiB of
compact UTF-8 and compact JSON otherwise. Neither layout has a terminal newline.
The editor enforces the 1 GiB file limit and selects revision 4 for mixed
armatures via `write_version`. Both writers serialize the model once. The
layout pass only touches the compact JSON emitted for small projects.

Read one JSON object. Require a signature string and an unsigned 32-bit version.
Skip unrecognized fields including generator. Decode every document immediately,
passing the most recent preceding path vector to the host. An absent table is
distinct from an empty one. Keep the last value for each repeated field, abort
on the first invalid occurrence and preserve the original error location.
The host owns the model, geometry, file extensions and version policy.
