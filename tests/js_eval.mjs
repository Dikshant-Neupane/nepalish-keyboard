import fs from 'fs';
const els={};
function makeEl(v=''){return {value:v,checked:true,textContent:'',innerHTML:'',hidden:false,className:'',dataset:{},style:{},classList:{add(){},remove(){},toggle(){}},setAttribute(){},addEventListener(){},appendChild(){},append(){},focus(){},querySelectorAll:()=>[]};}
function el(id){return els[id]??=makeEl('namaste');}
global.document={getElementById:el,querySelectorAll:()=>[],createElement:()=>makeEl(),createTextNode:t=>t};
global.localStorage={getItem:()=>'{}',setItem(){}};
global.fetch=async(u)=>({ok:true,json:async()=>JSON.parse(fs.readFileSync('web/'+u,'utf8')),text:async()=>fs.readFileSync('web/'+u,'utf8')});
eval(fs.readFileSync('web/app.js','utf8')+';globalThis.__cand=candidates;globalThis.__load=load;globalThis.__beam=beamWord;');
await globalThis.__load();
function cer(a,b){const m=a.length,n=b.length;const d=Array.from({length:m+1},(_,i)=>[i,...Array(n).fill(0)]);for(let j=0;j<=n;j++)d[0][j]=j;for(let i=1;i<=m;i++)for(let j=1;j<=n;j++)d[i][j]=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]===b[j-1]?0:1));return d[m][n]/Math.max(1,n);}
function evalFile(path,n){
  let lines=fs.readFileSync(path,'utf8').trim().split('\n');let seed=42;const rnd=()=>{seed=(seed*1103515245+12345)%2147483648;return seed/2147483648;};for(let i=lines.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[lines[i],lines[j]]=[lines[j],lines[i]];}const rows=lines.slice(0,n).map(l=>l.split('\t'));
  let t1=0,t5=0,c=0;const fails=[];const t=Date.now();
  for(const [r,d] of rows){const p=globalThis.__cand(r).map(x=>x.text||x);
    if(p[0]===d)t1++;else if(fails.length<12)fails.push([r,d,p.slice(0,3)]);
    if(p.slice(0,5).includes(d))t5++;c+=cer(p[0]||'',d);}
  return {n:rows.length,top1:+(t1/rows.length).toFixed(4),top5:+(t5/rows.length).toFixed(4),cer:+(c/rows.length).toFixed(4),ms_per_word:+((Date.now()-t)/rows.length).toFixed(1),failures:fails};
}
const N=parseInt(process.argv[2]||'200');const out={sample:'seeded random',official:evalFile('data/official_test.tsv',N),grouped:evalFile('data/test_grouped.tsv',N)};
// chat: word-level via candidates + english keep list is inside convert; approximate with candidates for alpha tokens not in keep set handled by app render? Use output element: set input value and trigger render if exposed
console.log(JSON.stringify(out,null,1));
fs.writeFileSync('artifacts/eval_js.json',JSON.stringify(out,null,1));
