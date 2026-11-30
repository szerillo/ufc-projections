// After-the-window check (C4, Nov 29). Run on a site copy that has at least one card after the 10-card window
// (make_c11.sh builds one from card 10). PASS needs all of:
//   A  the G3 check passes on that copy: the locked 15 numbers do not move when later cards exist;
//   B  an "After the window" section is rendered, apart from the window tiles (no window tile label starts with it);
//   C  every after-window tile states its count (fights / flags / dogs), and every tile past the first states its cards;
//   D  under the pre-set minimum (100 fights with an official close): no pos/neg colour anywhere in the section,
//      and the note says the sample is too small to judge alone;
//   E  (with --after-json) every tile equals the locked after-window grader's output (grade_after_window.py).
// usage: node check_after_window.js --locked <out.json> --root <site copy> [--after-json <grader out>] [--g3 <grading_page_check.js>]     (needs jsdom; NODE_PATH or JSDOM_PATH)
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
let JSDOM; try { ({ JSDOM } = require(process.env.JSDOM_PATH || 'jsdom')); } catch (e) { console.log('CANNOT RUN: jsdom missing'); process.exit(2); }
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
const ROOT = arg('--root'), LOCKED = arg('--locked'), AJ = arg('--after-json'), MIN = 100;
if (!ROOT || !LOCKED) { console.log('usage: node check_after_window.js --locked <out.json> --root <site copy>'); process.exit(2); }
let bad = 0; const ok = (name, pass, extra = '') => { if (!pass) bad++; console.log(`  ${pass ? 'ok  ' : 'FAIL'} ${name}${extra ? ' (' + extra + ')' : ''}`); };
// Split page (option 2, Nov 30): --forward <out_forward.json> is passed through to G3. Otherwise identical to
// markov_after_window_2026-11-29/check_after_window.js (sha256 7d0df411), except the window-tile selector below.
const FWD = arg('--forward');
const g3 = spawnSync(process.execPath, [arg('--g3') || path.join(__dirname, '..', 'grading_page_check.js'), '--locked', LOCKED, '--root', ROOT, ...(FWD ? ['--forward', FWD] : [])], { encoding: 'utf8', env: process.env });
const g3last = (g3.stdout || '').trim().split('\n').pop();
console.log('After-the-window check (' + ROOT + ')');
ok('A locked 15 unchanged with later cards present (G3)', g3.status === 0, g3last);
const get = (u) => { const p = path.join(ROOT, u.split('?')[0]); return fs.existsSync(p) ? { ok: true, status: 200, body: fs.readFileSync(p, 'utf8') } : { ok: false, status: 404, body: '' }; };
(async () => {
  const idx = get('index.html').body, app = get((idx.match(/form\/app\.js/) || ['form/app.js'])[0]).body;
  const dom = new JSDOM(idx.replace(/<script[^>]*src="[^"]*"[^>]*><\/script>/g, ''), { url: 'https://site.test/ufc-projections/', runScripts: 'outside-only', pretendToBeVisual: true });
  const w = dom.window;
  w.fetch = async (u) => { const r = get(String(u).replace(/^https:\/\/site\.test\/ufc-projections\//, '')); return { ok: r.ok, status: r.status, json: async () => JSON.parse(r.body), text: async () => r.body }; };
  w.scrollTo = () => {}; w.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
  w.eval(app); w.location.hash = '#/duration-grading'; w.dispatchEvent(new w.HashChangeEvent('hashchange'));
  for (let i = 0; i < 100; i++) { await new Promise((r) => setTimeout(r, 100)); if (w.document.querySelectorAll('#app .stats div').length >= 8) break; }
  await new Promise((r) => setTimeout(r, 300));
  const a = w.document.getElementById('app'), sec = a.querySelector('[data-section="after"]');
  const winLabels = [...a.querySelectorAll('.stats:not([data-section="after"]) span')].map((x) => x.textContent);
  ok('B after-window section rendered', !!sec);
  ok('B window tiles hold no after-window tile', winLabels.length > 0 && !winLabels.some((l) => l.startsWith('After the window')), winLabels.length + ' window tiles');
  if (!sec) { console.log('FAIL: ' + (bad) + ' item(s)'); process.exit(1); }
  const tl = [...sec.querySelectorAll('div > span')].map((x) => x.textContent);
  ok('C every tile states its count', tl.length >= 9 && tl.every((l) => /\d+ (fights?|flags?|dogs?)\b/.test(l)), tl.length + ' tiles');
  ok('C every tile past the first states its cards', tl.slice(1).every((l) => /\d+ cards?\b/.test(l)));
  const n = Number((tl[1].match(/\((\d+) fights?/) || [])[1]);
  const note = (a.querySelector('[data-note="after-sample"]') || {}).textContent || '';
  if (n < MIN) {
    const coloured = [...sec.querySelectorAll('.pos, .neg')].length;
    ok(`D no colour below ${MIN} fights (${n} now)`, coloured === 0, coloured + ' coloured');
    ok('D small-sample note present', /too few to judge alone/.test(note) && note.includes(String(MIN)));
  } else console.log(`  skip D: ${n} fights, at or past the pre-set ${MIN}`);
  if (AJ) {
    const O = JSON.parse(fs.readFileSync(AJ, 'utf8')), v = [...sec.querySelectorAll('div > b')].map((x) => x.textContent);
    const f4 = (x) => x == null ? '\u2014' : Number(x).toFixed(4), sg = (x) => (x > 0 ? '+' : '') + x.toFixed(2) + 'u';
    const want = [String(O.n_cards), f4(O.win_official.shrunk), f4(O.win_official.close_official), f4(O.pdec_gtd.pdec), f4(O.pdec_gtd.mkt_gtd),
      `${O.flags.w}-${O.flags.l}`, O.flags.n ? sg(O.flags.units) : '\u2014', `${O.vetoes.w}-${O.vetoes.n - O.vetoes.w}`, O.vetoes.n ? sg(O.vetoes.units) : '\u2014'];
    const names = ['cards', 'shrunk Brier', 'close Brier', 'P(dec) Brier', 'GTD Brier', 'flags W-L', 'flag units', 'vetoes W-L', 'veto units'];
    const nOk = (tl[0].match(/\((\d+) fights?\)/) || [])[1] === String(O.n_fights_graded) && n === O.win_official.n;
    const diff = names.filter((_, i) => v[i] !== want[i]).map((k) => `${k}: page ${v[names.indexOf(k)]} vs locked ${want[names.indexOf(k)]}`);
    ok('E page equals the locked after-window grader', !diff.length && nOk, diff.length ? diff.join('; ') : (nOk ? `${names.length} tiles + counts` : 'fight counts differ'));
  }
  console.log(bad ? `FAIL: ${bad} item(s)` : 'PASS: after-window section is separate, counted, neutral, and the locked 15 hold');
  process.exit(bad ? 1 : 0);
})();
