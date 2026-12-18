# Research, plan, critique (2026-12-17)

## Papers / case studies read
- Aksharantar (Madhani et al., EMNLP Findings 2023; arXiv:2205.03018): 26M pairs, 21 languages. Nepali train 2,458k (10k Wikidata, 2,455k IndicCorp mined, 6k manual), test 4,133. Licences: manual+benchmark CC-BY, mined/existing CC0, models MIT. IndicXlit: 11M char Transformer 6+6, d256; Nepali Aksharantar native-word top-1 80.25%, named entities 52.67%. Lesson: word-level char seq2seq works; named entities/chat are the hard part.
- NepaliXlit (Patel et al., CHiPSAL 2026): Romanized Nepali dominant on social media; fine-tune IndicXlit on 2,943 informal pairs, +8% accuracy, -11% CER on 736 held-out. Lesson: formal data alone misses phonetic variability; small informal adaptation matters.
- LipiMix (Sapkota et al., arXiv:2611.41692, Nov 2026): code-mixed sentence transliteration; 444k cleaned Romanized sentences, Phonetic Variant Dictionary 92.7k variants -> 15.6k canonical, 20.5k manual sentence pairs, ByT5 CER 5.96% WER 21.85%. Challenges: huncha/hunchha/hunxa variants, homophones kala कला/काला needing context, diacritics. Lesson: variant normalisation + sentence context + code-mix handling are core, not extras. Their data is social-media scraped; we do NOT reuse it (consent/licence unclear for us).
- Google Gboard WFST (Hellsten et al., FSMNLP 2017): transliteration keyboards launched 22 languages; pair LM + lexicon + language model composed, latency 0.5ms/char, WER Hindi 19.5->16.4%. Lesson: candidate list + lexicon + ranking, on-device latency/size budget, personalisation.
- Google Input Tools: fuzzy phonetic mapping, candidate list, space/enter picks first, number keys pick candidate. UX pattern adopted.
- Hamro Nepali Keyboard (Hamro Patro): Romanized + Unicode + traditional layouts; Dec 2026 news/social: adding AI Roman->Nepali, grammar fix. Market proof: users ask "k xa or के छ". Our differentiation: open model, honest eval, top-5, personal dictionary, runs in browser, no account.
- Dakshina / small-model case studies: tiny char Transformer/GRU (1.7-3.4M) can run CPU/ONNX; short words hardest; multi-reference exact match needed because many spellings valid.

## Plan
Minimum working thing: type Roman Nepali word -> top-5 Devanagari candidates instantly in browser; sentence mode converts word by word, keeps obvious English/code-mixed words in Latin when toggle on.
1. Data: Aksharantar nep.zip (HF ai4bharat/Aksharantar, sha e418c1f). Dedupe, normalise (NFC, lowercase Roman, strip), filter length/charset. Split by Devanagari word (all Roman variants of a Devanagari word in one split) for our val/test; ALSO report official Aksharantar test untouched.
2. Baselines: (a) lexicon exact (train Roman->most frequent Devanagari), (b) lexicon + edit-distance fuzzy, (c) rule phonetic mapper.
3. Model: char GRU seq2seq with attention, ~1-2M params, trained CPU on subset (frequency/variant-balanced, cap per Devanagari word to avoid mined duplicates dominating), beam 8 -> top-5, rerank with lexicon attestation + personal dictionary.
4. Variant augmentation (from LipiMix/NepaliXlit lesson, own rules): generate chat spellings from formal Roman (chh->x/ch, aa->a, ee->i, oo->u, ph->f, v->b/w, doubled consonant simplify, huncha-style) as extra training pairs, labelled synthetic-augmented, never in test.
5. Sentence: tokenise preserving punctuation/numbers/URLs; English keep-list + capitalised acronyms kept; per-word top-1 with alternatives on click.
6. Eval: official test top1/top5/CER; our grouped held-out; hand-written unseen chat set (sentences, abbreviations, code-mix) written before tuning on it; latency + model size.
7. Demo: static web, model weights exported JSON, GRU inference in JS (no server, text stays on device), deploy Vercel. ONNX export if torch available; JS runtime is primary.
8. Tests: unit (normalise, variants, sentence, personal dict), eval script, browser typing check.

## Critique of plan, fixes
- Flaw: Aksharantar mined pairs noisy/formal, duplicates inflate. Fix: dedupe, cap variants per Devanagari, grouped split, official test reported separately, chat set separate.
- Flaw: lexicon memorisation masquerading as model. Fix: baselines reported; model eval on grouped unseen Devanagari words; demo labels lexicon vs model candidate source.
- Flaw: word model cannot resolve homophones. Fix: top-5 always, sentence alternatives, personal dictionary; claim word-level only.
- Flaw: English words converted to Devanagari nonsense. Fix: keep-English toggle default on with common English list + acronym/number/URL preservation; measured on chat set.
- Flaw: chat spellings (x, abbreviations like xa, hunxa, timro) absent. Fix: variant augmentation + abbreviation lexicon entries from general knowledge, tested on unseen chat set, failures listed.
- Flaw: CPU training time/memory (7.8GB RAM, shared). Fix: subset ~400k pairs, small GRU, batch, checkpoint; if training fails, ship lexicon+rules+edit model honestly labelled, not fake neural.
- Flaw: JS GRU inference bug risk vs Python. Fix: parity test Python vs JS on fixed inputs (node).
- Licence: attribute AI4Bharat Aksharantar CC-BY/CC0 in README/demo; do not redistribute full dataset in repo; ship only derived lexicon subset + weights with attribution.
