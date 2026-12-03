// b49: publish on the post-tidy Dec 5 sheet (fixture read 05:10Z Dec 3): 14 fights, OUTSIDE_ empty, price_source by name.
// node test_publish_b49.js <Code.gs> <publish_to_site.gs> <fixture.json> <out_doc.json> [--positional]
'use strict';
const fs = require('fs'), vm = require('vm');
const [codeP, pubP, fixP, outP] = process.argv.slice(2);
const X = JSON.parse(fs.readFileSync(fixP, 'utf8'));
let pass = 0, fail = 0; const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL ' + m); } };
function colNum(s) { let n = 0; for (const ch of s) n = n * 26 + ch.charCodeAt(0) - 64; return n; }
function a1(s) { const m = /^([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?$/.exec(s); const r0 = +m[2], c0 = colNum(m[1]); return [r0, c0, m[3] ? +m[4] - r0 + 1 : 1, m[3] ? colNum(m[3]) - c0 + 1 : 1]; }
class Sheet { constructor(n) { this.n = n; this.cells = {}; } getName() { return this.n; } cell(r, c) { const k = r + ',' + c; return this.cells[k] || (this.cells[k] = { v: '', f: '' }); }
  getRange(r, c, nr, nc) { if (typeof r === 'string') [r, c, nr, nc] = a1(r); return new Range(this, r, c, nr || 1, nc || 1); } }
class Range { constructor(sh, r, c, nr, nc) { Object.assign(this, { sh, r, c, nr, nc }); }
  map(fn) { const o = []; for (let i = 0; i < this.nr; i++) { const row = []; for (let j = 0; j < this.nc; j++) row.push(fn(this.sh.cell(this.r + i, this.c + j))); o.push(row); } return o; }
  getValues() { return this.map(x => x.v); } getFormulas() { return this.map(x => x.f); } getValue() { return this.sh.cell(this.r, this.c).v; }
  set(v) { this.sh.cell(this.r, this.c).v = v; return this; } setF(f) { this.sh.cell(this.r, this.c).f = f; return this; } }
const SS = { s: {} }; ['Main Card', 'Prelims', 'Calculator', 'Feed'].forEach(n => SS.s[n] = new Sheet(n)); SS.getSheetByName = n => SS.s[n] || null;
const odds = s => Number(String(s).replace('+', ''));
[['Main Card', X.main], ['Prelims', X.pre]].forEach(([t, rows]) => rows.forEach((p, i) => { const r = 2 + i, sh = SS.s[t];
  sh.getRange(r, 1).set(p[0]); sh.getRange(r, 2).set(p[1]); sh.getRange(r, 3).set(p[2]); if (p[3]) { sh.getRange(r, 4).set(odds(p[3])); sh.getRange(r, 9).set(odds(p[4])); }
  sh.getRange(r, 44).set(p[5]); if (X.formula_rows[t].includes(r)) sh.getRange(r, 14).setF('=REC'); }));
X.calcA.forEach((n, i) => SS.s['Calculator'].getRange(2 + i, 1).set(n));
SS.s['Feed'].getRange(1, 6).set(new Date('2026-12-03T05:00:00Z'));
X.feed.forEach((x, i) => { const r = 6 + i, F = SS.s['Feed']; [x[0], x[1], x[2], x[3], x[4]].forEach((v, j) => F.getRange(r, 1 + j).set(v));
  F.getRange(r, 10).set(x[5]); F.getRange(r, 11).set(x[6]); F.getRange(r, 12).set(x[7]); F.getRange(r, 13).set(x[8]); });
let alerts = [];
const ctx = { console, JSON, Math, Date, String, Number, Object, Array, RegExp, isFinite, isNaN,
  SpreadsheetApp: { getActive: () => SS, getUi: () => ({ alert: (a, b) => alerts.push(String(b || a)), prompt: () => ({ getSelectedButton: () => 'OK', getResponseText: () => 'fn_adesanya_magomedov' }), ButtonSet: {}, Button: { OK: 'OK' } }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: () => null, setProperty() {} }) },
  UrlFetchApp: { fetch: () => { throw new Error('no network in test'); } }, Utilities: { base64Encode: s => s, Charset: {} }, Logger: { log() {} } };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(codeP, 'utf8') + '\n' + fs.readFileSync(pubP, 'utf8'), ctx);
vm.runInContext('syncLayout_ = function () {}; MAIN_ROWS = [2, 7]; PRE_ROWS = [2, 11];', ctx);   // loader defaults; Calculator links put prelims at calc row 8+
const doc = vm.runInContext("buildDoc_('fn_adesanya_magomedov')", ctx);
const outside = vm.runInContext('OUTSIDE_', ctx), miss = vm.runInContext('typeof PS_MISS_ === "undefined" ? [] : PS_MISS_', ctx);
fs.writeFileSync(outP, JSON.stringify(doc, null, 1) + '\n');
ok(doc.fights.length === 14, '14 fights exported (got ' + doc.fights.length + ')');
ok(outside.length === 0, 'OUTSIDE_ empty (got ' + JSON.stringify(outside) + ')');
ok(doc.fights.some(f => f.dog === 'Ion Cutelaba' && f.tab === 'Main Card' && f.row === 7 && f.calc_row === 7), 'Cutelaba present, Main Card row 7, Calculator row 7');
ok(doc.fights.some(f => f.dog === 'Robert Bryczek' && f.tab === 'Prelims' && f.row === 10 && f.calc_row === 16), 'Bryczek present, Prelims row 10, Calculator row 16');
const bad = doc.fights.filter(f => !f.price_source || f.price_source.dog !== f.dog || f.price_source.fav !== f.fav);
ok(bad.length === 0, 'price_source dog/fav = fight dog/fav on all 14; mismatches: ' + bad.map(f => f.tab + ' row ' + f.row + ' ' + f.dog + ' -> ' + (f.price_source ? f.price_source.dog + ' vs ' + f.price_source.fav : 'null')).join('; '));
ok(miss.length === 0, 'no PS_MISS_ lines');
ok(new Set(doc.fights.map(f => f.price_source && f.price_source.order)).size === 14, '14 distinct Feed rows used');
vm.runInContext('previewPublish()', ctx);
ok(alerts.length === 1 && /price row matches 14\/14/.test(alerts[0]) && !/NOT exported/.test(alerts[0]), 'Preview: price row matches 14/14, nothing listed as NOT exported');
console.log(alerts[0].split('\n')[0]);
console.log((fail ? 'FAILED' : 'PASS') + ': ' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
