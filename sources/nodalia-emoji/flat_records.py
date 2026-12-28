# SPDX-License-Identifier: MIT
"""Share whole ordered layer runs in COLR v0 without changing a paint."""
import struct
from collections import defaultdict
from fontTools.ttLib.tables.DefaultTable import DefaultTable

def shared_table(art,ids):
    # A layer run can reference any contiguous slice, including part of a
    # longer drawing. Register all starts and verify a full match, in order.
    bank=[]
    offsets=defaultdict(list)
    starts={}
    for seq in sorted({tuple(run) for run in art.values()},key=lambda v:(-len(v),v)):
        if not seq: raise ValueError('empty layer run')
        at=next((j for j in offsets[seq[0]] if tuple(bank[j:j+len(seq)])==seq),None)
        if at is None:
            at=len(bank)
            for record in seq:
                offsets[record].append(len(bank))
                bank.append(record)
        starts[seq]=at
    if len(bank)>65535:raise OverflowError(f'COLR v0 exceeds the layer record limit with {len(bank)} records')
    print(len(bank),'flat layer records,',sum(map(len,art.values()))-len(bank),'shared,',65535-len(bank),'free')
    base=b''.join(struct.pack('>HHH',ids[key],starts[tuple(run)],len(run)) for key,run in sorted(art.items(),key=lambda kv:ids[kv[0]]))
    layers=b''.join(struct.pack('>HH',ids[n],idx) for n,idx in bank)
    tab=DefaultTable('COLR')
    tab.data=struct.pack('>HHIIH',0,len(art),14,14+len(base),len(bank))+base+layers
    return tab
