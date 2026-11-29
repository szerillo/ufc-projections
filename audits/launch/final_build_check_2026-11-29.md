# Final launch build: phone check (G5) and QA crawl on the Pages output (C1, Nov 29 2026)

**Tree:** final launch tree 35a1c4f5 (scratch replay of steps 0 to 10, incl. 1b pages-exclude 8f7459d5 and c4/grading-launch f96f8eff). **Rerun on 6b7de090** (step 6 d528be90 with the live-price join in app.js, step 9 dec5-golive 6f609282): same results, G5 36/36, crawl 242 loads with 0 failed requests. Built with github-pages 233 (the version GitHub Pages runs) and served locally, so every page loads exactly the files Pages would publish. Nothing was pushed or deployed.

| Check | Result |
|---|---|
| G5 mobile_check.py (gate-g2-prep), 36 pages at 390 px | PASS: 36 of 36; no sideways scroll, nothing sticking out, 0 console errors |
| qa_crawl.py (prepublic-qa), every SPA route + 59 standalone pages at 390 and 1280 px (242 page loads) | 0 sideways scroll; 0 failed requests (nothing a page loads was excluded); 0 broken images; 0 stake figures; 0 stub text |
| Links | 2,340 distinct; 272 point at site files, and every one exists in the built output (0 missing) |
| Known cosmetic items, unchanged from the pre-public QA | 25 per-fight embed pages at 390 px with 1 or 2 elements sticking out (the clipped "%" labels; embed builder); 1 favicon 404 when a legacy standalone page is opened directly |

**Result:** the exclude list breaks nothing on the public site, and the final build passes G5. G5 on Wednesday still runs against live main, after the merges.
