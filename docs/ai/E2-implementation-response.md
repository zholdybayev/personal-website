## What was built
The first working version is done, and every test I ran on the local PHP server passed. Apache `.htaccess` is the one part I could not run, because Apache is not installed here. There is still no `tests/run_tests.py`.

## Files created (all under /home/claude/anuar-site/public)
- `.htaccess`, `app/.htaccess`
- `index.php` (front controller and page handlers), `setup.php`
- `app/config.example.php`, `app/bootstrap.php`
- `app/lib/i18n.php`, `http.php`, `view.php`, `db.php`, `csrf.php`, `auth.php`, `contact.php`
- `app/templates/layout.php` and `app/templates/pages/{home,education,courses,projects,life,plans,contact,privacy,login,private,404,403,500}.php`
- `assets/css/style.css`, `assets/js/theme.js`, `assets/js/main.js`, `assets/img/favicon.svg`

`/home/claude/anuar-site/.gitignore` already existed and already ignores `public/app/config.php`, `public/app/data/` and `*.sqlite`, so I left it alone. I did not create or edit kk.json, ru.json or en.json, and I ran no git commands.

## What I verified and how
- **PHP lint:** `find public -name '*.php' -exec php -l {} \;` shows no errors.
- **Routes (curl, PHP built-in server):**
  - All 7 public pages plus privacy, contact and login return 200 in kk, ru and en, including the `/en/courses/` trailing-slash form.
  - `/` returns 302 and picks the language from the cookie, then Accept-Language (q-values respected), then `kk`.
  - `/en/private` sends a logged-out visitor to login with 303.
  - Unknown pages, `/xx/` and GET on `/logout` or `/private/delete` return 404.
  - `/app/...`, including `../` and `%2e%2e` tricks, returns 404.
  - Assets are served directly.
  - With a language file removed (tested on a throwaway copy), that language returns a 404 page in English.
- **Response headers:**
  - The CSP, nosniff, Referrer-Policy and Permissions-Policy headers are on every response, and `X-Powered-By` is removed.
  - HSTS and `Secure` cookies appear only over HTTPS (tested with `X-Forwarded-Proto: https`).
  - `Cache-Control: no-store` is on contact, login and private.
  - The `lang` cookie is set on successful pages. Public pages don't start a session, and a forged session ID is replaced.
- **Contact form:**
  - Invalid input returns 422 with an error summary in form order, inline errors linked by `aria-describedby`, and the old values escaped.
  - A bad CSRF token returns 403 with `form.error_csrf`.
  - The honeypot fakes success and stores nothing.
  - Three messages are stored, and the 4th is rate-limited (429).
  - Success redirects 303 to `?sent=1` with the success box.
  - IPs are stored only as 64-character HMACs.
- **Setup and login** (with a temporary local `config.php`):
  - setup.php returns 403 with no token or a wrong one, and 422 on validation errors. It creates bcrypt accounts, then locks itself (403).
  - Owner: a wrong password gives the generic error; a correct login regenerates the session ID and redirects 303 to private. Private shows the phone and the inbox (HTML in messages escaped). Delete returns 403 with a bad CSRF token and 303 with a good one. Logout deletes the cookie and shows `login.logged_out`.
  - Reviewer: sees the phone and `inbox_owner_only`; delete returns a 403 page in Russian.
  - After 5 failures, the right password is refused (429 `error_locked`), only for that IP + username.
- **Database down** (unreachable MySQL, env=prod):
  - Public pages still return 200.
  - The contact form returns 503 with `form.error_generic` and keeps the values; login returns the 500 page.
  - No SQL appears in output, and the exception is logged.
- **Other checks:**
  - CLI script: `t()` placeholders, arrays and missing-key logging all work, and the 30-minute idle timeout logs the user out.
- **Headless Chrome:**
  - No horizontal scroll at 320, 375 or 1280 px in light or dark mode.
  - The Menu button toggles `aria-expanded`, and Escape closes it. Without JavaScript the nav stays visible and both buttons are hidden.
  - Client-side validation shows the messages in the page language (checked in Kazakh) and focuses the summary.
  - The theme choice persists after reload.
  - Screenshots look right: photo beside the text on desktop, above it on mobile.
- **Contrast:** all text is at least 6.3:1 in both themes, and field borders at least 4.6:1.
- **Size:** the home page is about 38 KB in total; CSS and JS together are 16 KB.
- **Cleanup:** the temporary `config.php`, the SQLite files, `public/app/data/` and all temp files with test tokens or cookies are deleted.

## Limitations and deviations
1. **`.htaccess` is untested.** It covers the HTTPS redirect, front-controller rewrite, dotfile 403, `/app` → index.php (404) and the ErrorDocument fallbacks. It needs checking on InfinityFree.
2. **`{link}` in `form.consent`:** all three JSON files changed during my work so the consent text contains a `{link}` placeholder. The template escapes the text and puts the privacy link there, or appends it if a translation has no placeholder.
3. **Hardening beyond the spec:**
   - The config.php fallback works only under `php -S`. On Apache a missing config.php shows the 500 page instead of running in dev mode with known secrets.
   - setup.php refuses to run without a real config.php and a `setup_token` of at least 32 characters.
   - IP hashing throws an error if `app_secret` is shorter than 32 characters.
   - `config.example.php` leaves both secrets empty, and its phone number is an obvious placeholder.
4. **Status codes I chose:** a wrong login returns 422 and a lock 429; contact rate limit 429 and database failure 503; a wrong method on a route 404 (no 405 page exists).
5. **Error log:** on the host it goes to `app/data/error.log`; under `php -S` it goes to the terminal.
6. **Times:** stored in PHP's Asia/Almaty time.
7. **Usernames:** case-insensitive in MySQL but case-sensitive in SQLite.
8. **Not tested:** behaviour behind InfinityFree's real proxy (whether `REMOTE_ADDR` is the visitor's IP).
9. **Last-resort text:** the hard-coded English fallback strings are in `.htaccess` (ErrorDocument 500) and `handle_exception`, used only if even the 500 template fails.
10. **Old messages:** messages older than 180 days are deleted only when the owner opens the inbox, because the host has no cron.
