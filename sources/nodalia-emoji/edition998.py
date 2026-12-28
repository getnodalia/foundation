# SPDX-License-Identifier: OFL-1.1
"""100-unit source from the Estudio gallery. Only normalized sequences are keys."""
import json
from pathlib import Path
from inventory import rows
from art import layer
gallery=json.loads(Path(__file__).with_name('studio998.json').read_text())
keys=list(rows)
artworks={}
titles={}
for record in gallery:
    key=record['emoji'].replace('\ufe0f','')
    assert key==keys[record['id']-1].replace('\ufe0f','') and key not in artworks
    artworks[key]=[part for c,d in record['g'] for part in layer(c,d)]
    titles[key]=record['label']
assert len(artworks)==198
from retouch998 import extra
for k,(title,paths) in extra.items():
    assert k not in artworks
    artworks[k]=paths
    titles[k]=title
