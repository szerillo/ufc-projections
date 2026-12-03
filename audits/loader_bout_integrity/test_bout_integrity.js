// Tests for bout_integrity.gs against the real loader code (patched with apply_hooks.py) on a mock spreadsheet.
// node test_bout_integrity.js <patched Code.gs> <stale_input_guard.gs> <bout_integrity.gs>
'use strict';
const fs = require('fs'), vm = require('vm');
const [codeP, guardP, biP] = process.argv.slice(2);
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL ' + m); } };

// ---- mock SpreadsheetApp (cells hold {v, f}; formulas are stored as given and returned as R1C1 too) ----
function colNum(s) { let n = 0; for (const ch of s) n = n * 26 + ch.charCodeAt(0) - 64; return n; }
function a1(s) { const m = /^([A-Z]+)(\d+)(?::([A-Z]+)(\d+))?$/.exec(s); const r0 = +m[2], c0 = colNum(m[1]); return [r0, c0, m[3] ? +m[4] - r0 + 1 : 1, m[3] ? colNum(m[3]) - c0 + 1 : 1]; }
class Sheet {
  constructor(name) { this.name = name; this.cells = {}; this.maxCol = 45; }
  getName() { return this.name; }
  cell(r, c) { const k = r + ',' + c; return this.cells[k] || (this.cells[k] = { v: '', f: '' }); }
  getRange(r, c, nr, nc) { if (typeof r === 'string') [r, c, nr, nc] = a1(r); return new Range(this, r, c, nr || 1, nc || 1); }
  getLastColumn() { return this.maxCol; }
  insertRowsBefore() {}
}
class Range {
  constructor(sh, r, c, nr, nc) { Object.assign(this, { sh, r, c, nr, nc }); }
  map(fn) { const o = []; for (let i = 0; i < this.nr; i++) { const row = []; for (let j = 0; j < this.nc; j++) row.push(fn(this.sh.cell(this.r + i, this.c + j))); o.push(row); } return o; }
  each(arr, fn) { for (let i = 0; i < this.nr; i++) for (let j = 0; j < this.nc; j++) fn(this.sh.cell(this.r + i, this.c + j), arr ? arr[i][j] : undefined); return this; }
  getValues() { return this.map(x => x.v); } getDisplayValues() { return this.map(x => String(x.v)); }
  getFormulas() { return this.map(x => x.f); } getFormulasR1C1() { return this.map(x => x.f); }
  getFormula() { return this.sh.cell(this.r, this.c).f; } getValue() { return this.sh.cell(this.r, this.c).v; }
  setValues(a) { return this.each(a, (x, v) => { if (typeof v === 'string' && v[0] === '=') { x.f = v; x.v = '#'; } else { x.f = ''; x.v = v; } }); }
  setFormulas(a) { return this.each(a, (x, v) => { x.f = v; x.v = '#'; }); }
  setValue(v) { return this.setValues([[v]]); }
  setFormula(f) { return this.setFormulas([[f]]); } setFormulaR1C1(f) { return this.setFormulas([[f]]); }
  clearContent() { return this.each(null, x => { x.v = ''; x.f = ''; }); }
  setNumberFormat() { return this; } setFontWeight() { return this; }
  getRow() { return this.r; } getLastRow() { return this.r + this.nr - 1; } getColumn() { return this.c; } getLastColumn() { return this.c + this.nc - 1; } getSheet() { return this.sh; }
}
let alerts = [];
function makeSS() {
  const s = { sheets: {} };
  ['Main Card', 'Prelims', 'Calculator', 'Feed'].forEach(n => s.sheets[n] = new Sheet(n));
  s.getSheetByName = n => s.sheets[n] || null;
  return s;
}
let SS;
const ctx = {
  console, JSON, Math, Date, String, Number, Object, Array, RegExp,
  SpreadsheetApp: { getActive: () => SS, getUi: () => ({ alert: m => { alerts.push(String(m)); }, ButtonSet: {}, Button: {} }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: () => null }) },
  UrlFetchApp: {}, Utilities: {}, Logger: { log() {} }, CacheService: {}, LockService: {}
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(codeP, 'utf8') + '\n' + fs.readFileSync(guardP, 'utf8') + '\n' + fs.readFileSync(biP, 'utf8'), ctx);

// ---- build tonight's broken state: 6 main rows (2-7), 10 prelim rows (2-11), Calculator 2-17 linked ----
const FORM = { 5: '=E', 6: '=F', 7: '=G', 8: '=H', 10: '=J', 11: '=K', 12: '=L', 13: '=M', 14: '=N', 32: '=AF', 22: '=V' };
function setup() {
  SS = makeSS(); alerts = [];
  const mc = SS.sheets['Main Card'], pr = SS.sheets['Prelims'], calc = SS.sheets['Calculator'];
  vm.runInContext('MAIN_ROWS = [2, 7]; PRE_ROWS = [2, 11]; WARN.length = 0;', ctx);
  const main = [['Kopylov', 'Adesanya'], ['Amosov', 'Garry'], ['Chokheli', 'Dulatov'], ['Mairon Santos', 'Abdullaev'], ['', ''], ['Cutelaba', 'Tuchalov']];
  const pre = [['Gnizditskiy', 'Satybaldiev'], ['Gabriel Santos', 'Riley'], ['Sosa', 'Hussein'], ['Brener', 'Rebecki'], ['Rodrigues', 'Duclos'],
    ['Bruno Silva', 'Filho'], ['Osmanli', 'Andrusca'], ['Park', 'Tulio'], ['Bryczek', 'Daniyalbekov'], ['', '']];
  main.forEach((p, i) => { mc.getRange(2 + i, 2, 1, 2).setValues([p]); });
  pre.forEach((p, i) => { pr.getRange(2 + i, 2, 1, 2).setValues([p]); });
  // formulas: Main Card rows 2-6 have them (row 7 missing = bug a); Prelims rows 2-9 (rows 10-11 missing = bug a)
  for (let r = 2; r <= 6; r++) Object.entries(FORM).forEach(([c, f]) => mc.getRange(r, +c).setFormula(f));
  for (let r = 2; r <= 9; r++) Object.entries(FORM).forEach(([c, f]) => pr.getRange(r, +c).setFormula(f));
  pr.getRange(4, 8).setFormula('=H_custom');            // a row with a deliberately different formula: must be kept
  for (let r = 2; r <= 17; r++) { const tab = r <= 7 ? 'Main Card' : 'Prelims', tr = r <= 7 ? r : r - 6;
    calc.getRange(r, 1).setFormula("='" + tab + "'!B" + tr); calc.getRange(r, 2).setValue('x'); calc.getRange(r, 7).setFormula('=CALC_G'); }
  calc.getRange(16, 7).clearContent();                    // Calculator row of Prelims 10 missing a formula
  // stale inputs: Main Card row 6 (empty, was Spivac) holds Spivac's Markov; Riley-Santos inputs live on Prelims row 3
  calc.getRange(6, 10).setValue(0.338); mc.getRange(6, 42).setValue(0.35); mc.getRange(6, 43).setValue(0.62);
  calc.getRange(9, 10).setValue(0.509); pr.getRange(3, 42).setValue(0.52); pr.getRange(3, 43).setValue(0.39);
  // an unrelated row's inputs that must never be touched
  calc.getRange(3, 10).setValue(0.552); mc.getRange(3, 42).setValue(0.66);
  return { mc, pr, calc };
}
const card = { fights: [
  { dog: 'Kopylov', fav: 'Adesanya', main: true }, { dog: 'Amosov', fav: 'Garry', main: true }, { dog: 'Gabriel Santos', fav: 'Riley', main: true },
  { dog: 'Chokheli', fav: 'Dulatov', main: true }, { dog: 'Mairon Santos', fav: 'Abdullaev', main: true }, { dog: 'Cutelaba', fav: 'Tuchalov', main: true }],
  ext: [{ a: 'Gabriel Santos', b: 'Riley', src: 'BestFightOdds' }], srcDown: [] };

// T1: self-check on the broken state fails loudly with each problem named
let { mc, pr, calc } = setup();
let res = vm.runInContext('biCheck_(SpreadsheetApp.getActive())', ctx);
const F = res.fail.join('\n');
ok(/Main Card row 7 \(Cutelaba vs Tuchalov\): no formula in E, F, G, H, J, K, L, M, N, V, AF/.test(F), 'T1 names Main Card row 7 missing formulas');
ok(/Prelims row 10 \(Bryczek vs Daniyalbekov\): no formula in E/.test(F), 'T1 names Prelims row 10 missing formulas');
ok(/Calculator row 16 \(Bryczek vs Daniyalbekov\): no formula in G/.test(F), 'T1 names Calculator row 16');
ok(res.warn.some(w => /Prelims row 4 .*: H formula differs/.test(w)), 'T1 a different existing formula is a warning, not a failure');
vm.runInContext('biSelfCheck_(SpreadsheetApp.getActive())', ctx);
ok(alerts.length === 1 && alerts[0].startsWith('!!! BOUT SELF-CHECK FAILED'), 'T1 self-check alerts with the failure header');

// T2: refresh path. Riley-Santos moved to the main card; the hook clears its prelim row; inputs follow the fight.
({ mc, pr, calc } = setup());
ctx.__card = card;
vm.runInContext(`var __pre = biBefore_(SpreadsheetApp.getActive());
  var __sh = SpreadsheetApp.getActive().getSheetByName('Prelims');
  // the patched writeTab_ !fq hook (the loader's own refresh would also place prices; names are what matter here)
  [3].forEach(function (row) { var cur = __sh.getRange(row, 2, 1, 2).getValues()[0];
    if (biMoved_(__card, __sh, cur[0], cur[1])) __sh.getRange(row, 1, 1, 3).clearContent(); });
  SpreadsheetApp.getActive().getSheetByName('Main Card').getRange(6, 2, 1, 2).setValues([['Gabriel Santos', 'Riley']]);
  biAfterWrite_(SpreadsheetApp.getActive(), __pre, {}, false);`, ctx);
ok(pr.getRange(3, 2).getValue() === '', 'T2 moved bout cleared from Prelims row 3 (no duplicate)');
ok(calc.getRange(6, 10).getValue() === 0.509 && mc.getRange(6, 42).getValue() === 0.52 && mc.getRange(6, 43).getValue() === 0.39, "T2 Spivac's stale J/AP/AQ gone; Riley-Santos's own inputs moved with the bout");
ok(calc.getRange(9, 10).getValue() === '' && pr.getRange(3, 42).getValue() === '', 'T2 old prelim row inputs cleared');
ok(calc.getRange(3, 10).getValue() === 0.552 && mc.getRange(3, 42).getValue() === 0.66, 'T2 unrelated row untouched');
ok(/Main Card row 6: empty row -> Gabriel Santos vs Riley; hand inputs reset, and the inputs from Prelims row 3 \(where this bout was\) moved here/.test(ctx.WARN.join('\n')), 'T2 load message names the row change: ' + ctx.WARN.join(' | '));

// T2b: tonight's exact state. Riley-Santos is ALREADY on Main Card row 6 (with Spivac's stale inputs) AND Prelims row 3.
({ mc, pr, calc } = setup());
mc.getRange(6, 2, 1, 2).setValues([['Gabriel Santos', 'Riley']]);
vm.runInContext(`WARN.length = 0; var __pre = biBefore_(SpreadsheetApp.getActive());
  var __sh = SpreadsheetApp.getActive().getSheetByName('Prelims'), cur = __sh.getRange(3, 2, 1, 2).getValues()[0];
  if (biMoved_(__card, __sh, cur[0], cur[1])) __sh.getRange(3, 1, 1, 3).clearContent();
  biAfterWrite_(SpreadsheetApp.getActive(), __pre, {}, false);`, ctx);
ok(pr.getRange(3, 2).getValue() === '', 'T2b duplicate removed from Prelims row 3');
ok(calc.getRange(6, 10).getValue() === 0.509 && mc.getRange(6, 42).getValue() === 0.52 && mc.getRange(6, 43).getValue() === 0.39, "T2b Main Card row 6: Spivac's 0.338/0.35/0.62 replaced by Riley-Santos's own inputs");
ok(calc.getRange(3, 10).getValue() === 0.552, 'T2b unrelated row untouched');

// T3: biMoved_ is false for a true cancellation (bout not on the card) and for a bout on its own tab
ok(!vm.runInContext("biMoved_(__card, SpreadsheetApp.getActive().getSheetByName('Prelims'), 'Spivac', 'Pinto')", ctx), 'T3 cancelled bout is not a move (old refuse/remove path still applies)');
ok(!vm.runInContext("biMoved_(__card, SpreadsheetApp.getActive().getSheetByName('Main Card'), 'Riley', 'Gabriel Santos')", ctx), 'T3 bout on its own tab is not a move (orientation ignored)');

// T4: replacement on a row (one fighter swapped): only that row resets
({ mc, pr, calc } = setup());
vm.runInContext(`var __pre = biBefore_(SpreadsheetApp.getActive());
  SpreadsheetApp.getActive().getSheetByName('Main Card').getRange(2, 2, 1, 2).setValues([['Magomedov', 'Adesanya']]);`, ctx);
calc.getRange(2, 10).setValue(0.71);
vm.runInContext(`__pre.rows['Main Card#2'].key = biKey_('Magomedov', 'Adesanya'); __pre.rows['Main Card#2'].dog = 'Magomedov';
  SpreadsheetApp.getActive().getSheetByName('Main Card').getRange(2, 2, 1, 2).setValues([['Kopylov', 'Adesanya']]);
  biAfterWrite_(SpreadsheetApp.getActive(), __pre, {}, false);`, ctx);
ok(calc.getRange(2, 10).getValue() === '', 'T4 replaced bout: its row J cleared');
ok(calc.getRange(3, 10).getValue() === 0.552, 'T4 other rows untouched');

// T5: favorite flip of the same two fighters is not a bout change
({ mc, pr, calc } = setup());
vm.runInContext(`var __pre = biBefore_(SpreadsheetApp.getActive());
  SpreadsheetApp.getActive().getSheetByName('Main Card').getRange(3, 2, 1, 2).setValues([['Garry', 'Amosov']]);
  biAfterWrite_(SpreadsheetApp.getActive(), __pre, {}, false);`, ctx);
ok(calc.getRange(3, 10).getValue() === 0.552, 'T5 flip keeps inputs');

// T6: re-stamp fixes missing formulas, keeps typed inputs and different formulas, then the self-check passes
({ mc, pr, calc } = setup());
mc.getRange(7, 32).setValue(0.4);          // typed AF (hand input column) on the formula-less row: must be kept
mc.getRange(7, 14).setValue('BET X');      // typed value in Bet Rec N: replaced by the template formula
vm.runInContext('WARN.length = 0; var __o = biRestamp_(SpreadsheetApp.getActive());', ctx);
ok(mc.getRange(7, 5).getFormula() === '=E' && mc.getRange(7, 14).getFormula() === '=N', 'T6 Main Card row 7 E and N re-stamped');
ok(pr.getRange(10, 32).getFormula() === '=AF' && pr.getRange(10, 14).getFormula() === '=N', 'T6 Prelims row 10 AF and N re-stamped');
ok(mc.getRange(7, 32).getValue() === 0.4 && !mc.getRange(7, 32).getFormula(), 'T6 typed hand input kept');
ok(pr.getRange(4, 8).getFormula() === '=H_custom', 'T6 a different existing formula is never replaced');
ok(calc.getRange(16, 7).getFormula() === '=CALC_G', 'T6 Calculator row 16 re-stamped');
ok(pr.getRange(11, 5).getFormula() === '', 'T6 empty Prelims row 11 is not stamped (not live)');
ok(/typed values replaced.*Main Card[!]N7 \(typed BET X\)/.test(ctx.WARN.join('\n')), 'T6 replaced typed value is reported');
res = vm.runInContext('biCheck_(SpreadsheetApp.getActive())', ctx);
ok(res.fail.length === 0, 'T6 self-check passes after re-stamp: ' + res.fail.join(' | '));

// T7: duplicates across tabs and a fighter in two bouts fail the self-check
({ mc, pr, calc } = setup());
vm.runInContext('biRestamp_(SpreadsheetApp.getActive())', ctx);
mc.getRange(6, 2, 1, 2).setValues([['Riley', 'Gabriel Santos']]);
for (const [c, f] of Object.entries(FORM)) mc.getRange(6, +c).setFormula(f);
res = vm.runInContext('biCheck_(SpreadsheetApp.getActive())', ctx);
ok(res.fail.some(x => /Riley vs Gabriel Santos is on Main Card row 6 AND Prelims row 3|Gabriel Santos vs Riley is on Main Card row 6 AND Prelims row 3/.test(x)), 'T7 duplicate bout across tabs fails: ' + res.fail.join(' | '));

// T9 (fix d): a row with both names blank shows blank after re-stamp; live rows, inputs, AR and Main Card row 2 untouched
({ mc, pr, calc } = setup());
for (const [c, f] of Object.entries(FORM)) pr.getRange(11, +c).setFormula(f);   // ex-Riley style: empty row still carrying formulas
pr.getRange(11, 42).setValue(0.52); pr.getRange(11, 44).setValue(false); pr.getRange(11, 23).setValue(0.3);   // typed AP input, AR box, typed W override
vm.runInContext('WARN.length = 0; biRestamp_(SpreadsheetApp.getActive())', ctx);
ok(Object.keys(FORM).every(c => pr.getRange(11, +c).getFormula() === '' && pr.getRange(11, +c).getValue() === ''), 'T9 blank Prelims row 11: template formulas cleared');
ok(Object.keys(FORM).every(c => mc.getRange(6, +c).getFormula() === ''), 'T9 blank Main Card row 6: template formulas cleared');
ok(pr.getRange(11, 42).getValue() === 0.52 && pr.getRange(11, 44).getValue() === false && pr.getRange(11, 23).getValue() === 0.3, 'T9 typed AP input, typed W override and Publish box AR kept');
ok(Object.keys(FORM).every(c => pr.getRange(10, +c).getFormula() === FORM[c]) && mc.getRange(3, 5).getFormula() === '=E', 'T9 live rows keep their formulas');
ok(/formulas cleared on blank row\(s\).*Main Card row 6.*Prelims row 11/.test(ctx.WARN.join('\n')), 'T9 cleared rows reported: ' + ctx.WARN.join(' | '));
res = vm.runInContext('biCheck_(SpreadsheetApp.getActive())', ctx);
ok(res.fail.length === 0, 'T9 self-check still passes: ' + res.fail.join(' | '));
// a bout landing in the blanked row gets its formulas back on the next re-stamp
pr.getRange(11, 2, 1, 2).setValues([['New Dog', 'New Fav']]);
calc.getRange(17, 1).setFormula("='Prelims'!B11");
vm.runInContext('biRestamp_(SpreadsheetApp.getActive())', ctx);
ok(Object.keys(FORM).every(c => pr.getRange(11, +c).getFormula() === FORM[c]), 'T9 bout lands in the blanked row: formulas re-stamped');
// Main Card row 2 (loader template row) is never cleared, even blank
({ mc, pr, calc } = setup());
mc.getRange(2, 2, 1, 2).setValues([['', '']]);
vm.runInContext('biRestamp_(SpreadsheetApp.getActive())', ctx);
ok(Object.keys(FORM).every(c => mc.getRange(2, +c).getFormula() === FORM[c]), 'T9 Main Card row 2 template row never cleared');

// T8: patched Code.gs carries all 5 hooks exactly once
const code = fs.readFileSync(codeP, 'utf8');
['biBefore_(ss)', 'biAfterWrite_(ss, biPre, opt, !!snap)', 'biRestamp_(ss); biSelfCheck_(ss)', 'biMoved_(opt.card, sh, cur[q][0], cur[q][1])', "'biSelfCheckMenu'"].forEach(h => ok(code.split(h).length === 2, 'T8 hook once: ' + h));

console.log((fail ? 'FAILED' : 'PASS') + ': ' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
