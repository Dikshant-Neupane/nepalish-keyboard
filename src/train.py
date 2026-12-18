import json, random, time, math, sys
import torch
import torch.nn as nn

torch.set_num_threads(4)
random.seed(17); torch.manual_seed(17)
PAD, BOS, EOS = 0, 1, 2
SRC_CHARS = list("abcdefghijklmnopqrstuvwxyz")
SRC = {c: i+3 for i, c in enumerate(SRC_CHARS)}

def load(name):
    return [l.rstrip('\n').split('\t')[:2] for l in open(f'data/{name}.tsv')]

train = load('train')[:300000] + load('aug')[:100000]
valid = load('valid')[:3000]
dev_chars = sorted({c for _, d in train for c in d})
TGT = {c: i+3 for i, c in enumerate(dev_chars)}
print('train', len(train), 'tgt vocab', len(dev_chars), ''.join(dev_chars))

def encode_src(s): return [SRC.get(c, PAD) for c in s]
def encode_tgt(s): return [BOS] + [TGT[c] for c in s if c in TGT] + [EOS]

class Model(nn.Module):
    def __init__(self, emb=112, hid=192):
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

model = Model()
print('params', sum(p.numel() for p in model.parameters()))
opt = torch.optim.Adam(model.parameters(), lr=0.001)
sched = torch.optim.lr_scheduler.ReduceLROnPlateau(opt, factor=0.5, patience=1)
lossf = nn.CrossEntropyLoss(ignore_index=PAD, label_smoothing=0.05)

@torch.no_grad()
def beam(roman, width=8, topk=5, max_len=28):
    model.eval()
    src = torch.tensor([encode_src(roman)]); lens = torch.tensor([len(roman)])
    enc_out, h = model.encode(src, lens)
    mask = torch.ones(1, len(roman), dtype=torch.bool)
    beams = [(0.0, [BOS], h)]
    done = []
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
    inv = {i: c for c, i in TGT.items()}
    out = []
    for score, seq in done:
        text = ''.join(inv.get(i, '') for i in seq[1:] if i not in (EOS, PAD, BOS))
        if text and text not in out:
            out.append(text)
        if len(out) >= topk: break
    model.train()
    return out

def evaluate(rows, n=1000):
    rows = rows[:n]; top1 = top5 = 0
    for r, d in rows:
        preds = beam(r)
        if preds and preds[0] == d: top1 += 1
        if d in preds: top5 += 1
    return top1/len(rows), top5/len(rows)

EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
best = 0
for epoch in range(EPOCHS):
    t0 = time.time()
    ordered = sorted(train, key=lambda x: len(x[0]))
    batches = [ordered[i:i+512] for i in range(0, len(ordered), 512)]
    random.shuffle(batches)
    total = steps = 0
    for rows in batches:
        S, lens, T = batch(rows)
        logits = model(S, lens, T)
        loss = lossf(logits.reshape(-1, logits.size(-1)), T[:, 1:].reshape(-1))
        opt.zero_grad(); loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
        total += loss.item(); steps += 1
    v1, v5 = evaluate(valid, 300)
    print(f"epoch {epoch+1} loss {total/steps:.4f} valid300 top1 {v1:.4f} top5 {v5:.4f} {time.time()-t0:.0f}s", flush=True)
    sched.step(total/steps)
    if v1 > best:
        best = v1
        torch.save({'state': model.state_dict(), 'dev_chars': dev_chars, 'epoch': epoch+1, 'valid_top1': v1},
                   'artifacts/model.pt')
        print('  saved best', flush=True)
print('best valid top1', best)
