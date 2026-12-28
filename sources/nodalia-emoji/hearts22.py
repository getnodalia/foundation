# SPDX-License-Identifier: OFL-1.1
"""Opposed hands, viewed obliquely from the backs. The unpainted centre stays open."""
from edition999 import tones
from art import layer as P, put as T, mix

# Each curled finger has its own outline, joint and highlight. The three
# knuckles recede behind the bridge that goes to the first fingertip.
little="M7 64C4 61 1 57 1.6 52L3 46C4 42 9 39 13 43L19 51L14 64Z"
little_in="M8 62Q2.7 57.4 3.2 52L4.6 46C5.7 42 10 42 12 45L17 53L13 63Z"
ring="M5.2 52C3.9 48 4.7 43 6 39L9 33C11 29 16 28 20 32L21 48L12 58Z"
ring_in="M6.7 51Q5.4 46 7.6 39.9L10.6 33.9C13 30 18 31 19 36L20 48L11 56Z"
middle="M9 42Q9 35 13 29L18.6 22.6C22 19 27 20 29 24L24 42L14 51Z"
middle_in="M10.5 41.5Q11 35 14.5 30L19.6 24C22.5 21 26 22 27.5 25L22 42L14 49Z"
palm="M-3.1 74.4L5.5 61Q7.1 58 8 52C8.7 45 12.2 39 15 34L22 24Q23.8 21.3 27.9 19L33.3 16C36.8 14.3 39.5 15 43.1 17.3L48.4 21.2C50.2 22.8 50.6 25.9 50 28.7C49.3 32.6 45.9 33.9 42.6 32.1L39.2 30Q36.9 28.5 34.4 30.1Q30.6 32 28.4 39C26.4 46.7 29.8 52 35.1 55.8L47.6 64.8Q50.3 66.6 50.4 71.4C50.5 76.4 47.8 79.9 42.7 78.9Q38.5 78 34.8 75.8L26.3 72.3Q20.4 70.7 18.7 74L12.2 85C7.2 86 -2.5 79.8 -3.1 74.4Z"
inside="M-1.5 74.7L7 61.6Q8.5 59 9.6 52C10.7 45 13.7 40 16.4 34.8L23.6 24.7Q25 22.4 28.5 20.6L34.1 17.6C36.9 16.2 39.6 17 42 18.8L47.3 22.7C50 25 48.8 33.7 43.7 30.6L39 27.5Q37 26.2 34 27.9Q28.9 30.2 26.6 38.6C24.4 46.9 28.1 52.9 34.2 57.2L46.7 66.4C50 68.7 49.8 78.3 43.2 77.1Q40 76.7 35.5 74.1L26.4 70.5Q19.4 67.7 17.4 73L11.5 83.3C7.8 83.5 .4 78.3 -1.5 74.7Z"
wrist="M-1.5 74.7L7 61.6Q9 58 10 50Q10 63 24.2 69.8Q19.4 67.7 17.4 73L11.5 83.3C7.8 83.5 .4 78.3 -1.5 74.7Z"
base="M19.7 69C24 63 22.5 54 26.3 47C28.5 53.3 31.7 55.5 34.2 57.2L46.7 66.4C50 68.7 49.8 78.3 43.2 77.1Q40 76.7 35.5 74.1L26.4 70.5Z"
index="M12.7 43Q14 39 16.4 34.8L23.6 24.7Q25 22.4 28.5 20.6L34.1 17.6C36.9 16.2 39.6 17 42 18.8L47.3 22.7C50 25 48.8 33.7 43.7 30.6L39 27.5Q37 26.2 34 27.9Q28.9 30.2 26.6 38.6L26 43.8Q19.4 47 12.7 43Z"
# Narrow folds mark the two distal joints. Nails wrap round the tips.
creases="M32.4 20.7Q34 22 34.3 25.4Q32.5 23 32.4 20.7Z M30 65Q30 62.6 33.6 60.9Q31.8 63.9 30 65Z M3 52Q5 53 5 55Q3.4 53.8 3 52Z M7.1 42Q9.8 43.8 9.5 46Q8.4 43.7 7.1 42Z M12 32.7Q14 32.6 15.2 34.8Q13.4 33.8 12 32.7Z"
nails="M42 20.8Q42.6 19.7 46.7 22.8Q48.2 24.1 48 26.5Q46.7 27 43 24.5Q41.3 23.2 42 20.8Z M39.3 66.1Q40 64.5 41.6 64.8L46.7 68Q47.8 70 46 72.4Q44.9 73.8 39.3 70.3Q37.6 69.3 39.3 66.1Z"
shines="M15.4 43C15.9 39 22 30.4 24.7 26.7Q27 23.7 32.9 21C29.7 25.3 25.9 26.7 22.5 35Q17 46 15.4 43Z M25 58C26 55 31.8 58 36 62L34.6 64Q28 59 25 58Z"
def hands(t,flat=False):
    e,s,m,b,l,h=tones[t]
    z=[]
    def add(n,col,d):
        z.extend(P(col if flat else f'AD2{n:03X}',d))
    for j,(edge,fill) in enumerate([(little,little_in),(ring,ring_in),(middle,middle_in)]):
        add(0,e,edge)
        add(j+1,m if j==0 else b,fill)
    add(0,e,palm)
    add(4,b,inside)
    add(5,m,wrist)
    add(6,b,base)
    add(7,b,index)
    add(8,s,creases)
    add(9,l,nails)
    add(10,l,shines)
    if not flat:
        add(14,e,"M9.8 50C10.7 44.6 16.8 31.7 24.7 23C20.8 31.3 16.5 32.7 11 54.7Z")
        add(11,h,"M17 49Q19 40 24.9 36.6Q26 40 23.4 50Q20 62 14 61Q10.4 56 17 49Z")
        add(12,s,"M17 65Q22.2 62.6 25 51.1Q25.3 61.7 20.6 65.5Z")
        add(13,h,"M5 72Q7 68 10.1 65.2Q14.1 65 15.3 69L10 78Q4 77 5 72Z")
    from fontTools.misc.transform import Transform
    z=[(col,d,Transform().translate(-1.75 if d in (little,little_in,ring,ring_in) else -1.35,0)) if d in (little,little_in,ring,ring_in,middle,middle_in) else (col,d,tr) for col,d,tr in z]
    if flat:return [p for a in z for p in [a]+T([a],mirror=True)]
    return z+T(z,mirror=True)

def light(t,c,g,glow,slide,solid):
    if not c.startswith('AD2'):return None
    j=int(c[-3:],16)
    e,s,m,b,l,h=tones[t]
    r=(g.xMax+g.xMin)>1000
    def x(a):return 100-a if r else a
    def shine(a,y,w,d,*p,fx=0,fy=0):return glow(x(a),y,w,d,*p,fx=-fx if r else fx,fy=fy)
    def line(a,y,u,v,*p):return slide(50+9*x(a),800-9*y,50+9*x(u),800-9*v,p)
    if j==0:return line(20,14,20,82,(0,mix(e,s,.62)),(.3,e),(.8,mix(e,s,.22)),(1,e))
    if j<=3:
        a,y=[(6.6,50),(11,39),(18,29)][j-1]
        return shine(a-1.6,y,6.6,9,(0,l),(.6,m),(1,s),fx=-.28,fy=-.33)
    if j==4:return shine(20,50,13,22,(0,l),(.45,b),(.8,m),(1,s),fx=-.2,fy=-.12)
    if j==5:return line(3,68,16.9,77,(0,s),(.29,b),(.56,l),(.81,m),(1,s))
    if j==6:return line(34,57.1,25,70.7,(0,s),(.11,b),(.35,l),(.6,b),(.88,m),(1,s))
    if j==7:return shine(31,26,21,21,(0,h),(.36,l),(.69,b),(.9,m),(1,m,.0),fx=-.16,fy=-.21)
    if j==8:return line(10,40,41,38,(0,e,.83),(1,e,.48))
    if j==9:return line(44,23,41,71,(0,h,.73),(.25,l,.44),(.8,h,.81),(1,l,.53))
    if j==10:return line(19,24,29,60,(0,h,.85),(.6,l,.06),(1,h,.57))
    if j==14:return shine(14,39,7.2,12,(0,s,.58),(.55,s,.24),(1,e,0))
    if j==11:return shine(19,49,6.4,11,(0,h,.62),(1,l,0))
    if j==12:return shine(22,59,3.8,7,(0,e,.45),(1,s,0))
    if j==13:return shine(10,71,5,6,(0,h,.42),(1,l,0))
