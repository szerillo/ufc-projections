# Q4: #app text of the grading page, every Duration card page and every tape page, for one site folder.
import asyncio, json, os, sys
from playwright.async_api import async_playwright
ROOT, OUT = sys.argv[1], sys.argv[2]
slugs = [c['slug'] for c in json.load(open(f'{ROOT}/data/manifest.json'))['cards']]
routes = ['#/duration-grading'] + [f'#/duration/{s}' for s in slugs] + [f'#/duration/{s}/tape' for s in slugs]
async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900})
        async def serve(route):
            u = route.request.url.split('://', 1)[1].split('/', 1)[1].split('?')[0].split('#')[0] or 'index.html'
            fp = os.path.join(ROOT, u)
            if not os.path.isfile(fp): return await route.fulfill(status=404, body='')
            await route.fulfill(status=200, body=open(fp, 'rb').read())
        await ctx.route('http://site.test/**', serve)
        pg = await ctx.new_page()
        for i, r in enumerate(routes):
            await pg.goto(f'http://site.test/index.html?r={i}{r}', wait_until='load')
            await pg.wait_for_selector('#app h2', timeout=30000); await pg.wait_for_timeout(500)
            res[r] = await pg.evaluate("() => document.getElementById('app').innerText")
        await b.close()
    json.dump(res, open(OUT, 'w'), indent=1)
    print(ROOT, len(res), 'routes')
asyncio.run(main())
