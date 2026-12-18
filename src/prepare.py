import zipfile, json, hashlib, random, collections, sys
sys.path.insert(0, 'src')
from common import normalize_roman, normalize_dev, ROMAN_RE, DEV_RE, chat_variants

random.seed(17)
z = zipfile.ZipFile('data/nep.zip')

def load(name):
    rows = []
    with z.open(name) as f:
        for line in f:
            try:
                r = json.loads(line)
            except Exception:
                continue
            roman = normalize_roman(r.get('english word',''))
            dev = normalize_dev(r.get('native word',''))
            if ROMAN_RE.match(roman) and DEV_RE.match(dev) and 2 <= len(roman) <= 24 and 1 <= len(dev) <= 24:
                rows.append((roman, dev, r.get('source','')))
    return rows

official_test = load('nep_test.json')
official_valid = load('nep_valid.json')
held_natives = {d for _, d, _ in official_test + official_valid}
print('official test', len(official_test), 'valid', len(official_valid), 'held natives', len(held_natives))

counts = collections.Counter()
sources = collections.Counter()
with z.open('nep_train.json') as f:
    for line in f:
        try:
            r = json.loads(line)
        except Exception:
            continue
        roman = normalize_roman(r.get('english word',''))
        dev = normalize_dev(r.get('native word',''))
        sources[r.get('source','')] += 1
        if ROMAN_RE.match(roman) and DEV_RE.match(dev) and 2 <= len(roman) <= 24 and 1 <= len(dev) <= 24:
            counts[(roman, dev)] += 1
print('train sources', sources)
print('unique pairs after filter', len(counts))

# grouped split by Devanagari word; exclude official held natives from all our splits
by_dev = collections.defaultdict(list)
for (roman, dev), c in counts.items():
    if dev in held_natives:
        continue
    by_dev[dev].append((roman, c))

def split_of(dev):
    h = int(hashlib.md5(dev.encode()).hexdigest()[:8], 16) % 100
    return 'train' if h < 90 else ('valid' if h < 95 else 'test')

splits = {'train': [], 'valid': [], 'test': []}
lexicon = collections.defaultdict(list)  # roman -> [(dev,count)]
for dev, variants in by_dev.items():
    variants.sort(key=lambda x: -x[1])
    sp = split_of(dev)
    for roman, c in variants[:4]:  # cap variants per native word
        splits[sp].append((roman, dev, c))
        if sp == 'train':
            lexicon[roman].append((dev, c))

for k, v in splits.items():
    random.shuffle(v)
    print(k, len(v), 'unique dev', len({d for _, d, _ in v}))

# training subset: prefer shorter + higher count, cap 420k, plus variant augmentation for 120k
by_len = sorted(splits['train'], key=lambda x: (len(x[0]), -x[2]))
short = by_len[:210000]
rest = by_len[210000:]; random.shuffle(rest)
subset = short + rest[:210000]
random.shuffle(subset)
aug = []
for roman, dev, c in subset[:160000]:
    for v in chat_variants(roman)[:2]:
        aug.append((v, dev, 1))
print('train subset', len(subset), 'augmented', len(aug))

def dump(name, rows):
    with open(f'data/{name}.tsv', 'w') as f:
        for r, d, c in rows:
            f.write(f"{r}\t{d}\t{c}\n")

dump('train', subset); dump('aug', aug)
dump('valid', splits['valid'][:20000]); dump('test_grouped', splits['test'][:20000])
dump('official_test', [(r, d, 1) for r, d, _ in official_test])
dump('official_valid', [(r, d, 1) for r, d, _ in official_valid])

# lexicon for demo: roman -> top devs by count, cap size by count/length
lex = {}
for roman, devs in lexicon.items():
    devs.sort(key=lambda x: -x[1])
    lex[roman] = [d for d, _ in devs[:3]]
# keep lexicon manageable for web: all (check size), else prune long rare
print('lexicon entries', len(lex))
json.dump(lex, open('data/lexicon.json', 'w'), ensure_ascii=False)
stats = {'official_test': len(official_test), 'official_valid': len(official_valid),
         'unique_pairs': len(counts), 'train_subset': len(subset), 'aug': len(aug),
         'valid': min(20000, len(splits['valid'])), 'test_grouped': min(20000, len(splits['test'])),
         'lexicon': len(lex), 'sources': dict(sources)}
json.dump(stats, open('data/stats.json', 'w'), indent=1)
print(stats)
