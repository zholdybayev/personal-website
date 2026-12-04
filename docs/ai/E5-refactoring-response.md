## What happened to this exchange

The prompt in `E5-refactoring-prompt.md` was sent to the same coding sub-agent that wrote the first version. Its complete reply was:

> Starting the review-fix task. First, the reviewer's report.

Then it stopped with the platform error *"Agent terminated early due to an API error: You've hit your weekly limit"*. `git status` confirmed that it had changed no files.

The same instructions were then carried out by the main Claude session (Claude Opus 5.5). Every change was tested before the commit. The result is below, in the table format the prompt asked for (commit `cb23abd`).

| Finding | Decision | Files changed | Test | Result |
|---|---|---|---|---|
| R-01 Retention promised more than the code did | Accepted | `app/lib/db.php`: new `purge_expired_data()`, the only clean-up function. `contact.php` and `auth.php`: old purge functions removed. `index.php`: called on contact POST, login POST and the inbox. `content/*.json`: 2 privacy paragraphs reworded in kk/ru/en | T-35 | PASS: an anonymous login POST deleted the 200-day-old message, cleared the IP hash of a 20-minute-old message and deleted a 25-hour-old login record |
| R-02 Login lock race | Accepted | `app/lib/auth.php`: `attempt_login()` records the attempt first, then counts (`> 5` means locked) | T-34, T-10 | PASS: 10 parallel wrong logins → 5 checked (422), 5 locked (429); before the fix, 9 were checked |
| R-03 Server messages not announced | Accepted (focus part) | `assets/js/main.js`: on load, focus moves to `#error-summary` or `main .notice` | T-36 | PASS: focus is on the message after a Kazakh login error and after an English contact success |
| R-04 `env=dev` and an http base_url could reach production | Corrected | `app/bootstrap.php`: `is_dev_mode()` is true only under `php -S` with `env=dev`. `app/lib/http.php`: `cookie_secure()` always returns true on the host. `app/lib/db.php`: tables are created automatically only in dev mode. `config.example.php`: `prod` and `https://YOUR-SUBDOMAIN`. `setup.php`: stops on a non-https `base_url` | T-40 | PASS: with `env=dev` outside `php -S`, dev mode is off and cookies are Secure; example defaults and the setup check are present |
| R-05 False "deleted" notice | Accepted | `app/lib/contact.php`: `message_delete()` returns a bool. `index.php`: one-time session note. `private.php`: new `inbox_not_found` notice; new key in kk/ru/en | T-37, T-11 | PASS: deleting id 999999 shows "already deleted"; a `?deleted=1` link shows nothing |
| R-05 (extension) `?out=1` on logout | Not changed, with a reason | — | T-26 | Logout destroys the session and deletes its cookie. A one-time session note would have to start a new session right after logout, which defeats deleting the cookie. "You have logged out" reveals nothing, so the URL flag stays |
| R-06 Fatal errors gave a blank page | Accepted | `app/bootstrap.php`: exception handler installed before the libraries; shutdown function for fatal errors | T-38 | PASS: running out of memory inside a template gives HTTP 500 with the Kazakh 500 page and a single `<html>` |
| R-07 Footer source link taken from the first project | Accepted | `templates/layout.php` reads the new key `site.source_url` (kk/ru/en) | T-39 | PASS |
| R-08 Wrong comment about app/ on Apache | Accepted | `public/.htaccess` comment; T-19 evidence text | T-19 | PASS; the real Apache answer is checked after deployment (D-07) |
| R-02 (contact part) insert-then-count for messages | Rejected | — | — | Measured excess: 10 parallel valid messages, 3 runs → 4, 3, 3 rows (limit 3) |
| R-03 (optional) `<title>` prefix | Rejected | — | — | Focus already moves to the message (T-36) |

**Full suite: 40 of 40 tests passed** (`python3 tests/run_tests.py`, exit code 0). `php -l` is clean on every PHP file.
