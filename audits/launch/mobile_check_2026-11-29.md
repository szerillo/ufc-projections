# Launch item 6: mobile check of the whole site at 390 px (Nov 29 2026)

- **Method:** audits/launch/mobile_check.py.
  - Headless Chrome emulating a phone: 390x844 viewport, touch, scale 2.
  - The site was served locally from main 6e2d8a25.
  - **Pages checked (36):** home, cards, card, two fight pages, fighters, two fighter pages, compare, rankings, Model, the Duration list, a Duration card, its tape, grading, methodology, glossary, Research, About, a judge page, all 15 Labs tabs, and Corrections.
- **Automated checks:**
  - whether the page scrolls sideways;
  - elements that stick out of the screen, excluding tables that scroll on purpose;
  - tap targets under 24 px;
  - console errors.
- **Visual check:** I also looked at the screenshots by eye.
- **Results:**
  - Main: mobile_check_main_6e2d8a25.json.
  - This branch: mobile_check_branch.json.

## Found on main

| # | Issue | Pages | Severity |
|---|---|---|---|
| 1 | The header plus a 3-row nav takes about 230 px of an 844 px screen (27%) before any content | all | High: first impression on every page |
| 2 | Long stat values are clipped: "Light Heavyweig" | fighter pages (last weight) | Medium |
| 3 | The card table's bout column squeezes to one word per line. Wide tables scroll sideways with nothing to show it | card pages, This Week | Medium |
| 4 | Judges' scores run together ("27 - 30.Ben Cartlidge") | fight pages with decisions | Low: the text comes this way from UFCStats |
| 5 | The browser's favicon request returns 404 (console error) | home, Corrections | Low |
| 6 | Fight 1 of Nov 21 (Mitchell vs Yousaf) has no fighter links, Elo or Fig, though both fighter files exist. Its slugs are null in the event file because the bout was a late add | that fight page and card row | Low. The next full build (Tue, row 3) should fill them; check then |

**No page scrolls sideways, nothing sticks out of the screen, and no other console errors.** Bruno Silva's combined page is the known launch item 3.

## Fixed on branch mobile-fixes
- **Phones (600 px and narrower) only, in CSS:**
  - The header is compact: the kicker and tagline are hidden.
  - The nav is a single row that scrolls sideways, starting from the left.
  - Stat values wrap at 15 px.
  - The bout column keeps at least 150 px.
  - Scroll shadows show when a table scrolls sideways.
- **JS, two small changes:**
  - The active nav tab scrolls into view.
  - Judges' scores get a space after each period, on display only; the data is unchanged.
- **Favicon:** a blank icon link added to index.html and corrections.html.
- **Cache-busting:** style.css v26 to v27; app.js v38 to v39.
- **Results:**
  - The header went from about 230 px to about 105 px.
  - The rerun is clean on all 36 pages: no sideways scrolling, nothing sticking out, no console errors.
  - A desktop screenshot at 1280 px looks the same as before.

Not fixed (judgment calls for Sean): the internal "Card notes" text on Duration card pages reads like working notes. Review it with the methodology page (item 7).
