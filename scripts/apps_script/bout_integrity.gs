/**
 * Bout integrity (loader fix, Dec 2 2026, for Sean via Kirk). File: bout_integrity.gs, next to Code.gs.
 *
 * Fixes three bugs the Dec 2 card swap exposed:
 *  (a) A row that comes into use (replacement bout, or a row below the old formula block) had no formulas in E:N / AF etc.,
 *      so no model and no Bet Rec. Fix: biRestamp_ re-writes every formula column on every card row of Main Card, Prelims
 *      and Calculator from the column's template on EVERY load, add, remove and refresh.
 *  (b) A bout moved between Main Card and Prelims was held on its old tab ("still listed on a price source"), so it showed
 *      twice; the row it moved into kept the previous bout's Markov J/AP/AQ. Fix: biMoved_ lets writeTab_ clear a row whose
 *      bout is on the card in the other section; biAfterWrite_ moves that bout's hand inputs with it.
 *  (c) A bout change must reset only that row's hand inputs. Fix: biAfterWrite_ compares every row's bout before and after
 *      the write; for a changed row (replacement, removal, move-in, move-out) it clears that row's typed hand inputs
 *      (Calculator C D E J K M AI; tab AD AE AF AH AI AJ AP AQ), then re-attaches the inputs that belong to the new bout if
 *      it came from another row. Rows whose bout did not change are never touched. A favorite flip of the same two
 *      fighters is not a bout change.
 *  (d) Blank rows (Dec 3, Kirk): a card row with BOTH names blank inside the loader layout (the ex-Riley Prelims row 2)
 *      still showed the template's output (0.0%, #DIV/0!, #N/A, "-"). Fix: biBlankRows_ clears the formula cells of the
 *      template columns on that tab row (only cells that hold a formula), so it shows blank. Formula TEXT is never changed (no IF($B="",...) wrap), so the
 *      live rows keep their exact formulas; when a bout lands in the row, (a) re-stamps it on that load. Never cleared:
 *      Main Card row 2 (the loader's fillFormulas_ template row), tab A:C, the AR Publish box, any typed value (hand
 *      inputs, method overrides), and the Calculator (its row 2 is also a loader template).
 *  Self-check: biSelfCheck_ runs at the end of every load and fails loudly (first line of the load message plus its own
 *  alert) if any live row lacks a template formula, a live row has no Calculator link, or a bout or a fighter is on two
 *  rows. Menu "UFC > Run bout self-check" runs it on demand.
 *
 * Template = for each column, the most common formula (R1C1, so row-relative references compare equal) among that tab's
 * card rows, used only when at least 2 rows and at least half of the rows that have any formula in the column carry it.
 * Rules when re-stamping a cell:
 *  - empty cell: write the template formula;
 *  - typed value in a hand-input column or in a method-override column (tab V W X Z AA AB): left alone (Sean's input);
 *  - typed value in any other formula column: replaced by the template formula (listed in the load message);
 *  - a DIFFERENT formula already in the cell: never replaced (listed as a self-check warning, not a failure).
 * Depends on Code.gs (MAIN_ROWS, PRE_ROWS, WARN) and stale_input_guard (guardMap_, GUARD, guardStamp_).
 */
var BI = {
  TABS: ['Main Card', 'Prelims'],
  CALC_INPUT: [3, 4, 5, 10, 11, 13, 35],          // Calculator C D E J K M AI (hand inputs)
  TAB_INPUT: [30, 31, 32, 34, 35, 36, 42, 43],     // tab AD AE AF AH AI AJ AP AQ (hand inputs)
  TAB_OVERRIDE: [22, 23, 24, 26, 27, 28],          // tab V W X Z AA AB (typed method overrides allowed)
  CALC_SKIP: [1, 26],                              // Calculator A (row links, owned by relink_) and Z (card-wide formula)
  TAB_SKIP: [1, 2, 3],                             // tab A B C (tag, names: written by the loader)
  FAIL: '!!! BOUT SELF-CHECK FAILED'
};

function biNorm_(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z]/g, ''); }
function biKey_(a, b) { var x = [biNorm_(a), biNorm_(b)].filter(String).sort(); return x.length === 2 ? x.join('|') : (x.length ? x[0] + '|' : ''); }
function biRows_(t) { return t === 'Main Card' ? MAIN_ROWS : PRE_ROWS; }
function biLetter_(c) { var s = ''; while (c > 0) { var m = (c - 1) % 26; s = String.fromCharCode(65 + m) + s; c = (c - m - 1) / 26; } return s; }

// Before the tabs are written: the bout on every row and that row's typed hand inputs (keyed by row, so a duplicate can be
// resolved toward the row the bout really came from).
function biBefore_(ss) {
  var rows = {}, m = guardMap_(ss), calc = ss.getSheetByName('Calculator');
  BI.TABS.forEach(function (t) {
    var sh = ss.getSheetByName(t), r = biRows_(t); if (!sh) return;
    var n = r[1] - r[0] + 1, v = sh.getRange(r[0], 2, n, 2).getValues(), tv = sh.getRange(r[0], 1, n, 43).getValues(), tf = sh.getRange(r[0], 1, n, 43).getFormulas();
    for (var i = 0; i < n; i++) {
      var id = t + '#' + (r[0] + i), cr = m.tab[id] || 0, e = { key: biKey_(v[i][0], v[i][1]), dog: v[i][0], fav: v[i][1], calc: {}, tab: {} };
      BI.TAB_INPUT.forEach(function (c) { if (!tf[i][c - 1] && tv[i][c - 1] !== '' && tv[i][c - 1] !== null) e.tab[c] = tv[i][c - 1]; });
      if (cr) { var cv = calc.getRange(cr, 1, 1, 35).getValues()[0], cf = calc.getRange(cr, 1, 1, 35).getFormulas()[0];
        BI.CALC_INPUT.forEach(function (c) { if (!cf[c - 1] && cv[c - 1] !== '' && cv[c - 1] !== null) e.calc[c] = cv[c - 1]; }); }
      rows[id] = e;
    }
  });
  return { rows: rows };
}

// writeTab_ hook: true when the bout on this row is on the card in the OTHER section (a move, not a cancellation).
function biMoved_(card, sh, a, b) {
  if (!card || !card.fights || !String(a || '').trim() || !String(b || '').trim()) return false;
  var k = biKey_(a, b);
  return card.fights.some(function (f) { return biKey_(f.dog, f.fav) === k && (f.main ? 'Main Card' : 'Prelims') !== sh.getName(); });
}

function biResetRow_(ss, calcRow, tab, tabRow) {
  var calc = ss.getSheetByName('Calculator'), sh = ss.getSheetByName(tab);
  if (calcRow) BI.CALC_INPUT.forEach(function (c) { var g = calc.getRange(calcRow, c); if (!g.getFormula()) g.clearContent(); });
  BI.TAB_INPUT.forEach(function (c) { var g = sh.getRange(tabRow, c); if (!g.getFormula()) g.clearContent(); });
  if (calcRow && typeof GUARD !== 'undefined') calc.getRange(calcRow, GUARD.STAMP_COL).setValue('');
}

// Same flips as Code.gs restoreInputs_ (a stored dog-side number becomes the fav side when the fight flipped).
function biPlace_(ss, e, flip, calcRow, tab, tabRow) {
  var calc = ss.getSheetByName('Calculator'), sh = ss.getSheetByName(tab), n = 0;
  var fp = function (v) { return (typeof v === 'number' && v >= 0 && v <= 1) ? 1 - v : v; };
  var flipCalc = { 3: fp, 4: fp, 5: fp, 6: fp, 10: fp, 11: function (v) { return v === 'G' ? 'GF' : v === 'GF' ? 'G' : v === 'D' ? '' : (typeof v === 'number' ? -v : v); }, 13: function (v) { return typeof v === 'number' ? -v : v; }, 35: function (v) { var m = /([+-]?\d+)\s*\/\s*([+-]?\d+)/.exec(String(v)); return m ? m[2] + '/' + m[1] : v; } };
  var swapTab = { 30: 34, 31: 35, 32: 36, 34: 30, 35: 31, 36: 32, 42: 43, 43: 42 };
  if (calcRow) Object.keys(e.calc).forEach(function (c) { var v = flip && flipCalc[c] ? flipCalc[c](e.calc[c]) : e.calc[c]; var g = calc.getRange(calcRow, +c); if (!g.getFormula()) { g.setValue(v); n++; } });
  Object.keys(e.tab).forEach(function (c) { var g = sh.getRange(tabRow, flip ? swapTab[c] : +c); if (!g.getFormula()) { g.setValue(e.tab[c]); n++; } });
  if (n && calcRow && typeof guardStamp_ === 'function') guardStamp_(ss, calcRow);
  return n;
}

// loadCard_ hook, after both writeTab_ calls and before restoreInputs_. fullRestore = the same-card reorder path, where
// restoreInputs_ re-attaches every fight's inputs itself, so nothing is done here.
// A row is reset when its bout changed, or when its bout is unchanged but the same bout just LEFT another row (a duplicate
// being resolved: the row it left had the bout's real inputs). After the reset, the inputs of the row the bout came from
// are moved onto it (re-oriented if the favorite flipped). Every other row is untouched.
function biAfterWrite_(ss, pre, opt, fullRestore) {
  try {
    if (fullRestore || !pre) return;
    var m = guardMap_(ss), cur = {}, done = [];
    BI.TABS.forEach(function (t) { var sh = ss.getSheetByName(t), r = biRows_(t); if (!sh) return;
      var v = sh.getRange(r[0], 2, r[1] - r[0] + 1, 2).getValues();
      for (var i = 0; i < v.length; i++) cur[t + '#' + (r[0] + i)] = { key: biKey_(v[i][0], v[i][1]), dog: v[i][0], fav: v[i][1] }; });
    var left = function (key, except) {   // a row this bout was on before and is not on now
      var ids = Object.keys(pre.rows); for (var j = 0; j < ids.length; j++) { var x = ids[j];
        if (x !== except && pre.rows[x].key === key && cur[x] && cur[x].key !== key) return x; } return null; };
    Object.keys(cur).forEach(function (id) {
      var p = pre.rows[id], c = cur[id]; if (!p) return;
      var src = c.key ? left(c.key, id) : null, changed = c.key !== p.key;
      if (!changed && !src) return;                                     // same bout, nothing moved in: untouched
      var t = id.split('#')[0], row = Number(id.split('#')[1]), cr = m.tab[id] || 0;
      biResetRow_(ss, cr, t, row);
      var note = id.replace('#', ' row ') + ': ' + (p.key ? p.dog + ' vs ' + p.fav : 'empty row') + ' -> ' + (c.key ? c.dog + ' vs ' + c.fav : 'cleared') + '; hand inputs reset';
      if (src) { var s = pre.rows[src], flip = biNorm_(s.dog) !== biNorm_(c.dog);
        if (biPlace_(ss, s, flip, cr, t, row)) note += ', and the inputs from ' + src.replace('#', ' row ') + ' (where this bout was) moved here'; }
      done.push(note);
    });
    if (done.length) WARN.push('Bout integrity: ' + done.join('; ') + '.');
  } catch (err) { WARN.unshift('!!! Bout integrity (after write) failed: ' + err); }
}

function biTemplate_(rng) {   // rng = range covering the card rows of one tab; returns {col: R1C1} for template columns
  var f = rng.getFormulasR1C1(), out = {}, ncol = f.length ? f[0].length : 0;
  for (var c = 0; c < ncol; c++) {
    var n = {}, any = 0, best = '', bn = 0;
    for (var r = 0; r < f.length; r++) { var x = f[r][c]; if (!x) continue; any++; n[x] = (n[x] || 0) + 1; if (n[x] > bn) { bn = n[x]; best = x; } }
    if (bn >= 2 && bn * 2 >= any) out[c + 1] = best;
  }
  return out;
}

function biStampSheet_(sh, rows, skip, keepTyped, live, out) {
  if (!sh || !rows.length) return;
  var r0 = rows[0], r1 = rows[rows.length - 1], ncol = sh.getLastColumn();
  var rng = sh.getRange(r0, 1, r1 - r0 + 1, ncol), tpl = biTemplate_(rng), f = rng.getFormulasR1C1(), v = rng.getValues();
  rows.forEach(function (row) {
    if (!live(row)) return;
    var i = row - r0;
    Object.keys(tpl).forEach(function (c) { c = +c; if (skip.indexOf(c) >= 0) return;
      var have = f[i][c - 1], val = v[i][c - 1];
      if (have) { if (have !== tpl[c]) out.differ.push(sh.getName() + '!' + biLetter_(c) + row); return; }
      if (val !== '' && val !== null && keepTyped.indexOf(c) >= 0) return;          // Sean's typed input or override
      if (val !== '' && val !== null) out.replaced.push(sh.getName() + '!' + biLetter_(c) + row + ' (typed ' + val + ')');
      sh.getRange(row, c).setFormulaR1C1(tpl[c]); out.stamped.push(sh.getName() + '!' + biLetter_(c) + row);
    });
  });
}

// (d) both names blank -> clear the template-column formulas on that row (never Main Card row 2, A:C, AR, typed values)
function biBlankRows_(sh, rows, names, r0, out) {
  if (!sh || !rows.length) return;
  var ncol = sh.getLastColumn(), rng = sh.getRange(rows[0], 1, rows.length, ncol), tpl = biTemplate_(rng), f = rng.getFormulasR1C1();
  var keep = BI.TAB_SKIP.concat([44]);   // only cells holding a formula are cleared, so typed inputs and overrides stay
  rows.forEach(function (row, i) {
    var x = names[row - r0];
    if (String(x[0] || '').trim() || String(x[1] || '').trim()) return;
    if (sh.getName() === 'Main Card' && row === 2) return;
    var n = 0;
    Object.keys(tpl).map(Number).forEach(function (c) { if (keep.indexOf(c) >= 0 || !f[i][c - 1]) return; sh.getRange(row, c).clearContent(); n++; });
    if (n) out.blanked.push(sh.getName() + ' row ' + row + ' (' + n + ' cells)');
  });
}

// loadCard_ hook, after writeCalculator_: re-stamp formulas on every live card row (tabs and Calculator).
function biRestamp_(ss) {
  var out = { stamped: [], replaced: [], differ: [], blanked: [] };
  try {
    var m = guardMap_(ss), liveCalc = {};
    BI.TABS.forEach(function (t) {
      var sh = ss.getSheetByName(t), r = biRows_(t); if (!sh) return;
      var names = sh.getRange(r[0], 2, r[1] - r[0] + 1, 2).getValues(), rows = [];
      for (var row = r[0]; row <= r[1]; row++) rows.push(row);
      var live = function (row) { var x = names[row - r[0]]; var on = !!(String(x[0] || '').trim() && String(x[1] || '').trim()); if (on && m.tab[t + '#' + row]) liveCalc[m.tab[t + '#' + row]] = 1; return on; };
      rows.forEach(live);
      biStampSheet_(sh, rows, BI.TAB_SKIP, BI.TAB_INPUT.concat(BI.TAB_OVERRIDE), live, out);
      biBlankRows_(sh, rows, names, r[0], out);
    });
    var calcRows = Object.keys(m.calc).map(Number).sort(function (a, b) { return a - b; });
    var allCalc = []; if (calcRows.length) for (var cr = calcRows[0]; cr <= calcRows[calcRows.length - 1]; cr++) allCalc.push(cr);
    biStampSheet_(ss.getSheetByName('Calculator'), allCalc, BI.CALC_SKIP, BI.CALC_INPUT, function (row) { return !!liveCalc[row]; }, out);
    if (out.stamped.length) WARN.push('Bout integrity: ' + out.stamped.length + ' missing formula cell(s) re-stamped from the template (' + out.stamped.slice(0, 12).join(', ') + (out.stamped.length > 12 ? ', ...' : '') + ').');
    if (out.blanked.length) WARN.push('Bout integrity: formulas cleared on blank row(s) so they show blank: ' + out.blanked.join(', ') + '.');
    if (out.replaced.length) WARN.push('Bout integrity: typed values replaced by the template formula: ' + out.replaced.join(', ') + '.');
  } catch (err) { WARN.unshift('!!! Bout integrity (re-stamp) failed: ' + err); }
  return out;
}

// Problems that make a Bet Rec wrong. Returns {fail: [...], warn: [...]}.
function biCheck_(ss) {
  var fail = [], warn = [], m = guardMap_(ss), seen = {}, fighters = {};
  BI.TABS.forEach(function (t) {
    var sh = ss.getSheetByName(t), r = biRows_(t); if (!sh) return;
    var rng = sh.getRange(r[0], 1, r[1] - r[0] + 1, sh.getLastColumn()), tpl = biTemplate_(rng), f = rng.getFormulasR1C1(), v = rng.getValues();
    for (var i = 0; i < v.length; i++) {
      var row = r[0] + i, a = String(v[i][1] || '').trim(), b = String(v[i][2] || '').trim(); if (!a && !b) continue;
      var label = t + ' row ' + row + ' (' + a + ' vs ' + b + ')';
      if (!a || !b) { fail.push(label + ': one fighter name is blank'); continue; }
      var typedOk = BI.TAB_INPUT.concat(BI.TAB_OVERRIDE);   // a typed value there is Sean's input, not a missing formula
      var miss = Object.keys(tpl).map(Number).filter(function (c) {
        if (BI.TAB_SKIP.indexOf(c) >= 0 || f[i][c - 1]) return false;
        var typed = v[i][c - 1] !== '' && v[i][c - 1] !== null;
        return !(typed && typedOk.indexOf(c) >= 0);
      });
      if (miss.length) fail.push(label + ': no formula in ' + miss.map(biLetter_).join(', '));
      Object.keys(tpl).map(Number).forEach(function (c) { if (f[i][c - 1] && f[i][c - 1] !== tpl[c]) warn.push(label + ': ' + biLetter_(c) + ' formula differs from the column template'); });
      if (!m.tab[t + '#' + row]) fail.push(label + ': no Calculator row links to it');
      var k = biKey_(a, b);
      if (seen[k]) fail.push(a + ' vs ' + b + ' is on ' + seen[k] + ' AND ' + t + ' row ' + row); else seen[k] = t + ' row ' + row;
      [a, b].forEach(function (n) { var nk = biNorm_(n); if (fighters[nk] && fighters[nk].k !== k) fail.push(n + ' is in two bouts: ' + fighters[nk].where + ' and ' + t + ' row ' + row); else fighters[nk] = { k: k, where: t + ' row ' + row }; });
    }
  });
  // Calculator rows linked to a live tab row: same template rule
  var calc = ss.getSheetByName('Calculator'), crs = Object.keys(m.calc).map(Number).sort(function (a, b) { return a - b; });
  if (calc && crs.length) {
    var c0 = crs[0], cr1 = crs[crs.length - 1], crng = calc.getRange(c0, 1, cr1 - c0 + 1, calc.getLastColumn());
    var ctpl = biTemplate_(crng), cf = crng.getFormulasR1C1(), cv = crng.getValues();
    crs.forEach(function (cr) {
      var t = m.calc[cr], tsh = ss.getSheetByName(t[0]); if (!tsh) return;
      var nm = tsh.getRange(t[1], 2, 1, 2).getValues()[0]; if (!String(nm[0] || '').trim()) return;
      var i = cr - c0, miss = Object.keys(ctpl).map(Number).filter(function (c) {
        if (BI.CALC_SKIP.indexOf(c) >= 0 || cf[i][c - 1]) return false;
        return !((cv[i][c - 1] !== '' && cv[i][c - 1] !== null) && BI.CALC_INPUT.indexOf(c) >= 0);
      });
      if (miss.length) fail.push('Calculator row ' + cr + ' (' + nm[0] + ' vs ' + nm[1] + '): no formula in ' + miss.map(biLetter_).join(', '));
    });
  }
  return { fail: fail, warn: warn };
}

// loadCard_ hook, last line before the load message: loud failure as the FIRST line of the load message plus an alert.
function biSelfCheck_(ss) {
  try {
    var res = biCheck_(ss);
    if (res.fail.length) {
      var msg = BI.FAIL + ' (' + res.fail.length + ' problem' + (res.fail.length > 1 ? 's' : '') + '). Do not use Bet Rec on the rows below until it passes:\n- ' + res.fail.join('\n- ') + '\nFix: run UFC > Refresh prices (re-stamps formulas, clears moved bouts). If it repeats, run UFC > Run bout self-check and send the message to C1.';
      WARN.unshift(msg);
      SpreadsheetApp.getUi().alert(msg);
    }
    if (res.warn.length) WARN.push('Bout self-check warnings (not failures): ' + res.warn.join('; ') + '.');
    return res;
  } catch (err) { WARN.unshift(BI.FAIL + ': the check itself crashed: ' + err); return { fail: ['crash: ' + err], warn: [] }; }
}

// Menu: UFC > Run bout self-check
function biSelfCheckMenu() {
  var ss = SpreadsheetApp.getActive(); if (typeof syncLayout_ === 'function') syncLayout_(ss);
  var res = biCheck_(ss);
  SpreadsheetApp.getUi().alert(res.fail.length ? BI.FAIL + ' (' + res.fail.length + '):\n- ' + res.fail.join('\n- ') + (res.warn.length ? '\n\nWarnings:\n- ' + res.warn.join('\n- ') : '')
    : 'Bout self-check passed: every live row has its formulas and a Calculator link, and no bout or fighter is on two rows.' + (res.warn.length ? '\n\nWarnings:\n- ' + res.warn.join('\n- ') : ''));
}
