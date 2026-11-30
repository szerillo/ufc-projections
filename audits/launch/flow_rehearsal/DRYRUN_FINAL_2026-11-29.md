# Final go-public dry run (Nov 29 2026 ~13:00 ET, C1, scratch clone only)

**Stand-in:** slot 7 is 8c4ed501, standing in for C4's rebuilt tip, which is still pending. The site tree doesn't read audit-locks, so the served output doesn't depend on which tip it is.

**Sequence:**
- the rewrite dry-run refs, then steps 1, 1b, 2, 3, 4, 5, 6 (c4/grading-launch ca4d12ef), 8, 9, 10;
- then the noindex flip, option A (index.html + form/corrections.html in scripts/search_index_allow.txt, `noindex.py --fix`);
- final scratch head 60b4d8c4 (947b385a before the flip);
- app.js?v=44 / style.css?v=27; conflicts only on the index.html cache line (steps 4 and 6);
- noindex: 2 indexable by list, 0 missing or wrong.

**Build and serve:** local GitHub Pages build (github-pages 233), served on 127.0.0.1. Internal URLs were checked with curl; public pages were loaded in headless Chrome.

| # | URL | Expect | Status | Detail |
|---|---|---|---|---|
| 1 | /SHEET_MAP.md | 404 | 404 | ok |
| 2 | /SHEET_MAP.html (rendered copy) | 404 | 404 | ok |
| 3 | /FRIDAY_RUNBOOK.md | 404 | 404 | ok |
| 4 | /audits/launch/LAUNCH_WEEK.md (audit) | 404 | 404 | ok |
| 5 | /markov/UFC_FN_Prochazka_vs_Stirling_V41b_Output.md | 404 | 404 | ok |
| 6 | /audits/launch/grading_page_check.md (grading note) | 404 | 404 | ok |
| 7 | /index.html#/ (app) | 200, app.js?v=44 | 200 | app.js?v=44 200; indexable; 0 failed requests. "This week" reads "No upcoming card loaded yet." until Tuesday's full build (G2) adds the Dec 5 event |
| 8 | /index.html#/duration-grading | 200, app.js?v=44 | 200 | app.js?v=44 200; "graded fights" rendered; 0 failed requests |
| 9 | /index.html#/methodology | 200, app.js?v=44 | 200 | app.js?v=44 200; "discipline layer" rendered; 0 failed requests |
| 10 | /form/corrections.html | 200 | 200 | static page (no app.js); indexable; heading "Corrections"; 0 failed requests |
| 11 | /index.html#/fight/2026-11-21-ufc-fight-night-prochazka-vs-stirling/1 | 200, app.js?v=44 | 200 | app.js?v=44 200; "Prochazka" rendered; 0 failed requests |

Rows 7 to 11 share one document (index.html), which is indexable after option A; every other served page keeps noindex,nofollow.
