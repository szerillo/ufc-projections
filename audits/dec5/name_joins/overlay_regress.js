// Old vs new overlayLive on every past card: feed file (last committed version) vs its event file. argv: old app.js, new app.js, pairs.json
const fs = require('fs');
function load(src) { const grab = (re) => (src.match(re) || [''])[0];
  const code = [grab(/^const last = .*$/m), grab(/^const nm = .*$/m), grab(/^const sameFighter = .*$/m),
    grab(/^\/\/ Live-odds join \(overlayLive\)[\s\S]*?^  return A\[0\]\[0\].*$/m), grab(/async function overlayLive\(ev\) \{[\s\S]*?\n\}\n/)].join('\n');
  return new Function('fetch', code + '\nreturn overlayLive;'); }
const [oldF, newF, pairsF] = process.argv.slice(2);
const mk = (src) => (feed) => load(src)(async () => ({ json: async () => feed }));
const O = mk(fs.readFileSync(oldF, 'utf8')), N = mk(fs.readFileSync(newF, 'utf8'));
(async () => { let tot = { bouts: 0, old: 0, neu: 0, differ: 0, lost: 0 };
  for (const [feedP, evP] of JSON.parse(fs.readFileSync(pairsF, 'utf8'))) {
    const feed = JSON.parse(fs.readFileSync(feedP, 'utf8')); feed.fights.forEach(f => { if (f.status === 'live') delete f.status; });
    const ev0 = JSON.parse(fs.readFileSync(evP, 'utf8')); const mkEv = () => { const e = JSON.parse(JSON.stringify(ev0)); e.status = 'upcoming'; e.bp_file = 'x'; delete e.__live; e.fights.forEach(f => delete f.live); return e; };
    const a = mkEv(), b = mkEv(); await O(feed)(a); await N(feed)(b);
    a.fights.forEach((f, i) => { const g = b.fights[i]; tot.bouts++; if (f.live) tot.old++; if (g.live) tot.neu++;
      if (f.live && !g.live) { tot.lost++; console.log('LOST', evP, f.a.name, 'vs', f.b.name); }
      else if (f.live && g.live && (f.live.ma !== g.live.ma || f.live.mb !== g.live.mb)) { tot.differ++; console.log('DIFFER', evP, f.a.name, 'vs', f.b.name, JSON.stringify(f.live), JSON.stringify(g.live)); }
      else if (!f.live && g.live) console.log('GAINED', evP, f.a.name, 'vs', f.b.name, JSON.stringify(g.live)); }); }
  console.log(JSON.stringify(tot)); process.exit(tot.lost ? 1 : 0); })();
