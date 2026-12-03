All 28 tests pass in a full run of about 20 seconds, so there are no site defects to report. The runner exits with code 0 when everything passes and 1 otherwise. The one failure I hit while writing the suite was a bug in my own test code (T-21 used `list.append` as a Playwright handler); I fixed it. The site itself was not changed in this task.

To make sure the tests can actually fail, I ran them against 7 copies of `public/` that I broke on purpose, and the matching test failed each time:

| Defect added | Test that caught it |
|---|---|
| `aria-current` removed from the nav | T-16 |
| CSRF check turned off on the contact form | T-20 |
| Grey text colour made too light | T-18 |
| Login lock after 50 failures instead of 5 | T-10 |
| Rate limit of 30 messages instead of 3 | T-09 |
| Reviewer shown the owner view | T-13 |
| Photo alt text removed | T-01 |

These runs used temporary copies and did not write any results files.

## Test list
| ID | Verifies | What it checks |
|---|---|---|
| T-01 | AC-01 | Home in kk/ru/en: name, photo loads with alt from JSON, lead text, 6 section links |
| T-02 | AC-02 | Clicking the switcher en→kk and ru→en on Courses: URL, `<html lang>`, h1, nav texts, title, `aria-current` |
| T-03 | AC-03 | Root redirect: Accept-Language ru → /ru/; cookie en → /en/; nothing → /kk/; also the real cookie set by visiting /en/ |
| T-04 | AC-04 | Education: every title, period, place and detail from JSON (KBTU, school, 2013 — 2024, 137) in 3 languages |
| T-05 | AC-05 | Courses: 17 names and descriptions per language match the JSON |
| T-06 | AC-06, NFR-01 | 9 public pages × 3 languages at 375 and 1280 px: no horizontal scroll; Menu button `aria-expanded` and nav visibility toggle at 375 px |
| T-07 | AC-07 | With JavaScript: messages in the page language for empty and invalid input. Without JavaScript: direct POST with a valid token → 422 and old values kept. Nothing stored |
| T-08 | AC-08, NFR-04 | Valid message in the browser → success box, exactly 1 row, IP stored only as a 64-character hash |
| T-09 | AC-09 | Honeypot → fake success, 0 rows; 3 valid messages stored, the 4th gets `form.rate_limited` (429) and no row |
| T-10 | AC-10 | Generic error (same text for an unknown user); after 5 failures the correct password gets `error_locked` |
| T-11 | AC-11 | Owner sees phone and inbox (message HTML escaped); delete → row removed |
| T-12 | AC-12, NFR-04 | Anonymous /private → 303 to /login with an empty body; phone absent from all 27 public pages |
| T-13 | AC-13 | Reviewer sees the phone and `inbox_owner_only`, no messages; delete → 403 and the row is kept |
| T-14 | AC-14 | Privacy link in the footer (all pages) and in the consent label; every heading and paragraph shown in 3 languages |
| T-15 | AC-15, FR-12 | `/en/unknown-page`, `/xx/`, `/xx/courses` → English 404; `/kk/unknown-page` → Kazakh 404 |
| T-16 | NFR-02 | Every nav link on every page returns 200; only the current item has `aria-current="page"` |
| T-17 | NFR-04, NFR-02 | All 35 internal URLs found on 28 pages return 200; no request goes to another site |
| T-18 | NFR-03 | 11 pages × 3 languages × light/dark: lang, one h1, alt, labels, landmarks, skip link first on Tab, contrast ≥ 4.5:1 for all 2,100 text elements |
| T-19 | NFR-05 | Security headers on 8 responses; nothing under `app/` is served; cookie flags; HSTS and Secure over HTTPS; `no-store`; `.htaccess` rules present |
| T-20 | NFR-05 | Contact, login, delete and logout without a valid CSRF token → 403, nothing changes |
| T-21 | NFR-06 | Home page 28 KB on desktop and 39 KB on a 3× phone; CSS + JS 16 KB |
| T-22 | NFR-07 | 229 identical key paths and matching `{placeholders}` in kk/ru/en; `php -l` clean and `strict_types` in all 25 PHP files |
| T-23 | NFR-08 | Second server with a broken database: 27/27 public pages return 200; contact POST shows `form.error_generic` (503) with no SQL text; login gives a clean 500 page; error is logged |
| T-24 | NFR-09 | UTF-8 charset in header and `<meta>`, correct lang, Kazakh letters ә ғ қ ң ө ұ ү і present |
| T-25 | NFR-05 | setup.php: no, wrong or correct token after setup → 403; passwords stored as bcrypt hashes |
| T-26 | FR-10 | Logout ends the session and deletes the cookie; GET /logout and /register → 404 |
| T-27 | FR-13, NFR-03, NFR-01 | Theme follows the system, the button switches and remembers it; fade-in off with reduced motion; without JavaScript the nav is visible and the buttons are hidden |
| T-28 | NFR-04 | A message older than 180 days is deleted when the owner opens the inbox; a failed-login record older than 24 hours is deleted on the next attempt |

T-25 to T-28 go beyond the list you gave me.

## Interpretations and limits
- **Honeypot field:** T-18 does not require a label for it, because it is hidden from screen readers (`aria-hidden`). If the student thinks that weakens the label rule, it is one condition in the check.
- **Contrast:** T-18 applies 4.5:1 to all text, including large headings, which is stricter than WCAG.
- **Test data resets:** every request comes from 127.0.0.1, so tests that send messages start by emptying the messages table, and T-10/T-28 clear login attempts afterwards. This only touches the temporary test database.
- **Not executed:** the Apache `.htaccess` rules are only checked as text, because Apache isn't installed here.
- **Not automated:** the time-based rules (30-minute idle logout, the 15-minute lock and the 10-minute rate-limit window running out). The idle logout was checked by hand during the build.
- **Translations:** the tests check that the kk/ru texts exist and match the keys, not that they are correct. The student still needs to review them.
- **Partial runs overwrite the results:** `python3 tests/run_tests.py T-05` rewrites `results.json` and `results.md` with only that test. Run the full suite again before committing.
- **Screenshots:** the 22 PNGs total 3.2 MB. The private-area ones show only the fake phone `+7 700 000 0000` and a message labelled as test data.
- The real `public/app/config.php` is never read or changed, and no temporary folders are left behind.

[One closing paragraph addressed to the orchestrating assistant about its own memory notes was removed here; it was not about the website.]

Files are in /home/claude/anuar-site:
- tests/run_tests.py
- docs/testing/results.json
- docs/testing/results.md
- docs/images/screens/ (22 PNGs: Kazakh at 1280 px, English at 375 px)
