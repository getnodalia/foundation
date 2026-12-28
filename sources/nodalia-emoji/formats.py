# SPDX-License-Identifier: OFL-1.1
"""Configure Brotli for the emoji font exporters."""

from fontTools.ttLib import woff2

if not woff2.haveBrotli:

    from portable import Brotli
    woff2.brotli = Brotli
    woff2.haveBrotli = True
