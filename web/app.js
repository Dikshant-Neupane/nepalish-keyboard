// Nepalish Keyboard: Roman Nepali to Devanagari, model runs in the browser.
const el = id => document.getElementById(id);

let model = null;
let lexicon = {};
let weights = {};

// Words kept in Latin when the toggle is on.
const ENGLISH = new Set([
  "ready", "the", "a", "an", "and", "or", "but", "if", "then", "else", "i", "you", "he", "she",
  "it", "we", "they", "is", "am", "are", "was", "were", "have", "has", "had", "do", "does",
  "will", "would", "can", "could", "hello", "hi", "bye", "thanks", "thank", "please", "sorry",
  "yes", "no", "ok", "okay", "good", "morning", "night", "today", "tomorrow", "meeting",
  "office", "class", "exam", "project", "work", "job", "interview", "email", "computer",
  "laptop", "internet", "online", "video", "photo", "message", "call", "group", "friend",
  "family", "home", "market", "bank", "hospital", "doctor", "teacher", "student", "send",
  "check", "update", "share", "download", "upload", "file", "link", "password", "account",
  "money", "price", "free", "new", "happy", "birthday", "welcome", "what", "where", "when",
  "why", "how", "who", "which", "this", "that", "there", "here", "now", "later", "soon", "al",
  "still", "just", "also"
]);

// Common chat words and names the small model often misses.
const COMMON = {
  namaste: "नमस्ते", k: "के", xa: "छ", chha: "छ", cha: "छ", hunxa: "हुन्छ", huncha: "हुन्छ",
  hunchha: "हुन्छ", tapai: "तपाईं", tapailai: "तपाईंलाई", malai: "मलाई", timro: "तिम्रो",
  mero: "मेरो", ghar: "घर", kaha: "कहाँ", aaja: "आज", bholi: "भोलि", ramro: "राम्रो",
  sathi: "साथी", dhanyabad: "धन्यवाद", khana: "खाना", pani: "पानी", man: "मन",
  janchhu: "जान्छु", aauchhu: "आउँछु", chhau: "छौ", ho: "हो", ma: "म", timi: "तिमी",
  hami: "हामी", usle: "उसले", aama: "आमा", nepal: "नेपाल", kathmandu: "काठमाडौं",
  pokhara: "पोखरा", sagarmatha: "सगरमाथा", ke: "के", gardai: "गर्दै", kasto: "कस्तो",
  kati: "कति", baje: "बजे", bhayo: "भयो", bujhina: "बुझिन", feri: "फेरि", bhana: "भन",
  chahiyo: "चाहियो", sahayog: "सहयोग", padhai: "पढाइ", kitab: "किताब", yo: "यो", naam: "नाम",
  bato: "बाटो", sangai: "सँगै", janchhau: "जान्छौं", baschha: "बस्छ", paisa: "पैसा",
  aliali: "अलिअलि", matra: "मात्र", chhito: "छिटो", aau: "आऊ", hai: "है", sakiyo: "सकियो",
  aba: "अब", chaldaina: "चल्दैन", kina: "किन", sutna: "सुत्न", bihana: "बिहान", uthnu: "उठ्नु",
  parchha: "पर्छ", dherai: "धेरै", janu: "जानु", pathaideu: "पठाइदेऊ", khayau: "खायौ",
  piuna: "पिउन", bolna: "बोल्न", jane: "जाने", mausam: "मौसम", bata: "बाट", hu: "हुँ",
  hunuhunchha: "हुनुहुन्छ", garyo: "गर्‍यो", banaunu: "बनाउनु", le: "ले", maile: "मैले",
  lai: "लाई", college: "कलेज", phone: "फोन", school: "स्कुल", aauchha: "आउँछ",
  aauchhan: "आउँछन्", janchhan: "जान्छन्", baschhan: "बस्छन्", garchha: "गर्छ",
  garchhu: "गर्छु", bhanchha: "भन्छ", herchha: "हेर्छ", dinchha: "दिन्छ", linchha: "लिन्छ",
  nepali: "नेपाली", bidesh: "विदेश", sahar: "सहर", bajar: "बजार", gaun: "गाउँ", kotha: "कोठा",
  pasal: "पसल", dai: "दाइ", bhai: "भाइ", didi: "दिदी", bahini: "बहिनी", buwa: "बुवा",
  hajurbuwa: "हजुरबुवा", hajuraama: "हजुरआमा", dhoka: "ढोका", jhyaal: "झ्याल", khane: "खाने",
  piune: "पिउने", herne: "हेर्ने", jaane: "जाने", aaune: "आउने", dikshant: "दिक्षान्त",
  aarav: "आरव", anisha: "अनिशा", priya: "प्रिया", rohan: "रोहन", sagar: "सागर", bibek: "विवेक",
  sandesh: "सन्देश", prashant: "प्रशान्त", ashish: "आशिष", suman: "सुमन", deepak: "दीपक",
  ramesh: "रमेश", sunita: "सुनिता", kabita: "कविता", bishal: "विशाल", prakash: "प्रकाश",
  suraj: "सुरज", kiran: "किरण", manoj: "मनोज", gita: "गीता", sita: "सीता", ram: "राम",
  hari: "हरि", shyam: "श्याम", krishna: "कृष्ण", arjun: "अर्जुन", bikash: "विकास",
  nabin: "नवीन", sarita: "सरिता", anita: "अनिता", puja: "पूजा", janchha: "जान्छ",
  aauchhau: "आउँछौ", garchhin: "गर्छिन्", garchhan: "गर्छन्", bolchhu: "बोल्छु",
  bolchha: "बोल्छ", baschhu: "बस्छु", herchhu: "हेर्छु", dinchhu: "दिन्छु", lagi: "लागि",
  najik: "नजिक", kahile: "कहिले", kohi: "कोही", chhaina: "छैन", usko: "उसको", hamro: "हाम्रो",
  timiharu: "तिमीहरू", uniharu: "उनीहरू", yaha: "यहाँ", tyaha: "त्यहाँ", aja: "आज",
  hijo: "हिजो", asti: "अस्ति", parsi: "पर्सि", sadhai: "सधैं", kahilekai: "कहिलेकाहीँ",
  bistarai: "बिस्तारै", thik: "ठीक", sajilo: "सजिलो", gahro: "गाह्रो", naya: "नयाँ",
  purano: "पुरानो", thulo: "ठूलो", sano: "सानो", lago: "लाग्यो", bhanchhu: "भन्छु",
  sunchhu: "सुन्छु", bujhchhu: "बुझ्छु", khanchhu: "खान्छु", piuchhu: "पिउँछु", chhu: "छु",
  chhan: "छन्", janxu: "जान्छु"
};

// Chat spellings of the common words above: chhito typed chito, chhaina
// typed chaina. Same substitutions the training augmentation uses. Exact
// COMMON entries always win; a variant never replaces a real entry.
const COMMON_VARIANTS = {};
for (const [word, dev] of Object.entries(COMMON)) {
  const subs = [["chh", "ch"], ["chh", "x"], ["aa", "a"], ["ee", "i"],
    ["oo", "u"], ["ph", "f"], ["bh", "b"], ["dh", "d"], ["gh", "g"],
    ["jh", "j"], ["th", "t"], ["kh", "k"], ["sh", "s"], ["ai", "ae"],
    ["au", "ou"]];
  for (const [from, to] of subs) {
    if (!word.includes(from)) continue;
    const variant = word.replace(from, to);
    if (variant.length >= 2 && !COMMON[variant] && !COMMON_VARIANTS[variant]) {
      COMMON_VARIANTS[variant] = dev;
    }
  }
}

const POSTPOSITIONS = {
  lai: "लाई", le: "ले", bata: "बाट", ko: "को",
  sanga: "सँग", dekhi: "देखि", samma: "सम्म", haru: "हरू",
};
// "ma" attaches as locative मा after a place, or before these verbs.
const PLACES = new Set([
  "ghar", "nepal", "kathmandu", "pokhara", "school", "college",
  "office", "bajar", "sahar", "gaun", "kotha", "bato", "pasal",
  "phone", "hospital", "bank",
]);
const LOCATIVE_NEXT = new Set([
  "chha", "chhin", "chhan", "baschha", "baschhan",
  "hunchha", "huncha", "hunxa", "chhau", "chhu",
]);

function dequantize(q) {
  const bin = atob(q.data);
  const out = new Float32Array(bin.length);
  for (let i = 0; i < bin.length; i++) {
    let v = bin.charCodeAt(i);
    if (v > 127) v -= 256;
    out[i] = v * q.scale;
  }
  return { shape: q.shape, data: out };
}

async function loadParts(parts) {
  const chunks = await Promise.all(parts.map(async part => {
    const r = await fetch(part);
    if (!r.ok) throw new Error(part + " " + r.status);
    return r.text();
  }));
  return JSON.parse(chunks.join(""));
}

async function load() {
  const status = el("status");
  status.textContent = "Loading the model, about 1.4 MB. It is cached after this visit.";
  try {
    const r = await fetch("manifest.json");
    if (!r.ok) throw new Error("manifest " + r.status);
    const manifest = await r.json();
    const [loadedModel, loadedLexicon] = await Promise.all([
      loadParts(manifest.model_parts),
      loadParts(manifest.lexicon_parts).catch(() => ({})),
    ]);
    model = loadedModel;
    lexicon = loadedLexicon;
    for (const name in model.weights) weights[name] = dequantize(model.weights[name]);
    status.textContent = "Model epoch " + model.epoch + ", running on your device. Your text stays on this page.";
    el("sheet").setAttribute("aria-busy", "false");
    convert();
  } catch (e) {
    el("sheet").setAttribute("aria-busy", "false");
    el("output").textContent = "The model could not load. Check your connection, then retry.";
    el("output").classList.add("is-empty");
    status.textContent = "The model did not load (" + e.message + "). ";
    const retry = document.createElement("button");
    retry.className = "example";
    retry.textContent = "Retry";
    retry.onclick = () => location.reload();
    status.appendChild(retry);
  }
}

const sigmoid = x => 1 / (1 + Math.exp(-x));

function matvec(w, x) {
  const [rows, cols] = w.shape;
  const out = new Float32Array(rows);
  for (let i = 0; i < rows; i++) {
    let sum = 0;
    const offset = i * cols;
    for (let j = 0; j < cols; j++) sum += w.data[offset + j] * x[j];
    out[i] = sum;
  }
  return out;
}

// PyTorch GRU cell, gate order r, z, n.
function gruStep(prefix, x, h) {
  const hid = h.length;
  const ih = matvec(weights[prefix + ".weight_ih_l0"], x);
  const hh = matvec(weights[prefix + ".weight_hh_l0"], h);
  const bih = weights[prefix + ".bias_ih_l0"].data;
  const bhh = weights[prefix + ".bias_hh_l0"].data;
  const out = new Float32Array(hid);
  for (let i = 0; i < hid; i++) {
    const r = sigmoid(ih[i] + bih[i] + hh[i] + bhh[i]);
    const z = sigmoid(ih[hid + i] + bih[hid + i] + hh[hid + i] + bhh[hid + i]);
    const n = Math.tanh(ih[2 * hid + i] + bih[2 * hid + i] + r * (hh[2 * hid + i] + bhh[2 * hid + i]));
    out[i] = (1 - z) * n + z * h[i];
  }
  return out;
}

function embedding(table, index, dim) {
  return table.data.slice(index * dim, (index + 1) * dim);
}

function encode(roman) {
  const hid = weights["bridge.bias"].shape[0];
  const embDim = weights["src_emb.weight"].shape[1];
  let h = new Float32Array(hid);
  const outputs = [];
  for (const ch of roman) {
    const index = ch >= "a" && ch <= "z" ? ch.charCodeAt(0) - 97 + 3 : 0;
    h = gruStep("enc", embedding(weights["src_emb.weight"], index, embDim), h);
    outputs.push(h);
  }
  const bridged = matvec(weights["bridge.weight"], h);
  const bias = weights["bridge.bias"].data;
  const init = new Float32Array(hid);
  for (let i = 0; i < hid; i++) init[i] = Math.tanh(bridged[i] + bias[i]);
  return { outputs, init, projected: outputs.map(o => matvec(weights["att_e.weight"], o)) };
}

function beamWord(roman, width = 8, topk = 5) {
  if (!model || !/^[a-z]+$/.test(roman)) return [];
  const { outputs, init, projected } = encode(roman);
  const hid = weights["bridge.bias"].shape[0];
  const embDim = weights["src_emb.weight"].shape[1];
  const rank = b => b.score / Math.pow(Math.max(1, b.seq.length - 1), 0.6);
  let beams = [{ score: 0, seq: [1], h: init }];
  const done = [];

  for (let step = 0; step < 28; step++) {
    const candidates = [];
    for (const beam of beams) {
      if (beam.seq[beam.seq.length - 1] === 2) { done.push(beam); continue; }
      const decProj = matvec(weights["att_d.weight"], beam.h);
      const v = weights["att_v.weight"].data;
      const scores = projected.map(encProj => {
        let sum = 0;
        for (let i = 0; i < hid; i++) sum += v[i] * Math.tanh(encProj[i] + decProj[i]);
        return sum;
      });
      const maxScore = Math.max(...scores);
      let total = 0;
      const exps = scores.map(s => { const e = Math.exp(s - maxScore); total += e; return e; });
      const context = new Float32Array(hid);
      outputs.forEach((o, i) => {
        const a = exps[i] / total;
        for (let j = 0; j < hid; j++) context[j] += a * o[j];
      });
      const input = new Float32Array(embDim + hid);
      input.set(embedding(weights["tgt_emb.weight"], beam.seq[beam.seq.length - 1], embDim));
      input.set(context, embDim);
      const h2 = gruStep("dec", input, beam.h);
      const logits = matvec(weights["out.weight"], h2);
      const bias = weights["out.bias"].data;
      for (let i = 0; i < logits.length; i++) logits[i] += bias[i];
      const maxLogit = Math.max(...logits);
      let sumExp = 0;
      for (const value of logits) sumExp += Math.exp(value - maxLogit);
      const logSumExp = maxLogit + Math.log(sumExp);
      const top = [...logits.keys()].sort((a, b) => logits[b] - logits[a]).slice(0, width);
      for (const i of top) {
        candidates.push({ score: beam.score + logits[i] - logSumExp, seq: [...beam.seq, i], h: h2 });
      }
    }
    if (!candidates.length) break;
    candidates.sort((a, b) => rank(b) - rank(a));
    beams = candidates.slice(0, width);
    if (done.length >= width) break;
  }

  const results = [];
  for (const beam of [...done, ...beams].sort((a, b) => rank(b) - rank(a))) {
    const text = beam.seq.slice(1).filter(i => i > 2).map(i => model.dev_chars[i - 3]).join("");
    if (text && !results.includes(text)) results.push(text);
    if (results.length >= topk) break;
  }
  return results;
}

function personalWords() {
  try { return JSON.parse(localStorage.getItem("nepalish-personal") || "{}"); }
  catch (e) { return {}; }
}

const candidateCache = new Map();

function candidates(word) {
  const w = word.toLowerCase();
  if (candidateCache.has(w)) return candidateCache.get(w);
  const out = [];
  const push = (text, source) => {
    if (text && !out.find(o => o.text === text)) out.push({ text, source });
  };
  const personal = personalWords();
  if (personal[w]) push(personal[w], "yours");
  if (COMMON[w]) push(COMMON[w], "common");
  else if (COMMON_VARIANTS[w]) push(COMMON_VARIANTS[w], "common");
  (lexicon[w] || []).forEach(text => push(text, "lexicon"));
  if (!personal[w]) beamWord(w).forEach(text => push(text, "model"));
  const result = out.slice(0, 5);
  candidateCache.set(w, result);
  return result;
}

function keepInEnglish(word) {
  if (!el("keep").checked) return false;
  return ENGLISH.has(word.toLowerCase())
    || (word.length >= 1 && word === word.toUpperCase());
}

function convertWord(word) {
  if (keepInEnglish(word)) return word;
  const list = candidates(word);
  return list.length ? list[0].text : word;
}

function shouldAttach(word, prevWord, nextWord) {
  if (!prevWord) return false;
  if (el("keep").checked && ENGLISH.has(prevWord)) return false;
  const prevIsPostposition = (prevWord in POSTPOSITIONS
      && !(prevWord === "haru" && ["sanga", "le", "lai", "ko", "bata"].includes(word)))
    || prevWord === "ma";
  if (prevIsPostposition) return false;
  const prevIsVerb = /(chha|chhu|chhau|hunxa|huncha|hunchha|bhayo)$/.test(prevWord);
  if (word in POSTPOSITIONS) return !(word === "haru" && prevIsVerb);
  if (word === "ma") return LOCATIVE_NEXT.has(nextWord) || PLACES.has(prevWord);
  return /nu$/.test(prevWord)
    && ["parchha", "hunuhunchha", "hunchha", "huncha"].includes(word);
}

const ABBREVIATIONS = new Set(["dr", "mr", "mrs", "ms", "prof", "st", "vs", "etc"]);

function isSentencePeriod(tokens, i) {
  const prev = tokens.slice(0, i).reverse().find(t => !/^\s+$/.test(t));
  const next = tokens.slice(i + 1).find(t => !/^\s+$/.test(t));
  if (!prev || prev === "." || next === ".") return false;
  if (/^[A-Za-z]$/.test(prev)) return false;
  if (/^[A-Za-z]+$/.test(prev) && ABBREVIATIONS.has(prev.toLowerCase())) return false;
  return /^[A-Za-z]+$/.test(prev) || /^\d/.test(prev) || /[\u0900-\u097F]$/.test(prev);
}

function convert() {
  if (!model) return;
  const text = el("input").value;
  const tokens = text.match(/https?:\/\/\S+|www\.\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+|(?:e\.g|i\.e|etc|dr|mr|mrs|ms|prof|st|vs)\.|(?:[A-Za-z0-9-]+\.)+(?:com|org|net|edu|gov|io|np|dev|app|js|json|html|css|md)\b|[A-Za-z]+|\d+(?:[.,]\d+)*|\s+|[^\sA-Za-z\d]/gi) || [];
  const parts = [];
  let prevWord = null;

  tokens.forEach((token, i) => {
    if (!/^[A-Za-z]+$/.test(token)) {
      if ((token === "." && isSentencePeriod(tokens, i)) || token === "|") {
        while (parts.length && /^\s+$/.test(parts[parts.length - 1])) parts.pop();
        parts.push("।");
      } else {
        parts.push(token);
      }
      if (!/^\s+$/.test(token)) prevWord = null;
      return;
    }
    const word = token.toLowerCase();
    const nextWord = (tokens.slice(i + 1).find(t => /^[A-Za-z]+$/.test(t)) || "").toLowerCase();
    if (shouldAttach(word, prevWord, nextWord)) {
      while (parts.length && /^\s+$/.test(parts[parts.length - 1])) parts.pop();
      parts.push(POSTPOSITIONS[word] || (word === "ma" ? "मा" : convertWord(token)));
    } else if (word === "ma" && ((el("keep").checked && ENGLISH.has(prevWord)) || PLACES.has(prevWord))) {
      parts.push("मा");
    } else {
      parts.push(convertWord(token));
    }
    prevWord = word;
  });

  const output = el("output");
  const converted = parts.join("");
  output.textContent = converted || "Devanagari will appear here as you type.";
  output.classList.toggle("is-empty", !converted);
  renderCandidates(text);
}

let currentCandidates = [];
let currentWord = "";
let highlightedCandidate = 0;

function pickCandidate(index) {
  const candidate = currentCandidates[index];
  if (!candidate || !currentWord) return;
  const personal = personalWords();
  personal[currentWord.toLowerCase()] = candidate.text;
  try { localStorage.setItem("nepalish-personal", JSON.stringify(personal)); } catch (e) {}
  candidateCache.delete(currentWord.toLowerCase());
  convert();
  el("input").focus();
}

function pressedCandidateIndex() {
  const keys = [...el("cands").querySelectorAll(".cand")];
  const index = keys.findIndex(key => key.getAttribute("aria-pressed") === "true");
  return index < 0 ? 0 : index;
}

function clearCandidateHighlight() {
  highlightedCandidate = pressedCandidateIndex();
  [...el("cands").querySelectorAll(".cand")].forEach((key, i) => {
    key.classList.remove("is-highlighted");
    key.tabIndex = i === highlightedCandidate ? 0 : -1;
  });
}

function highlightCandidate(index, focusKey, updateRoving = true) {
  if (!currentCandidates.length) return;
  highlightedCandidate = (index + currentCandidates.length) % currentCandidates.length;
  const keys = [...el("cands").querySelectorAll(".cand")];
  keys.forEach((key, i) => {
    key.classList.toggle("is-highlighted", i === highlightedCandidate);
    if (updateRoving) key.tabIndex = i === highlightedCandidate ? 0 : -1;
  });
  if (focusKey && keys[highlightedCandidate]) keys[highlightedCandidate].focus();
}

function renderCandidates(text) {
  const words = text.trim().split(/\s+/);
  const last = words[words.length - 1] || "";
  const box = el("cands");
  box.innerHTML = "";
  currentWord = last;
  currentCandidates = [];
  highlightedCandidate = 0;
  if (!/^[A-Za-z]+$/.test(last) || keepInEnglish(last)) {
    const empty = document.createElement("p");
    empty.className = "cands-empty";
    empty.textContent = text.trim()
      ? "Finish a Roman Nepali word and its spelling keys will appear here."
      : "Start typing and spelling keys for the last word will appear here.";
    box.appendChild(empty);
    return;
  }
  currentCandidates = candidates(last);
  currentCandidates.forEach((candidate, i) => {
    const button = document.createElement("button");
    button.className = "cand";
    const number = document.createElement("span");
    number.className = "cand-num";
    number.textContent = i + 1;
    const source = document.createElement("span");
    source.className = "cand-src";
    source.textContent = candidate.source + (i === 0 ? " · in use" : "");
    const word = document.createElement("span");
    word.className = "cand-word";
    word.lang = "ne";
    word.textContent = candidate.text;
    button.append(number, word, source);
    button.type = "button";
    button.setAttribute("aria-pressed", i === 0 ? "true" : "false");
    button.setAttribute("aria-label",
      "Option " + (i + 1) + ": " + candidate.text + ", " + candidate.source + " spelling"
      + (i === 0 ? ", currently used in the output" : "") + ". Activate to use and save it.");
    button.tabIndex = i === 0 ? 0 : -1;
    button.addEventListener("focus", () => highlightCandidate(i, false));
    button.addEventListener("mouseenter", () => highlightCandidate(i, false, false));
    button.addEventListener("keydown", event => {
      if (event.key === "ArrowRight" || event.key === "ArrowDown") {
        event.preventDefault(); highlightCandidate(i + 1, true);
      } else if (event.key === "ArrowLeft" || event.key === "ArrowUp") {
        event.preventDefault(); highlightCandidate(i - 1, true);
      } else if (event.key === "Home") {
        event.preventDefault(); highlightCandidate(0, true);
      } else if (event.key === "End") {
        event.preventDefault(); highlightCandidate(currentCandidates.length - 1, true);
      } else if (/^[1-5]$/.test(event.key)) {
        event.preventDefault(); highlightCandidate(Number(event.key) - 1, true);
      } else if (event.key === "Enter" || event.key === " ") {
        event.preventDefault(); pickCandidate(i);
      } else if (event.key === "Escape") {
        event.preventDefault(); clearCandidateHighlight(); el("input").focus();
      }
    });
    button.onclick = () => pickCandidate(i);
    box.appendChild(button);
  });
}

el("cands").addEventListener("focusout", event => {
  if (!el("cands").contains(event.relatedTarget)) clearCandidateHighlight();
});
el("cands").addEventListener("mouseleave", () => {
  if (!el("cands").contains(document.activeElement)) clearCandidateHighlight();
});

let debounce;
el("input").addEventListener("input", () => {
  clearTimeout(debounce);
  debounce = setTimeout(convert, 80);
});
el("keep").addEventListener("change", convert);

el("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(el("output").textContent);
    el("copy").textContent = "Copied";
  } catch (e) {
    el("copy").textContent = "Copy failed, select the text";
  }
  setTimeout(() => { el("copy").textContent = "Copy Devanagari"; }, 1600);
};

el("clear-personal").onclick = () => {
  localStorage.removeItem("nepalish-personal");
  candidateCache.clear();
  convert();
  el("status").textContent = "Your saved words are cleared from this browser.";
};

document.querySelectorAll("[data-ex]").forEach(button => {
  button.onclick = () => {
    el("input").value = button.dataset.ex;
    convert();
    el("input").focus();
  };
});


el("input").addEventListener("keydown", event => {
  if (event.altKey && /^[1-5]$/.test(event.key)) {
    event.preventDefault();
    pickCandidate(Number(event.key) - 1);
  } else if (event.key === "ArrowDown" && currentCandidates.length
      && el("input").selectionStart === el("input").value.length) {
    event.preventDefault();
    highlightCandidate(highlightedCandidate, true);
  }
});

const howto = el("howto");
try {
  if (localStorage.getItem("nepalish-howto-dismissed") === "1") howto.hidden = true;
} catch (e) {}
el("dismiss-howto").onclick = () => {
  howto.hidden = true;
  try { localStorage.setItem("nepalish-howto-dismissed", "1"); } catch (e) {}
  el("input").focus();
};
el("show-howto").onclick = () => {
  howto.hidden = false;
  el("dismiss-howto").focus();
};

load();
