import json, sys, time, re
sys.path.insert(0,'src')
import torch
from model import Model, beam, load
from common import cer, COMMON, ENGLISH_KEEP, tokenize_sentence, is_english_keep

ckpt = torch.load('artifacts/model.pt', map_location='cpu', weights_only=False)
dev_chars = ckpt['dev_chars']
model = Model(dev_chars); model.load_state_dict(ckpt['state']); model.eval()
lex = json.load(open('web/lexicon.json')) if __import__('os').path.exists('web/lexicon.json') else {}

def candidates(word):
    out=[]
    def push(t):
        if t and t not in out: out.append(t)
    if word in COMMON: push(COMMON[word])
    for t in lex.get(word,[]): push(t)
    for t in beam(model, word, dev_chars): push(t)
    return out[:5]

def eval_words(name, rows):
    res={}
    for system in ['model_only','system']:
        top1=top5=0; cers=[]; fails=[]; t=time.time()
        for r,d in rows:
            preds = beam(model,r,dev_chars) if system=='model_only' else candidates(r)
            if preds and preds[0]==d: top1+=1
            elif len(fails)<15: fails.append([r,d,preds[:3]])
            if d in preds[:5]: top5+=1
            cers.append(cer(preds[0] if preds else '', d))
        res[system]={'top1':round(top1/len(rows),4),'top5':round(top5/len(rows),4),
                     'cer':round(sum(cers)/len(cers),4),'n':len(rows),
                     'ms_per_word':round((time.time()-t)*1000/len(rows),1),'failures':fails}
        print(name,system,res[system]['top1'],res[system]['top5'],res[system]['cer'],res[system]['ms_per_word'],'ms')
    return res

def convert_sentence(text):
    out=[]
    for tok in tokenize_sentence(text):
        if re.fullmatch(r'[A-Za-z]+',tok):
            if is_english_keep(tok,True): out.append(tok)
            else:
                c=candidates(tok.lower()); out.append(c[0] if c else tok)
        else: out.append(tok)
    return ''.join(out)

out={'epoch':ckpt['epoch'],'valid_top1_during_training':ckpt['valid_top1']}
out['official_test']=eval_words('official_test', load('official_test'))
out['grouped_test_2000']=eval_words('grouped', load('test_grouped')[:2000])
chat=json.load(open('data/chat_test.json'))
exact=0; cers=[]; rows=[]
for x in chat:
    pred=convert_sentence(x['roman'])
    ok=pred==x['dev']; exact+=ok; cers.append(cer(pred,x['dev']))
    rows.append({'roman':x['roman'],'expected':x['dev'],'pred':pred,'exact':ok})
out['chat']={'sentence_exact':round(exact/len(chat),4),'cer':round(sum(cers)/len(cers),4),'n':len(chat),'rows':rows}
print('chat exact',out['chat']['sentence_exact'],'cer',out['chat']['cer'])
for r in rows:
    if not r['exact']: print(' CHATFAIL',r)
json.dump(out,open('artifacts/eval.json','w'),ensure_ascii=False,indent=1)
