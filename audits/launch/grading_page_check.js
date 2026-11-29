#!/usr/bin/env node
// Launch gate G3: the Duration Model grading page must show exactly the locked grading numbers.
// Renders #/duration-grading with the site's own form/app.js in jsdom, reads every tile, and compares it with the
// locked output of grade_window.py (analysis/markov_grading_2026-11-29/out.json on audit-locks).
// Also checks the page text: the public close wording is present, and (when BOOK_REF_VENUE is set) the reference
// book's name never appears on the page.
//
// Usage: node grading_page_check.js --locked <out.json> [--root <repo checkout> | --url https://szerillo.github.io/ufc-projections/]
// Needs: npm install jsdom (any recent version). Exit 0 = PASS, 1 = mismatch, 2 = could not run.
'use strict';
const fs = require('fs'), path = require('path');
let JSDOM;
try { ({ JSDOM } = require(process.env.JSDOM_PATH || 'jsdom')); } catch (e) { console.log('CANNOT RUN: jsdom is not installed (npm install jsdom)'); process.exit(2); }
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const LOCKED = arg('--locked'), ROOT = arg('--root'), URL = arg('--url');
if (!LOCKED || (!ROOT && !URL)) { console.log('usage: node grading_page_check.js --locked <out.json> (--root <dir> | --url <site>)'); process.exit(2); }
const L = JSON.parse(fs.readFileSync(LOCKED, 'utf8')).cards1_10;
const WORDING = 'US books plus one sharp reference book';

// Expected tiles, straight from the locked grader output (4 decimals, as the page prints them)
const f4 = (x) => x.toFixed(4);
const exp = {
  'graded fights': String(L.ml_all[0]),
  'shrunk (official, n)': String(L.official_ml_close[0]), 'shrunk Brier (official)': f4(L.official_ml_close[1].shrunk),
  'official close Brier': f4(L.official_ml_close[1].close_official),
  'raw (official, n)': String(L.official_ml_raw_close[0]), 'raw Brier': f4(L.official_ml_raw_close[1].raw),
  'official close Brier on raw fights': f4(L.official_ml_raw_close[1].close_official),
  'P(dec) n': String(L.gtd_mkt[0]), 'P(dec) Brier': f4(L.gtd_mkt[1].pdec), 'market GTD Brier': f4(L.gtd_mkt[1].mkt_gtd),
  'secondary all-books n': String(L.allbook_ml_close[0]), 'secondary shrunk': f4(L.allbook_ml_close[1].shrunk),
  'secondary all-books close': f4(L.allbook_ml_close[1].close_all),
};
const out = JSON.parse(fs.readFileSync(LOCKED, 'utf8'));
if (out.dcode_shadow) { exp['D-code record'] = `${out.dcode_shadow.w}-${out.dcode_shadow.n - out.dcode_shadow.w}`; exp['D-code units'] = (out.dcode_shadow.units >= 0 ? '+' : '') + out.dcode_shadow.units.toFixed(2) + 'u'; }

async function getText(u) {
  if (ROOT) { const p = path.join(ROOT, u.split('?')[0]); if (!fs.existsSync(p)) return { ok: false, status: 404 }; return { ok: true, status: 200, body: fs.readFileSync(p, 'utf8') }; }
  const r = await fetch(new globalThis.URL(u, URL).href, { cache: 'no-store' }); return { ok: r.ok, status: r.status, body: r.ok ? await r.text() : '' };
}
(async () => {
  const idx = await getText('index.html');
  if (!idx.ok) { console.log('CANNOT RUN: index.html ' + idx.status); process.exit(2); }
  const appSrc = (idx.body.match(/form\/app\.js(\?v=\d+)?/) || ['form/app.js'])[0];
  const app = await getText(appSrc);
  if (!app.ok) { console.log('CANNOT RUN: ' + appSrc + ' ' + app.status); process.exit(2); }
  const html = idx.body.replace(/<script[^>]*src="[^"]*"[^>]*><\/script>/g, '');
  const dom = new JSDOM(html, { url: 'https://site.test/ufc-projections/' + (process.argv.includes('--short') ? '?labels=short' : ''), runScripts: 'outside-only', pretendToBeVisual: true });
  const w = dom.window;
  w.fetch = async (u) => { const rel = String(u).replace(/^https:\/\/site\.test\/ufc-projections\//, ''); const r = await getText(rel);
    return { ok: r.ok, status: r.status, json: async () => JSON.parse(r.body), text: async () => r.body }; };
  w.scrollTo = () => {}; w.matchMedia = () => ({ matches: false, addListener() {}, addEventListener() {} });
  const errs = []; w.addEventListener('error', (e) => errs.push(String(e.message)));
  w.eval(app.body);
  w.location.hash = '#/duration-grading'; w.dispatchEvent(new w.HashChangeEvent('hashchange'));
  let tiles = [], txt = '';
  for (let i = 0; i < 100; i++) { await new Promise((r) => setTimeout(r, 100));
    const a = w.document.getElementById('app'); txt = a ? a.textContent : ''; tiles = a ? [...a.querySelectorAll('.stats div')] : [];
    if (tiles.length >= 8) break; }
  if (tiles.length < 8) { console.log('FAIL: grading page did not render (' + tiles.length + ' tiles)' + (errs.length ? '; errors: ' + errs.join(' | ') : '')); process.exit(1); }
  const T = tiles.map((d) => ({ k: d.getAttribute('data-k') || '', n: d.getAttribute('data-n') || '', c: d.getAttribute('data-c') || '',
    v: (d.querySelector('b') || {}).textContent || '', l: (d.querySelector('span') || {}).textContent || '' }));
  const keyed = T.some((t) => t.k);
  if (process.argv.includes('--dump')) { for (const t of T) console.log(`TILE ${t.v} | ${t.l}`); }
  // Tiles carry data-k / data-n / data-c (any label wording); older pages are read from the long label text.
  const find = (k, re) => (keyed ? T.find((t) => t.k === k) : T.find((t) => re.test(t.l))) || { v: '', l: '', n: '', c: '' };
  const num = (s, re) => ((s.match(re) || [])[1] || '');
  const sh = find('shrunk', /^Win % Brier · shrunk/), cl = find('close', /^Win % Brier · official close/), rw = find('raw', /^Win % Brier · raw/);
  const pd = find('pdec', /^P\(dec\) Brier/), gt = find('gtd', /^GTD Brier/), dc = find('veto', /^D-code vetoed/), du = find('vetou', /^Shadow result/);
  const sec = txt.match(/Secondary close basis \(all books in the Fight Form feed\): shrunk (\d\.\d{4}) vs close (\d\.\d{4}) on (\d+) fights/) || [];
  const got = {
    'graded fights': num(txt, /(\d+) graded fights over/),
    'shrunk (official, n)': (keyed ? sh.n : num(sh.l, /\((\d+) fights with an official close\)/)), 'shrunk Brier (official)': sh.v,
    'official close Brier': cl.v,
    'raw (official, n)': (keyed ? rw.n : num(rw.l, /\((\d+) fights;/)), 'raw Brier': rw.v, 'official close Brier on raw fights': (keyed ? rw.c : num(rw.l, /close on the same fights (\d\.\d{4})/)),
    'P(dec) n': (keyed ? pd.n : num(pd.l, /same (\d+) fights/)), 'P(dec) Brier': pd.v, 'market GTD Brier': gt.v,
    'secondary all-books n': sec[3] || '', 'secondary shrunk': sec[1] || '', 'secondary all-books close': sec[2] || '',
    'D-code record': dc.v, 'D-code units': du.v,
  };
  let bad = 0;
  console.log('G3 grading page vs locked out.json (' + (ROOT ? 'repo ' + ROOT : URL) + ', ' + appSrc + ')');
  for (const k of Object.keys(exp)) { const ok = got[k] === exp[k]; if (!ok) bad++; console.log(`  ${ok ? 'ok  ' : 'DIFF'} ${k.padEnd(36)} page ${String(got[k]).padEnd(8)} locked ${exp[k]}`); }
  const hasWording = txt.includes(WORDING); if (!hasWording) bad++;
  console.log(`  ${hasWording ? 'ok  ' : 'DIFF'} public close wording "${WORDING}" on the page`);
  const venue = process.env.BOOK_REF_VENUE;
  if (venue) { const leak = txt.toLowerCase().includes(venue.toLowerCase()); if (leak) bad++; console.log(`  ${leak ? 'DIFF' : 'ok  '} reference book not named on the page`); }
  else console.log('  skip reference-book name check (BOOK_REF_VENUE not set)');
  if (errs.length) { bad++; console.log('  DIFF page errors: ' + errs.join(' | ')); }
  console.log(bad ? `FAIL: ${bad} mismatch(es)` : 'PASS: page = locked out.json, 0 mismatches');
  process.exit(bad ? 1 : 0);
})().catch((e) => { console.log('CANNOT RUN: ' + e.message); process.exit(2); });
