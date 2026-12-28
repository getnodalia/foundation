# SPDX-License-Identifier: OFL-1.1
from fontTools.ttLib.tables.otTables import PaintFormat as PF

def shade22(i,c,g,index,solid):
    x,y,u,v=g.xMin,g.yMin,g.xMax,g.yMax
    def line(colors):
        return dict(ColorStop=[dict(StopOffset=t,PaletteIndex=index(k),Alpha=alpha[0] if alpha else 1.) for t,k,*alpha in colors])
    def slide(a,b,d,e,colors):
        a,b,d,e=map(round,(a,b,d,e))
        return dict(Format=PF.PaintLinearGradient,ColorLine=line(colors),x0=a,y0=b,x1=d,y1=e,x2=a+b-e,y2=b+d-a)
    def across(*colors):return slide(x,v,u,v,colors)
    def down(*colors):return slide(x,v,x,y,colors)
    def glow(X,Y,W,H,*colors,fx=0,fy=0):
        cx=round(50+X*9);cy=round(800-Y*9);r=round(9*W);aspect=H/W
        p=dict(Format=PF.PaintRadialGradient,ColorLine=line(colors),x0=cx+round(fx*r),y0=cy-round(fy*r),x1=cx,y1=cy,r0=0,r1=r)
        return dict(Format=PF.PaintTransform,Paint=p,Transform=dict(xx=1.,xy=0.,yx=0.,yy=aspect,dx=0.,dy=cy*(1-aspect)))
    def oval(*colors,fx=0,fy=0):
        return glow(((x+u)*.5-50)/9,(800-(y+v)*.5)/9,(u-x)/18,(v-y)/18,*colors,fx=fx,fy=fy)
    if i==87:
        if c in ('FF7561','FF7562'):return oval((0,'FF505B',.91),(.32,'FF5252',.78),(.66,'FF6147',.47),(.87,'FF702D',.16),(1,'FF8138',0))
        if c=='FFF3B5':return glow(50,15.6,27.2,10.1,(0,'FFFCE5',1),(.4,'FFFEE9',.94),(.8,'FFF9AA',.49),(1,'FFEEAA',0))
        if c=='98735A':return down((0,'865945'),(.32,'A08272'),(.8,'AC7F65'),(1,'BA6334'))
        if c=='FDFDFB':return oval((0,'FFFEFE'),(.60,'FFFFFF'),(.83,'FAFAF9'),(.94,'E7E6E5'),(1,'CBC7C6'),fx=-.18,fy=-.08)
        if c=='130F18':return oval((0,'412836'),(.39,'1F1623'),(.86,'160F1B'),(1,'251620'),fx=-.34,fy=-.47)
        if c=='E0DEEA':return oval((0,'FFFAF8',.87),(.58,'FFFDEC',.60),(1,'FFFFFF',0))
        if c=='753318':return down((0,'B7652C'),(.37,'8A411C'),(1,'63311F'))
        if c=='683622':return down((0,'88391F'),(.26,'53252A'),(.73,'632D24'),(1,'91401F'))
        if c=='ED8429':return down((0,'B03013',.65),(1,'FE9638',0))
    if i==35:
        if c=='C55824':return oval((0,'852704',.76),(.48,'B93D00',.53),(1,'AD3C05',0))
        if c=='BE551C':return oval((0,'8F2B09',.58),(.6,'AB4305',.41),(1,'D54703',0))
        if c=='FFC944':return across((0,'CC711C'),(.16,'FFBC24'),(.49,'FFE87C'),(.65,'FFDE54'),(1,'EE8B19'))
        if c=='FAB128':return slide(561,109,631,63,[(0,'AE470D'),(.26,'FBA51C'),(.46,'FFDE5E'),(.7,'F8A924'),(1,'B8460D')])
        if c=='FFCE41':return glow(45,76,15.8,25.2,(0,'FFF295'),(.34,'FFDA46'),(.72,'FFBB23'),(.91,'F89E18'),(1,'E47917'),fx=.17,fy=-.27)
        if c=='FFDD70':return down((0,'FFF7CA'),(.5,'FFF48A',.7),(1,'FFDE75',0))
        if c=='FFE57E':return down((0,'FFF6A7',.94),(.67,'FFEE93',.25),(1,'FFEB78',0))
        if c=='F29527':return across((0,'E4800A',0),(.4,'D75B10',.9),(1,'FFAA26',.06))
        if c=='F69B27':return down((0,'8E3311'),(.7,'FD991D'),(1,'AF4A10'))
    if i==51:
        if c in ('E88B29','CE7221'):return dict(Format=PF.PaintSolid,PaletteIndex=index('943215'),Alpha=.41 if c=='E88B29' else .5)
    if i in (51,52,53) and c in ('305882','5187B2','355B85','639AC1'):
        return down((0,'86B5CE'),(.25,c),(.76,c),(1,'6194B6'))
    if 395<=i<=400:
        from hearts22 import light
        return light(i-395,c,g,glow,slide,solid)
    return None
