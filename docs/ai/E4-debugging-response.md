All five defects are reproduced, fixed and covered by new tests T-29 to T-33, and the full suite now passes 33 of 33 (exit code 0). I also ran each new test against a copy of the site with only its own fix undone, and every one failed with a clear message, so they really guard against the defects coming back.

| Defect | Evidence before | Root cause (file:line, before the fix) | Fix | Test | Evidence after |
|---|---|---|---|---|---|
| **DEF-01** success box without a send | A direct GET of `/en/contact?sent=1` returned 200 with "Thank you! Your message has been sent." After a real send, reloading `?sent=1` showed it again. | `public/index.php:94` showed the box whenever `?sent=1` was in the URL (`isset($_GET['sent'])`), and both redirects added `?sent=1` (lines 109 and 128). | Two small session helpers in `app/bootstrap.php:109-120` remember a one-time note and forget it once read. A new `contact_finish()` (`index.php:107`) is used by both the real send and the honeypot, so bots get the exact same response. Both now redirect 303 to `/{lang}/contact`. | T-29 | A `?sent=1` link shows no box. A real send shows the box once, and it is gone after reload. The honeypot gets the identical 303 and one-time box, and nothing is stored. |
| **DEF-02** `/favicon.ico` and `/robots.txt` missing | Both returned 404 with a 2.8 KB HTML error page. | Neither file existed. The local-server router (`index.php:14-19`) only let through `/assets` and `/setup.php`. | New `public/favicon.ico` (48, 32 and 16 px, made from the AZ SVG with ImageMagick, 15 KB). New `public/robots.txt` that blocks `/setup.php` and the login and private pages in all three languages. The router allows both files (`index.php:15`); Apache serves real files directly. | T-30 | `favicon.ico` returns 200 as a real icon file. `robots.txt` returns 200 as plain text with 7 Disallow rules, and all 24 public pages are allowed. |
| **DEF-03** capital letters give 404 | `/EN/`, `/Ru/courses` and `/EN/contact?sent=1` all returned 404. | `index.php:64` checks the language code exactly, in lowercase only. | `index.php:66-69`: for a GET whose lowercased language exists, 301 to the lowercase path with the query string kept. Anything else still goes to the 404. | T-31 | `/EN/` → 301 `/en/`; `/Ru/courses` → 301 `/ru/courses`; `/KK/Contact?x=1&y=2` → 301 `/kk/contact?x=1&y=2`. `/XX/`, `/Xx/courses` and `/EN-us/` still give 404. |
| **DEF-04** delete without confirmation | Logged in as owner, one click on Delete: no dialog, the row count went from 1 to 0, and the page went to `?deleted=1`. | The delete form at `templates/pages/private.php:52` has no confirmation step, and `main.js` had no handler for it. | New key `pages.private.inbox_confirm` in kk, ru and en with your texts (keys still identical). The delete form gets a `data-confirm` attribute with that text. `main.js:166-176` asks the question and cancels the submit on "Cancel". No inline script, and the server is unchanged. | T-32 | Kazakh and English: the dialog shows the right text; Cancel keeps the message, OK deletes it. Without JavaScript the form still deletes directly. |
| **DEF-05** tall header at 375 px | Header 219 px tall. Role, language switcher and Menu were on three rows. Theme button 40×40 px, Menu button 77×43 px. | The Menu button was a separate flex item outside `.header-tools` (`layout.php:61`). Languages and theme (257 px) + Menu (77 px) + gap (16 px) = 350 px, more than the 335 px available, so it wrapped. Contributing: `style.css:260-261` (theme button 2.5rem = 40 px), `:270` (Menu only 43 px tall), and the 1.65 line height with generous padding. | Menu button moved into `.header-tools` (`layout.php:59`). Theme button 2.75rem and Menu `min-height` 2.75rem, both 44 px. Name and role use line height 1.35. Mobile-only CSS: smaller paddings and gaps, language links 0.9rem, Menu pushed to the right end, and the row may wrap so nothing overflows. | T-33 | At 375 px the header is 118 px (kk, ru) and 138 px (en), with Menu, theme and languages on one row and both buttons ≥ 44×44 px. At 320 px no page scrolls sideways; there the Menu button moves under the language row and the header is 190 px, which is allowed. |

**Test changes:** T-07, T-08 and T-09 checked for `?sent=1` in the URL, so I updated them to expect the plain contact URL. They check the same things as before; only the expected address changed. The test HTTP client now also keeps the raw response bytes, which T-30 needs to check the icon.

**Full suite: 33 of 33 passed.** Home page size is now 29.6 KB on desktop and 40.4 KB on a phone, with CSS + JS at 17.4 KB, so NFR-06 still holds. `php -l` is clean, and the screenshots in `docs/images/screens/` were regenerated with the new header. No local config, database or temporary folders were left behind.

**Same pattern elsewhere, not changed:** `?deleted=1` on the private page and `?out=1` on the login page also show a one-time message based only on the URL. The deleted message is only visible to a logged-in user, and "You have logged out" is harmless, so I left both alone. The same session helpers could be used there in a few lines if the student wants consistency.

Files changed:
- `public/index.php`
- `public/app/bootstrap.php`
- `public/app/templates/layout.php`
- `public/app/templates/pages/private.php`
- `public/assets/js/main.js`
- `public/assets/css/style.css`
- `public/app/content/en.json`, `ru.json`, `kk.json` (one new key each)
- `tests/run_tests.py`
- `docs/testing/results.json` and `results.md`

Files added:
- `public/favicon.ico`
- `public/robots.txt`
