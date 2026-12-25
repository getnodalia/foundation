// SPDX-License-Identifier: MIT
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const el=()=>({value:'',children:[],options:[{}],setAttribute(){},style:{setProperty(){}},add(v){this.children.push(v)},append(v){this.children.push(v)},replaceChildren(){this.children=[]},classList:{toggle(){return true}}})
const nodes={}, get=id=>nodes[id]??=el(),listeners={}
const document={getElementById:get,createElement:el,body:el(),querySelector:get,addEventListener(k,v){listeners[k]=v}}
const s=fs.readFileSync('review/Nodalia-Emoji.html','utf8').split('<script>')[1].split('</script>')[0]
vm.runInNewContext(s,{document,CSS:{supports(){return true}},Option:function(a,b){this.label=a;this.value=b}})
assert.equal(get('hero').textContent,'🫪')
assert.equal(get('cat').children.length,10)
get('q').oninput()
const seen=new Set()
do{
 for(const btn of get('board').children)seen.add(btn.textContent)
 if(get('next').disabled)break
 get('next').onclick()
}while(true)
assert.equal(seen.size,JSON.parse(fs.readFileSync('out/coverage.json')).filter(r=>['fully-qualified','component'].includes(r[3])).length)
for (const term of ['U+1F600','🇪🇸','👩🏿‍🚀','🥰','vergüenza','verguenza','🫪','U+1FAEA','🫶🏾','españa','protesis','🍆']){
 get('q').value=term;get('q').oninput();assert.ok(get('board').children.length,term)
}
get('mark').onclick();get('q').value='';get('src').value='pending';get('src').onchange()
assert.equal(get('board').children.length,1);get('mark').onclick()
assert.equal(get('board').children.length,0)
for(const v of ['hands','objects','heraldry']){
 get('src').value=v;get('src').onchange();const was=get('hero').textContent
 listeners.keydown({target:{tagName:'BODY'},key:'ArrowRight',preventDefault(){}})
 assert.notEqual(was,get('hero').textContent)
}
console.log('Catalog OK',seen.size)