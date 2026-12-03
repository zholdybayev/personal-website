# 03 · Software design

## 1. Sitemap

```
/                     → redirect to /kk/, /ru/ or /en/ (cookie → browser language → kk)
/{lang}/              Home
/{lang}/education     Education
/{lang}/courses       Courses
/{lang}/projects      Projects
/{lang}/life          Hobbies and achievements
/{lang}/plans         Future plans
/{lang}/contact       Contact links + contact form (GET shows, POST submits)
/{lang}/privacy       Privacy statement
/{lang}/login         Login form (GET shows, POST submits)
/{lang}/logout        POST only, ends the session
/{lang}/private       Private area (login required)
/{lang}/private/delete  POST only, owner deletes one message
/setup.php            One-time installer (needs the setup token, locks itself once accounts exist)
{lang} = kk | ru | en
```

Mermaid source: `docs/diagrams/sitemap.mmd`.

## 2. Architecture

A small server-rendered PHP application with no framework and no Composer packages.

```
public/                      ← upload the CONTENTS of this folder to InfinityFree htdocs/
  .htaccess                  HTTPS redirect, front-controller rewrite, security headers, deny dotfiles
  index.php                  front controller (also the router for `php -S`)
  setup.php                  one-time installer
  assets/css/style.css       all styles (light + dark), no inline CSS
  assets/js/theme.js         sets theme before first paint (loaded in <head>)
  assets/js/main.js          menu toggle, theme button, client-side form validation
  assets/img/                photo (JPEG + WebP), favicon.svg
  app/                       NOT web-accessible (.htaccess "deny all")
    .htaccess
    config.example.php       copy to config.php and fill in (config.php is in .gitignore)
    bootstrap.php            loads config, error handling, session settings, security headers
    lib/i18n.php             load language JSON, t('key.path'), supported languages
    lib/http.php             request path parsing, redirects, status pages, cookies
    lib/view.php             render(template, data) inside layout, e() escaping helper
    lib/db.php               PDO connection (MySQL in production, SQLite locally), schema
    lib/csrf.php             per-session CSRF token, verification
    lib/auth.php             login, logout, current user, require_login, require_role, rate limit
    lib/contact.php          validate, rate-limit, save, list, delete, purge old messages
    content/kk.json ru.json en.json   ALL user-facing text (identical key structure)
    templates/layout.php     <html lang>, head metadata, header, nav, language switcher, footer
    templates/pages/*.php    one template per page + 404/403/500
tests/run_tests.py           automated tests (Playwright + HTTP), maps to acceptance criteria
docs/                        requirements, privacy, design, diagrams, AI evidence, test results
```

Mermaid source of the component diagram: `docs/diagrams/components.mmd`. Login sequence: `docs/diagrams/sequence-login.mmd`.

### Request flow

1. Apache rewrites every request that is not a real file to `index.php` (`php -S` uses `index.php` as router).
2. `bootstrap.php` loads `config.php`, sets error handling (log, never display), and sends security headers.
3. `index.php` splits the path into `{lang}` and `{page}`. An unknown language or page gives 404.
4. The handler for the page runs (for POST: CSRF check → validation → database), then `render()` outputs the page template inside `layout.php` with text from `content/{lang}.json`.

## 3. Language-switching mechanism

- The language is part of the URL (`/kk/…`, `/ru/…`, `/en/…`). Every page therefore has its own address, its own `<html lang>` and its own `<title>` and `<meta name="description">`, and it works without JavaScript.
- The switcher in the header links to the **same page** in the other two languages (`/ru/courses` ↔ `/kk/courses`). The current language is marked with `aria-current="true"`.
- `<link rel="alternate" hreflang="…">` tags point to the three versions.
- When a page is shown, the server stores the language in a `lang` cookie (1 year, SameSite=Lax). The root `/` uses it for the redirect.
- All text, including buttons, validation messages, error pages, alt text and page metadata, comes from `content/{lang}.json`. The three files must have exactly the same keys (checked by a test).

## 4. Storage approach

| Data | Where | Why |
|---|---|---|
| Page text in three languages | JSON files in `app/content/` | Content separate from presentation; easy to review translations |
| Photo | `assets/img/` (JPEG + WebP, max 640 px) | Public by the owner's choice |
| Accounts, messages, login attempts | MySQL (InfinityFree) through PDO; SQLite file for local development | Server-side access control needs server storage |
| Secrets (DB password, app secret, setup token) | `app/config.php`, never committed | Keeps secrets out of Git |
| Theme choice | `localStorage` in the visitor's browser | Cosmetic only |

### Database schema (MyISAM-compatible: no foreign keys, no triggers)

```
users(id PK, username UNIQUE, password_hash, role ['owner'|'reviewer'], created_at)
messages(id PK, name, email, body, lang, ip_hash, created_at)
login_attempts(id PK, ip_hash, username, created_at)
```

## 5. Security design and threat model

| Asset | Threat | Control |
|---|---|---|
| Owner and reviewer accounts | Password guessing, credential stuffing | bcrypt hashes (`password_hash`), 5 failures per 15 min per IP+username → lock, generic error text |
| Session | Session theft or fixation | HTTPS only, cookie `HttpOnly` + `Secure` + `SameSite=Lax`, `session_regenerate_id(true)` after login, 30-minute idle timeout |
| Inbox messages (visitors' personal data) | Unauthorised reading | Role check on every request (owner only), reviewer gets 403 |
| Phone number | Scraping | Shown only inside the private area, never in public HTML |
| Forms | CSRF, spam, injection | CSRF token on every POST, honeypot field, rate limit, length limits, prepared statements, `htmlspecialchars` on output |
| Configuration | Leaked secrets | `config.php` outside Git, `app/` denied by `.htaccess`, setup token, setup locks itself |
| Pages | Clickjacking, script injection | `Content-Security-Policy` (self only, no inline scripts), `frame-ancestors 'none'`, `X-Content-Type-Options: nosniff` |

Out of scope: attacks on InfinityFree itself, denial of service, a compromised owner device.

## 6. Design decisions and trade-offs

**DD-1 · Language in the URL path instead of a JavaScript switch.**
Chosen: `/kk/`, `/ru/`, `/en/` rendered by PHP.
Trade-off: needs a front controller and rewrite rules, and every link must include the language. In return, each page has the correct `lang`, title and metadata, works without JavaScript, can be bookmarked and shared in one language, and search engines see all three versions.

**DD-2 · Plain PHP + MySQL instead of a static site generator or a framework (Laravel).**
Chosen: plain PHP 8.3 with small function libraries.
Trade-off: no ready-made routing or ORM, so security features (CSRF, rate limit) are written by hand and must be tested. In return: it runs on InfinityFree without Composer or SSH, there are no dependencies to audit, and the student can explain every file.

**DD-3 · Store contact messages in the database instead of emailing them.**
Chosen: messages are saved in MySQL and read in the private inbox.
Trade-off: the owner must log in to read messages, and the site now holds visitors' personal data, so it needs a privacy statement, access control and a retention rule. Email was not an option because PHP `mail()` is disabled on InfinityFree free hosting, and an external SMTP account would add a third-party secret.

**DD-4 · No CSS framework.**
Chosen: one hand-written stylesheet with CSS custom properties.
Trade-off: more CSS to write by hand, but the page stays small (NFR-06), no CDN request is needed (NFR-04) and the design stays minimal like the reference sites.

## 7. Reused components and licences

| Component | Used for | Licence |
|---|---|---|
| None at runtime | The website loads only its own files | — |
| Playwright (Python) | Automated browser tests (development only) | Apache-2.0 |
| Mermaid CLI | Rendering diagrams for the report (development only) | MIT |
| System font stack | Text rendering (no web fonts downloaded) | Fonts belong to the visitor's operating system |

Own code: MIT licence (`LICENSE`). Text and photo: © Anuar Zholdybayev, all rights reserved.

## 8. Visual design

Minimal and text-first, inspired by karpathy.ai (restrained, chronological), lexfridman.com (simple navigation, grouped topics) and mihaileric.com (short professional identity). One accent colour, system fonts, generous line height, maximum text width about 70 characters, light and dark themes, a short fade-in animation that is turned off when the visitor prefers reduced motion.
