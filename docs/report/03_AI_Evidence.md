# AI Evidence — Personal Website Project

Software Engineering · TSIS #01 · Zholdybayev Anuar

| | |
|---|---|
| Student | Anuar Zholdybayev, KBTU, Computer Technology and Software, 3rd year |
| Vibe coding platform | **Claude** (claude.ai, Anthropic): the Claude app with an agentic workspace; sub-agents for coding and review |
| Model names | Main session: Claude Opus 5.5 (`claude-opus-5-5`). Sub-agent model names are not shown in the interface |
| Source files | `docs/ai/` in the repository; every prompt and response below is copied from there without changes |

**How to read this document.** Each exchange shows the exact prompt (in a box, character for character), the complete response, the commit that contains the result and an evaluation. Exchange E1 happened directly between the student and Claude in the chat. E7 was also sent directly by the student, from the deployed site. For E2–E6 the student worked through the main Claude session, which wrote the context-engineered prompts from the student's requirements and decisions and sent them to sub-agents. This is stated for every exchange so it is clear who wrote what.

## AI-use record

| ID | Tool and date | Prompt summary | Output used | Problems found | Changes made | Verification sources |
|---|---|---|---|---|---|---|
| E1 | Claude app · 4 Dec 2026 | Assignment text + "do brief, ask questions" | Brief, checklist of minimum numbers, 15 questions | Guessed the wrong program and courses; recommended no login | Facts corrected by the student; real login chosen (PHP + MySQL) | Assignment text; student's own answers |
| E2 | Claude sub-agent · 4 Dec 2026 | Context-engineered prompt: IDs of requirements, design, repository map, hosting limits, file list, definition of done | First version, 31 files (commit d89e4a6) | .htaccess could not be tested locally (no Apache) | None at this stage; committed unchanged for comparison | php -l; every route requested; screenshots checked by the student |
| E3 | Claude sub-agent · 4 Dec 2026 | Write automated tests mapped to AC/NFR | 28 tests (commit e29e675) | All passed, yet 5 defects were found manually afterwards | Regression tests T-29–T-40 added later | Suite run against 7 deliberately broken copies; rerun by the student |
| E4 | Claude sub-agent · 4 Dec 2026 | 5 defects from manual testing: reproduce, root cause, fix, regression test | Fixes and tests T-29–T-33 (commit 6531697) | Same URL-flag pattern also in ?deleted=1 | index.php, bootstrap.php, layout, CSS, JS, JSON changed | Each new test fails when its fix is removed; full suite 33/33 |
| E5 | Claude sub-agent → main session · 4 Dec 2026 | Apply the student's verified review decisions | Refactoring and fixes (commit cb23abd) | Agent stopped by a usage limit after one sentence | Single clean-up function, record-then-count lock, focus on messages, one-time notices, safer config | Tests T-34–T-40; full suite 40/40; git status checked |
| E6 | Fresh Claude sub-agent · 4 Dec 2026 | Read-only review against requirements, security, privacy, accessibility, maintainability | 8 findings (3 Medium, 5 Low) | Login race, privacy text promising more than the code | 7 accepted, 1 corrected, 2 rejected | Local reproduction: 10 parallel logins → 9 checked; ?deleted=1; fatal-error test; contact race 4/3/3 |
| E7 | Claude app · 5 Dec 2026 | Login on the deployed site gives a 500 page; server error log attached | Cause and fix: empty app_secret in config.php | Secret missing in the server configuration | app_secret set on the server (not in Git) | Server error log; login retried on https://zholdybayev.fwh.is |

| ID | Purpose | Sent by | Result commit |
|---|---|---|---|
| E1 | Planning | The student, in the chat | `—` |
| E2 | Implementation (first version) | Main Claude session, from the student's requirements and design | `d89e4a6 (first usable output, committed unchanged)` |
| E3 | Testing | Main Claude session | `e29e675` |
| E4 | Debugging | Main Claude session, with 5 defects from manual exploratory testing | `6531697` |
| E5 | Refactoring and review fixes | Main Claude session, with the student's verified review decisions | `cb23abd` |
| E6 | Agentic code review | Main Claude session | `62c803c (review saved); fixes in cb23abd` |
| E7 | Debugging on the deployed site | The student, in the chat (with the server error log) | `— (configuration on the server only; config.php is never committed)` |

<!-- pagebreak -->

## E1 · Planning

| | |
|---|---|
| Date | 4 Dec 2026, 00:28 |
| Tool | Claude app (claude.ai), agentic workspace |
| Model | Claude Opus 5.5 |
| Sent by | The student, in the chat |
| Result in repository | `—` |

### Exact prompt

The full assignment text pasted by the student (Appendix A), ending with the line:

~~~~
Do brief, ask questions to me
~~~~

### Complete response

#### Part 1: message

### Project brief: Personal website (KBTU)

**Goal:** Build your own personal website in **Kazakh, Russian and English** and put it live on an **InfinityFree HTTPS subdomain**. You also need evidence for every step of how it was built: requirements → design → code → tests → review → launch. A website without that evidence counts as incomplete.

**Required pages**
1. **Home:** short intro and a language selector
2. **Education:** KBTU (Automation & Control, 3rd year) and your high school
3. **Courses / portfolio:** your subjects, described accurately
4. **Hobbies, achievements, activities**
5. **Projects:** evidence of your skills
6. **Future plans**
7. **Contact and privacy statement**

**What you submit**
- `01_Report.pdf`: requirements, backlog, ethics, design, UML diagrams, traceability, tests, launch evidence, reflection
- `02`: GitHub repo link (code, README, AGENTS.md, diagram source, licenses)
- `03_AI_Evidence.pdf`: at least 6 exact prompts with full answers, plus your evaluation
- `04_Demo.txt`: the URL, final commit ID and known limitations

**Minimum numbers**
- 8 functional and 6 non-functional requirements
- 6 user stories (Given/When/Then)
- 2 iterations
- 2 UML diagrams and 2 design decisions
- 12+ tests, including 1 real person testing the site
- 6+ AI exchanges
- Agent code review: 3 suggestions accepted, 1 corrected, 1 rejected
- Reflection of 400–600 words

**My suggested tech plan**
- **Code:** plain HTML, CSS and a little JavaScript. No framework and no database, so it's fast, easy to explain at the defense, and safe on InfinityFree.
- **Languages:** separate folders `/kk/`, `/ru/`, `/en/` built from one template. Each page gets the correct `lang`, works without JavaScript, and the switcher keeps you on the same page.
- **Content:** all text goes in one file per language, so content stays separate from design.
- **Diagrams:** Mermaid (GitHub shows it directly).

**Only you can do these:** create the InfinityFree account and upload the files, own the GitHub repo, check the translations, find one friend to test, and attend the checkpoints.

**Tip:** this chat already counts as AI evidence (tool: Claude, model: Claude Opus 5.5), so keep it.

#### Part 2: multiple-choice questions shown in the app

1. Which visual style do you want for your personal website? Minimal, text-first (Recommended) / Engineering theme / Bright and modern
2. Login is optional in this assignment. Should your personal website have one? No login (Recommended) / Yes, real login
3. How should visitors contact you on your personal website? Contact form, no server (Recommended) / Email and profile links only / Form via Formspree
4. What should I make first for the website assignment? Checkpoint 1 documents (Recommended) / Website prototype first / Both together

#### Part 3: student's follow-up and final reply

The student answered the first question with "where is the questions brief" and skipped the rest. Claude replied:

Here's the brief with all my questions in one place. You can answer in Kazakh, Russian or English, and short answers are fine.

### Brief

**Goal:** your personal website in Kazakh, Russian and English, live on an InfinityFree HTTPS subdomain. You also need evidence for each step: requirements → design → code → tests → review → launch.

**Pages:** Home (intro and language selector), Education, Courses/Portfolio, Hobbies and Achievements, Projects, Future Plans, Contact and Privacy.

**What you submit:** `01_Report.pdf`, a GitHub repo link, `03_AI_Evidence.pdf` and `04_Demo.txt`.

**Plan:** plain HTML, CSS and JavaScript, with separate `/kk/`, `/ru/` and `/en/` pages built from one template. Diagrams in Mermaid. I'll follow the 5 checkpoints in order.

### Questions

**A. Decisions** (my default is in brackets; reply "ok" to accept them all)
1. Style: minimal and text-first like Karpathy, an engineering theme with dark design and circuit accents, or bright and colorful? *(minimal)*
2. Login: none, or a real login for private photos? *(none)*
3. Contact: a form that opens the visitor's email app, only email and links, or Formspree? *(the form, because the tests need a form)*
4. What first: Checkpoint 1 documents, a prototype, or both? *(Checkpoint 1 documents)*
5. Extra language besides kk/ru/en (Turkish, Japanese or another)? *(none)*

**B. Content**
6. High school: name, city and years?
7. Which KBTU courses should I show? For example TLCS, PLC1, PCS, Foundations of Electrical Engineering, Statistics. Should grades be shown?
8. Projects: can I show the greenhouse automation work (SIS1–SIS3), the PLC pump project and the motor comparison? The kids' websites had other authors, so you'd need their permission to include them.
9. Hobbies, sports, achievements, certificates, clubs or volunteering?
10. Future plans: a master's degree, a job in automation (АСУ ТП, КИПиА), or something else?
11. Your photo on the site: yes or no?
12. Contact details: which email, and do you have LinkedIn, GitHub or Telegram you want to show?

**C. Logistics**
13. Deadlines for each checkpoint? Which checkpoint is next?
14. Do you already have GitHub and InfinityFree accounts?
15. Who will be your manual tester (a friend or groupmate)?

### Student's answers (input to the next stage)

Minimal style · real login · contact form · requirements and prototype together · no extra language · School-lyceum No. 119, Almaty, 2013–2024 · program Computer Technology and Software, 3rd year, 17 courses · projects: earlier personal website and «Ертегілер әлемі» · hobbies: physics and astronomy videos, gym · achievements: first car at 19 bought with own money, UNT 137 · plan: data analyst at an IT company, then move abroad · photo: yes · contacts: Telegram and phone · GitHub: @zholdybayev · tester: a friend.


### Evaluation

- **Useful:** it turned a long assignment into a checklist of pages, files and minimum numbers (8 FR, 6 NFR, 6 stories, 12 tests, 6 exchanges). That checklist later became the structure of the traceability table.
- **Wrong, and corrected by me:** it guessed the wrong program (Automation & Control) and suggested course names that are not mine. I gave my real program and course list. From then on every personal fact came from my own answers.
- **Changed decision:** it recommended no login and a static site. I chose a real login, which changed the architecture to PHP + MySQL (design decisions DD-2 and DD-3).

<!-- pagebreak -->

## E2 · Implementation (first version)

| | |
|---|---|
| Date | 4 Dec 2026 |
| Tool | Claude sub-agent (general-purpose), started from the main Claude session |
| Model | Not shown in the interface (sub-agents use the main session's model unless configured otherwise) |
| Sent by | Main Claude session, from the student's requirements and design |
| Result in repository | `d89e4a6 (first usable output, committed unchanged)` |

### Exact prompt

~~~~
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
~~~~

### Complete response

#### What was built
The first working version is done, and every test I ran on the local PHP server passed. Apache `.htaccess` is the one part I could not run, because Apache is not installed here. There is still no `tests/run_tests.py`.

#### Files created (all under /home/claude/anuar-site/public)
- `.htaccess`, `app/.htaccess`
- `index.php` (front controller and page handlers), `setup.php`
- `app/config.example.php`, `app/bootstrap.php`
- `app/lib/i18n.php`, `http.php`, `view.php`, `db.php`, `csrf.php`, `auth.php`, `contact.php`
- `app/templates/layout.php` and `app/templates/pages/{home,education,courses,projects,life,plans,contact,privacy,login,private,404,403,500}.php`
- `assets/css/style.css`, `assets/js/theme.js`, `assets/js/main.js`, `assets/img/favicon.svg`

`/home/claude/anuar-site/.gitignore` already existed and already ignores `public/app/config.php`, `public/app/data/` and `*.sqlite`, so I left it alone. I did not create or edit kk.json, ru.json or en.json, and I ran no git commands.

#### What I verified and how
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

#### Limitations and deviations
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

### Evaluation

- **Useful:** a complete first version (31 files) that followed AGENTS.md: no inline scripts, all text from JSON, prepared statements, CSRF on every form. It also added hardening I had not asked for, such as setup.php refusing a short token and the dev fallback working only under `php -S`.
- **Checked by me:** I committed the output unchanged so it can be compared with the release. I took my own screenshots and read `index.php` and `auth.php` before accepting it.
- **Limits:** the agent could not test `.htaccess`, because there is no Apache locally, and it said so. Some choices were its own (HTTP 422/429 status codes, logging to `app/data/error.log`); I accepted them after checking that they do not break the requirements.

<!-- pagebreak -->

## E3 · Testing

| | |
|---|---|
| Date | 4 Dec 2026 |
| Tool | Same coding sub-agent (continued conversation) |
| Model | Not shown in the interface |
| Sent by | Main Claude session |
| Result in repository | `e29e675` |

### Exact prompt

~~~~
Thanks. Next task: TESTING. Write the automated test suite `tests/run_tests.py` for the site you built. Context:

- Acceptance criteria AC-01..AC-15 and NFR-01..NFR-09 are in docs/01-requirements.md. Every test must name the AC/NFR it verifies.
- The kk.json and ru.json files now exist in public/app/content/ with the same keys as en.json (Kazakh and Russian drafts; the student reviews the translations before launch).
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
3. Save full-page screenshots of every page in kk at 1280 px and en at 375 px into `docs/images/screens/` (PNG). Emulate `prefers-reduced-motion: reduce` for screenshots so the fade-in animation does not make them look faded.
4. Write results to `docs/testing/results.json` and a Markdown table `docs/testing/results.md` (ID, verifies, description, result PASS/FAIL, evidence/details). Exit code 1 if any test fails.
5. Run it. Do NOT weaken a requirement to make a test pass. If a test fails because of a real bug in the site, do NOT fix the site yet — report the failing tests and the reason so the student can see the defect first.

Reply with: the test list, the pass/fail summary, and for each failure the observed behaviour and the likely cause. Do not paste the full test file.
~~~~

### Complete response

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

#### Test list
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

#### Interpretations and limits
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

### Evaluation

- **Useful:** each test is mapped to an acceptance criterion or NFR. Running the suite against 7 deliberately broken copies shows the tests can actually fail.
- **Lesson:** all 28 tests passed, yet manual testing then found 5 defects (E4). Tests only check what they are asked to check.
- **Checked by me:** the fixtures that empty tables touch only the temporary test database, never a real configuration. I reran the suite myself and got the same result.

<!-- pagebreak -->

## E4 · Debugging

| | |
|---|---|
| Date | 4 Dec 2026 |
| Tool | Same coding sub-agent |
| Model | Not shown in the interface |
| Sent by | Main Claude session, with 5 defects from manual exploratory testing |
| Result in repository | `6531697` |

### Exact prompt

~~~~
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
~~~~

### Complete response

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

### Evaluation

- **Useful:** every defect was reproduced first, then given a root cause with file and line, a small fix and a regression test that fails when the fix is removed.
- **Checked by me:** the changes to T-07–T-09 only changed the expected URL (`?sent=1` was removed on purpose), not what they verify. I reran the full suite and got 33 of 33.
- **Good extra:** the agent pointed out the same pattern in `?deleted=1`. The independent reviewer later found it too (R-05), and it was fixed in E5.

<!-- pagebreak -->

## E5 · Refactoring and review fixes

| | |
|---|---|
| Date | 4 Dec 2026 |
| Tool | Coding sub-agent (stopped by a usage limit), then the main Claude session |
| Model | Main session: Claude Opus 5.5 |
| Sent by | Main Claude session, with the student's verified review decisions |
| Result in repository | `cb23abd` |

### Exact prompt

~~~~
REFACTORING + REVIEW FIXES. An independent reviewer (a different agent) reviewed the code; its full report is in docs/ai/E6-review-response.md. The student verified the findings locally:
- R-02 reproduced: 10 parallel sessions with a wrong password → 9 passwords checked and 9 failure rows (limit 5).
- R-05 reproduced: GET /en/private?deleted=1 as owner shows "The message has been deleted." with nothing deleted.
- R-04 confirmed: config.example.php has 'env' => 'dev' and base_url http://127.0.0.1:8000.
- R-06 tested: the reviewer's register_shutdown_function code, applied to a copy with a forced memory-exhaustion error in a template, produced a clean HTTP 500 page in English (one <html>, h1 "Something went wrong").
- Contact rate-limit race (second half of R-02) measured: 10 parallel valid messages, 3 runs → 4, 3 and 3 rows stored (limit 3).

Implement exactly these decisions. Keep every change small and explainable; follow AGENTS.md; do not run git.

ACCEPTED
1. R-01 (privacy retention) — Refactor all clean-up into ONE function `purge_expired_data()` in app/lib/db.php that (a) deletes messages older than 180 days, (b) sets ip_hash = '' on messages older than 10 minutes, (c) deletes login_attempts older than 24 hours. Call it on contact POST, login POST and when the inbox is shown. Remove the old separate purge functions so there is a single place. Replace these JSON texts (same keys, all three languages):
   - pages.privacy.sections[1].paragraphs[0]
     en: "Contact form: your name, email address, message, the page language and the date. A one-way scrambled (hashed) form of your IP address is kept for 10 minutes only, to stop spam."
     ru: "Форма обратной связи: ваше имя, адрес электронной почты, сообщение, язык страницы и дата. Необратимо преобразованный (хешированный) вид вашего IP-адреса хранится только 10 минут для защиты от спама."
     kk: "Кері байланыс формасы: атыңыз, электрондық пошта мекенжайыңыз, хабарламаңыз, беттің тілі және күні. IP-мекенжайыңыздың қайтымсыз түрлендірілген (хештелген) түрі спамнан қорғау үшін тек 10 минут сақталады."
   - pages.privacy.sections[2].paragraphs[0]
     en: "Messages are used only to answer you. I delete them after answering. Messages older than 180 days and login records older than 24 hours are deleted automatically by a clean-up that runs every time the contact form, the login page or the inbox is used."
     ru: "Сообщения используются только для ответа вам. Я удаляю их после ответа. Сообщения старше 180 дней и записи о входе старше 24 часов удаляются автоматически при очистке, которая запускается каждый раз, когда используется форма обратной связи, страница входа или список сообщений."
     kk: "Хабарламалар тек сізге жауап беру үшін қолданылады. Жауап бергеннен кейін оларды өшіремін. 180 күннен ескі хабарламалар мен 24 сағаттан ескі кіру жазбалары кері байланыс формасы, кіру беті немесе хабарламалар тізімі қолданылған сайын іске қосылатын тазалау арқылы автоматты түрде өшіріледі."
2. R-02 (login race) — record the attempt first, then count, as in the reviewer's sketch (lock when count > 5). Keep the generic error and the dummy hash.
3. R-03 (accessibility) — focus part only: on page load, main.js moves focus (tabindex="-1") to a server-rendered error summary or notice (success, rate-limit, expired form, database error, login error, deleted message). Do NOT change the <title> (see REJECTED).
4. R-05 — message_delete() returns whether a row was deleted; use the existing one-time session message helpers instead of ?deleted=1, with a new key pages.private.inbox_not_found:
   en "This message was already deleted." · ru "Это сообщение уже удалено." · kk "Бұл хабарлама бұрын өшірілген."
   For consistency (refactoring), also replace ?out=1 on the login page with the same one-time message helper.
5. R-06 — move set_exception_handler() above the require lines and add the reviewer's register_shutdown_function for fatal errors.
6. R-07 — new key site.source_url (same value https://github.com/zholdybayev/personal-website in all three files); the footer uses it instead of projects item 0.
7. R-08 — fix the .htaccess comment for rule 3 (it is a backup; Apache normally answers 403 from app/.htaccess first). In the T-19 evidence text, say that 404 is the php -S result and that Apache is expected to answer 403 (launch check D-07).

CORRECTED (student's version instead of the reviewer's)
8. R-04 — The problem is accepted, but instead of runtime log warnings: (a) config.example.php defaults to 'env' => 'prod' and base_url 'https://YOUR-SUBDOMAIN'; (b) development behaviour (display_errors, automatic CREATE TABLE) is enabled only when PHP_SAPI === 'cli-server' AND env === 'dev', so a forgotten 'dev' value can never show errors on the real host; (c) cookies always get Secure = true when not running under cli-server; (d) setup.php refuses to run on the real host (not cli-server) when base_url does not start with "https://", with a clear English message — the mistake is caught once during installation instead of being written to a log nobody reads on free hosting.

REJECTED (do not implement)
- The contact-form part of R-02 (insert-then-count for messages): measured excess is at most one extra message in 10 parallel requests; the honeypot and CSRF already stop simple bots; the fix would add an insert-then-delete path that is harder to explain.
- The optional <title> prefix in R-03: the focus change already makes screen readers read the notice, and changing titles would add more keys per state in three languages.

Tests: add regression tests from T-34 (login race with 10 parallel sessions → at most 5 failure rows/password checks; purge_expired_data effects; ip_hash cleared after 10 minutes; focus on server notices; delete of a non-existing id shows inbox_not_found; ?deleted=1 / ?out=1 links show nothing; fatal error → translated 500 page; footer source link uses site.source_url; prod-mode behaviour with env='dev' outside cli-server cannot be tested with php -S, so test the decision function directly). Update existing tests only where the expected URL/text legitimately changed. Run the FULL suite.

Reply with a table: finding, decision, files and lines changed, test ID, result — then the full-suite summary.
~~~~

### Complete response

#### What happened to this exchange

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

### Evaluation

- **Useful:** the prompt contained my measured verification of each finding, not only the reviewer's opinion. The changes stayed small: one clean-up function instead of three, and one-time messages instead of URL flags.
- **Process lesson:** the agent stopped after its first sentence because of a platform usage limit. A tool can fail in the middle of a task, so `git status` was used to confirm nothing was half-changed before continuing.
- **Deviation kept on purpose:** `?out=1` after logout stayed, because a one-time message would need a new session cookie right after deleting it.

<!-- pagebreak -->

## E6 · Agentic code review

| | |
|---|---|
| Date | 4 Dec 2026 |
| Tool | A fresh Claude sub-agent that had not seen the code being written |
| Model | Not shown in the interface |
| Sent by | Main Claude session |
| Result in repository | `62c803c (review saved); fixes in cb23abd` |

### Exact prompt

~~~~
You are a senior reviewer. Review the code of a student's personal website in /home/claude/anuar-site against its requirements, security, accessibility and maintainability. You did not write this code. Do NOT modify any files — this is a read-only review.

Context to read first:
- AGENTS.md (conventions and constraints)
- docs/01-requirements.md (FR, NFR, user stories, acceptance criteria AC-01..AC-15)
- docs/03-design.md (architecture, threat model, design decisions)
- docs/testing/results.md (automated test results — all currently pass)
- Code: public/index.php, public/setup.php, public/.htaccess, public/app/.htaccess, public/app/bootstrap.php, public/app/lib/*.php, public/app/templates/**, public/assets/js/*.js, public/assets/css/style.css

Deployment target: InfinityFree free hosting (PHP 8.3, MySQL MyISAM, Apache .htaccess, HTTPS via a proxy that sets X-Forwarded-Proto, no mail(), no cron, no SSH). The student must be able to explain the code, so prefer simple fixes.

Review checklist:
1. Requirements: is every FR and AC actually implemented? Anything missing or only cosmetic?
2. Security: authentication and session handling, rate limiting, CSRF, XSS/output escaping, SQL injection, secrets handling, setup.php exposure, HTTP headers, HTTPS detection behind a proxy (can X-Forwarded-Proto be spoofed in a way that matters?), cookie flags, error disclosure, file access to app/.
3. Privacy: data minimisation, IP hashing, retention/purge, what the reviewer role can see.
4. Accessibility: semantics, labels, focus management, ARIA usage, keyboard, contrast, reduced motion.
5. Reliability: database failure, missing translations, edge cases in routing (trailing slashes, uppercase, double slashes, query strings), HTTP status codes.
6. Maintainability: duplication, naming, function size, dead code, comments, consistency with AGENTS.md.

Output format — a numbered list of findings. For each finding give:
- ID (R-01, R-02, …), severity (High / Medium / Low), category
- File and line(s)
- What is wrong and why it matters (with a concrete failure scenario)
- A suggested fix (short code sketch if useful)

Order findings by severity. Report at most 12 findings — only real, verifiable issues, no style nitpicks. End with a one-paragraph overall assessment.
~~~~

### Complete response

#### Code review of /home/claude/anuar-site: 8 findings (3 Medium, 5 Low, none High)

I changed no project files. To confirm R-02, R-05, R-06 and the routing edge cases, I ran a copy of `public/` under `/tmp` with `php -S`, then deleted the copy. Everything else comes from reading the code against AGENTS.md and docs/01, 03 and 05, plus docs/testing/results.md.

#### Findings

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

#### Overall assessment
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

### Evaluation

- **Useful:** it found real issues that 33 passing tests did not: a race condition in the login lock, a privacy statement that promised more than the code did, and screen-reader feedback after a reload.
- **Verified by me before deciding:** R-02 reproduced (10 parallel logins → 9 passwords checked). R-05 reproduced. The R-06 fix tested on a copy with a forced memory error. The contact race measured (4/3/3 rows).
- **Decisions:** 7 accepted, 1 corrected (R-04: dev mode tied to the local server instead of log warnings), 2 rejected with evidence (contact insert-then-count; `<title>` prefix). See report section 7.4.

<!-- pagebreak -->

## E7 · Debugging on the deployed site

| | |
|---|---|
| Date | 5 Dec 2026, 01:18 |
| Tool | Claude app (claude.ai), agentic workspace |
| Model | Claude Opus 5.5 |
| Sent by | The student, in the chat (with the server error log) |
| Result in repository | `— (configuration on the server only; config.php is never committed)` |

### Exact prompt

~~~~
When the error appears, address bar end in /en/login
Yes I get the same error with any passwords

[05-Dec-2026 01:13:46 Asia/Almaty] RuntimeException: app_secret in config.php must be at least 32 characters in /home/vol9_6/infinityfree.com/if0_43614961/htdocs/app/lib/http.php:97
[05-Dec-2026 01:14:11 Asia/Almaty] RuntimeException: app_secret in config.php must be at least 32 characters in /home/vol9_6/infinityfree.com/if0_43614961/htdocs/app/lib/http.php:97
[05-Dec-2026 01:15:29 Asia/Almaty] RuntimeException: app_secret in config.php must be at least 32 characters in /home/vol9_6/infinityfree.com/if0_43614961/htdocs/app/lib/http.php:97
[05-Dec-2026 01:18:20 Asia/Almaty] RuntimeException: app_secret in config.php must be at least 32 characters in /home/vol9_6/infinityfree.com/if0_43614961/htdocs/app/lib/http.php:97
~~~~

### Complete response

The log shows the cause: the `app_secret` line in `config.php` is empty or too short. It must be at least 32 characters. The site uses it to hash visitors' IP addresses, which login and the contact form both do, so both fail until you fix it.

**Fix it**
1. In Terminal, run:
   ```
   openssl rand -hex 32
   ```
   Copy the result: 64 letters and numbers.
2. In File Manager, open `htdocs` → `app` → `config.php` → **Edit**.
3. Find this line:
   ```
   'app_secret' => '',
   ```
   Paste the new string between the two `'` marks, so it looks like:
   ```
   'app_secret' => '4f1c9a…(64 characters)…e07b',
   ```
   Leave no spaces inside the quotes, and keep the comma at the end. **Save.**
4. Use a different string from your `setup_token`; don't copy the same one.

Then log in again at `https://zholdybayev.fwh.is/en/login`, once as the owner and once as `reviewer`. You don't need to run setup again; your accounts are already saved.

Also send a test message from the Contact page. It uses the same `app_secret`, so it should work now too. As the owner you should then see it in the private area.

### Evaluation

- **Useful:** the error log line identified the cause at once: `app_secret` in `config.php` was empty. The fix took one minute.
- **Good design confirmed:** the site did not show the error to visitors. It showed the translated 500 page and wrote the details to `app/data/error.log`, which `.htaccess` keeps private.
- **Lesson:** the deployment guide asked for the secret, but nothing told me it was missing until login. Next time, setup.php should refuse to run without a valid `app_secret`.

<!-- pagebreak -->

## Appendix A · Exact first prompt (E1): the assignment text

~~~~
● Build and publish an original personal website through a
documented vibe-coding workflow.
● Apply requirements analysis, software design, coding, testing,
review and launch as one traceable engineering process.

● Language Support: The completed website must support Kazakh,
Russian, and English and be fully functional on both desktop and
mobile devices.
● Additional Languages: Support for languages such as Japanese,
Chinese, French, Turkish, or Italian is encouraged but not
required.
● Native Language Option: Students whose native language is
neither Kazakh nor Russian may use their mother tongue (e.g.,
German, Tatar, Karakalpak, Ukrainian, Uyghur, Uzbek, etc. ).

● Authentication (optional): If implemented, ensure secure
authentication with a clearly defined threat model. Cosmetic
login pages without real access control receive no credit.
● Restricted Content: Store private photos or sensitive content in
authenticated areas only.
● Enhancements: Animations are encouraged and can improve user
experience.

● InfinityFree service provides free hosting and free subdomains.
It allows students to bring a separately registered domain, but it
does not provide free custom-domain registration.
● Use InfinityFree hosting and a free InfinityFree subdomain. A
separately registered custom domain is optional.

● Domains: Use of an InfinityFree subdomain (e.g.,
YourStudentID.freedev.app) is acceptable.
● CSS Frameworks: Any CSS framework may be used on an
InfinityFree domain, including Bootstrap, Tailwind CSS, Bulma,
and Materialize.

1. Requirements baseline and Agile plan
2. Content, privacy and ethical review
3. Software design and UML models
4. Vibe-coded implementation
5. Multilingual and accessible experience
6. Testing, security and quality improvement
7. Repository, AI workflow and agentic code review
8. Deployment, launch evidence and reflection

● Define the target audience, user goals, project scope, constraints,
risks and exclusions before generating code.
● Write at least 8 functional requirements and 6 non-functional
requirements. Include responsiveness, usability, accessibility,
privacy, security, performance and maintainability.

● Create at least 6 user stories with Given / When / Then
acceptance criteria. Assign stable IDs such as FR-01, NFR-01,
US-01 and AC-01.
● Prepare a small prioritized backlog and use at least two
iterations. Record what changed after each teacher supervision
checkpoint.

● Prepare a content inventory for all three languages. Identify the
source and owner of every photograph, icon, certificate or
external item.
● Classify each personal detail as public, private or omitted. Obtain
permission before publishing information or photographs about
another person.
● Write a short privacy and ethical risk assessment covering
oversharing, copyright, false claims, bias in generated text and
account security.
● Provide a clear contact method that does not expose unnecessary
personal data.

● Create a sitemap and low-fidelity wireframes for desktop and
mobile layouts.
● Submit one use-case or sequence diagram and one component or
class diagram in editable PlantUML or Mermaid source.

● Explain the architecture, page or component structure,
navigation, language-switching mechanism and storage approach.
● Document at least two design decisions and their trade-oﬀs.
Apply reuse where useful, but identify and license every reused
component.

● Use an AI coding assistant to generate a first version from your
requirements and design. Save the exact initial prompt and the
first usable output.
● Build semantic HTML, maintainable CSS and appropriate
JavaScript or PHP. Keep content separate from presentation
where practical.

● Use a repository with meaningful commits. Include README.md
and AGENTS.md or an equivalent instruction file describing scope,
commands, conventions and acceptance criteria.
Repository can be in GitHub or in Vibe Coding platform
● Inspect generated files and dependencies. Remove unused code,
placeholder text, fabricated claims, exposed secrets and
unnecessary packages.

● Provide complete Kazakh, Russian and English versions of all
essential content, navigation labels, buttons, validation messages
and page metadata.
● A visitor must be able to switch languages from every main page
without becoming lost. Use consistent structure and terminology
across translations.

● Declare the page language correctly and use UTF-8. Check Kazakh
and Cyrillic characters on the deployed website.
● Review translations yourself. Automated translation may assist,
but untranslated or misleading text counts as an incomplete
requirement.

● Create a requirements traceability table that maps every
acceptance criterion to a test and its result.
● Execute at least 12 tests: navigation, three-language switching,
responsive layouts, links, forms, accessibility, browser
compatibility, error handling and deployed-site checks.

● Run automated checks where suitable, then perform manual user
testing with at least one other person. Record evidence, defects
and corrections.
● Review security and dependability: HTTPS, input validation, secret
handling, authentication if used, graceful failure and backup of
source files.

● Preserve at least 6 meaningful AI exchanges covering planning,
implementation, testing, debugging, refactoring and review.
Record tool and model names when visible.
● Use context engineering: provide requirements, repository map,
constraints and relevant files instead of relying on vague
prompts.

● Ask an agent to review the code against requirements, security,
accessibility and maintainability. Verify every important finding
yourself.
● Document at least 3 accepted suggestions, 1 corrected
suggestion and 1 rejected suggestion with your reasons and
evidence.

● Create an InfinityFree account and free subdomain, upload the
release through the File Manager or FTP, and use the HTTPS
version of the subdomain.
● Test the public URL after deployment. Check every language,
navigation path, asset, form and mobile layout in the hosted
environment.

● Tag or archive the submitted release. Record the public URL, final
commit identifier, launch date, screenshots and any hosting
limitations.
● Write a 400–600 word reflection on what changed from first
prompt to launch, what you verified, remaining limitations and
the next improvement.

● Home page with a short introduction and clear language selector
● Education: KBTU, major, and previous high school
● Completed subjects or selected learning portfolio with accurate
descriptions
● Hobbies, achievements and extracurricular activities
● Projects or evidence of skills, with links only when safe to publish
● Future study or career plans
● Contact or professional links and a short privacy statement
● Accessible navigation, meaningful page titles, alternative text and
responsive layout

Design references
○ Mihail Eric: https://www.mihaileric.com/
● Samples
○ Study how a concise professional identity connects teaching,
engineering and current work.
○ (Our “the modern software developer” course author)

○ Lex Fridman: https://www.lexfridman.com
● Samples
○ Study simple navigation, topic grouping and direct links to
work and interests.

○ Andrej Karpathy: https://karpathy.ai
● Samples
○ Study chronological storytelling, restrained visual design and
clear links to projects.

Submission package
● 01_Report.pdf: requirements, backlog, ethics, design decisions,
diagrams, traceability, test evidence, launch evidence and
reflection
● 02_Source or repository link: complete source, README,
repository instructions, diagram source and license information
(GitHub or Vibe Coding Platform repository link).
● 03_AI_Evidence.pdf: exact prompts and complete responses for
at least 6 meaningful exchanges, plus your evaluation
● 04_Demo.txt: public HTTPS URL, final commit identifier, test
credentials only if a login is required, and known limitations
Do not submit passwords for personal accounts, hosting
accounts, email accounts or private repositories.

Teacher supervision checkpoints
● Checkpoint #01 | Requirements approval: scope, public/private
content, stories, criteria and backlog
● Checkpoint #02 | Design approval: sitemap, wireframes, UML,
architecture and multilingual plan
● Checkpoint #03 | Prototype review: first deployed or local
version, repository structure and identified risks
● Checkpoint #04 | Quality review: traceability, executed tests,
defects, agentic review and corrections
● Checkpoint #05 | Launch review: public URL, final evidence,
reflection and short demonstration

Definition of done
● The public website opens through HTTPS and contains no broken
essential links or missing assets.
● Kazakh, Russian and English content is complete, consistent and
usable on desktop and mobile screens.
● Submitted evidence traces requirements through design, code,
tests, review and deployment.
● The student can explain the code, architecture, AI-assisted
decisions, security choices and remaining limitations during the
demonstration.
● A website that exists without verifiable engineering evidence is
incomplete.

Do brief, ask questions to me
~~~~
