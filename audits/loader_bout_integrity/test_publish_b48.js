// Tests for publish_to_site.gs b48 (row layout from the loader, Bet Rec formula gate, duplicate refusal) on a mock sheet.
// node test_publish_b48.js <Code.gs> <publish_to_site.gs>
'use strict';
const fs = require('fs'), vm = require('vm');
const [codeP, pubP] = process.argv.slice(2);
let pass = 0, fail = 0; const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL ' + m); } };
function colNum(s) { let n = 0; for (const ch of s) n = n * 26 + ch.charCodeAt(0) - 64; return n; }
function a1(s) { const m = /^([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?$/.exec(s); const r0 = +m[2], c0 = colNum(m[1]); return [r0, c0, m[3] ? +m[4] - r0 + 1 : 1, m[3] ? colNum(m[3]) - c0 + 1 : 1]; }
class Sheet { constructor(n) { this.n = n; this.cells = {}; } getName() { return this.n; } cell(r, c) { const k = r + ',' + c; return this.cells[k] || (this.cells[k] = { v: '', f: '' }); }
  getRange(r, c, nr, nc) { if (typeof r === 'string') [r, c, nr, nc] = a1(r); return new Range(this, r, c, nr || 1, nc || 1); } getLastColumn() { return 45; } }
class Range { constructor(sh, r, c, nr, nc) { Object.assign(this, { sh, r, c, nr, nc }); }
  map(fn) { const o = []; for (let i = 0; i < this.nr; i++) { const row = []; for (let j = 0; j < this.nc; j++) row.push(fn(this.sh.cell(this.r + i, this.c + j))); o.push(row); } return o; }
  getValues() { return this.map(x => x.v); } getFormulas() { return this.map(x => x.f); } getValue() { return this.sh.cell(this.r, this.c).v; } getFormula() { return this.sh.cell(this.r, this.c).f; }
  setValue(v) { const x = this.sh.cell(this.r, this.c); x.v = v; x.f = ''; return this; } setFormula(f) { const x = this.sh.cell(this.r, this.c); x.f = f; x.v = '#'; return this; } }
let SS, alerts = [];
const ctx = { console, JSON, Math, Date, String, Number, Object, Array, RegExp, isFinite,
  SpreadsheetApp: { getActive: () => SS, getUi: () => ({ alert: m => alerts.push(String(m)), prompt: () => ({ getSelectedButton: () => 'OK', getResponseText: () => 'fn_adesanya_magomedov' }), ButtonSet: {}, Button: { OK: 'OK' } }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: () => null, setProperty() {} }) },
  UrlFetchApp: { fetch: () => { throw new Error('no network in test'); } }, Utilities: { base64Encode: s => s, Charset: {} }, Logger: { log() {} } };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(codeP, 'utf8') + '\n' + fs.readFileSync(pubP, 'utf8'), ctx);
vm.runInContext('syncLayout_ = function () {};', ctx);   // layout fixed by the test: Main Card 2-7, Prelims 2-11
function setup(dup) {
  SS = { s: {} }; ['Main Card', 'Prelims', 'Calculator', 'Feed'].forEach(n => SS.s[n] = new Sheet(n)); SS.getSheetByName = n => SS.s[n] || null; alerts = [];
  vm.runInContext('MAIN_ROWS = [2, 7]; PRE_ROWS = [2, 11];', ctx);
  const main = [['Kopylov', 'Adesanya'], ['Amosov', 'Garry'], ['Gabriel Santos', 'Riley'], ['Chokheli', 'Dulatov'], ['Mairon Santos', 'Abdullaev'], ['Cutelaba', 'Tuchalov']];
  const pre = [[dup ? 'Gabriel Santos' : 'Gnizditskiy', dup ? 'Riley' : 'Satybaldiev'], ['Sosa', 'Hussein'], ['Brener', 'Rebecki'], ['Rodrigues', 'Duclos'], ['Bruno Silva', 'Filho'], ['Osmanli', 'Andrusca'], ['Park', 'Tulio'], ['Bryczek', 'Daniyalbekov'], ['Extra', 'NoFormula']];
  const put = (sh, rows, offset) => rows.forEach((p, i) => { const r = 2 + i; sh.getRange(r, 2).setValue(p[0]); sh.getRange(r, 3).setValue(p[1]); sh.getRange(r, 4).setValue(120); sh.getRange(r, 9).setValue(-140);
    sh.getRange(r, 44).setValue(true); if (!(sh.n === 'Prelims' && r === 10)) sh.getRange(r, 14).setFormula('=REC');
    SS.s['Calculator'].getRange(r + offset, 1).setValue(p[0]); });
  put(SS.s['Main Card'], main, 0); put(SS.s['Prelims'], pre, 6);
  [...main, ...pre].forEach((p, i) => { const r = 1 + i; const F = SS.s['Feed']; F.getRange(r, 1).setValue(i + 1); F.getRange(r, 2).setValue(i < 6 ? 'MC' : 'P'); F.getRange(r, 4).setValue(p[0]); F.getRange(r, 5).setValue(p[1]); });
}
setup(false);
let doc = vm.runInContext("buildDoc_('fn_adesanya_magomedov')", ctx);
const rows = doc.fights.map(f => f.tab + '#' + f.row);
ok(rows.includes('Main Card#7') && doc.fights.find(f => f.row === 7 && f.tab === 'Main Card').calc_row === 7, 'T1 6th main-card bout (row 7) exported, Calculator row 7');
ok(rows.includes('Prelims#9') && doc.fights.find(f => f.tab === 'Prelims' && f.row === 9).calc_row === 15, 'T1 Prelims row 9 exported, Calculator row 15 (offset 6)');
ok(!rows.includes('Prelims#10') && vm.runInContext('OUTSIDE_.join("|")', ctx).includes('Prelims row 10: Extra vs NoFormula (ticked) has no Bet Rec formula in N'), 'T2 row without the Bet Rec formula skipped and named');
ok(doc.fights.length === 14, 'T2 14 of 15 ticked rows exported (got ' + doc.fights.length + ')');
ok(doc.fights.filter(f => /Riley/.test(f.dog + f.fav)).length === 1 && doc.fights.find(f => /Riley/.test(f.fav)).tab === 'Main Card' && doc.fights.find(f => /Riley/.test(f.fav)).row === 4, 'T3 Riley-Santos once, Main Card');
ok(vm.runInContext('pubDupes_', ctx)(doc.fights).length === 0, 'T3 no duplicates');
setup(true);
vm.runInContext('previewPublish()', ctx);
ok(alerts.length === 1 && /^REFUSED, nothing exported: the same bout is ticked on two rows\.\nGabriel Santos vs Riley: Main Card row 4 and Prelims row 2/.test(alerts[0]), 'T4 duplicate tick refused with both rows named: ' + alerts[0]);
console.log((fail ? 'FAILED' : 'PASS') + ': ' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
