#!/usr/bin/env python3
"""Compatibility entry point. Supply the directory with the two Arco 1.250 weights."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    subprocess.run(["node", str(Path(__file__).with_name("arco.cjs")), *sys.argv[1:]], check=True)
