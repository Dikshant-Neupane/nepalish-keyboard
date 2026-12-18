# Nepalish Keyboard training on Kaggle GPU. Data: Aksharantar Nepali (CC-BY/CC0, AI4Bharat).
import os, glob, json, random, time
import torch, torch.nn as nn
print("cuda", torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu")
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
random.seed(17); torch.manual_seed(17)
BASE = glob.glob("/kaggle/input/**/train.tsv", recursive=True)
print("found", BASE)
ROOT = os.path.dirname(BASE[0]) if BASE else "."
def load(name):
    return [l.rstrip("\n").split("\t")[:2] for l in open(os.path.join(ROOT, name+".tsv"))]

PAD, BOS, EOS = 0, 1, 2
SRC_CHARS = list("abcdefghijklmnopqrstuvwxyz")
SRC = {c: i+3 for i, c in enumerate(SRC_CHARS)}



def encode_src(s): return [SRC.get(c, PAD) for c in s]
def encode_tgt(s): return [BOS] + [TGT[c] for c in s if c in TGT] + [EOS]

class Model(nn.Module):
    def __init__(self, dev_chars, emb=112, hid=192):
        set_vocab(dev_chars)
        super().__init__()
        self.hid = hid
        self.src_emb = nn.Embedding(len(SRC)+3, emb, padding_idx=PAD)
        self.tgt_emb = nn.Embedding(len(TGT)+3, emb, padding_idx=PAD)
        self.enc = nn.GRU(emb, hid, batch_first=True)
        self.dec = nn.GRU(emb+hid, hid, batch_first=True)
        self.att_e = nn.Linear(hid, hid, bias=False)
        self.att_d = nn.Linear(hid, hid, bias=False)
        self.att_v = nn.Linear(hid, 1, bias=False)
        self.out = nn.Linear(hid, len(TGT)+3)
        self.bridge = nn.Linear(hid, hid)
    def encode(self, src, lens):
        e = self.src_emb(src)
        packed = nn.utils.rnn.pack_padded_sequence(e, lens.cpu(), batch_first=True, enforce_sorted=False)
        out, h = self.enc(packed)
        out, _ = nn.utils.rnn.pad_packed_sequence(out, batch_first=True)
        return out, torch.tanh(self.bridge(h[-1]))
    def step(self, prev, h, enc_out, mask, enc_proj=None):
        # attention from previous hidden
        score = self.att_v(torch.tanh((enc_proj if enc_proj is not None else self.att_e(enc_out)) + self.att_d(h).unsqueeze(1))).squeeze(-1)
        score = score.masked_fill(~mask, -1e9)
        attn = torch.softmax(score, dim=1)
        ctx = torch.bmm(attn.unsqueeze(1), enc_out).squeeze(1)
        inp = torch.cat([self.tgt_emb(prev), ctx], dim=1).unsqueeze(1)
        out, h2 = self.dec(inp, h.unsqueeze(0))
        return self.out(out.squeeze(1)), h2.squeeze(0), attn
    def forward(self, src, lens, tgt):
        enc_out, h = self.encode(src, lens)
        mask = torch.arange(src.size(1), device=src.device).unsqueeze(0) < lens.unsqueeze(1)
        logits = []
        enc_proj = self.att_e(enc_out)
        for t in range(tgt.size(1)-1):
            logit, h, _ = self.step(tgt[:, t], h, enc_out, mask, enc_proj)
            logits.append(logit)
        return torch.stack(logits, dim=1)

def batch(rows):
    srcs = [encode_src(r) for r, _ in rows]
    tgts = [encode_tgt(d) for _, d in rows]
    lens = torch.tensor([len(s) for s in srcs])
    S = torch.zeros(len(rows), max(lens), dtype=torch.long)
    T = torch.zeros(len(rows), max(len(t) for t in tgts), dtype=torch.long)
    for i, s in enumerate(srcs): S[i, :len(s)] = torch.tensor(s)
    for i, t in enumerate(tgts): T[i, :len(t)] = torch.tensor(t)
    return S, lens, T

# TGT/dev_chars set by caller
def set_vocab(dev_chars):
    global TGT
    TGT = {c: i+3 for i, c in enumerate(dev_chars)}
    return TGT

@torch.no_grad()
def beam(model, roman, dev_chars, width=8, topk=5, max_len=28):
    model.eval()
    src = torch.tensor([encode_src(roman)]); lens = torch.tensor([len(roman)])
    enc_out, h = model.encode(src, lens)
    mask = torch.ones(1, len(roman), dtype=torch.bool)
    beams = [(0.0, [BOS], h)]; done = []
    for _ in range(max_len):
        cand = []
        for score, seq, hh in beams:
            if seq[-1] == EOS:
                done.append((score, seq)); continue
            logit, h2, _ = model.step(torch.tensor([seq[-1]]), hh, enc_out, mask)
            logp = torch.log_softmax(logit, dim=1)[0]
            topv, topi = torch.topk(logp, width)
            for v, i in zip(topv.tolist(), topi.tolist()):
                cand.append((score+v, seq+[i], h2))
        if not cand: break
        cand.sort(key=lambda x: x[0]/max(1, len(x[1])-1)**0.6, reverse=True)
        beams = cand[:width]
        if len(done) >= width: break
    done += [(s, seq) for s, seq, _ in beams]
    done.sort(key=lambda x: x[0]/max(1, len(x[1])-1)**0.6, reverse=True)
    inv = {i+3: c for i, c in enumerate(dev_chars)}
    out = []
    for score, seq in done:
        text = ''.join(inv.get(i, '') for i in seq[1:] if i not in (EOS, PAD, BOS))
        if text and text not in out: out.append(text)
        if len(out) >= topk: break
    return out

train = load("train") + load("aug")
valid = load("valid")[:3000]
dev_chars = sorted({c for _,d in train for c in d})
print("train",len(train),"vocab",len(dev_chars))
model = Model(dev_chars, emb=128, hid=256).to(DEVICE)
print("params",sum(p.numel() for p in model.parameters()))
opt=torch.optim.Adam(model.parameters(),lr=0.001)
sched=torch.optim.lr_scheduler.ReduceLROnPlateau(opt,factor=0.5,patience=1)
lossf=nn.CrossEntropyLoss(ignore_index=PAD,label_smoothing=0.05)
def evaluate(rows,n=500):
    rows=rows[:n]; t1=t5=0
    for r,d in rows:
        # beam on GPU model: move inputs inside beam is CPU tensors; use cpu copy
        preds=beam(model_cpu,r,dev_chars)
        if preds and preds[0]==d: t1+=1
        if d in preds: t5+=1
    return t1/len(rows),t5/len(rows)
best=0
for epoch in range(10):
    t0=time.time()
    ordered=sorted(train,key=lambda x:len(x[0]))
    batches=[ordered[i:i+1024] for i in range(0,len(ordered),1024)]
    random.shuffle(batches); total=steps=0
    model.train()
    for rows in batches:
        S,lens,T=batch(rows); S,lens,T=S.to(DEVICE),lens.to(DEVICE),T.to(DEVICE)
        logits=model(S,lens,T)
        loss=lossf(logits.reshape(-1,logits.size(-1)),T[:,1:].reshape(-1))
        opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(),1.0); opt.step()
        total+=loss.item(); steps+=1
    model_cpu=Model(dev_chars,emb=128,hid=256); model_cpu.load_state_dict({k:v.cpu() for k,v in model.state_dict().items()}); model_cpu.eval()
    v1,v5=evaluate(valid,500)
    print(f"epoch {epoch+1} loss {total/steps:.4f} valid500 top1 {v1:.4f} top5 {v5:.4f} {time.time()-t0:.0f}s",flush=True)
    sched.step(total/steps)
    if v1>best:
        best=v1
        torch.save({"state":{k:v.cpu() for k,v in model.state_dict().items()},"dev_chars":dev_chars,"epoch":epoch+1,"valid_top1":v1,"emb":128,"hid":256},"/kaggle/working/model.pt")
        print("saved best",flush=True)
print("BEST",best)
