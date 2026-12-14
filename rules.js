/* Initial English structural rules; indicators, not semantic judgments. */
const MICRO=[
['negation',/\b(?:not|never|no|neither|nor|nothing|cannot)\b|n['’]t\b/gi],
['contrast',/\b(?:but|yet|whereas|however|although|nevertheless|rather than)\b/gi],
['contrast_pair',/\bnot\b[^.!?;]{1,120}\bbut\b/gi],
['simile_marker',/\b(?:as if|as though|like)\b/gi],
['metaphor_candidate',/\b(?:is|are|was|were)\s+(?:a|an)\s+[a-z]+(?:\s+[a-z]+){0,2}/gi],
['parenthesis',/\([^)]*\)/g],
['ellipsis',/\.{3}|…/g],
['question',/\?/g],
['exclamation',/!/g],
['enumeration',/\b[\w-]+,\s+[\w-]+,\s+(?:(?:and|or)\s+)?[\w-]+/gi],
['polysyndeton',/\b(and|or)\b[^.!?]{1,80}\b\1\b[^.!?]{1,80}\b\1\b/gi],
['epizeuxis',/\b([a-z]+)[, ]+\1\b/gi],
['semicolon',/;/g],['dash',/[–—]/g],['number',/\b\d+(?:\.\d+)?\b/g]
];
function analyze(text){
const sentences=text.match(/[^.!?…]+(?:[.!?…]+|$)/g)?.map(s=>s.trim()).filter(Boolean)||[];
const hits=[];const words=s=>s.toLowerCase().match(/[a-z]+(?:['’][a-z]+)?/g)||[];
sentences.forEach((s,i)=>{for(const [figure,re] of MICRO){for(const m of s.matchAll(re))hits.push({figure,level:'micro',start:i,end:i,match:m[0],offset:m.index});}if(words(s).length>=30)hits.push({figure:'long_sentence',level:'micro',start:i,end:i,match:s});});
const add=(figure,start,end,match)=>hits.push({figure,level:'macro',start,end,match});
for(let i=0;i<sentences.length-1;i++){let a=words(sentences[i]),b=words(sentences[i+1]);if(a.length&&b.length){if(a[0]===b[0])add('anaphora',i,i+1,a[0]);if(a.at(-1)===b.at(-1))add('epiphora',i,i+1,a.at(-1));if(a.at(-1)===b[0])add('anadiplosis',i,i+1,b[0]);if(a.length>=2&&b.length>=2&&a.slice(0,2).join(' ')===b.slice(0,2).join(' '))add('parallel_opening',i,i+1,a.slice(0,2).join(' '));}if(i+2<sentences.length){let c=words(sentences[i+2]);if(a.length<b.length&&b.length<c.length)add('length_gradation',i,i+2,[a.length,b.length,c.length].join(' < '));}}
const counts={};for(const h of hits)counts[h.figure]=(counts[h.figure]||0)+1;
return {version:'0.1',text,sentences,words:words(text).length,hits,counts};}
const FIGURES=[...MICRO.map(x=>x[0]),'long_sentence','anaphora','epiphora','anadiplosis','parallel_opening','length_gradation'];
function download(data,name){const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);}
function cell(row,value){const c=row.insertCell();c.textContent=value;return c;}
