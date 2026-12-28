# SPDX-License-Identifier: OFL-1.1
"""Export web formats, checking glyph maps, advance widths and styles after decoding."""

import subprocess
import sys
from pathlib import Path

from fontTools.ttLib import TTFont, woff2

if not woff2.haveBrotli:

    from portable import Brotli
    woff2.brotli = Brotli
    woff2.haveBrotli = True
