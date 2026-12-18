import re
import unicodedata

ROMAN_RE = re.compile(r"^[a-z]+$")
DEV_RE = re.compile(r"^[\u0900-\u097f]+$")

def normalize_roman(s):
    return unicodedata.normalize("NFC", s.strip().lower())

def normalize_dev(s):
    return unicodedata.normalize("NFC", s.strip())

def chat_variants(roman):
    """Generate informal chat spellings from a formal romanization (augmentation only)."""
    out = set()
    r = roman
    subs = [("chh","x"),("chh","ch"),("aa","a"),("ee","i"),("oo","u"),("ph","f"),
            ("bh","b"),("dh","d"),("gh","g"),("jh","j"),("th","t"),("kh","k"),
            ("sh","s"),("v","b"),("w","b"),("ai","ae"),("au","ou")]
    for a,b in subs:
        if a in r:
            out.add(r.replace(a,b))
    out.add(re.sub(r"([bcdfgjklmnpqrstvwxz])\1", r"\1", r))
    # Chat often drops a final a on longer words.
    if len(r) > 5 and r.endswith("a"):
        out.add(r[:-1])
    out.discard(r)
    return sorted(x for x in out if ROMAN_RE.match(x) and len(x) >= 2)

ENGLISH_KEEP = set("""the a an and or but if then else when at by for with about into through after over between out against during without before under around among
i you he she it we they me him her us them my your his its our their mine yours
is am are was were be been being have has had do does did will would shall should can could may might must
hello hi bye thanks thank please sorry yes no ok okay good morning night today tomorrow yesterday
meeting office class exam project work job interview email computer laptop internet online
video photo message call group friend family home market bank hospital doctor teacher student
please send check update share download upload file link password account money price free new
happy birthday congratulations welcome sorry excuse really very much more most other some any each
what where when why how who which this that these those there here now later soon already still just also
""".split())

TOKEN_RE = re.compile(r"https?://\S+|www\.\S+|[\w.+-]+@[\w-]+\.[\w.]+|[A-Za-z]+|\d+(?:[.,]\d+)?|\s+|[^\sA-Za-z\d]")

def tokenize_sentence(text):
    return TOKEN_RE.findall(text)

def is_english_keep(tok, keep_english=True):
    if not keep_english:
        return False
    low = tok.lower()
    if low in ENGLISH_KEEP:
        return True
    if len(tok) >= 2 and tok.isupper():  # acronym
        return True
    return False

def edit_distance(a, b, cap=3):
    if abs(len(a)-len(b)) > cap:
        return cap+1
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        best = i
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j]+1, cur[j-1]+1, prev[j-1]+(ca != cb)))
            best = min(best, cur[-1])
        if best > cap:
            return cap+1
        prev = cur
    return prev[-1]

CONS = {"ksh":"क्ष","gy":"ज्ञ","kh":"ख","gh":"घ","ng":"ङ","chh":"छ","ch":"च","jh":"झ",
"th":"थ","dh":"ध","ph":"फ","bh":"भ","sh":"श","k":"क","g":"ग","c":"च","j":"ज","t":"त","d":"द",
"n":"न","p":"प","b":"ब","m":"म","y":"य","r":"र","l":"ल","w":"व","v":"व","s":"स","h":"ह","f":"फ","x":"छ","z":"ज","q":"क"}
VOWEL_IND = {"aa":"आ","ai":"ऐ","au":"औ","ee":"ई","oo":"ऊ","a":"अ","i":"इ","u":"उ","e":"ए","o":"ओ"}
VOWEL_MATRA = {"aa":"ा","ai":"ै","au":"ौ","ee":"ी","oo":"ू","a":"","i":"ि","u":"ु","e":"े","o":"ो"}

def _match(s, i, table):
    for L in (3,2,1):
        k = s[i:i+L]
        if k in table:
            return k, table[k]
    return None, None

def rule_transliterate(roman):
    s = normalize_roman(roman)
    out, i = [], 0
    while i < len(s):
        ck, cv = _match(s, i, CONS)
        if ck:
            i += len(ck)
            vk, vv = _match(s, i, VOWEL_MATRA)
            if vk:
                out.append(cv + vv); i += len(vk)
            elif i >= len(s):
                out.append(cv)  # final inherent a kept (baseline simplification)
            else:
                out.append(cv + "्")
            continue
        vk, vv = _match(s, i, VOWEL_IND)
        if vk:
            out.append(vv); i += len(vk); continue
        i += 1
    return "".join(out)

def cer(pred, ref):
    if not ref:
        return 0.0 if not pred else 1.0
    return edit_distance(pred, ref, cap=max(len(pred), len(ref))) / len(ref)

COMMON = {'namaste': 'नमस्ते', 'k': 'के', 'xa': 'छ', 'chha': 'छ', 'cha': 'छ', 'hunxa': 'हुन्छ', 'huncha': 'हुन्छ', 'hunchha': 'हुन्छ', 'tapai': 'तपाईं', 'tapailai': 'तपाईंलाई', 'malai': 'मलाई', 'timro': 'तिम्रो', 'mero': 'मेरो', 'ghar': 'घर', 'kaha': 'कहाँ', 'aaja': 'आज', 'bholi': 'भोलि', 'ramro': 'राम्रो', 'sathi': 'साथी', 'dhanyabad': 'धन्यवाद', 'khana': 'खाना', 'pani': 'पानी', 'man': 'मन', 'janchhu': 'जान्छु', 'aauchhu': 'आउँछु', 'chhau': 'छौ', 'ho': 'हो', 'ma': 'म', 'timi': 'तिमी', 'hami': 'हामी', 'usle': 'उसले', 'aama': 'आमा', 'nepal': 'नेपाल', 'kathmandu': 'काठमाडौं', 'pokhara': 'पोखरा', 'sagarmatha': 'सगरमाथा', 'ke': 'के', 'gardai': 'गर्दै', 'kasto': 'कस्तो', 'kati': 'कति', 'baje': 'बजे', 'bhayo': 'भयो', 'bujhina': 'बुझिन', 'feri': 'फेरि', 'bhana': 'भन', 'chahiyo': 'चाहियो', 'sahayog': 'सहयोग', 'padhai': 'पढाइ', 'kitab': 'किताब', 'yo': 'यो', 'naam': 'नाम', 'bato': 'बाटो', 'sangai': 'सँगै', 'janchhau': 'जान्छौं', 'baschha': 'बस्छ', 'paisa': 'पैसा', 'aliali': 'अलिअलि', 'matra': 'मात्र', 'chhito': 'छिटो', 'aau': 'आऊ', 'hai': 'है', 'sakiyo': 'सकियो', 'aba': 'अब', 'chaldaina': 'चल्दैन', 'kina': 'किन', 'sutna': 'सुत्न', 'bihana': 'बिहान', 'uthnu': 'उठ्नु', 'parchha': 'पर्छ', 'dherai': 'धेरै', 'janu': 'जानु', 'pathaideu': 'पठाइदेऊ', 'khayau': 'खायौ', 'piuna': 'पिउन', 'bolna': 'बोल्न', 'jane': 'जाने', 'mausam': 'मौसम', 'bata': 'बाट', 'hu': 'हुँ', 'hunuhunchha': 'हुनुहुन्छ', 'garyo': 'गर्\u200dयो', 'banaunu': 'बनाउनु', 'le': 'ले', 'maile': 'मैले', 'lai': 'लाई'}
