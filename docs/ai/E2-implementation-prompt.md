You are the implementation agent for a student's personal website. Build the FIRST WORKING VERSION of the code in /home/claude/anuar-site. Read these files first — they are the source of truth:

1. /home/claude/anuar-site/AGENTS.md — conventions, commands, "do not" rules
2. /home/claude/anuar-site/docs/01-requirements.md — FR-01..FR-13, NFR-01..NFR-09, US-01..US-09, AC-01..AC-15
3. /home/claude/anuar-site/docs/03-design.md — sitemap, file layout, request flow, language switching, storage, DB schema, threat model, design decisions
4. /home/claude/anuar-site/public/app/content/en.json — ALL user-facing text and the key structure. kk.json and ru.json will have exactly the same keys; they are being written in parallel, so do NOT create them. If a language file is missing, that language must return a 404 page rendered in English.

Already present: public/assets/img/anuar-640.jpg|.webp and anuar-320.jpg|.webp (portrait photo, 640x793 and 320x396).

## Context
- Target host: InfinityFree free plan — PHP 8.3, MySQL with MyISAM (no foreign keys), Apache .htaccess with mod_rewrite, PHP mail() disabled, no SSH/cron/Composer, HTTPS terminated by a proxy (check both `$_SERVER['HTTPS']` and `HTTP_X_FORWARDED_PROTO`).
- Local development: `php -S 127.0.0.1:8000 -t public public/index.php` with SQLite (pdo_sqlite is available). Production uses MySQL through PDO. The DSN comes from config.
- The student must be able to explain every line at the defense: plain PHP, small functions, short comments, no framework, no packages.

## Build exactly these files
- public/.htaccess — force HTTPS (use `%{HTTPS}` and `%{HTTP:X-Forwarded-Proto}`), rewrite non-files to index.php, deny dotfiles, `AddDefaultCharset UTF-8`, `Options -Indexes`, custom ErrorDocument fallbacks.
- public/app/.htaccess — deny all (Apache 2.2 and 2.4 syntax inside IfModule blocks).
- public/index.php — front controller. Under `php -S`: serve real files under /assets directly (return false), but NEVER serve anything under /app (404). Routes exactly as in the sitemap in docs/03-design.md, including POST /{lang}/contact, POST /{lang}/login, POST /{lang}/logout, GET /{lang}/private, POST /{lang}/private/delete. `/` redirects (302) using cookie `lang` → Accept-Language → `kk`. Trailing slash variants must work (`/en/courses/`).
- public/setup.php — one-time installer: requires `?token=` equal to config `setup_token` (hash_equals); creates tables for the configured driver (MySQL MyISAM or SQLite); shows a form to create the owner account and the reviewer account (username + password, min 12 chars, password_hash); refuses to run (403) once any user exists. Use CSRF. Text on this admin-only page may be English only.
- public/app/config.example.php — returns an array: env ('dev'|'prod'), db_dsn, db_user, db_pass, app_secret (for HMAC of IP addresses), setup_token, private_phone, base_url. Add a .gitignore at the repo root that ignores public/app/config.php, *.sqlite, and public/app/data/.
- public/app/bootstrap.php, public/app/lib/{i18n,http,view,db,csrf,auth,contact}.php — responsibilities exactly as listed in docs/03-design.md section 2.
- public/app/templates/layout.php and public/app/templates/pages/{home,education,courses,projects,life,plans,contact,privacy,login,private,404,403,500}.php
- public/assets/css/style.css, public/assets/js/theme.js, public/assets/js/main.js, public/assets/img/favicon.svg (simple "AZ" monogram).

## Functional details
- Layout: skip link → header (site name linking home, role line, nav with the 7 items from `nav.*`, language switcher linking to the SAME page in kk/ru/en with hreflang + `aria-current` on the current one, theme button) → `<main id="main">` → footer (rights text, Privacy link, Log in / Private area + Log out form, Source code link to the GitHub repo URL from projects item 0). Mark the current nav item with `aria-current="page"`. Head: charset, viewport, title and meta description from `pages.{page}.title/description`, `<link rel="alternate" hreflang>` for kk/ru/en + x-default, canonical, favicon, stylesheet, `theme.js` (no defer, sets data-theme before paint), `main.js` (defer).
- On every successful page render, set cookie `lang` (1 year, path /, SameSite=Lax, Secure when HTTPS).
- Home: photo with `<picture>` (WebP + JPEG, width/height attributes, srcset 320/640) and alt from `pages.home.photo_alt`, h1, lead, text, then a list of section links using `pages.home.sections.*` with `nav.*` as link text.
- Education/Courses/Projects/Life/Plans/Privacy: render the arrays from JSON with semantic HTML (sections, h2/h3, lists, `<time>` not required). Projects: show the link only when `url` is not empty.
- Contact: links list; form with name (2–80 chars), email (valid, ≤ 120), message (10–2000), consent checkbox (link to privacy page), hidden honeypot field named `website` (visually hidden, `tabindex="-1"`, `autocomplete="off"`, `aria-hidden="true"`), CSRF token. Use `novalidate` and do client-side validation in main.js with messages taken from `data-*` attributes rendered from `form.*` (so messages are in the page language). Server-side validation mirrors it; on errors re-render with HTTP 422, an error summary (`form.errors_heading`) linked to fields, inline messages with `aria-describedby`, and the old values. If the honeypot is filled, pretend success but store nothing. Rate limit: max 3 stored messages per ip_hash per 10 minutes → `form.rate_limited`. On success redirect (303) to `/{lang}/contact?sent=1` and show `pages.contact.success` in a `role="status"` box. If the database fails, show `form.error_generic` and log the exception — never show SQL errors.
- ip_hash = hash_hmac('sha256', REMOTE_ADDR, app_secret). Never store raw IPs.
- Auth: login by username + password_verify; generic error `login.error_invalid`; lock after 5 failures in 15 minutes for the same ip_hash+username (`login.error_locked`, check BEFORE verifying the password); delete login_attempts older than 24 h on each attempt; on success session_regenerate_id(true), store user id + role + last activity, redirect 303 to /{lang}/private. Session cookie: name AZSESS, HttpOnly, Secure when HTTPS, SameSite=Lax; idle timeout 30 minutes. Start the session only on pages that need it (contact, login, private, logout, and when a session cookie already exists — so the footer can show "Private area").
- Private: require login (else 303 to /{lang}/login). Show `private.signed_in` with {user} and {role}, phone from config `private_phone` under `private.contact_heading`. Owner only: inbox (newest first, all fields escaped) with a delete button (POST + CSRF) per message; purge messages older than 180 days when the inbox is shown. Reviewer: show `private.inbox_owner_only` instead; a POST to /private/delete by a reviewer returns 403 page.
- Logout: POST + CSRF, destroy session, delete cookie, redirect to /{lang}/login?out=1 showing `login.logged_out`.
- Errors: 404/403/500 pages with correct HTTP status, in the current language (English when the language is unknown), link home. set_exception_handler → log + 500 page. display_errors off when env=prod.
- Security headers from PHP on every response: Content-Security-Policy `default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'`, X-Content-Type-Options nosniff, Referrer-Policy strict-origin-when-cross-origin, Permissions-Policy camera=(), microphone=(), geolocation=(), and HSTS (max-age=31536000) only over HTTPS. `Cache-Control: no-store` on login/private/contact responses.
- `t('a.b.c', ['name' => 'x'])` returns strings with {name} replaced; arrays are returned as arrays. A missing key must be logged and return the key itself (no fatal error).
- Local dev: if config.php is missing, fall back to config.example.php values with env=dev and SQLite at public/app/data/dev.sqlite, and auto-create the tables (dev only).

## Visual design
Minimal, text-first, like karpathy.ai and mihaileric.com: system font stack (must render Kazakh letters ә ғ қ ң ө ұ ү һ і), max content width ~720px, one accent colour, light and dark themes with CSS custom properties (`[data-theme=dark]` and `prefers-color-scheme`), visible focus outlines, contrast ≥ 4.5:1, home page with the photo beside the intro on desktop and above it on mobile. Below 760px the nav collapses behind a "Menu" button (`aria-expanded`, `aria-controls`); without JavaScript the nav stays visible. A short fade-in on `main` that is disabled under `prefers-reduced-motion: reduce`. No horizontal scrolling at 320px.

## When you are done
1. Run `find public -name '*.php' -exec php -l {} \;` and fix every error.
2. Start the local server, request every route in English with curl, test one contact POST and one login flow (create a test owner with setup.php using a local config.php you create — delete that config.php and the SQLite file afterwards so no local secrets remain).
3. Do NOT run git commands.
4. Reply with: the list of files you created, what you verified and how, and any known limitations or deviations from the requirements. Do not paste the full file contents in the reply.
