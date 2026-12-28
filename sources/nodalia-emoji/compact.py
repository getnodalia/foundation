# SPDX-License-Identifier: OFL-1.1
"""Schedule opaque flat fills, respecting all possible occlusions."""
from handforms import pack,extent
from itertools import groupby

def size(a):
    return sum(1 for _ in groupby(a,key=lambda x:x[0]))

def order(a):
    # Move a ready colour forward if it unlocks a long chain of layers.
    overlap=[]
    for i,(_,d,m) in enumerate(a):
        x,y,u,v=extent(d,m)
        overlap.append(sum(1<<j for j,(_,p,t) in enumerate(a[:i])
                           for X,Y,U,V in (extent(p,t),)
                           if not (X>u+1 or Y>v+1 or U<x-1 or V<y-1)))
    depth=[1]*len(a)
    for i in reversed(range(len(a))):
        for j in range(i):
            if (overlap[i]>>j)&1:depth[j]=max(depth[j],depth[i]+int(a[j][0]!=a[i][0]))
    out=[];left=(1<<len(a))-1
    while left:
        ready=[i for i,b in enumerate(overlap) if left&(1<<i) and not left&b]
        c=a[max(ready,key=lambda i:(bool(out and out[-1][0]==a[i][0]),depth[i]))][0]
        for i in ready:
            if a[i][0]==c:out.append(a[i]);left ^= 1<<i
    return out

def compact(a):
    return min((a,order(a),order(a[::-1])[::-1],pack(a[::-1])[::-1]),key=size)
