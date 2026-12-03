"""Apply the 4 PropFeed (v2.10) hooks to a Code.gs text. Each anchor must occur exactly once, else exit 2 and change nothing.
python3 -I apply_hooks_v210.py Code.gs > Code.v210.gs   (works on top of the bout-integrity hooks too)"""
import sys
src = open(sys.argv[1], encoding='utf-8').read()
GTD = "gtd: propStat(function (t) { return /^Fight goes to decision/i.test(t); }),"
H = [
 ("    function propStat(pred) {\n      var idxs = []; for (var i = 0; i < pr.length; i++) if (pred(pr[i].name)) idxs.push(i);\n      if (!idxs.length) return null; var yes = pr[idxs[0]], no = pr[idxs[0] + 1] || { odds: {} };",
  "    function propStat(pred, feedRows) {   // v2.10: feedRows (PropFeed) used only when BFO has no priced row\n      var idxs = []; for (var i = 0; i < pr.length; i++) if (pred(pr[i].name)) idxs.push(i);\n      if (!idxs.length && !(feedRows && feedRows.length)) return null; var yes = idxs.length ? pr[idxs[0]] : { odds: {} }, no = (idxs.length && pr[idxs[0] + 1]) || { odds: {} };"),
 ("      if (!rows.length) return null;\n      var incl = rows.filter(",
  "      if (!rows.length && feedRows && feedRows.length) rows = feedRows;\n      if (!rows.length) return null;\n      var incl = rows.filter("),
 (GTD,
  "gtd: propStat(function (t) { return /^Fight goes to decision/i.test(t); }) || propFeedTag_(propStat(function (t) { return /^Fight goes to decision/i.test(t); }, propFeedRows_(dogName, favName, 'GTD')), dogName, favName, 'GTD'),"),
 ("f.dogStats || '', f.favStats || '', f.weighNote || '', f.exchDog == null ? '' : f.exchDog, propOutl_(f)]);",
  "f.dogStats || '', f.favStats || '', f.weighNote || '', f.exchDog == null ? '' : f.exchDog, (f.props.gtd && f.props.gtd.feedSrc ? 'GTD src: ' + f.props.gtd.feedSrc + '; ' : '') + propOutl_(f)]);"),
]
bad = [a[:90] for a, _ in H if src.count(a) != 1]
if bad:
    sys.stderr.write('ANCHOR NOT FOUND EXACTLY ONCE (nothing changed):\n' + '\n'.join(bad) + '\n'); sys.exit(2)
for a, b in H: src = src.replace(a, b, 1)
sys.stdout.write(src)
