// Runs form/app.js's own overlayLive() on a Dec 5 event built from the live feed (build_form order: by feed n, descending).
// argv: app.js path, feed json path. Prints which event bout each feed bout updated.
const fs = require('fs'); const src = fs.readFileSync(process.argv[2], 'utf8'); const feed = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
const grab = (re) => { const m = src.match(re); if (!m) throw new Error('not found: ' + re); return m[0]; };
const code = [grab(/^const last = .*$/m), grab(/^const nm = .*$/m), grab(/^const sameFighter = .*$/m), ((src.match(/^\/\/ Live-odds join \(overlayLive\)[\s\S]*?^  return A\[0\]\[0\].*$/m) || [''])[0]), grab(/async function overlayLive\(ev\) \{[\s\S]*?\n\}\n/)].join('\n');
const EN = process.argv[4] ? JSON.parse(fs.readFileSync(process.argv[4], 'utf8')) : null;  // optional: baked event names by feed n
const fights = feed.fights.slice().sort((a, b) => b.n - a.n).map(f => ({ n: f.n, a: { name: EN ? EN[f.n][0] : f.fighter_a.name }, b: { name: EN ? EN[f.n][1] : f.fighter_b.name } }));
const ev = { status: 'upcoming', bp_file: 'x', fights };
global.fetch = async () => ({ json: async () => feed });
eval(code + '\nglobalThis.__ov = overlayLive;');
(async () => { await globalThis.__ov(ev);
  const bp = (f) => { const s = feed.fights.find(x => x.n === f.n); const c = (nm) => (s.markets.moneyline.find(z => z.label === nm) || {}).books.consensus.cost; return [c(s.fighter_a.name), c(s.fighter_b.name)]; };
  let bad = 0;
  for (const f of ev.fights) { const exp = bp(f); const got = f.live ? [f.live.ma, f.live.mb] : null;
    const ok = got && got[0] === exp[0] && got[1] === exp[1]; if (!ok) bad++;
    console.log(`${ok ? 'PASS' : got ? 'WRONG' : 'DROP'}\t#${f.n}\t${f.a.name} vs ${f.b.name}\tlive=${JSON.stringify(got)} expected=${JSON.stringify(exp)}`); }
  console.log('bad', bad); process.exit(bad ? 1 : 0); })();
