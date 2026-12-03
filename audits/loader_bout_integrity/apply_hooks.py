"""Apply the 5 bout-integrity hooks to a Code.gs text. Each anchor must occur exactly once, else exit 2 and change nothing.
python3 -I apply_hooks.py Code.gs > Code.patched.gs"""
import sys
src = open(sys.argv[1], encoding='utf-8').read()
H = [
 ("  var mainRows = writeTab_(ss.getSheetByName('Main Card'), main, MAIN_ROWS, opt);",
  "  var biPre = biBefore_(ss);   // bout integrity\n", 'before'),
 ("  var preRows = writeTab_(ss.getSheetByName('Prelims'), pre, PRE_ROWS, opt);",
  "\n  biAfterWrite_(ss, biPre, opt, !!snap);   // bout integrity", 'after'),
 ("  writeCalculator_(ss, mainRows.concat(preRows), opt);",
  "\n  biRestamp_(ss); biSelfCheck_(ss);   // bout integrity", 'after'),
 ("      if (!fq) { var src_ = ",
  "      if (!fq && biMoved_(opt.card, sh, cur[q][0], cur[q][1])) { WARN.push(sh.getName() + ' row ' + (rows[0] + q) + ': ' + cur[q][0] + ' vs ' + cur[q][1] + ' moved to the other tab; row cleared (bout integrity).'); sh.getRange(rows[0] + q, 1, 1, 3).clearContent(); continue; }\n", 'before'),
 ("    .addItem('Remove a cancelled bout…', 'removeCancelledMenu')",
  "\n    .addItem('Run bout self-check', 'biSelfCheckMenu')", 'after'),
]
bad = [a for a, _, _ in H if src.count(a) != 1]
if bad:
    sys.stderr.write('ANCHOR NOT FOUND EXACTLY ONCE (nothing changed):\n' + '\n'.join(bad) + '\n'); sys.exit(2)
for a, ins, where in H:
    src = src.replace(a, ins + a if where == 'before' else a + ins, 1)
sys.stdout.write(src)
