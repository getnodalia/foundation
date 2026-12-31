# GIMP palette compatibility

The contract is the 0.1.0 package used by Ánima at Foundation revision
`d6ba152de9691955180f2938502ddbd010ef45ea`. The loader accepts at most
1 MiB of UTF-8 including a possible leading byte order mark. The first trimmed
line must say `GIMP Palette`. Keep the last palette name up to the 1,024th
usable swatch, including the space after the colon. Default to an empty name.

A swatch starts with three decimal byte values. Allow leading zeros and a plus
sign. Ignore malformed rows and comments. Collapse Unicode whitespace in labels
and preserve duplicates, blank labels, literal hashes and the word `Untitled`.
The editor handles its own default label. The Brisa sample was imported with
Ánima CLI 0.9.0.
