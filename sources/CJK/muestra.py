# SPDX-License-Identifier: MIT
"""Compile a standalone proof using only the embedded Nodalia fonts."""
from pathlib import Path
import base64, json, html
from fontTools.ttLib import TTFont
root=Path(__file__).resolve().parents[2]
src=root/'Pruebas/CJK'
f=next(src.glob('*.ttf'))
cm=TTFont(f).getBestCmap()
han=sorted(i for i in cm if 0x4e00<=i<=0x9fff or i==0x20b9f)
new=Path(__file__).with_name('new.txt').read_text().strip()
assert len(set(new))==886 and set(map(ord,new))<=set(han)
def font(name,path):
    return '@font-face{font-family:'+name+';font-display:swap;src:url(data:font/woff2;base64,'+base64.b64encode(path.read_bytes()).decode()+') format("woff2")}'
def a(i):return ''.join(map(chr,i))
groups=[('Nuevos Han',new),('Han anteriores',a(c for c in han if chr(c) not in new)),('Hiragana',a(range(0x3041,0x3097))),('Katakana',a(range(0x30a1,0x30fb))),('Extensiones katakana',a(range(0x31f0,0x3200))),('Zhuyin',a([*range(0x3105,0x3130),*range(0x31a0,0x31c0)]))]
pairs=[('Parque','公园','公園'),('Coche','汽车','自動車'),('Estudio','学习','勉強'),('Mundo','世界','世界'),('Caballo','马','馬'),('Pájaro','鸟','鳥'),('Papel','纸','紙'),('Lectura','读书','読書'),('Foto','照片','写真'),('Comprar','买','買う'),('Vender','卖','売る'),('Comida','饭','食事'),('Precio','价格','価格'),('Teléfono','电话','電話'),('Llegada','到达','到着'),('Estación','车站','駅'),('Bosque','森林','森林'),('Carácter','汉字','漢字'),('Nube','云','雲'),('Lluvia','雨','雨'),('Tiempo','天气','天気'),('Estaciones','春夏秋冬','春夏秋冬'),('Flor','花','花'),('Bosque','森林','森林'),('Té verde','绿茶','緑茶'),('Té negro','红茶','紅茶'),('Visita','访问','訪問'),('Bosque de bambú','竹林','竹林'),('Hermanas','姐妹','姉妹'),('Gato','猫','猫'),('Cielo despejado','晴天','晴れ'),('Conectar','连接','接続'),('Desconectar','断开','切断'),('Enviar','发送','送信'),('Recibir','接收','受信'),('Confirmar','确认','確認'),('Compartir','共享','共有'),('Reiniciar','重新启动','再起動'),('Reproducir','播放','再生'),('Foto','照片','写真'),('Guardar','保存','保存'),('Editar','编辑','編集'),('Eliminar','删除','削除'),('Idioma','语言','言語'),('Información','信息','情報'),('Volumen','音量','音量'),('Advertencia','警告','警告'),('Ajustes','设置','設定')]
pairs=[('Ala','机翼','翼'),('Aeropuerto','机场','空港'),('Dirección','地址','住所'),('Biblioteca','图书馆','図書館'),('Historial','历史','履歴'),('Avión','飞机','飛行機'),('Estado','状态','状態'),('Pago','付款','支払い'),('Comprobar','检查','確認'),('Actualización','更新','更新'),('Motor','发动机','エンジン'),('Velocidad','速度','速度')]+list(dict.fromkeys(pairs))
assert all(ord(c) in cm for _,zh,ja in pairs for c in zh+ja)
def css(name):return font(name,root/'Web'/('NodaliaArco-'+('Bold' if name=='Tit' else 'Regular')+'.woff2'))
catalog=['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nodalia Arco CJK · 0.210</title><style>''',css('Arco'),css('Tit'),font('CJK',f.with_suffix('.woff2')),''':root{--accent:#05685f;--bg:#f4f6f7;--panel:white;--text:#142639;--muted:#52647a;--line:#d6e0e2;--tint:#d9f3ed;--px:32px;color-scheme:light dark}
@media(prefers-color-scheme:dark){:root{--bg:#111926;--panel:#1b2c40;--accent:#94efdb;--text:#f7fbff;--line:#32465b;--muted:#c0cfda;--tint:#194944}}*{box-sizing:border-box}
body{max-width:890px;margin:auto;padding:clamp(16px,4vw,36px);color:var(--text);background:var(--bg);font:16px/1.48 Arco,sans-serif}
header{display:flex;justify-content:space-between;font:17px Tit,sans-serif;color:var(--accent);border-bottom:1px solid var(--line);padding-bottom:18px}
h1,h2,b,th{font-family:Tit,sans-serif;font-weight:400}h1{font-size:clamp(38px,7vw,64px);letter-spacing:-.04em;margin:.4em 0 0}p{margin:0 0 16px;color:var(--muted)}
h2{font-size:24px;letter-spacing:-.02em;margin:28px 0 10px}h2 small{color:var(--muted);font:15px Arco,sans-serif}
label{display:block;color:var(--accent);margin-bottom:6px}textarea,.group,table{border:1px solid var(--line);background:var(--panel);color:var(--text);width:100%;border-radius:14px}
textarea{display:block;font:var(--px)/1.6 CJK,Arco,sans-serif;resize:vertical;padding:12px;margin:6px 0;height:6em}
select{font:16px Arco,sans-serif;border:1px solid var(--line);border-radius:8px;color:var(--text);background:var(--panel);padding:8px;margin-bottom:6px}#controls{margin-top:14px}input{accent-color:var(--accent);width:100%;margin:12px 0}
output{display:block;overflow-wrap:anywhere;font:15px/1.5 Arco,sans-serif;color:var(--accent)}
.group{padding:10px;display:grid;grid-template-columns:repeat(auto-fill,minmax(max(36px,calc(var(--px)*1.45)),1fr));gap:7px 0;text-align:center}
span{font:var(--px)/1.4 CJK,sans-serif;display:block}span:hover{background:var(--tint)}span small{display:block;font:10px/1.3 Arco,sans-serif;color:var(--muted)}
details{margin:0 0 12px}summary{cursor:pointer;color:var(--accent);font:17px/1.5 Tit,sans-serif;padding:12px 0}.phrases small{color:var(--muted);font:14px Arco,sans-serif}.phrases p{color:var(--text)}.phrases{background:var(--panel);padding:16px;border-radius:12px}.phrases p{font:var(--px)/1.4 CJK,sans-serif;overflow-wrap:anywhere;margin:0 0 .45em}.phrases p:last-child{margin:0}table{border-spacing:0;text-align:left}th,td{font-size:clamp(12px,3.8vw,16px);padding:10px 6px;border-bottom:1px solid var(--line)}
td[lang]{font:clamp(17px,5vw,25px)/1.1 CJK,sans-serif}tr:last-child td{border-bottom:0}td:first-child,th:first-child{padding-left:12px}th{color:var(--accent)}
a{display:inline-block;color:var(--accent);margin-right:12px;line-height:2}footer{margin-top:32px;border-top:1px solid var(--line);padding:16px 0}
.joyo button{background:transparent;color:inherit;font:inherit;font-size:var(--px);padding:3px 0;border:0;cursor:pointer;font-family:CJK,sans-serif}.joyo button:hover,.joyo button:focus{background:var(--tint)}.joyo small{display:block;font:10px Arco,sans-serif;color:var(--muted)}</style><header id="top">Nodalia <b>0.210　/　R21</b></header>
<h1>Arco CJK</h1><p>8.886 Han · 86 hiragana · 90 katakana</p>
<p>Prueba de escritura horizontal para interfaces. Incluye 104 variantes regionales de prueba. El idioma del texto determina qué forma se muestra. La fuente incluye los 2.136 kanji de uso común de la lista japonesa de 2010. La lectura de los trazos está pendiente de revisión lingüística.</p>
<nav><a href="#joyo">Kanji de uso común</a><a href="#menus">Frases</a><a href="#vocab">Vocabulario</a><a href="#g0">886 nuevos</a><a href="#g1">Han anteriores</a><a href="#g2">Kana</a><a href="#g5">Zhuyin</a></nav>
<h2>Prueba un texto</h2><label for="idioma">Forma del carácter</label><select id="idioma"><option value="zh-Hans">Chino simplificado</option><option value="ja">Japonés</option><option value="und">Predeterminada</option></select><textarea id="editor" lang="zh-Hans" aria-label="Texto de prueba" spellcheck="false">立即起飞
即時離陸</textarea>
<output id="out" aria-live="polite">Los signos ausentes pueden mostrarse con la fuente del sistema.</output>
<div id="controls" hidden><label for="size">Tamaño de prueba <b id="px">32 px</b></label><input id="size" type="range" min="12" max="60" value="32"></div>
<h2>Un texto, dos formas</h2><p>Compara los trazos de 骨 y el remate inferior de 令. Las dos líneas contienen los mismos ocho caracteres.</p><div class="phrases"><small>Chino simplificado</small><p lang="zh-Hans">骨令直今海食角冷</p><small>Japonés</small><p lang="ja">骨令直今海食角冷</p></div>
<h2 id="menus">Frases</h2><p>Arco CJK cubre los caracteres de estas 212 frases. En R20 cubría 200. Abre una sección para probar el tamaño de letra en contexto.</p>''']
from extension import examples as phrases
topics=['Archivos y actualizaciones','Conexión y escritura','Billetes y bibliotecas','Comida y tiempo','Pagos y energía','Trabajo y planos','Sonido y ayuda','Libros y viajes','Cuentas y compras','Mapas e ingeniería']
extra=Path(__file__).with_name('textos.txt').read_text().splitlines()
assert len(extra)==48 and len(phrases)==100
samples=[extra[i:i+12] for i in range(0,48,12)]+[phrases[i:i+10] for i in range(0,100,10)]
topics=['Formas y materiales','Aeronáutica y mecánica','Instrumentos y mensajes','Energía y vida cotidiana']+topics
extra20=Path(__file__).with_name('frases20.txt').read_text().splitlines()
assert len(extra20)==32 and all(ord(c) in cm for line in extra20 for c in line)
topics=['Vuelos y destinos','Medición y velocidad','Salud y descanso','Comercio e interfaces']+topics
samples=[extra20[i:i+8] for i in range(0,32,8)]+samples
extra21=Path(__file__).with_name('frases21.txt').read_text().splitlines()
assert len(extra21)==32 and all(ord(c) in cm for line in extra21 for c in line)
topics=['Navegación aérea','Mantenimiento','Permisos y archivos','Transporte y tiempo']+topics
samples=[extra21[i:i+8] for i in range(0,32,8)]+samples
for section,topic in enumerate(topics):
    catalog.append(f'<details{" open" if not section else ""}><summary>{topic}</summary><div class="phrases">')
    for index,phrase in enumerate(samples[section]):
        lang,title=('ja','Japonés') if index%2 else ('zh-Hans','Chino')
        catalog.append(f'<small>{title}</small><p lang="{lang}">{html.escape(phrase)}</p>')
    catalog.append('</div></details>')
catalog+=['''<h2 id="vocab">Vocabulario</h2><table><tr><th>Español</th><th>Chino</th><th>Japonés</th></tr>''']
for es,zh,ja in pairs:
    catalog.append(f'<tr><td>{es}</td><td lang="zh-Hans">{zh}</td><td lang="ja">{ja}</td></tr>')
catalog.append('</table>')
joyo=Path(__file__).with_name('joyo2010.txt').read_text().strip()
assert len(set(joyo))==2136 and set(joyo)&set(new)==set(new[:192])
catalog.append('<h2 id="joyo">Kanji de uso común</h2><p>Los 192 incorporados en R21 aparecen primero. Toca un carácter para verlo ampliado en la caja de prueba.</p>')
for label,seq in [('Nuevos',new[:192]),('Ya disponibles',''.join(c for c in joyo if c not in new))]:
    catalog.append(f'<details><summary>{label} · {len(seq)}</summary><div class="group joyo" lang="ja">')
    catalog.extend(f'<button type="button" value="{c}" aria-label="{c} U+{ord(c):04X}">{c}<small>{ord(c):04X}</small></button>'for c in seq)
    catalog.append('</div></details>')
for i,(title,chars) in enumerate(groups):
    catalog.append(f'<h2 id="g{i}">{title} <small> · {len(chars)}</small></h2><div class="group">')
    catalog.extend(f'<span>{html.escape(c)}<small>{ord(c):04X}</small></span>' for c in chars)
    catalog.append('</div>')
catalog.append('''<footer><a href="#top">Volver arriba</a> Nodalia · SIL Open Font License 1.1</footer>
<script>
const recent=new Set('''+json.dumps(list(new))+''')
const supported=new Set('''+json.dumps(sorted(cm))+''')
const el=id=>document.getElementById(id)
function update(){
 const s=Array.from(el('editor').value.normalize('NFC')).filter(c=>!/\\s/u.test(c))
 const missing=Array.from(new Set(s.filter(c=>!supported.has(c.codePointAt(0)))))
 el('out').textContent=missing.length?'Sin dibujo en Arco CJK · '+missing.map(c=>c+' (U+'+c.codePointAt(0).toString(16).toUpperCase()+')').join('  '):s.length+' caracteres cubiertos por Arco CJK · '+new Set(s.filter(c=>recent.has(c))).size+' signos distintos añadidos en R21'
}
for(const btn of document.querySelectorAll('.joyo button'))btn.addEventListener('click',()=>{
 el('idioma').value='ja'
 el('idioma').dispatchEvent(new Event('change'))
 el('editor').value=btn.value
 el('size').value=60
 el('size').dispatchEvent(new Event('input'))
 update()
 el('idioma').scrollIntoView({block:'start'})
})
el('controls').hidden=false
el('idioma').addEventListener('change',e=>{
 for(const item of document.querySelectorAll('#editor,.group:not(.joyo)')) item.lang=e.target.value
})
el('idioma').dispatchEvent(new Event('change'))
el('editor').addEventListener('input',update)
el('size').addEventListener('input',e=>{document.documentElement.style.setProperty('--px',e.target.value+'px');el('px').textContent=e.target.value+' px'})
update()
</script></html>''')
(src/'Nodalia-Arco-CJK-R21.html').write_text(''.join(catalog),encoding='utf-8')
