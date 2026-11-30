# Nov 29 launch item 6: every site page at 390x844 (iPhone width), headless Chrome. Reports horizontal page overflow,
# elements sticking out of the viewport (outside scrollable .tw tables), tiny tap targets, console errors; full-page shots.
import asyncio, json, sys, os
from playwright.async_api import async_playwright
BASE = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
EV = "2026-11-21-ufc-fight-night-prochazka-vs-stirling"; DM = sys.argv[3]
LT = ["query", "upsets", "size", "spots", "divisions", "octagon", "metrics", "cardio", "live", "props", "scoring", "rounds", "judges", "refs", "log"]
R = ["#/", "#/cards", f"#/card/{EV}", f"#/fight/{EV}/1", f"#/fight/{EV}/6", "#/fighters", "#/fighter/jiri-prochazka", "#/fighter/bruno-silva",
     "#/compare/jiri-prochazka/alex-pereira", "#/rankings", "#/model", "#/duration", f"#/duration/{DM}", f"#/duration/{DM}/tape", "#/duration-grading",
     "#/methodology", "#/glossary", "#/research", "#/about", "#/judge/eric-colon"] + [f"#/labs/{t}" for t in LT]
JS = r"""() => { const W = innerWidth, out = [];
  const inScroll = el => { for (let p = el.parentElement; p; p = p.parentElement) { const s = getComputedStyle(p); if (/(auto|scroll)/.test(s.overflowX) && p.scrollWidth > p.clientWidth + 1) return true; } return false; };
  for (const el of document.querySelectorAll('body *')) { const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    if (r.right > W + 1 && !inScroll(el)) out.push({tag: el.tagName, cls: el.className && el.className.baseVal === undefined ? el.className : '', right: Math.round(r.right), txt: (el.innerText || '').slice(0, 40)}); }
  const taps = [...document.querySelectorAll('a,button,select,input')].filter(e => { const r = e.getBoundingClientRect(); return r.width && r.height && r.height < 24 && !inScroll(e) && getComputedStyle(e).display !== 'inline'; }).length;
  const tw = [...document.querySelectorAll('.tw')].filter(p => p.scrollWidth > p.clientWidth + 1).length;
  return {sw: document.documentElement.scrollWidth, W, over: out.slice(0, 8), nover: out.length, taps, scroll_tables: tw, h: document.documentElement.scrollHeight,
          banner: (document.querySelector('.banner') || {}).innerText || ''}; }"""
async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page(); errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for i, h in enumerate(R + ["corrections"]):
            errs.clear()
            url = BASE + "/form/corrections.html" if h == "corrections" else f"{BASE}/index.html?r={i}{h}"
            try: await pg.goto(url, wait_until="load", timeout=30000)
            except Exception as ex: print("GOTO FAIL", h, ex); continue
            await pg.wait_for_timeout(1500)
            try: await pg.wait_for_function("!document.querySelector('.loading')", timeout=15000)
            except Exception: pass
            m = await pg.evaluate(JS); m["errors"] = list(errs)[:4]
            name = (h.strip("#/").replace("/", "_") or "home")
            await pg.screenshot(path=f"{OUT}/{name}.png", full_page=False)
            res[h] = m; flag = "OVERFLOW" if m["sw"] > 391 or m["nover"] else "ok"
            print(f"{flag:8s} {h:55s} sw={m['sw']} stick-out={m['nover']} small-taps={m['taps']} scroll-tables={m['scroll_tables']} err={len(m['errors'])} {m['banner'][:50]}")
        await b.close()
    json.dump(res, open(OUT + "/mobile_check.json", "w"), indent=1)
asyncio.run(main())
