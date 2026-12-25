import fs from 'node:fs';
import assert from 'node:assert/strict';
import {makeEmojiSelector} from './out/selector.js';
const entries=JSON.parse(fs.readFileSync('out/coverage.json','utf8'));
const pick=makeEmojiSelector(entries);
for(const [e,,,status] of entries){
 assert.equal(pick(e,true),'Nodalia Emoji Preview');
 assert.equal(pick(e), status==='unqualified'? null : 'Nodalia Emoji Preview');
}
for(const s of ['👨‍','a','9','👍🏽👍','🇯','❤︎'])assert.equal(pick(s,true),null);
console.log(entries.length,'JS selector tests OK')
