import fs from 'fs';
import assert from 'assert';

const els = {};
const makeEl = () => ({
  value: '', checked: true, textContent: '', innerHTML: '', hidden: false,
  className: '', dataset: {}, style: {},
  classList: { add() {}, remove() {}, toggle() {} },
  setAttribute() {}, addEventListener() {}, appendChild() {}, append() {},
  focus() {}, querySelectorAll: () => []
});
const el = id => els[id] ??= makeEl();
global.document = { getElementById: el, querySelectorAll: () => [], createElement: makeEl };
global.localStorage = { getItem: () => '{}', setItem() {}, removeItem() {} };
global.fetch = async u => ({
  ok: true,
  json: async () => JSON.parse(fs.readFileSync('web/' + u, 'utf8')),
  text: async () => fs.readFileSync('web/' + u, 'utf8')
});
eval(fs.readFileSync('web/app.js', 'utf8') + ';globalThis.__load=load;globalThis.__convert=convert;');
await globalThis.__load();

const html = fs.readFileSync('web/index.html', 'utf8');
assert.ok(html.includes('>namaste sathi, k xa? hunxa ma bholidekhi college janxu .</textarea>'));

const cases = [
  ['namaste sathi, k xa? hunxa ma bholidekhi college janxu .', 'नमस्ते साथी, के छ? हुन्छ म भोलिदेखि कलेज जान्छु।'],
  ['aaja ghar janxu. bholi feri aauchhu .', 'आज घर जान्छु। भोलि फेरि आउँछु।'],
  ['timi kaha baschhau . ma pokhara baschhu.', 'तिमी कहाँ बस्छौ। म पोखरा बस्छु।'],
  ['mero number 3.5 chha, site example.com ho.', 'मेरो नुम्बर 3.5 छ, सिटे example.com हो।'],
  ['version 1.2.3 chha, email ram@example.com ho.', 'वर्सन 1.2.3 छ, email ram@example.com हो।'],
  ['Dr. Ram aauchha, e.g. bholi.', 'Dr. राम आउँछ, e.g. भोलि।'],
  ['A. B. Ram aauchha.', 'A. B. राम आउँछ।'],
  ['ma janxu...', 'म जान्छु...'],
  ['ma janxu | timi aauchhau', 'म जान्छु। तिमी आउँछौ']
];
for (const [roman, expected] of cases) {
  el('input').value = roman;
  globalThis.__convert();
  assert.equal(el('output').textContent, expected, roman);
}
console.log('punctuation cases pass', cases.length);
