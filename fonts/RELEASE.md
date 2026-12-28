# Nodalia Arco 1.250 and Nodalia Emoji 1.0

The 36 static SFNTs in nodalia-manifest.txt belong to the three Arco families. The system uses Arco as sans and Arco Mono for fixed cells. Engineering uses Técnica and Mono. Install the OFL alongside the faces. The nodalia-arco crate selects UI roles in a host toolkit and leaves content fonts to the application.

All 36 faces cover modern Georgian, Latin including Vietnamese, Greek, Hebrew and modern Cyrillic. The two separate East Asian proofs are for evaluation only. Keep the system's regional CJK, Korean, complex-script and specialist fonts installed, including Noto. Do not select the proofs globally or treat their repertoire as complete.

For a rebuild start with the 36 TTFs from the Arco 1.230 parent in a separate directory. From sources/nodalia-arco run release_1240.py INPUT INTERMEDIATE WEB_TMP then release.py INTERMEDIATE DESKTOP WEB and install.py DESKTOP. Each command runs under Python. The last pass checks code points, contours, endpoints and advances for every source glyph. Install the pinned requirements, Brotli and the HarfBuzz command line utilities. The contour store uses shared components, leaving existing metrics and coordinates intact.

Emoji is a separate COLRv1 font containing 3,972 drawings. Use it with a colour-aware shaper. Keep a system fallback for missing sequences. In sources/nodalia-emoji run python3 build.py, python3 color_light.py, python3 verify.py, node test_select.mjs and ONLY_SHAPE=1 python3 verify_light.py. The release font is light/NodaliaEmoji-Regular.ttf. The COLRv0 preview has a different name. The selector test covers that compatibility preview. Ship the Unicode data notice alongside the OFL.
