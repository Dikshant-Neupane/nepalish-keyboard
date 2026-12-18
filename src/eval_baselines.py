import json, sys, collections, time
sys.path.insert(0,'src')
from common import rule_transliterate, cer, edit_distance

def load(name):
    return [l.rstrip('\n').split('\t')[:2] for l in open(f'data/{name}.tsv')]

lex = json.load(open('data/lexicon.json'))
# fuzzy index from train subset only
train = load('train')
by_len = collections.defaultdict(list)
for r,d in train:
    by_len[(len(r),r[:2])].append((r,d))

def fuzzy(roman, k=5):
    cands=[]
    for L in range(max(2,len(roman)-2), len(roman)+3):
        for r,d in by_len.get((L,roman[:2]),[]):
            dist=edit_distance(roman,r,cap=2)
            if dist<=2:
                cands.append((dist,abs(len(r)-len(roman)),d))
    cands.sort()
    out=[]
    for _,_,d in cands:
        if d not in out: out.append(d)
        if len(out)>=k: break
    return out

def evalset(name, rows, fuzzy_n=300):
    res={}
    for method in ['lexicon_exact','rule']:
        top1=top5=0; cers=[]
        for r,d in rows:
            if method=='lexicon_exact':
                preds=lex.get(r,[])
            else:
                preds=[rule_transliterate(r)]
            if preds and preds[0]==d: top1+=1
            if d in preds[:5]: top5+=1
            cers.append(cer(preds[0] if preds else '', d))
        res[method]={'top1':top1/len(rows),'top5':top5/len(rows),'cer':sum(cers)/len(cers),'n':len(rows)}
    sub=rows[:fuzzy_n]; top1=top5=0; cers=[]; t=time.time()
    for r,d in sub:
        preds=fuzzy(r)
        if preds and preds[0]==d: top1+=1
        if d in preds[:5]: top5+=1
        cers.append(cer(preds[0] if preds else '', d))
    res['lexicon_fuzzy_subset']={'top1':top1/len(sub),'top5':top5/len(sub),'cer':sum(cers)/len(cers),'n':len(sub),'sec':round(time.time()-t,1)}
    print(name, json.dumps(res,indent=1))
    return res

out={}
out['official_test']=evalset('official_test', load('official_test'))
out['grouped_test']=evalset('grouped_test', load('test_grouped')[:5000])
json.dump(out, open('artifacts/baselines.json','w'), indent=1)
