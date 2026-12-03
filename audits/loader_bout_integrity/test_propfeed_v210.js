// Tests for PropFeed (loader v2.10). Runs the real patched Code.gs and propfeed.gs in a sandbox; propStat is taken verbatim
// from the patched Code.gs. Prices: Kirk's fightodds.io read, Dec 2 23:43 ET (non-bettable books included, renamed NonUsBookA-C
// on purpose, to prove they are dropped). node test_propfeed_v210.js <Code.v210.gs> <propfeed.gs>
'use strict';
const fs = require('fs'), vm = require('vm');
const [codeP, pfP] = process.argv.slice(2);
let pass = 0, fail = 0; const ok = (c, m) => { if (c) pass++; else { fail++; console.log('FAIL ' + m); } };
const NOW = Date.parse('2026-12-03T04:50:00Z'), FRESH = '2026-12-03T04:43:00Z', OLD = '2026-12-02T12:00:00Z';
let TAB = [];
const ctx = { console, JSON, Math, String, Number, Object, Array, RegExp, isNaN,
  Date: class extends Date { static now() { return NOW; } },
  SpreadsheetApp: { getActive: () => ({ getSheetByName: n => n === 'PropFeed' ? { getLastRow: () => TAB.length + 1, getRange: () => ({ getValues: () => TAB }) } : null }), getUi: () => ({ alert() {} }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: () => null }) }, UrlFetchApp: {}, Utilities: {}, Logger: { log() {} } };
vm.createContext(ctx);
const code = fs.readFileSync(codeP, 'utf8');
vm.runInContext(code + '\n' + fs.readFileSync(pfP, 'utf8'), ctx);
// propStat exactly as patched (it is a closure inside buildCard_): from its header to the line before "var lastTok"
const s = code.indexOf('    function propStat(pred, feedRows) {'), e = code.indexOf('    var lastTok = function', s);
ok(s > 0 && e > s, 'patched propStat found');
vm.runInContext('var pr = []; ' + code.slice(s, e), ctx);
const B = ['NonUsBookA', 'NonUsBookB', 'DraftKings', 'BetMGM', 'Caesars', 'NonUsBookC', 'Polymarket', 'Kalshi'];
const put = (dog, fav, books, gtd, itd, when) => books.forEach((b, i) => TAB.push([dog, fav, 'GTD', b, gtd[i], itd[i], when || FRESH]));
function load() {
  TAB = [];
  put('Bruno Silva', 'Jafel Filho', B, [100, 100, 100, 100, 105, -102, -104, -117], [-130, -130, -130, -135, -135, -135, -144, -170]);
  put('JunYong Park', 'Marco Tulio', ['NonUsBookA', 'NonUsBookB', 'DraftKings', 'Caesars', 'NonUsBookC', 'Polymarket', 'Kalshi'], [-110, -110, 105, -115, -111, -122, -104], [-120, -120, -140, -115, -123, -144, -138]);
  put('Mahammadali Osmanli', 'Pavel Andrusca', B, [-120, -120, -115, -115, -115, -123, -122, -117], [-110, -110, -115, -115, -115, -111, -122, -117]);
  put('Modestino Rodrigues', 'Matthieu Duclos', B, [300, 305, 350, 350, 275, 269, 127, 285], [-400, -460, -550, -600, -400, -417, -456, -376]);
  put('Robert Bryczek', 'Anvarbek Daniyalbekov', ['Polymarket', 'Kalshi'], [-400, -186], [-1900, -9900]);
  vm.runInContext('PROPFEED_CACHE_ = null; WARN.length = 0;', ctx);
}
const gtd = (dog, fav) => vm.runInContext(`propStat(function (t) { return /^Fight goes to decision/i.test(t); }) || propFeedTag_(propStat(function (t) { return /^Fight goes to decision/i.test(t); }, propFeedRows_(${JSON.stringify(dog)}, ${JSON.stringify(fav)}, 'GTD')), ${JSON.stringify(dog)}, ${JSON.stringify(fav)}, 'GTD')`, ctx);
load();
const exp = {};
[['Bruno Silva', 'Jafel Filho'], ['JunYong Park', 'Marco Tulio'], ['Mahammadali Osmanli', 'Pavel Andrusca'], ['Modestino Rodrigues', 'Matthieu Duclos']].forEach(([d, f]) => {
  const r = gtd(d, f); exp[d] = r;
  ok(r && r.feedSrc === 'fightodds.io (PropFeed)', 'T1 PropFeed fills GTD for ' + d);
  ok(r && r.srcRows.every(x => ['DraftKings', 'BetMGM', 'Caesars', 'Polymarket', 'Kalshi'].includes(x.book)), 'T2 only bettable US books + exchanges used for ' + d + ': ' + (r ? r.srcRows.map(x => x.book) : ''));
});
ok(gtd('Robert Bryczek', 'Anvarbek Daniyalbekov') === null && ctx.WARN.some(w => /Bryczek vs Anvarbek Daniyalbekov GTD has exchange quotes only/.test(w)), 'T3 exchange-only bout left blank with a WARN');
ok(gtd('Shara Magomedov', 'Israel Adesanya') === null, 'T4 no PropFeed rows for a bout -> null (S:T stay as today)');
ok(gtd('Jafel Filho', 'Bruno Silva').prob === exp['Bruno Silva'].prob, 'T5 reversed fighter order gives the same GTD (prop not sided)');
// T6 BFO first: a priced BFO row wins, PropFeed not read
vm.runInContext("pr = [{ name: 'Fight goes to decision', odds: { DraftKings: 150, Caesars: 140 } }, { name: 'Fight ends inside distance', odds: { DraftKings: -180, Caesars: -170 } }]; WARN.length = 0;", ctx);
let r = gtd('Bruno Silva', 'Jafel Filho');
ok(r && !r.feedSrc && r.srcRows.length === 2 && !ctx.WARN.some(w => /PropFeed/.test(w)), 'T6 BFO priced -> BFO used, no PropFeed');
// T7 BFO row present but every book cell empty (tonight's case) -> PropFeed fills
vm.runInContext("pr = [{ name: 'Fight goes to decision', odds: { DraftKings: '', Caesars: null } }, { name: 'Fight ends inside distance', odds: {} }];", ctx);
load(); r = gtd('Bruno Silva', 'Jafel Filho');
ok(r && r.feedSrc && Math.abs(r.prob - exp['Bruno Silva'].prob) < 1e-12, 'T7 empty BFO cells -> PropFeed fills');
vm.runInContext('pr = [];', ctx);
// T8 stale rows ignored with a WARN
load(); TAB = TAB.map(x => (x[0] === 'Mahammadali Osmanli' ? x.slice(0, 6).concat([OLD]) : x)); vm.runInContext('PROPFEED_CACHE_ = null; WARN.length = 0;', ctx);
ok(gtd('Mahammadali Osmanli', 'Pavel Andrusca') === null && ctx.WARN.some(w => /older than 12h ignored for Mahammadali Osmanli/.test(w)), 'T8 stale PropFeed rows ignored with a WARN');
// T9 the Feed-tab tag hook is in writeFeed_
ok(code.includes("(f.props.gtd && f.props.gtd.feedSrc ? 'GTD src: ' + f.props.gtd.feedSrc + '; ' : '') + propOutl_(f)]"), 'T9 Feed tab tag hook present');
console.log('Expected S (GTD %) after a PropFeed fill with the 23:43 quotes, loader math, US books + exchanges only:');
for (const [d, x] of Object.entries(exp)) console.log('  ' + d.padEnd(20) + (x.prob * 100).toFixed(1) + '%  (books only ' + (x.bookProb * 100).toFixed(1) + '%, exch ' + (x.exch == null ? '-' : (x.exch * 100).toFixed(1) + '%') + ', n books ' + x.n + ')');
console.log((fail ? 'FAILED' : 'PASS') + ': ' + pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
