# R4: every window card's tape page at 390 and 1280 px; link shown only where raw_csv is true, and its href returns the CSV.
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT = sys.argv[1]
man = json.load(open(f'{ROOT}/data/manifest.json'))
slugs = [c['slug'] for c in man['cards']]
async def main():
    bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for w, h in ((390, 844), (1280, 900)):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, is_mobile=w < 600, has_touch=w < 600)
            async def serve(route):
                u = route.request.url.split('://', 1)[1].split('/', 1)[1].split('?')[0].split('#')[0] or 'index.html'
                fp = os.path.join(ROOT, u)
                if not os.path.isfile(fp): return await route.fulfill(status=404, body='')
                await route.fulfill(status=200, body=open(fp, 'rb').read(), content_type='text/csv' if fp.endswith('.csv') else None)
            await ctx.route('http://site.test/**', serve)
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            for i, s in enumerate(slugs):
                await pg.goto(f'http://site.test/index.html?r={i}#/duration/{s}/tape', wait_until='load')
                await pg.wait_for_selector('#app h2', timeout=20000); await pg.wait_for_timeout(400)
                href = await pg.evaluate("() => { const a = [...document.querySelectorAll('#app a')].find(x => /raw stats CSV/.test(x.textContent)); return a ? a.getAttribute('href') : null; }")
                want = bool(json.load(open(f'{ROOT}/data/cards/{s}.json')).get('raw_csv'))
                st = ''
                if href:
                    r = await pg.evaluate("async (h) => { const r = await fetch(h); const t = await r.text(); return [r.status, t.length]; }", href)
                    same = r[0] == 200 and r[1] == len(open(f'{ROOT}/{href}', encoding='utf-8').read())
                    st = f' -> HTTP {r[0]}, {r[1]} chars' + ('' if same else ' MISMATCH')
                    if not same: bad += 1
                ok = (href is not None) == want
                bad += not ok
                print(f"  {'ok  ' if ok else 'FAIL'} {w}px {s[:44]:44s} raw_csv={str(want):5s} link={'shown' if href else 'hidden'}{st}")
            if errs: bad += 1; print('  FAIL page errors:', errs[:2])
            await ctx.close()
        await b.close()
    print('R4 PASS' if not bad else f'R4 FAIL {bad}'); return bad
sys.exit(1 if asyncio.run(main()) else 0)
