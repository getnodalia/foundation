# SPDX-License-Identifier: MIT
"""Run with the path to a directory of 128 px PNGs from the Emoji gallery."""
import csv,sys,io
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont as RF
from reportlab.lib.colors import HexColor
# PDF text extraction needs UTF-16BE, including surrogate pairs above the BMP.
from reportlab.pdfbase import ttfonts as rl
original_cmap=rl.makeToUnicodeCMap
def proper_cmap(name,subset):
 data=original_cmap(name,subset)
 for val in subset:
  if val>0xFFFF: data=data.replace(f'<{val:X}>','<'+chr(val).encode('utf-16-be').hex().upper()+'>')
 return data
rl.makeToUnicodeCMap=proper_cmap
from fontTools.ttLib import TTFont
r=Path(__file__).resolve().parents[2]
src=r/'Pruebas/CJK'
for n,name in [('b','Arco-Bold'),('r','Arco-Regular'),('m','ArcoMono-Medium')]:
 fm.registerFont(RF(n,str(r/'Escritorio'/('Nodalia'+name+'.ttf'))))
local=list(csv.reader((src/'Regiones.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]
for lang,n in [('und','han'),('ja','jp'),('zh-Hans','zh')]:
 ft=TTFont(next(src.glob('*.ttf')))
 d={ord(ch):gl for l,ch,u,default,gl in local if l==lang}
 for table in ft['cmap'].tables:
  if table.isUnicode(): table.cmap.update(d)
 for name in ft['name'].names:
  if name.nameID==6: name.string=('ArcoProof-'+n).encode(name.getEncoding())
 buf=io.BytesIO();ft.save(buf);buf.seek(0)
 fm.registerFont(RF(n,buf))
new=Path(__file__).with_name('new.txt').read_text().strip()
assert len(set(new))==len(new)==886
W,H=454,742
c=canvas.Canvas(str(r/'Nodalia-Arco-Muestra-R21.pdf'),pagesize=(W,H),pageCompression=1)
c.setTitle('Nodalia Arco · Muestra R21')
c.setAuthor('Nodalia')
ink='#15283B';accent='#066D62';paper='#F6F7F4';muted='#50627A';line='#C9D6D7';cyan='#81E2CA'
def rect(x,y,w,h,k):
 c.setFillColor(HexColor(k));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def t(x,y,s,sz=13,f='r',k=ink,a='l'):
 c.setFillColor(HexColor(k));c.setFont(f,sz)
 width=fm.stringWidth(s,f,sz)
 assert x+width*dict(c=.5,r=0,l=1)[a]<W-4 and x-width*dict(c=.5,l=0,r=1)[a]>=4,(s,width,x)
 {'l':c.drawString,'c':c.drawCentredString,'r':c.drawRightString}[a](x,H-y,s)
def head(i,title,cat='ARCO CJK    /    0.210'):
 rect(0,0,W,H,paper)
 t(23,32,'N O D A L I A     /     R 2 1',10,'b',accent)
 t(431,32,cat,10,'m',accent,'r')
 rect(23,46,408,.7,line)
 t(23,87,title,32,'b')
 rect(23,697,408,.7,line)
 t(23,720,'Nodalia Arco    /    Muestra tipográfica',11,'r',muted)
 t(431,720,f'{i:02}   /   10',11,'m',accent,'r')
head(1,'Arco y Emoji','28   /   12   /   2026')
t(23,115,'886 caracteres Han nuevos, entre ellos 192 kanji de uso común.',13,'r',muted)
rect(0,142,W,278,ink)
t(24,171,'ARCO CJK     /     DESPEGUE INMEDIATO',11,'b',cyan)
for y,n,label in [(209,'zh','Chino simplificado'),(316,'jp','Japonés')]:
 t(24,y,label,14,'r','#D1E6EA')
 t(22,y+63,'立即起飞' if n=='zh' else '即時離陸',51,n,'#FFFFFF')
t(23,459,'Nodalia Emoji',23,'b')
t(431,459,'0.999  /  R21',11,'m',accent,'r')
t(23,483,'0087    /    Ojos más separados, mirada frontal y boca recta.',13,'r',muted)
for x,rev in [(128,20),(326,21)]:
 folder=Path(sys.argv[1]).resolve().parent/f'hero{rev}'
 c.drawImage(str(folder/'0087.png'),x-82,H-654,164,164,mask='auto')
 t(x,671,f'R{rev}',12,'m',muted if rev==20 else accent,'c')
c.showPage()
head(2,'Variantes regionales')
t(23,114,'La fuente selecciona el dibujo según el idioma del texto.',13,'r',muted)
for i,chars in enumerate(['骨令海食','琴直冷角']):
 y=147+200*i
 for j,cc in enumerate(chars):
  x=105+92*j
  t(x,y,f'U+{ord(cc):04X}',11,'m',muted,'c')
  for k,n in enumerate(['zh','jp']):
   t(x,y+76+82*k,cc,72,n,ink if k==0 else accent,'c')
   if not j:t(23,y+54+82*k,['ZH','JA'][k],12,'m',muted)
 rect(23,y+175,408,.6,line)
t(23,557,'104 formas localizadas',21,'b')
for i,s in enumerate(['21 para chino simplificado y 83 para japonés. Los caracteres','conservan su código Unicode. Para ver estas formas, el programa','debe indicar el idioma y admitir la función OpenType locl.']):
 t(23,586+20*i,s,13,'r',muted)
t(23,669,'Prueba de escritura horizontal pendiente de revisión lingüística.',12,'r',accent)
c.showPage()
lines=Path(__file__).with_name('frases21.txt').read_text().splitlines()
for j,title in enumerate(['Navegación aérea','Mantenimiento','Permisos y archivos','Transporte y tiempo']):
 head(3+j,title)
 t(23,115,'CHINO SIMPLIFICADO',10,'b',accent);t(431,115,'JAPONÉS',10,'b',accent,'r')
 for h in range(4):
  y=173+h*132
  zh,ja=lines[j*8+h*2:j*8+h*2+2]
  t(23,y,zh,26,'zh');t(431,y+48,ja,26,'jp',accent,'r')
  if h!=3:rect(23,y+78,408,.55,line)
 c.showPage()
for i in range(4):
 part=new[240*i:240*(i+1)]
 head(7+i,'Nuevos caracteres Han')
 t(23,114,'Forma predeterminada',13,'r',muted)
 if not i:
  t(23,653,'Las primeras doce filas reúnen los 192 kanji de uso común',12,'r',accent)
  t(23,671,'que faltaban en la R20.',12,'r',accent)
 t(431,114,f'{240*i+1:04} – {240*i+len(part):04}   /   0886',11,'m',accent,'r')
 for h in range(15):
  chars=part[h*16:(h+1)*16]
  if not chars: break
  y=150+h*32
  if (h//4)%2:rect(20,y-20,414,32,'#E7EFED')
  for j,ch in enumerate(chars):t(35.75+j*25.5,y,ch,22,'han',ink,'c')
 if i==3:
  t(23,517,'Cobertura por repertorio',20,'b')
  t(23,544,'Lista de referencia',12,'b',muted)
  for col,label in enumerate(['R20','R21','Total']):t([273,351,430][col],544,label,12,'b',muted,'r')
  for j,row in enumerate(list(csv.reader((src/'Repertorios.tsv').open(encoding='utf-8-sig'),delimiter='\t'))[1:]):
   y=568+j*24
   t(23,y,row[0],13);rect(23,y+8,408,.6,line)
   for col,num in enumerate([row[2],row[3],row[1]]):t([273,351,430][col],y,f'{int(num):,}'.replace(',','.'),13,'m',accent if col==1 else ink,'r')
  t(23,677,'Las listas se solapan. Las cifras indican caracteres disponibles.',12,'r',muted)
 c.showPage()
c.save()
