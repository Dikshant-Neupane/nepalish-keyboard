import fs from 'fs';
const els={};
function makeEl(v=''){return {value:v,checked:true,textContent:'',innerHTML:'',hidden:false,className:'',dataset:{},style:{},classList:{add(){},remove(){},toggle(){}},setAttribute(){},addEventListener(){},appendChild(){},append(){},focus(){},querySelectorAll:()=>[]};}
function el(id){return els[id]??=makeEl('namaste sathi');}
global.document={getElementById:el,querySelectorAll:()=>[],createElement:()=>makeEl(),createTextNode:t=>t};
global.localStorage={getItem:()=>'{}',setItem(){}};

global.fetch=async(u)=>({ok:true,json:async()=>JSON.parse(fs.readFileSync('web/'+u,'utf8')),text:async()=>fs.readFileSync('web/'+u,'utf8')});
const src=fs.readFileSync('web/app.js','utf8');
eval(src+';globalThis.__beam=beamWord;globalThis.__cand=candidates;globalThis.__load=load;');
await globalThis.__load();
for(const w of ['namaste','kathmandu','hunxa','ramro','sagarmatha','pariskrit','disha']){
  const t=Date.now(); console.log(w, globalThis.__beam(w), (Date.now()-t)+'ms');
}
console.log('output:', el('output').textContent);
