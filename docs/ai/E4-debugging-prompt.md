DEBUGGING task. During manual exploratory testing (curl + browser at 375 px) the student found these defects that the automated suite does not cover. For EACH one: (1) reproduce it and quote the evidence, (2) explain the root cause with file and line, (3) fix it with the smallest change the student can explain, (4) add a regression test to tests/run_tests.py (new IDs from T-29), (5) at the end run the FULL suite and report the summary.

DEF-01 (AC-08, honesty of the UI) — Opening /en/contact?sent=1 directly shows "Thank you! Your message has been sent." although nothing was sent. Anyone can share such a link, and reloading the page after a real submission shows it again. Expected: the success box appears only once, right after a real successful POST (or after the honeypot fake success — keep that behaviour identical so bots cannot tell the difference). Hint: a one-time flash value in the session instead of trusting the query string.

DEF-02 (FR-12, NFR-07) — GET /favicon.ico returns a full 404 HTML page. Some browsers request /favicon.ico even when `<link rel="icon" href="/assets/img/favicon.svg">` exists, so every visit adds a 404 to the hosting logs. Expected: /favicon.ico returns 200 with a small icon made from the existing AZ monogram (ImageMagick `convert` is installed), and a /robots.txt that allows indexing of public pages but disallows /setup.php and the private/login URLs.

DEF-03 (NFR-02) — /EN/ and /Ru/courses return 404. People type language codes in capitals. Expected: a 301 redirect to the lowercase URL (keep the query string). Unknown languages still give 404.

DEF-04 (FR-11, safety) — In the owner inbox the Delete button removes a message immediately and permanently, with no confirmation. Expected: a confirmation question before deleting, in the page language, implemented in assets/js/main.js (CSP forbids inline scripts) with the text from a new key `pages.private.inbox_confirm`:
- en: "Delete this message? This cannot be undone."
- ru: "Удалить это сообщение? Это действие нельзя отменить."
- kk: "Бұл хабарламаны өшіресіз бе? Оны қайтару мүмкін емес."
Without JavaScript the form must still work (server side unchanged).

DEF-05 (NFR-01, usability) — At 375×812 the header takes about 218 px (more than a quarter of the screen) because the role line, the language switcher and the Menu button are on three separate rows. Expected: on narrow screens the Menu button sits on the same row as the language switcher and the theme button, so the header is clearly shorter (target ≤ 160 px), with no horizontal scrolling at 320 px and touch targets of at least 44×44 px for the Menu and theme buttons.

Constraints: follow AGENTS.md (no inline JS/CSS, all text in the JSON files with identical keys, no new dependencies). Do not run git. Reply with a table: defect, evidence before, root cause (file:line), fix, regression test ID, evidence after — then the full-suite summary.
