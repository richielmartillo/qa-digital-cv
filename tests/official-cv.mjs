import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
const read = path => readFileSync(new URL('../' + path, import.meta.url));
const officialHash = 'f02b5c439da5ff5bbb81edccd2eac66d6239d254f8a5aea08804228d5f076f0e';
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
test('original and downloadable copy are byte-identical to the reviewed two-page PDF', () => {
  const source = read('assets/cv/curriculo-richard-balestrim.pdf');
  const copy = read('assets/cv/Richard_Marlon_Balestrim_CV_PT.pdf');
  assert.equal(hash(source), officialHash);
  assert.equal(hash(copy), officialHash);
  assert.deepEqual(copy, source);
  assert.equal(copy.subarray(0,5).toString(), '%PDF-');
});
test('official facts and all complementary courses remain visible in Portuguese HTML', () => {
  const html = read('index.html').toString();
  for (const fact of ['Richard Marlon','Balestrim','Agosto/2026','2022','uTest','Anthor','25 anos','Buenos Aires','2009','2025','2026','Cypress','Cucumber','Postman','Appium','WebdriverIO','Charles Proxy','Docker','Jenkins','k6','JMeter','TypeScript','React','Python','SQL','MongoDB','ADB','Logcat']) assert.ok(html.includes(fact), fact);
  const pt = JSON.parse(read('locales/pt-BR.json'));
  for (let n=0;n<8;n++) assert.ok(html.includes(pt['course'+n]));
  for (const fact of ['junho/2026','julho/2026','agosto/2026','25 testes','94,44%','Jest','Supertest','Swagger']) assert.ok(html.includes(fact), fact);
  assert.doesNotMatch(html, /em transição de carreira/i);
});
test('download works without JS and resolves below a GitHub Pages repository path', () => {
  const html = read('index.html').toString();
  const tag = html.match(/<a class="download-button"[^>]+>/)[0];
  assert.match(tag, /download="Richard_Marlon_Balestrim_CV_PT.pdf"/);
  assert.doesNotMatch(tag, /js-control|onclick|target=/);
  const href = tag.match(/href="([^"]+)"/)[1];
  assert.equal(new URL(href,'https://richielmartillo.github.io/qa-digital-cv/').pathname, '/qa-digital-cv/assets/cv/Richard_Marlon_Balestrim_CV_PT.pdf');
  for (const lang of ['pt-BR','es-AR','en']) {
    const cat = JSON.parse(read('locales/'+lang+'.json'));
    assert.match(cat.downloadNote, /Português|Español|English/);
    for (const key of ['internationalOne','internationalTwo','internationalThree','projectVersioning']) assert.ok(cat[key]);
  }
});
