"""Rebuild card 11 outcome B (Amosov debut-rule veto, label only) from C5's trio. Every edit must match exactly once.
python3 -I audits/dec5/markov_engine/rebuild_b.py <dir with C5's MD, flags.json, Raw_Stats.csv>   (run from the repo root)"""
import json, shutil, subprocess, sys
from pathlib import Path
src, R = Path(sys.argv[1]), Path('.').resolve()
N = 'UFC_FN_Adesanya_vs_Magomedov'
MD, FL, CSV = (R / 'markov' / f'{N}_V41b_Output.md', R / 'markov' / f'{N}_V41b_Output.flags.json', R / 'markov' / f'{N}_Raw_Stats.csv')
for p in (MD, FL, CSV): shutil.copyfile(src / p.name, p)

def sub(path, pairs):
    t = path.read_text(encoding='utf-8')
    for a, b in pairs:
        assert t.count(a) == 1, f'{path.name}: expected 1 match, got {t.count(a)}: {a[:80]}'
        t = t.replace(a, b)
    path.write_text(t, encoding='utf-8')

# B label edits (same wording as 4c8fa877), MD
sub(MD, [
  ('D-code active on 5 dogs.', 'D-code active on 6 dogs.'),
  ('| 2 | Amosov (+142) | 55.2% | 59.5% | 66% | Garry 53% |  | ML lean (Amosov); D-rule question open |',
   '| 2 | Amosov (+142) [D-FLAG] | 55.2% | 59.5% | 66% | Garry 53% | D | vetoed (D-code) |'),
  ('**D-code vetoes:** Chokheli +142', '**D-code vetoes:** Amosov +142 (2 UFC bouts; last pre-UFC bout CFFC 140 (Mar 2025, minor; Bellator champion before that)), Chokheli +142'),
  ('**Amosov (open question for Sean, not coded):** dog (+142), 2 UFC bouts, last pre-UFC bout CFFC 140 (Mar 2025, minor by the letter; Bellator champion before that). The D rule as written would fire. Left uncoded per Kirk. Chokheli has the same shape (ex-Bellator, last pre-UFC bout Phoenix FC 4) and IS coded D per the rule as written; if Sean exempts Amosov on Bellator grounds, Chokheli should get the same ruling.',
   '**Amosov (ruling: debut-rule veto applied):** dog (+142), 2 UFC bouts, last pre-UFC bout CFFC 140 (Mar 2025, minor by the letter; Bellator champion before that). Coded D under the rule as written, the same ruling as Chokheli (ex-Bellator, last pre-UFC bout Phoenix FC 4). Label change only; no number changes.'),
  ('- **Yaroslav Amosov +142 (model 55.2 / 59.5 vs market 39.1, +16.1) [lean].**', '- **Yaroslav Amosov +142 (model 55.2 / 59.5 vs market 39.1, +16.1) [VETOED, D-code].**'),
  ('  - Pending: The debut-rule (D) veto question for Amosov is open (2 UFC bouts, last pre-UFC bout CFFC 140). If the veto is applied, this flag becomes vetoed.',
   '  - Vetoed: debut-rule (D) veto applied (2 UFC bouts, last pre-UFC bout CFFC 140). Veto only; never a reason to bet the other side.'),
])
# flags: Amosov flag vetoed, veto entry first (as in 4c8fa877), debutants line
fl = json.loads(FL.read_text(encoding='utf-8'))
am = [f for f in fl['ml_flags'] if f['side'] == 'Yaroslav Amosov']; assert len(am) == 1 and am[0]['fight_order'] == 2
am[0]['confidence'] = 'vetoed'; am[0].pop('pending')
assert not any(v['side'] == 'Yaroslav Amosov' for v in fl['vetoes'])
fl['vetoes'].insert(0, {'fight_order': 2, 'side': 'Yaroslav Amosov', 'market_odds': 142, 'code': 'D',
  'reason': 'D-code: underdog with 2 UFC bouts; last pre-UFC bout CFFC 140 (Mar 2025, minor; Bellator champion before that). Automatic no-bet.'})
old = "Amosov is not a debutant (2 UFC bouts) and is NOT coded D: Sean's debut-rule decision is open."
i = [k for k, n in enumerate(fl['notes_extra']) if old in n]; assert len(i) == 1
fl['notes_extra'][i[0]] = fl['notes_extra'][i[0]].replace(old, 'Amosov is not a debutant (2 UFC bouts) but is coded D under the debut rule as written (last pre-UFC bout CFFC 140), same as Chokheli.')
FL.write_text(json.dumps(fl, indent=1, ensure_ascii=False), encoding='utf-8')   # C5's layout: indent 1, no trailing newline
# CSV: Amosov DataQuality
sub(CSV, [('10.15,"THIN SAMPLE (9.4 UFC-side min); §1d; D-rule decision open (Sean), not coded"', '10.15,THIN SAMPLE (9.4 UFC-side min); §1d; D-CODE')])

subprocess.run([sys.executable, '-I', 'scripts/markov_card_build.py', str(MD.relative_to(R)), '--slug', 'ufc-fight-night-adesanya-vs-magomedov',
                '--title', 'UFC Fight Night: Adesanya vs Magomedov', '--csv', str(CSV.relative_to(R)), '--flags', str(FL.relative_to(R))], check=True, stdout=subprocess.DEVNULL)

# card-only edits (same as de94e2ee / 4c8fa877): no internal names or sheet labels on the public card
CP = R / 'data' / 'cards' / 'ufc-fight-night-adesanya-vs-magomedov.json'
c = json.loads(CP.read_text(encoding='utf-8'))
c.pop('grading_window_index', None)
rep = [('(C1 card overrides, three sources)', '(three published sources)'),
       (' (UFC.com order, read Dec 2 17:07Z and Dec 3 01:15Z by C1)', ' (UFC.com order, read Dec 2 and Dec 3)'),
       ('Sheet rule (v4.7): no favorite reaches 80% de-vigged (highest', 'After the vig is removed, no favorite reaches 80% (highest')]
for a, b in rep:
    hits = [k for k, n in enumerate(c['notes']) if a in n]; assert len(hits) == 1, a
    c['notes'][hits[0]] = c['notes'][hits[0]].replace(a, b)
amf = [f for f in c['ml_flags'] if f['side'] == 'Yaroslav Amosov'][0]
assert amf['counter'].endswith(' The debut-rule veto question for Amosov is open.')
amf['counter'] = amf['counter'][:-len(' The debut-rule veto question for Amosov is open.')]
CP.write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding='utf-8')
bad = [w for w in ('C1', 'C4', 'C5', 'Kirk', 'Sean', 'v4.7', 'open question') if w in json.dumps(c, ensure_ascii=False)]
print('card written; internal words left in the card:', bad or 'none')
