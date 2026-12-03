/**
 * PropFeed (loader v2.10, Dec 3 2026, C1 for Kirk/Sean). File: propfeed.gs, next to Code.gs.
 *
 * Why: BestFightOdds lists "Fight goes to decision" for some bouts with every book cell empty, so Listed GTD/ITD (tab S:T)
 * stays blank. fightodds.io prices those props, but its API sits behind a bot check, so Apps Script cannot fetch it and we do
 * not bypass it. A Mac-side extractor reads the rendered page in Sean's own Chrome and writes rows to a "PropFeed" tab; this
 * file turns those rows into the same {book, o1, o2} rows BFO gives, and propStat runs its normal math on them
 * (median of included two-sided books, 0.5 exchange blend, bettable best, outliers). No model in the loop.
 *
 * PropFeed tab, row 1 = header, then one row per book per bout per prop:
 *   A dog | B fav | C prop (GTD) | D book | E yes_odds (fight goes the distance) | F no_odds (ends inside) | G fetched_at (ISO UTC)
 * Rules (all enforced here, whatever the extractor writes):
 *  - BFO first: PropFeed is read only when BFO has no priced row for that prop on that bout.
 *  - Only the loader's bettable US books (Script Property BETTABLE_BOOKS) and its exchanges (Novig, Polymarket, Kalshi) are used;
 *    any other book name is dropped and counted in the WARN line, never stored in the card.
 *  - At least one bettable book must quote both sides, else the bout is skipped (exchange-only quotes are too thin).
 *  - Rows older than PROPFEED_MAX_AGE_H (12 h) are ignored, with a WARN line.
 *  - Names match with the loader's nameScore_ on both fighters, either orientation; yes/no are not swapped (GTD is not sided).
 *  - Both odds must pass validOdds_ (|odds| 100 to 19999).
 */
var PROPFEED_TAB = 'PropFeed';
var PROPFEED_MAX_AGE_H = 12;
var PROPFEED_SRC = 'fightodds.io (PropFeed)';
var PROPFEED_CACHE_ = null;

function propFeedLoad_() {
  if (PROPFEED_CACHE_) return PROPFEED_CACHE_;
  var sh = SpreadsheetApp.getActive().getSheetByName(PROPFEED_TAB), rows = [];
  if (sh && sh.getLastRow() > 1) rows = sh.getRange(2, 1, sh.getLastRow() - 1, 7).getValues();
  PROPFEED_CACHE_ = rows; return rows;
}

function propFeedNum_(v) { var n = Number(String(v).replace(/[^\d+\-.]/g, '')); return validOdds_(n) ? n : null; }

// Rows for one bout and prop, shaped like propStat's BFO rows. Returns [] when nothing usable (then propStat returns null).
function propFeedRows_(dogName, favName, prop) {
  try {
    var now = Date.now(), byBook = {}, stale = 0, other = 0;
    propFeedLoad_().forEach(function (r) {
      if (String(r[2]).trim().toUpperCase() !== prop) return;
      var match = (nameScore_(r[0], dogName) && nameScore_(r[1], favName)) || (nameScore_(r[0], favName) && nameScore_(r[1], dogName));
      if (!match) return;
      var book = String(r[3]).trim();
      if (!bettable_(book) && !EXCHANGE_BOOKS[book]) { other++; return; }
      var t = r[6] instanceof Date ? r[6].getTime() : Date.parse(String(r[6]));
      if (!(t > 0) || (now - t) > PROPFEED_MAX_AGE_H * 3600e3) { stale++; return; }
      var o1 = propFeedNum_(r[4]), o2 = propFeedNum_(r[5]); if (o1 == null) return;
      if (!byBook[book] || t > byBook[book].t) byBook[book] = { book: book, o1: o1, o2: o2, t: t };
    });
    var rows = Object.keys(byBook).map(function (k) { var x = byBook[k]; return { book: x.book, o1: x.o1, o2: x.o2 }; });
    var label = dogName + ' vs ' + favName + ' ' + prop;
    if (stale) WARN.push('PropFeed: ' + stale + ' row(s) older than ' + PROPFEED_MAX_AGE_H + 'h ignored for ' + label + '; rerun the extractor before Refresh.');
    if (!rows.some(function (x) { return bettable_(x.book) && x.o2 != null; })) {
      if (rows.length) WARN.push('PropFeed: ' + label + ' has exchange quotes only, no two-sided bettable book; left blank.');
      return [];
    }
    if (other) WARN.push('PropFeed: ' + other + ' row(s) from books outside BETTABLE_BOOKS and the exchanges dropped for ' + label + '.');
    return rows;
  } catch (e) { WARN.push('PropFeed read failed (' + e + '); BFO only.'); return []; }
}

// Tags a propStat result that came from PropFeed (shown in the Feed tab's last column and in the load message).
function propFeedTag_(res, dogName, favName, prop) {
  if (!res) return res;
  res.feedSrc = PROPFEED_SRC;
  WARN.push(prop + ' for ' + dogName + ' vs ' + favName + ' from ' + PROPFEED_SRC + ' (BFO had no priced row): ' + (Math.round(res.prob * 1000) / 10) + '%, ' + res.n + ' book(s)' + (res.exch != null ? ' + exchange' : '') + '.');
  return res;
}
