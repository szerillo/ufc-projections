#!/usr/bin/env node
// Tests form/app.js overlayLive(), the site's live-odds join (odds-bot feed bout -> card bout), using the function's own source.
// Run from the repo root: node scripts/test_overlay_live.js
const fs = require('fs'), path = require('path'), assert = require('assert');
const R = path.resolve(__dirname, '..'), src = fs.readFileSync(path.join(R, 'form/app.js'), 'utf8');
const grab = (re) => { const m = src.match(re); assert(m, 'not found in app.js: ' + re); return m[0]; };
const code = [grab(/^const last = .*$/m), grab(/^const nm = .*$/m), grab(/^const sameFighter = .*$/m),
  grab(/^\/\/ Live-odds join \(overlayLive\)[\s\S]*?^  return A\[0\]\[0\].*$/m), grab(/async function overlayLive\(ev\) \{[\s\S]*?\n\}\n/)].join('\n');
const overlay = (feed) => new Function('fetch', code + '\nreturn overlayLive;')(async () => ({ json: async () => feed }));
const ml = (pairs) => pairs.map(([label, cost]) => ({ label, books: { consensus: { cost } } }));
const bout = (n, a, b, sel) => ({ n, fighter_a: { name: a }, fighter_b: { name: b }, markets: { moneyline: ml(sel) } });
const card = (...ps) => ({ status: 'upcoming', bp_file: 'x', fights: ps.map(([a, b], i) => ({ n: ps.length - i, a: { name: a }, b: { name: b } })) });
const run = async (ev, fights) => { await overlay({ updated_at: 't', fights })(ev); return ev.fights.map(f => f.live ? [f.live.ma, f.live.mb] : null); };
let n = 0; const t = async (name, fn) => { await fn(); n++; console.log('ok', name); };
(async () => {
  const FEED = JSON.parse(fs.readFileSync(path.join(R, 'audits/dec5/name_joins/feed_bettingpros_2026-11-29T1253Z.json'), 'utf8'));
  const own = (f, nmx) => f.markets.moneyline.find(z => z.label === nmx).books.consensus.cost;
  // Names build_form bakes into the Dec 5 event (site fighter name where one exists, else the feed name), by feed n
  const BAKED = { 1: ['Mateusz Rebecki', 'Elves Brener'], 2: ['Luke Riley', 'Gabriel Santos'], 3: ['Abdul Hussein', 'Hecher Sosa'],
    4: ['Modestino Rodrigues', 'Matthieu Duclos'], 5: ['Pavel Andrusca', 'Mahammadali Osmanli'], 6: ['Marco Tulio', 'JunYong Park'],
    7: ['Uran Satybaldiev', 'Ivan Gnizditskiy'], 8: ['Bruno Silva', 'Jafel Filho'], 9: ['Magomed Tuchalov', 'Ion Cutelaba'],
    10: ['Mairon Santos', 'Akbar Abdullaev'], 11: ['Levan Chokheli', 'Islam Dulatov'], 12: ['Serghei Spivac', 'Mario Pinto'],
    13: ['Ian Machado Garry', 'Yaroslav Amosov'], 14: ['Israel Adesanya', 'Shara Magomedov'] };
  for (const [label, names] of [['feed names', null], ['baked names', BAKED]]) await t(`Dec 5: all 14 bouts priced, own prices (${label})`, async () => {
    const fs_ = FEED.fights.slice().sort((a, b) => b.n - a.n);
    const ev = { status: 'upcoming', bp_file: 'x', fights: fs_.map(f => ({ n: f.n, a: { name: names ? names[f.n][0] : f.fighter_a.name }, b: { name: names ? names[f.n][1] : f.fighter_b.name } })) };
    const got = await run(ev, FEED.fights);
    fs_.forEach((f, i) => assert.deepStrictEqual(got[i], [own(f, f.fighter_a.name), own(f, f.fighter_b.name)], `#${f.n}`)); });
  await t('surname alone never joins (Mairon vs Gabriel Santos)', async () => {
    const got = await run(card(['Mairon Santos', 'Akbar Abdullaev'], ['Luke Riley', 'Gabriel Santos']), [bout(2, 'Luke Riley', 'Gabriel Santos', [['Gabriel Santos', 116], ['Luke Riley', -143]])]);
    assert.deepStrictEqual(got, [null, [-143, 116]]); });
  await t('one-letter surname variant with the same initial joins; different initial does not', async () => {
    const got = await run(card(['Serghei Spivac', 'Mario Pinto'], ['Elves Brener', 'Mateusz Rebecki']),
      [bout(1, 'Sergey Spivak', 'Mario Pinto', [['Sergey Spivak', 257], ['Mario Pinto', -335]]), bout(2, 'Mateusz Rebecki', 'Alves Brenner', [['Mateusz Rebecki', -135], ['Alves Brenner', 112]])]);
    // second bout: Rebecki alone matches (one fighter), so it still joins, priced from the feed bout's own two labels
    assert.deepStrictEqual(got, [[257, -335], [112, -135]]); });
  await t('a bout matched on both fighters beats a stale one-fighter bout', async () => {
    const got = await run(card(['Louie Sutherland', 'Jose Montanha']),
      [bout(1, 'Louie Sutherland', 'Henrique Lopes', [['Louie Sutherland', -200], ['Henrique Lopes', 160]]), bout(2, 'Louie Sutherland', 'Jose Montanha Da Silva', [['Louie Sutherland', -188], ['Jose Montanha Da Silva', 152]])]);
    assert.deepStrictEqual(got, [[-188, 152]]); });
  await t('two one-fighter bouts for one card bout: no live price (keep baked)', async () => {
    const got = await run(card(['Louie Sutherland', 'Jose Montanha']),
      [bout(1, 'Louie Sutherland', 'Henrique Lopes', [['Louie Sutherland', -200], ['Henrique Lopes', 160]]), bout(2, 'Louie Sutherland', 'Carlos Vera', [['Louie Sutherland', -188], ['Carlos Vera', 152]])]);
    assert.deepStrictEqual(got, [null]); });
  await t('the bout\'s own label wins over a stray alternate (Cody vs Chase Gibson, Ian Garry vs Ian Machado Garry)', async () => {
    const got = await run(card(['Cody Gibson', 'Abdul Hussein'], ['Islam Makhachev', 'Ian Machado Garry']),
      [bout(1, 'Cody Gibson', 'Abdul Hussein', [['Abdul Hussein', -550], ['Chase Gibson', 441], ['Cody Gibson', 400]]),
       bout(2, 'Islam Makhachev', 'Ian Garry', [['Ian Garry', 270], ['Ian Machado Garry', 275], ['Islam Makhachev', -360]])]);
    assert.deepStrictEqual(got, [[400, -550], [-360, 270]]); });
  await t('renamed fighter on one side still joins via the other fighter (Yana Santos = Yana Kunitskaya)', async () => {
    const got = await run(card(['Yana Santos', 'Luana Santos']), [bout(1, 'Yana Kunitskaya', 'Luana Santos', [['Luana Santos', -340], ['Yana Kunitskaya', 272]])]);
    assert.deepStrictEqual(got, [[272, -340]]); });
  await t('a feed bout already live is skipped', async () => {
    const b_ = bout(1, 'Luke Riley', 'Gabriel Santos', [['Gabriel Santos', 116], ['Luke Riley', -143]]); b_.status = 'live';
    assert.deepStrictEqual(await run(card(['Luke Riley', 'Gabriel Santos']), [b_]), [null]); });
  console.log(`${n}/${n} passed`);
})().catch(e => { console.error('FAIL', e.message); process.exit(1); });
