// Rebuild the Nodalia masters from Foundation Arco 1.250. Needs node, sharp, python3 and fontTools.
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp');
const {execFileSync}=require('node:child_process');
const fonts=path.resolve(process.argv[2]||'../../../fonts/nodalia-arco');
const [n,...word]=JSON.parse(execFileSync('python3',['-c',`
import json,sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
out=[]
for font,chars in [('ExtraBold','n'),('Bold','nodalia')]:
 f=TTFont(sys.argv[1]+'/NodaliaArco-'+font+'.ttf')
 assert f['head'].fontRevision==1.25
 gs=f.getGlyphSet()
 for c in chars:
  g=gs[f.getBestCmap()[ord(c)]]
  p=SVGPathPen(gs);b=BoundsPen(gs);g.draw(p);g.draw(b)
  out.append([p.getCommands(),g.width,b.bounds])
print(json.dumps(out))
`,fonts],{encoding:'utf8'}))
process.chdir(__dirname);
const ink='#0B0D13',paper='#F4F5F9',grad='url(#g)';
const defs='<defs><linearGradient id="g" x1="0" y1="1" x2="1" y2="0"><stop stop-color="#8ADBE0"/><stop offset="1" stop-color="#A79BFF"/></linearGradient></defs>';
const svg=(view,body)=>'<svg xmlns="http://www.w3.org/2000/svg" viewBox="'+view+'" role="img" aria-label="Nodalia">'+defs+body+'</svg>\n';
const round=x=>Number(x.toFixed(5));
// Split the last 160 units of the 166-unit stem, leaving a 49-unit aperture.
if(!n[0].includes('V0H401V292'))throw Error('Different Arco master')
const nd=n[0].replace('V0H401V292','V209H401V292')
function mark(color,node=grad){
 return '<g transform="translate(4.818 56) scale(.08791 -.08791)"><path fill="'+color+'" d="'+nd+'"/><rect x="401" y="0" width="166" height="160" rx="26" fill="'+node+'"/></g>'
}
const tile=(bg,fg)=>'<rect width="64" height="64" rx="15" fill="'+bg+'"/><g transform="translate(8 8) scale(.75)">'+mark(fg)+'</g>';
const tracking=[-20,1,-17,-6,3,-7,0];
let advance=0,ymax=0,ymin=0
let letters=word.map(([d,w,box],i)=>{
 const tag='<path transform="translate('+advance+')" d="'+d+'"/>';
 ymax=Math.max(ymax,box[3]);ymin=Math.min(ymin,box[1]);
 advance+=w+tracking[i];return tag
}).join('');
const scale=round(164/advance),baseline=round(32+(ymax+ymin)*scale/2);
const name=c=>'<g fill="'+c+'" transform="translate(78 '+baseline+') scale('+scale+' -'+scale+')">'+letters+'</g>';
const lockup=(fg,node=grad)=>mark(fg,node)+name(fg);
const plate=(bg,edge,fg)=>'<rect x=".5" y=".5" width="290" height="83" rx="20" fill="'+bg+'" stroke="'+edge+'"/><g transform="translate(20 10)">'+lockup(fg)+'</g>';
const set={};
function variant(key,box,content){const id='nodalia-'+key;set[id]=svg(box,content);fs.writeFileSync(id+'.svg',set[id]);}
for(const [tone,fg,bg] of [['black',ink,paper],['white',paper,ink]]){
 const black=tone==='black';
 variant('mark'+(black?'-light':''),'0 0 64 64',tile(bg,fg));
 variant('mark-bare'+(black?'-dark':''),'8 8 48 48',mark(fg));
 variant('mark-mono-'+tone,'8 8 48 48',mark(fg,fg));
 variant('name-'+tone,'77 10 167 44',name(fg));
 variant('wordmark-'+tone,'0 0 251 64',lockup(fg));
 variant('wordmark-mono-'+tone,'0 0 251 64',lockup(fg,fg));
 variant('wordmark-badge'+(black?'-light':''),'0 0 291 84',plate(bg,black?'#D9DCE3':'#2C313C',fg));
}
fs.writeFileSync('favicon.svg',set['nodalia-mark']);
fs.writeFileSync('nodalia-wordmark.svg',set['nodalia-wordmark-white']);
fs.writeFileSync('nodalia-logo.svg',set['nodalia-mark']);
const social=svg('0 0 1200 630','<rect width="1200" height="630" fill="'+ink+'"/><g transform="translate(236.05 222.2) scale(2.9)">'+lockup(paper)+'</g>');
fs.writeFileSync('nodalia-social-card.svg',social);
const png=(s,w,h)=>sharp(Buffer.from(s),{density:800}).resize(w,h).png().toBuffer();
(async()=>{
 for(const [key,doc] of Object.entries(set)){
  const square=key.startsWith('nodalia-mark');
  fs.mkdirSync('png/'+key,{recursive:true});
  for(const size of (square?[16,32,48,64,128,256,512,1024]:[64,128,256,512])){
   fs.writeFileSync('png/'+key+'/'+size+(square?'':'h')+'.png',await png(doc,square?size:null,size));
  }
 }
 fs.writeFileSync('png/nodalia-social-card.png',await png(social,1200,630));
 fs.writeFileSync('apple-touch-icon.png',await png(set['nodalia-mark'],180,180));
 const dims=[16,32,48,64,128,256],hdr=Buffer.alloc(6+dims.length*16);hdr[2]=1;hdr[4]=dims.length;
 let offset=hdr.length;
 const images=dims.map((sz,i)=>{const b=fs.readFileSync('png/nodalia-mark/'+sz+'.png');let p=6+i*16;hdr[p]=hdr[p+1]=sz%256;hdr[p+4]=1;hdr[p+6]=32;hdr.writeUInt32LE(b.length,p+8);hdr.writeUInt32LE(offset,p+12);offset+=b.length;return b})
 fs.writeFileSync('favicon.ico',Buffer.concat([hdr,...images]));
})().catch(err=>{console.error(err);process.exitCode=1});
