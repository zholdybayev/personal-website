Thanks. Next task: TESTING. Write the automated test suite `tests/run_tests.py` for the site you built. Context:

- Acceptance criteria AC-01..AC-15 and NFR-01..NFR-09 are in docs/01-requirements.md. Every test must name the AC/NFR it verifies.
- The kk.json and ru.json files now exist in public/app/content/ with the same keys as en.json. The `form.consent` string now contains a `{link}` placeholder where the privacy link must appear (word order differs in Kazakh). Update the contact template so the link is inserted at `{link}` (escape the text parts and the link text).
- Tools available offline: Python 3.13 with `playwright` (Chromium only; Firefox and WebKit are NOT installed), `requests` may not be installed — use `urllib.request` or Playwright's `request` context. PHP 8.3 CLI with pdo_sqlite. No network installs are possible.

Requirements for the test runner:
1. Copy `public/` to a temporary directory, write a test `app/config.php` there (env=dev, SQLite file inside the temp dir, random app_secret and setup_token, private_phone '+7 700 000 0000' as a fake test value), start `php -S 127.0.0.1:<free port>` on the copy, and create one owner and one reviewer through `setup.php` (real HTTP requests with the CSRF token). Never touch the real public/app/config.php.
2. Tests (at least these, each mapped to an ID):
   - T-01 AC-01 Home in kk/ru/en: name, photo with non-empty alt, lead text, links to all 6 sections.
   - T-02 AC-02 On /en/courses click the Kazakh switcher link → URL /kk/courses, `<html lang="kk">`, the h1 equals kk.json `pages.courses.h1`. Repeat ru→en.
   - T-03 AC-03 Root redirect: Accept-Language ru → /ru/; cookie lang=en → /en/; nothing → /kk/.
   - T-04 AC-04 Education shows the KBTU title, school title, 2013 — 2024 and 137 in all three languages (values read from the JSON files).
   - T-05 AC-05 Courses shows all 17 course names from the JSON in each language.
   - T-06 AC-06/NFR-01 Every public page in every language at 375×812 and 1280×800 has no horizontal scrolling; at 375 the Menu button toggles `aria-expanded` and nav visibility.
   - T-07 AC-07 Empty and invalid submissions (with JavaScript: inline messages in the page language; without JavaScript: direct POST with a valid CSRF token → HTTP 422) store nothing.
   - T-08 AC-08 A valid submission shows the success message and adds exactly one row.
   - T-09 AC-09 Honeypot filled → no row; fourth valid message within 10 minutes → `form.rate_limited` and no row.
   - T-10 AC-10 Wrong password → generic error; after 5 failures the correct password is also rejected with `login.error_locked`.
   - T-11 AC-11 Owner login → phone and inbox visible; deleting a message removes it.
   - T-12 AC-12 Anonymous GET /en/private → 303 to /en/login and the response body does not contain the phone.
   - T-13 AC-13 Reviewer → phone visible, inbox not shown, POST /en/private/delete → 403.
   - T-14 AC-14 Privacy page linked from the footer and from the form; all section headings present in each language.
   - T-15 AC-15 /en/unknown-page → 404 with the English 404 text; /xx/ → 404.
   - T-16 NFR-02 Every nav link on every page returns 200 and the current item has aria-current="page".
   - T-17 Links/assets: every internal href/src on every page returns 200; no request goes to another origin while loading pages.
   - T-18 NFR-03 Accessibility on every page: correct html lang, exactly one h1, every img has alt, every input/textarea has a label, skip link target exists, header/nav/main/footer landmarks, text contrast ≥ 4.5:1 for body text and links in light AND dark theme (compute from computed styles), Tab focuses the skip link first.
   - T-19 NFR-05 Security headers present (CSP, nosniff, Referrer-Policy, Permissions-Policy, frame-ancestors); /app/content/en.json and /app/config.php are not served; session cookie is HttpOnly and SameSite=Lax.
   - T-20 NFR-05 POST to contact and login without a CSRF token → rejected, nothing stored.
   - T-21 NFR-06 Home page total transfer size < 300 KB; CSS + JS < 30 KB.
   - T-22 NFR-07 JSON key parity across kk/ru/en and `php -l` clean on every PHP file.
   - T-23 NFR-08 With a broken database DSN (second server instance): public pages still return 200 and a contact POST shows `form.error_generic` with no SQL text in the HTML.
   - T-24 NFR-09 `Content-Type` has charset=utf-8, `<meta charset="utf-8">`, and the Kazakh page text contains ә ғ қ ң ө ұ ү і.
3. Save full-page screenshots of every page in kk at 1280 px and en at 375 px into `docs/images/screens/` (PNG).
4. Write results to `docs/testing/results.json` and a Markdown table `docs/testing/results.md` (ID, verifies, description, result PASS/FAIL, evidence/details). Exit code 1 if any test fails.
5. Run it. Do NOT weaken a requirement to make a test pass. If a test fails because of a real bug in the site, do NOT fix the site yet — report the failing tests and the reason so the student can see the defect first.

Reply with: the test list, the pass/fail summary, and for each failure the observed behaviour and the likely cause. Do not paste the full test file.
