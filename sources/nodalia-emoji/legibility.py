# SPDX-License-Identifier: OFL-1.1
"""Role-dependent pigments for the two editions, applied before colour packing."""
from art import skins,tones,put
from studio import fit
from repairs import RIM,SIGNS
from inventory import rows
GESTURES={k.replace('\ufe0f','') for k,v in rows.items() if v[1].startswith('hand') or v[1]=='hands'}
PALE=set('💨💭🗯💬🦷🦴👀🐩🐮🐏🐑🐁🐇🐻🐦🕊🦢🪿🪶💮🌼🐚🧄🌯🥚🍿🍙🍛🍥🥛🍽🧭⏱⏲📡⚾🏐🏸🥋⛸🎲🃏🀄🥼🖱📖📃📜📄🩹📑📋📈📉🧻⚪⬜◻◽▫')|{'🐻‍❄️'.replace('\ufe0f','')}
DEEP=set('👹🦬🐋🐜🌃🌉⚽🥷🦹🧛🕵🎥📷📓🧕🧔🦸🕶🎬🕳🦱🦋')|{'🐈‍⬛','🐦‍⬛','🐻‍❄'}
# Reduce glare at the light end. Lift shadow-side planes while preserving
# local contrast against eyebrows, sockets, and overlapping fingers.
TONE={'FFD9BC':'F6CCAE','66392F':'794836','643231':'5D2F2E','8B6961':'AB7964',
      '5C332C':'68392E','885D50':'AF795E','4D2928':'542925','3E2024':'351A21',
      'EDC2A8':'E3AF94','B6796B':'975A4E','D19D89':'C08470'}
FINGERS={'AE5A20':'A4501F','E49226':'D98620','FFBA35':'FCB036','FFE17A':'FFE58C',
         'FFCB42':'FFCC47','ECAE78':'EBAC74','C98654':'CD8856','995737':'9F593B'}
PAPER={'FFFFFF':'F6FAFF','F6F7FF':'EDF3FC','FAFBFF':'EDF4FA','77859D':'526681',
       '75809B':'516785','8E9BB9':'667D98','8C9AB3':'637A9B','8190A9':'657A97',
       'C5D2E5':'B2C4DC','E5EAF6':'D9E5F2','E4E6EB':'D6E1EE','F0F1F4':'DBE6F3'}
INK={'262A35':'373E50','412838':'573D4A','362536':'503544','432A3D':'563A4A',
     '513740':'664952','42323C':'60484E','374766':'4D6281','354C80':'48649B',
     '334475':'4A6594','9CAEC8':'AEBFD5','6D5966':'856777','465675':'5F7494'}
def adjust(e,group,a):
    from edition999 import artworks as current
    if e.replace("\ufe0f","") in current:return a
    from edition998 import artworks
    if e.replace("\ufe0f","") in artworks:return a
    k=e.replace('\ufe0f','')
    p={}
    if group in ('People & Body','Component'):
        p.update(TONE)
        if k in GESTURES:
            p.update(FINGERS)
            if k.endswith(tones[-1]) and len(k)==2 and not any(c=='B37556' for c,d,m in a):
                edge=[('B37556',d,m) for c,d,m in a if c in ('66392F','3E2024','5C332C','4D2928')]
                if edge:a=fit(sum((put(edge,50+x,50+y) for x,y in [(0,1.45),(0,-1.45),(1.45,0),(-1.45,0)]),[])+a)
        if tones[-1] in k or k[0] in DEEP:p.update(INK)
    if k in RIM or k in SIGNS or k in DEEP:p.update(INK)
    if k in PALE:p.update(PAPER)
    if group=='Symbols' and k in '🚭🚯🚷🚫🚳🚱🔞📵':
        p.update({'8C9AB3':'476083','77859D':'495B75','FFCC98':'CC915E','FF5C4D':'CD2340'})
    # Contrast for isolated pale fur and thin pictograms. Avoid filling counters.
    if k in ('🦳','🐇','🐐','🐑','🐩','🪽','🕊','🦢','🪿','🌼','💮','⚾','🌬','💨','🥼','📃','📄','📑','👻','🦴','🦷','🫍'):
        key='819BBB' if k=='🫍' else '7486A1'
        edge=[(key,d,m) for c,d,m in a if c not in ('75809B','77859D')]
        a=fit(sum((put(edge,50+x,50+y) for x,y in [(0,1.55),(0,-1.55),(1.55,0),(-1.55,0)]),[])+a)
        p.update(PAPER)
    if k=='🚭':p.update({'E4E6EB':'576579','D69963':'995324'})
    if k[0]=='💂':p.update({'364460':'4B5B7B','607291':'7D91AE'})
    if k in ('🦱','👹'):p.update({'432A3D':'614356','412838':'573747','362536':'553948'})
    if group=='Flags':
        if k=="🏴‍☠":
            from art import box
            a=box("8497B3",1.8,14.8,96.4,70.4,2.4)+[(c,d,m) for c,d,m in a if c!="9CAEC8"]
        p.update({'7687A1':'627895','152E68':'1B3976','262A35':'526889' if k in ('🚩','🎌') else '252A38'})
    return [(p.get(c,c),d,m) for c,d,m in a]
