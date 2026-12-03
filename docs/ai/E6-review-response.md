## Code review of /home/claude/anuar-site: 8 findings (3 Medium, 5 Low, none High)

I changed no project files. To confirm R-02, R-05, R-06 and the routing edge cases, I ran a copy of `public/` under `/tmp` with `php -S`, then deleted the copy. Everything else comes from reading the code against AGENTS.md and docs/01, 03 and 05, plus docs/testing/results.md.

### Findings

**1. R-01 · Medium · Privacy (NFR-04, FR-09)**
- **Files:** `public/index.php:195-198`, `public/app/lib/contact.php:98-103`, `public/app/lib/auth.php:23, 60-65`, `public/app/lib/db.php:59`, `public/app/content/en.json:280-289` (kk and ru say the same).
- **Problem:** Deletion only happens when someone uses the site.
  - Old messages are deleted only when the owner opens the inbox.
  - Failed-login rows are deleted only on the next login attempt.
  - The privacy statement promises messages are deleted "automatically after 180 days at the latest" and login records are "kept for 24 hours".
- **Failure scenario:** The course ends and Anuar stops logging in. Visitors' names, emails and messages then stay on free hosting with no end date. A `login_attempts` row where someone typed their password into the username field also stays for good if nobody tries to log in again.
- **Also:** `ip_hash` is only needed for the 10-minute rate-limit window. It is kept for the message's whole life and links messages from the same person, which contradicts "used only to stop spam".
- **Fix:** Add one purge function. Call it from every request that already uses the database (contact POST, login POST, inbox):
  ```php
  function purge_expired_data(): void {
      db()->prepare('DELETE FROM messages WHERE created_at < ?')->execute([db_time_ago(MESSAGE_KEEP_SECONDS)]);
      db()->prepare("UPDATE messages SET ip_hash = '' WHERE ip_hash <> '' AND created_at < ?")->execute([db_time_ago(CONTACT_WINDOW_SECONDS)]);
      db()->prepare('DELETE FROM login_attempts WHERE created_at < ?')->execute([db_time_ago(LOGIN_ATTEMPTS_KEEP_SECONDS)]);
  }
  ```
  Without cron there is still no hard upper limit, so also change the statement wording to stop promising "at the latest".

**2. R-02 · Medium · Security (AC-10, NFR-05; also AC-09)**
- **Files:** `public/app/lib/auth.php:23-33`; `public/index.php:133-138` with `public/app/lib/contact.php:72-84`.
- **Problem:** The code checks first and records later. `attempt_login()` counts failures (line 24), runs bcrypt, and only then records the failure (line 31), so parallel requests all read the same count. PHP's session lock makes requests in one session wait for each other, but an attacker can simply open N sessions with one GET `/login` each.
- **Verified locally:** 8 workers, 8 sessions, parallel POSTs for the owner username → 7 passwords checked and 7 failure rows. The limit is 5, and the excess grows with how many requests the host runs at once. The contact limit (3 per 10 minutes) has the same race.
- **Separate point:** The lock is per IP + username by design, so guessing spread across many IPs is not limited at all. The real defence is the 12-character minimum in setup.php, and the threat model should say so.
- **Fix:** Record the attempt first, then count:
  ```php
  login_purge_old_attempts();
  login_record_failure($ipHash, $username);              // this attempt counts immediately
  if (login_failures($ipHash, $username) > LOGIN_MAX_FAILURES) { return 'locked'; }
  $user = find_user($username);
  $hash = $user['password_hash'] ?? DUMMY_PASSWORD_HASH;
  if (!password_verify($password, $hash) || $user === null) { return 'invalid'; }  // row already stored
  login_clear_failures($ipHash, $username);
  ```
  Each request's count includes its own row and every earlier one, so at most 5 requests reach `password_verify`. Side effect: tries made while locked extend the lock, which is acceptable.

**3. R-03 · Medium · Accessibility (NFR-03, AC-07, AC-08)**
- **Files:** `templates/pages/contact.php:41-56`, `templates/pages/login.php:14-20`, `templates/layout.php:21`, `assets/js/main.js:83, 128-145`, `lib/contact.php:42`.
- **Problem:** Every server-side result arrives as a full page load:
  - the success note after the redirect (`role="status"`)
  - the server error summary (`role="alert"`)
  - the rate-limit, expired-form and database notices
  - the login error

  Screen readers don't reliably announce a live region that is already in the page when it loads. Focus stays at the top and the `<title>` doesn't change.
- **Failure scenario:** A screen-reader user sends the contact form and hears only "Contact — Anuar Zholdybayev" again. They can't tell whether it was sent, may send it again, and then get a 429.
- **Server errors also happen with JavaScript on:** `main.js` accepts emails that PHP rejects. I checked `ivan@mail..ru`, `user@exa_mple.com` and `имя@почта.рф` in both. In that case the summary is shown but not focused, because `main.js` only moves focus for its own client-side errors.
- **Fix (main.js):**
  ```js
  var serverNote = document.querySelector('#error-summary:not([hidden]), main .notice');
  if (serverNote) { serverNote.setAttribute('tabindex', '-1'); serverNote.focus(); }
  ```
  Optionally also put the error or success text at the start of `<title>`, which works without JavaScript too.

**4. R-04 · Low · Security / Configuration**
- **Files:** `app/config.example.php:12, 29`, `app/bootstrap.php:36-38, 95, 131-133`, `app/lib/db.php:26-28`, `app/lib/http.php:62`, `templates/layout.php:27-31`, `AGENTS.md:20`.
- **Problem:** AGENTS.md says to copy the example to `config.php`, and the example defaults to `'env' => 'dev'` and `'base_url' => 'http://127.0.0.1:8000'`. Nothing checks these values in production. If one is left unchanged:
  - `display_errors=1` prints PHP warnings with server paths to visitors (for example, "Undefined array key" when a JSON item is missing a field).
  - Every request that uses the database runs CREATE TABLE.
  - All canonical and hreflang links point to 127.0.0.1, which breaks NFR-09 for search engines.
- **Related:** The Secure flag on both cookies and the HSTS header depend on `is_https()`, which reads a request header, even though production is always HTTPS.
- **Fix:**
  - Make the example default `'prod'`.
  - Treat the site as dev only when `PHP_SAPI === 'cli-server' && config('env') === 'dev'`.
  - In production, set `'secure' => true`.
  - Log a warning when env is `prod` and `base_url` doesn't start with `https://`.

**5. R-05 · Low · Correctness (FR-11)**
- **Files:** `public/index.php:199, 202-215`, `app/lib/contact.php:92-96`.
- **Problem:** `private_delete()` always redirects to `?deleted=1`, and the page shows its notice based on that query string.
- **Verified:** Deleting id=999999 → 303 to `/en/private?deleted=1` → "The message has been deleted."
- **Failure scenario:** The owner deletes the same message in two tabs, or it was already purged, and still sees a success message. Any link with `?deleted=1` shows it too. This is the same bug already fixed for the contact form (DEF-01, T-29).
- **Fix:** Make `message_delete()` return `$stmt->rowCount() > 0`. Then call `flash_set($ok ? 'message_deleted' : 'message_not_found')` and read it with `flash_take()` in `private_page()`, the same helper the contact form uses.

**6. R-06 · Low · Reliability (FR-12, NFR-08)**
- **Files:** `app/bootstrap.php:13-19` (the `require` lines), `:32` (`set_exception_handler`) and `:143-160`; `public/.htaccess:11`.
- **Problem:** Fatal errors such as running out of memory or hitting the CPU time limit are not exceptions, so `handle_exception()` never runs. The library files are also loaded before the handler is installed. A syntax error in one of them (for example after an edit in InfinityFree's File Manager) is therefore not caught either.
- **Verified:** With `display_errors=0`, a fatal error gives HTTP 500 with an empty body. The visitor sees a blank page instead of the translated 500 page with a link home that FR-12 requires.
- **Fix:** Move `set_exception_handler()` above the `require` lines; its plain-text fallback already covers missing libraries. Then add:
  ```php
  register_shutdown_function(function (): void {
      $e = error_get_last();
      if ($e !== null && in_array($e['type'], [E_ERROR, E_PARSE, E_CORE_ERROR, E_COMPILE_ERROR], true)) {
          handle_exception(new ErrorException($e['message'], 0, $e['type'], $e['file'], $e['line']));
      }
  });
  ```

**7. R-07 · Low · Maintainability**
- **Files:** `templates/layout.php:13-14, 92-94`.
- **Problem:** The footer "Source code" URL is taken from `pages.projects.items[0].url`.
- **Failure scenario:** If the projects are reordered, for example with «Ертегілер әлемі» first, "Source code" silently opens the children's website. If that project has no URL, the footer link disappears. No test catches this, because T-17 only checks that links resolve.
- **Fix:** Add an explicit `site.source_url` key (the same in kk, ru and en) or a `config('source_url')` value, and have the layout read that.

**8. R-08 · Low · Testing / Documentation (NFR-05, D-07)**
- **Files:** `public/.htaccess:25-26`, `public/app/.htaccess:4-6`, `docs/testing/results.md` (T-19).
- **Problem:** The comment says `/app/...` "is answered by index.php with a 404", and T-19 records "app/ files → 404". That result comes from `php -S`; the test notes say "Apache not run".
- **What Apache will actually do:** It checks `Require all denied` in app/.htaccess before it runs the RewriteRules. So `/app/config.php` gets a 403, and ErrorDocument 403 shows the "Access denied" page.
- **Impact:** This is still safe (no file contents leak), and D-07 accepts 403. But the comment and the test evidence describe something production won't show, so the explanation at the defense would be wrong.
- **Fix:** Rule 3 is still useful as a backup if `app/.htaccess` was never uploaded (FileZilla hides dotfiles). Change the comment to say it is a backup and that Apache normally answers 403 first. Record the real D-07 result from InfinityFree.

### Overall assessment
The code is small, consistent and the student can explain it.
- **Security basics are in place:** every query is prepared and all output goes through `e()`. Every POST has CSRF, including logout. Sessions use strict mode, a new ID at login, HttpOnly/SameSite and a 30-minute idle timeout. Passwords use bcrypt, with a dummy hash so wrong usernames take as long as wrong passwords.
- **`app/` is protected twice**, by app/.htaccess and by rewrite rule 3.
- **Requirements:** every FR and AC I traced is really implemented, not just cosmetic.
- **Routing:** the edge cases I tried all gave sensible status codes: trailing and double slashes, capital letters (301, query kept), query strings, POST to GET-only routes, `/app/` and `/en/index.php`.
- **Reviewer role:** it sees only the phone number, its own username and its role, which matches FR-11 and AC-13.

The real gaps are where the docs promise more than the code does: data deletion (R-01), the login lock under parallel requests (R-02), and feedback for screen-reader users after a page reload (R-03).

**Can X-Forwarded-Proto be spoofed in a way that matters?** No:
- A client can only fake it on its own request. That skips the HTTP→HTTPS redirect, and Secure cookies or HSTS sent over plain HTTP are ignored by browsers.
- A third party can't make a victim's browser send that header.

The only hardening needed is the unconditional Secure flag in R-04.

**The opposite assumption matters more:** both rate limits assume `REMOTE_ADDR` is the visitor's own address behind InfinityFree's TLS proxy. I couldn't confirm this. A [forum thread](https://forum.infinityfree.com/t/record-ip-address-of-visitors-to-my-site/41744) hints it is the visitor's ISP address but doesn't settle it. Add a launch check: compare the address the site logs with a "what is my IP" page from two different networks.
- If it turns out to be the proxy's address, every visitor shares one hash. Anyone could then lock out the owner or the reviewer and block the contact form.
- Do not switch to X-Forwarded-For to fix that: anyone can fake it and get around both limits.
