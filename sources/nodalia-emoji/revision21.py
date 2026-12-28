# SPDX-License-Identifier: OFL-1.1
"""U+1FAEA. Return to the front-facing R19 expression and isolate it from later general rules."""
import revision20 as prior
from revision11 import ident,P,T,D
notes={87:'Mirada frontal con ojos ovalados separados, pupilas pequeñas y boca recta en la parte baja'}
def distorted(a,flat):
    # Keep the original 828-unit circular face and a wide space over the mouth.
    base=a[:14]+P("FFF1A3","M28 14 Q48 4 72 14 Q75 18 67 19 Q50 21 33 19 Q25 18 28 14Z")
    assert base[0][0]=='B57C3C'
    brow=P('7B4025','M11 27 C15 18 24 13 34 14 Q37 14.5 35 17 C26 16 17 19 11 27Z')
    eye=D('CF792B',21.5,42.4,18.3,23.2)+D('95847C',21.5,42,17.8,22.2)+D('D9D9D8',21.5,42.1,16.9,21.1)+D('FFFFFE',21.5,42.3,16.2,20.2)
    iris=D('271B20',20.2,41.6,6.8,8.4)+D('150F19',20.2,41,6.3,7.9)
    lip=P('DF7824','M37 84Q33 84 33 87Q33 90.5 37 90.5Q50 91.7 63 90.5Q67 90.5 67 87Q67 84 63 84Z')+P('66331E','M37 83Q34 83 34 85.6Q34 88 37 88 Q50 89.2 63 88Q66 88 66 85.6Q66 83 63 83Q50 83.8 37 83Z')
    part=brow+eye+iris
    pair=part+T(part,mirror=True) if not flat else [x for v in part for x in ([v]+T([v],mirror=True))]
    return base+pair+lip
def extra(k,a):
    if ident(k)==87:return distorted(prior.ref.extra(k,a),False)
    return prior.extra(k,a)
def flat_master(k,a):
    if ident(k)==87:return distorted(prior.ref.flat_master(k,a),True)
    return prior.flat_master(k,a)
