#!/usr/bin/env python3
"""Grading page check at phone and desktop width (C4, Nov 29). Headless Chrome via Playwright. The site is served
from a local folder through request interception (no web server). Rules, set before the first run:

  V1 no sideways scroll: page scrollWidth <= viewport; no element sticks out past the viewport outside a scroll box
  V2 no console errors and no page errors
  V3 no offshore book named: rendered text and every file the page fetched (pattern read from scripts/scan_public.py)
  V4 no unit stake in the rendered text (scan_public's "unit stake" pattern; signed results such as +4.52u allowed)
  V5 after-window section: no better-or-worse wording against the close (better, worse, beat(s), outperform,
     underperform, edge over, ahead of)
  V6 after-window section (when present): every tile states its count and cards, the small-sample note is shown,
     and no tile is coloured
  V7 stub cards (manifest summary "grading stub") never appear in the after-window section
Report only: small tap targets, the page height, which window notes mention stubs.

  python3 -I grading_page_visual_check.py --root <site folder> --label <name> --out <dir> [--short]
Exit 0 PASS, 1 FAIL.
"""
import argparse, asyncio, json, mimetypes, os, re, sys
from playwright.async_api import async_playwright

def scan_patterns():  # the offshore and stake patterns come from scripts/scan_public.py, so no book name is written here
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts', 'scan_public.py'), encoding='utf-8').read()
    i = src.index('PAT = {'); j = src.index('\n}\n', i) + 3; ns = {'re': re}; exec(src[i:j], ns)
    return ns['PAT']['offshore'], ns['PAT']['unit stake']


OFFSHORE, STAKE = scan_patterns()
BW = re.compile(r"\b(better|worse|beats?|beating|outperform\w*|underperform\w*|edge over|ahead of)\b", re.I)
JS = r"""() => { const W = innerWidth, out = [];
  const inScroll = el => { for (let p = el.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (/(auto|scroll)/.test(s.overflowX) && p.scrollWidth > p.clientWidth + 1) return true; } return false; };
  for (const el of document.querySelectorAll('#app *')) { const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    if (r.right > W + 1 && !inScroll(el)) out.push(el.tagName + ' ' + (el.innerText || '').slice(0, 40)); }
  const taps = [...document.querySelectorAll('#app a, #app button')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height && r.height < 24 && !inScroll(e) && getComputedStyle(e).display !== 'inline'; }).length;
  const sec = document.querySelector('[data-section="after"]');
  let after = null;
  if (sec) { let h = sec.previousElementSibling; while (h && h.tagName !== 'H3') h = h.previousElementSibling;
    const parts = []; let n = h; while (n) { parts.push(n); n = n.nextElementSibling; }
    after = { text: parts.map(x => x.innerText).join('\n'), labels: [...sec.querySelectorAll('div > span')].map(x => x.textContent),
      coloured: sec.querySelectorAll('.pos, .neg').length, note: (document.querySelector('[data-note="after-sample"]') || {}).textContent || '',
      links: parts.flatMap(x => [...x.querySelectorAll('a[href^="#/duration/"]')].map(a => a.getAttribute('href').split('/')[2])) }; }
  return { sw: document.documentElement.scrollWidth, W, over: out, taps, h: document.documentElement.scrollHeight,
           text: document.getElementById('app').innerText, after }; }"""


async def run(root, label, out, width, height, short):
    fetched, errs = {}, []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        mob = width < 600
        ctx = await b.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob)
        async def serve(route):
            u = route.request.url.split('://', 1)[1].split('/', 1)[1].split('?')[0].split('#')[0] or 'index.html'
            fp = os.path.join(root, u)
            if not os.path.isfile(fp): return await route.fulfill(status=404, body='')
            body = open(fp, 'rb').read(); fetched[u] = body
            await route.fulfill(status=200, body=body, content_type=mimetypes.guess_type(fp)[0] or 'application/octet-stream')
        await ctx.route('http://site.test/**', serve)
        pg = await ctx.new_page()
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://site.test/index.html' + ('?labels=short' if short else '') + '#/duration-grading', wait_until='load')
        await pg.wait_for_selector('#app .stats div', timeout=30000); await pg.wait_for_timeout(1200)
        m = await pg.evaluate(JS)
        await pg.screenshot(path=f'{out}/{label}_{width}.png', full_page=True)
        await b.close()
    return m, fetched, errs


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--label', required=True)
    ap.add_argument('--out', required=True); ap.add_argument('--short', action='store_true'); a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    man = json.load(open(os.path.join(a.root, 'data/manifest.json')))
    stubs = {c['slug'] for c in man['cards'] if 'grading stub' in (c.get('summary') or '')}
    bad = 0
    for w, h in ((390, 844), (1280, 900)):
        m, fetched, errs = asyncio.run(run(a.root, a.label, a.out, w, h, a.short))
        res = []
        def ok(k, cond, extra=''):
            nonlocal bad
            bad += not cond; res.append(f"  {'ok  ' if cond else 'FAIL'} {k}{(' (' + extra + ')') if extra else ''}")
        ok('V1 no sideways scroll', m['sw'] <= w + 1 and not m['over'], f"scrollWidth {m['sw']}, sticking out {len(m['over'])}" + (': ' + '; '.join(m['over'][:3]) if m['over'] else ''))
        ok('V2 no console or page errors', not errs, '; '.join(errs[:3]))
        leak = [k for k, v in fetched.items() if OFFSHORE.search(v.decode('utf-8', 'ignore'))]
        ok('V3 no offshore book named (page text + fetched files)', not OFFSHORE.search(m['text']) and not leak, f"{len(fetched)} files fetched" + (', in: ' + ', '.join(leak) if leak else ''))
        st = [x.group(0) for x in STAKE.finditer(m['text'])]
        ok('V4 no unit stake in the page text', not st, ', '.join(st[:5]))
        A = m['after']
        if A:
            bw = sorted({x.group(0).lower() for x in BW.finditer(A['text'])})
            ok('V5 after-window: no better-or-worse wording', not bw, ', '.join(bw))
            cnt = all(re.search(r'\d+ (fights?|flags?|dogs?)\b', l) for l in A['labels']) and all(re.search(r'\d+ cards?\b', l) for l in A['labels'][1:])
            ok('V6 after-window: counts on every tile, note shown, no colour', cnt and 'too few to judge alone' in A['note'] and A['coloured'] == 0,
               f"{len(A['labels'])} tiles, {A['coloured']} coloured")
            leaked = sorted(set(A['links']) & stubs)
            ok('V7 no stub card in the after-window section', not leaked, ', '.join(leaked))
        else:
            res.append('  skip V5-V7: no after-window section on this site')
        stubnote = 'grading stubs' in m['text']
        print(f"{a.label}{' ?labels=short' if a.short else ''} @ {w}px: page height {m['h']} px, small taps {m['taps']}, window note names the stub cards: {stubnote}")
        print('\n'.join(res))
    print('PASS' if not bad else f'FAIL: {bad} item(s)')
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main())
