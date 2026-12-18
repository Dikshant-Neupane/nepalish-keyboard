import fs from 'fs';
const els={};
function makeEl(v=''){return {value:v,checked:true,textContent:'',innerHTML:'',hidden:false,className:'',dataset:{},style:{},classList:{add(){},remove(){},toggle(){}},setAttribute(){},addEventListener(){},appendChild(){},append(){},focus(){},querySelectorAll:()=>[]};}
function el(id){return els[id]??=makeEl('');}
global.document={getElementById:el,querySelectorAll:()=>[],createElement:()=>makeEl(),createTextNode:t=>t};
global.localStorage={getItem:()=>'{}',setItem(){}};
global.fetch=async(u)=>({ok:true,json:async()=>JSON.parse(fs.readFileSync('web/'+u,'utf8')),text:async()=>fs.readFileSync('web/'+u,'utf8')});
eval(fs.readFileSync('web/app.js','utf8')+';globalThis.__load=load;globalThis.__convert=convert;');
await globalThis.__load();
function cer(a,b){const m=a.length,n=b.length;const d=Array.from({length:m+1},(_,i)=>[i,...Array(n).fill(0)]);for(let j=0;j<=n;j++)d[0][j]=j;for(let i=1;i<=m;i++)for(let j=1;j<=n;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));return d[m][n]/Math.max(1,n);}
const chat=JSON.parse(fs.readFileSync(process.argv[2]||'data/chat_test.json','utf8'));
let exact=0,c=0;const rows=[];
for(const x of chat){el('input').value=x.roman;globalThis.__convert();const pred=el('output').textContent;const ok=pred===x.dev;exact+=ok;c+=cer(pred,x.dev);rows.push({roman:x.roman,expected:x.dev,pred,exact:ok});}
const out={n:chat.length,sentence_exact:+(exact/chat.length).toFixed(4),cer:+(c/chat.length).toFixed(4),rows};
console.log('chat exact',out.sentence_exact,'cer',out.cer);
rows.filter(r=>!r.exact).slice(0,15).forEach(r=>console.log('FAIL',r.roman,'| exp',r.expected,'| got',r.pred));
if(!process.argv[2])fs.writeFileSync('artifacts/chat_eval.json',JSON.stringify(out,null,1));
