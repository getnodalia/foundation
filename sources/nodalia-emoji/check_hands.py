# SPDX-License-Identifier: MIT
"""The same gesture keeps its projections across every skin tone."""
from revision23 import notes,base,artwork
from collections import defaultdict
groups=defaultdict(list)
for i in notes:
    if 173<=i<=468:groups[base(i)].append(i)
assert len(groups)==45 and 329 not in groups
for first,ids in groups.items():
    expected=26 if first==413 else 6
    assert len(ids)==expected
    def points(i):return [(d,t) for d,c,v,t in artwork(i)]
    assert all(points(i)==points(first) for i in ids),(first,ids)
    print(first,ids[-1],len(points(first)),'component projections match in',expected,'variants')
