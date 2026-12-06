# Personal Website Project — Engineering Report

| | |
|---|---|
| Student | Anuar Zholdybayev |
| University | Kazakh-British Technical University (KBTU) |
| Program, year | Computer Technology and Software, 3rd year |
| Course | Software Engineering · TSIS #01 |
| Public URL | https://zholdybayev.fwh.is |
| Repository | https://github.com/zholdybayev/personal-website |
| Release | tag `v1.0`; final commit identifier in `04_Demo.txt` |
| Vibe coding platform | Claude (claude.ai, Anthropic) |
| Date | December 2026 |

**Contents**

1. Requirements baseline and Agile plan
2. Content, privacy and ethical review
3. Software design and UML models
4. Vibe-coded implementation
5. Multilingual and accessible experience
6. Testing, security and quality improvement
7. Repository, AI workflow and agentic code review
8. Deployment, launch evidence and reflection

AI assistance: this project was built with Claude (Anthropic) as the AI coding assistant. The exact prompts and complete responses are in `03_AI_Evidence.pdf`.

# 1 · Requirements baseline and Agile plan

Project: **Personal website of Anuar Zholdybayev** (KBTU, Computer Technology and Software, 3rd year)
Hosting: InfinityFree free plan, free subdomain, HTTPS · Languages: Kazakh (kk), Russian (ru), English (en)

## 1. Target audience and goals

| Audience | Main goal on the site |
|---|---|
| A-1 Course teacher / assessor | Check content, three languages, login security and engineering evidence |
| A-2 Recruiter or IT company (data analyst internship) | Understand who Anuar is, what he studied, how to contact him |
| A-3 Classmates, friends, family (kk/ru speakers) | Read about Anuar in their own language and send a message |
| A-4 Owner (Anuar) | Read contact messages safely in a private area |

## 2. Scope

In scope: public pages Home, Education, Courses, Projects, Life (hobbies and achievements), Plans, Contact, Privacy; language switcher on every page; contact form that stores messages in MySQL; real authentication (owner and reviewer roles); private area with private contact details and an inbox; custom 404/403/500 pages; light/dark theme; small animations.

## 3. Constraints

- InfinityFree free plan: PHP 8.3 only, MySQL with MyISAM (no foreign keys, no triggers), PHP `mail()` disabled, no SSH or cron, 50,000 daily hits, provider anti-bot JavaScript check on first visit.
- No paid services, no build server; files are uploaded through the File Manager or FTP.
- The student must be able to explain every line at the defense, so no framework and no Composer packages.
- No third-party requests from the browser (fonts, CDNs, analytics) for privacy.

## 4. Risks

| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| R-1 | Free hosting downtime or slow SSL activation | Medium | High | Keep source in GitHub and a release zip; test HTTPS before launch |
| R-2 | Wrong or misleading translation | Medium | Medium | Student reviews all three languages; key-parity test |
| R-3 | Oversharing personal data (phone, car details, grades) | Medium | High | Data classification table; phone only behind login |
| R-4 | AI-generated false claims or invented facts | Medium | High | Every fact traced to the student's own answers; review pass |
| R-5 | Spam or abuse of the contact form | High | Low | Honeypot, rate limit, server-side validation, CSRF |
| R-6 | Brute-force login or session theft | Medium | High | Hashed passwords, rate limit, secure cookies, HTTPS |
| R-7 | Lost source files | Low | High | Git history on GitHub, tagged release zip |

## 5. Exclusions (not built)

Blog or CMS, email notifications (mail is disabled on the host), comments, analytics or trackers, self-registration, payments, grades/GPA, the service price list from the old website, private photos of other people, extra languages beyond kk/ru/en.

## 6. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The Home page shows the name, photo, a short introduction and links to every section. | Must |
| FR-02 | Every page has a language switcher (Қазақша / Русский / English) that opens the same page in the chosen language. | Must |
| FR-03 | The root URL sends a first-time visitor to the language from the `lang` cookie, then the browser language, then Kazakh. | Should |
| FR-04 | The Education page shows KBTU (program, year of study, since 2024), School-lyceum No. 119 in Almaty (2013–2024) and the UNT result. | Must |
| FR-05 | The Courses page lists 17 KBTU courses in three groups, each with a short accurate description. | Must |
| FR-06 | The Projects page lists projects with a description, year, role and a link only when the link is safe to publish. | Must |
| FR-07 | The Life page shows hobbies and achievements; the Plans page shows short- and long-term career plans. | Must |
| FR-08 | The Contact page shows public links (Telegram, GitHub) and a contact form (name, email, message, consent) with validation messages in the page language; valid messages are stored in the database. | Must |
| FR-09 | The Privacy page explains what data is collected, why, for how long, and how to ask for deletion. | Must |
| FR-10 | Users with an account can log in and log out; there is no public registration. | Must |
| FR-11 | The private area is shown only to logged-in users: both roles see private contact details; only the owner sees and deletes inbox messages. | Must |
| FR-12 | Unknown URLs return a 404 page, forbidden actions a 403 page and server errors a 500 page, each in the current language with a link home. | Must |
| FR-13 | A theme button switches between light and dark mode; the default follows the system setting. | Could |

## 7. Non-functional requirements

| ID | Category | Requirement | How it is measured |
|---|---|---|---|
| NFR-01 | Responsiveness | Pages work from 320 px to 1920 px wide with no horizontal scrolling; the menu collapses into a button below 760 px. | Automated viewport tests at 375 px and 1280 px |
| NFR-02 | Usability | Any main page is one click away from any other page; the same terms are used for the same thing in each language. | Navigation test; translation review |
| NFR-03 | Accessibility | WCAG 2.1 AA target: landmarks, skip link, one `h1`, alt text, form labels, visible focus, contrast ≥ 4.5:1, keyboard use, `prefers-reduced-motion`. | Automated checks plus a manual keyboard test |
| NFR-04 | Privacy | No third-party requests; the phone number appears only after login; IP addresses are stored only as salted hashes; messages older than 180 days are deleted automatically. | Network request test; code review |
| NFR-05 | Security | HTTPS only; `password_hash` (bcrypt); prepared statements; CSRF tokens; escaped output; HttpOnly + Secure + SameSite cookies; 5 failed logins per 15 minutes then a lock; security headers; no secrets in Git. | Security tests; header check; `git grep` for secrets |
| NFR-06 | Performance | Home page under 300 KB in total; no framework; CSS and JS under 30 KB together. | Transfer-size test |
| NFR-07 | Maintainability | All text in one JSON file per language with identical keys; one template per page; PHP lint clean; one command runs all tests; AGENTS.md explains the conventions. | Key-parity test; `php -l` |
| NFR-08 | Reliability | Public pages work even if the database is down; errors are logged, not shown; source backed up in GitHub and a release zip. | Database-down test |
| NFR-09 | Internationalisation | UTF-8 everywhere; correct `lang` on `<html>`; `hreflang` links; Kazakh letters (ә ғ қ ң ө ұ ү һ і) display correctly. | Automated check on every page |

## 8. User stories and acceptance criteria

**US-01** As a recruiter, I want to see who Anuar is on the first screen, so that I can quickly decide whether to read more.
- **AC-01** Given I open the Home page, when it loads, then I see his name, a photo with alt text, a short introduction and links to all sections.

**US-02** As a Kazakh- or Russian-speaking visitor, I want to switch the language on any page, so that I can read in my language without getting lost.
- **AC-02** Given I am on `/en/courses`, when I choose “Қазақша”, then `/kk/courses` opens with navigation, headings and text in Kazakh and `<html lang="kk">`.
- **AC-03** Given my browser language is Russian and I have no `lang` cookie, when I open the site root, then I am redirected to `/ru/`; given I chose English before, then I am redirected to `/en/`.

**US-03** As the teacher, I want to read accurate education and course information, so that I can assess the content requirements.
- **AC-04** Given I open Education, then KBTU (program and year), School-lyceum No. 119 (2013–2024) and the UNT score are shown.
- **AC-05** Given I open Courses, then all 17 courses appear, each with a name and a description in the current language.

**US-04** As a visitor on a phone, I want a layout that fits my screen, so that I can read and navigate comfortably.
- **AC-06** Given a 375 px wide screen, when I open any page, then there is no horizontal scrolling and the Menu button opens and closes the navigation.

**US-05** As a visitor, I want to send Anuar a message without seeing his phone number or email, so that we can talk safely.
- **AC-07** Given the form is empty or the email is invalid, when I submit, then error messages appear next to the fields in the current language and nothing is saved.
- **AC-08** Given valid input and consent, when I submit, then I see a success message and the message is stored.
- **AC-09** Given I have sent 3 messages in the last 10 minutes, or the hidden honeypot field is filled, when I submit, then the message is not stored.

**US-06** As the owner, I want to log in and read my messages, so that only I can see them.
- **AC-10** Given wrong credentials, when I log in, then a generic error appears; after 5 failures in 15 minutes, further attempts are blocked even with the right password.
- **AC-11** Given correct owner credentials, when I log in, then I see the private area with private contact details and the inbox, and I can delete a message.
- **AC-12** Given I am not logged in, when I open `/en/private` directly, then I am redirected to the login page and no private data is in the response.

**US-07** As the teacher with a reviewer account, I want to verify the protected area, so that I can check real access control without reading visitors' messages.
- **AC-13** Given I log in as reviewer, when I open the private area, then I see private contact details but no inbox, and inbox actions return 403.

**US-08** As a visitor, I want to know how my data is used, so that I can decide whether to send a message.
- **AC-14** Given I open Privacy (linked in the footer and next to the form), then I see what is collected, why, how long it is kept and how to ask for deletion, in the current language.

**US-09** As a visitor who followed a broken link, I want a helpful error page, so that I am not stuck.
- **AC-15** Given I open `/en/unknown-page`, then I get HTTP 404 and a page in English with a link to Home.

## 9. Prioritised backlog and iterations

| ID | Backlog item | Covers | Priority | Iteration |
|---|---|---|---|---|
| B-01 | Front controller, routing, config, error handling | FR-12, NFR-08 | Must | 1 |
| B-02 | Content JSON (kk/ru/en) and language switcher | FR-02, FR-03, NFR-09 | Must | 1 |
| B-03 | Public pages: Home, Education, Courses, Projects, Life, Plans | FR-01, FR-04–FR-07 | Must | 1 |
| B-04 | Responsive layout and mobile menu | NFR-01, NFR-02 | Must | 1 |
| B-05 | Contact form with validation and storage | FR-08 | Must | 1 |
| B-06 | Privacy page | FR-09, NFR-04 | Must | 1 |
| B-07 | Authentication, sessions, rate limit, setup script | FR-10, NFR-05 | Must | 1 |
| B-08 | Private area, roles, inbox | FR-11 | Must | 1 |
| B-09 | Automated test suite mapped to acceptance criteria | NFR-07 | Must | 2 |
| B-10 | Accessibility pass (labels, focus, contrast, skip link) | NFR-03 | Must | 2 |
| B-11 | Agentic code review and fixes | NFR-05, NFR-07 | Must | 2 |
| B-12 | Security headers, HTTPS redirect, secrets check | NFR-05 | Must | 2 |
| B-13 | Theme switch and animations | FR-13 | Could | 2 |
| B-14 | Deployment to InfinityFree and launch checks | Definition of done | Must | 2 |
| B-15 | Extra language, blog, email notifications | — | Won't (this release) | — |

**Iteration 1 (Checkpoint #03 · prototype):** an AI coding agent generated the first version from these requirements and the design document (see `docs/ai/`).
**Iteration 2 (Checkpoint #04 · quality):** tests, debugging, refactoring, agentic code review and the fixes that came from it.

## 10. Checkpoint log

Fill in the teacher's feedback after each checkpoint meeting.

| Checkpoint | Date | Teacher feedback | What changed afterwards |
|---|---|---|---|
| #01 Requirements approval | | | |
| #02 Design approval | | | |
| #03 Prototype review | | | |
| #04 Quality review | | | |
| #05 Launch review | | | |

# 2 · Content, privacy and ethical review

## 1. Content inventory (all three languages)

Every text item lives in `public/app/content/{kk,ru,en}.json` under the same key. The key-parity test fails if any language is missing a key.

| Page | Content items | kk | ru | en | Source of the facts |
|---|---|---|---|---|---|
| All pages | Site name, role line, skip link, menu, 7 navigation labels, language switcher, theme button, footer (rights, privacy, login/logout, source code) | ✓ | ✓ | ✓ | Owner's answers (4 Dec 2026) |
| All pages | `<title>` and meta description per page | ✓ | ✓ | ✓ | Written for this site |
| Home | Greeting, lead, short text, photo alt text, 6 section links | ✓ | ✓ | ✓ | Owner's answers |
| Education | KBTU (program, 3rd year, since 2024), School-lyceum No. 119 (Almaty, 2013–2024), UNT 137/140 | ✓ | ✓ | ✓ | Owner's answers |
| Courses | 17 course names + descriptions in 3 groups | ✓ | ✓ | ✓ | Course list from the owner; descriptions written for this site from standard course content — **owner must confirm** |
| Projects | This website; «Ертегілер әлемі»; earlier personal website (2021–2023, linked) | ✓ | ✓ | ✓ | Owner's answers; public pages of both websites |
| Hobbies | Physics/astronomy videos, gym, UNT, first car at 19, websites and video editing since 2021 | ✓ | ✓ | ✓ | Owner's answers; the owner's earlier website |
| Plans | Finish bachelor's; data analyst at an IT company; later move abroad | ✓ | ✓ | ✓ | Owner's answers |
| Contact | Telegram, GitHub, form labels, consent text, success message | ✓ | ✓ | ✓ | Owner's answers |
| Contact form | 10 validation and error messages | ✓ | ✓ | ✓ | Written for this site |
| Privacy | 6 sections | ✓ | ✓ | ✓ | Matches the code behaviour |
| Login, Private | Labels, errors, roles, inbox labels | ✓ | ✓ | ✓ | Written for this site |
| Error pages | 404, 403, 500 title + text + link | ✓ | ✓ | ✓ | Written for this site |

## 2. Assets: source and owner

| Asset | File | Source | Owner / licence | Permission |
|---|---|---|---|---|
| Portrait photo | `assets/img/anuar-320/640.(jpg/webp)` | Provided by the owner on 4 Dec 2026, resized and cropped for the web | © Anuar Zholdybayev | Owner chose to publish it (answer 11) |
| Favicon “AZ” monogram | `assets/img/favicon.svg` | Made for this project | Own work, MIT | — |
| Icons | none | No icon library is used; links are text | — | — |
| Certificates | none | No certificate scans are published | — | — |
| External links | GitHub, Telegram, «Ертегілер әлемі» | Owner's own accounts and project | — | Owner provided the links |

## 3. Classification of personal details

| Detail | Class | Where it appears | Reason |
|---|---|---|---|
| Full name | Public | Everywhere | Needed for a personal website |
| Portrait photo | Public | Home | Owner's choice |
| University, program, year | Public | Education, Home | Core content |
| School name, city, years | Public | Education | Required content |
| UNT score (137/140) | Public | Education, Hobbies | Owner's choice, achievement |
| Courses | Public | Courses | Required content |
| Hobbies, plans | Public | Hobbies, Plans | Required content |
| First car bought at 19 (model) | Public | Hobbies | Owner's choice |
| Telegram handle, GitHub handle | Public | Contact | Chosen contact method |
| Phone number | **Private** on this site | Private area only (stored in `config.php`, not in Git). The separately hosted earlier website still shows it (see below) | Not needed by the public on this site; prevents scraping and spam calls |
| Visitors' names, emails, messages | **Private** | Inbox, owner only | Visitors' personal data |
| Grades / GPA | Omitted | — | Not needed; owner did not ask to publish |
| Date of birth, home address, ID numbers | Omitted | — | Not needed, high risk |
| Car year, engine, plate number | Omitted | — | Unnecessary detail |
| Instagram, VK, WhatsApp from the old website | Omitted | — | Personal social accounts; WhatsApp shows the phone number |
| Prices and service list from the old website | Omitted | — | Out of scope; services are not offered now |
| Statistics from the old website (lines of code, number of projects) | Omitted | — | Cannot be verified (risk of false claims) |
| Link to the earlier website (zholdybayev.github.io/com) | Public | Projects | Owner's choice. That older page shows the owner's phone number; the owner decided to keep it there |

**Other people:** the site names no other person. If the «Ертегілер әлемі» project had other authors, they must be credited and asked before the project is shown as the owner's work.

## 4. Privacy and ethical risk assessment

| Risk | What could go wrong | Control in this project | Remaining risk |
|---|---|---|---|
| Oversharing | Phone number, exact car data, grades or location details make the owner easy to target | Classification table above; on this site the phone is only behind login; no address, birth date or grades | Medium: the linked earlier website shows the phone number by the owner's choice |
| Copyright | Using photos, icons or text that belong to someone else | Only the owner's own photo and text; no icon packs or stock images; MIT licence for code, "all rights reserved" for text and photo | Low |
| False claims | AI writes achievements or skills the owner does not have | Every fact comes from the owner's answers; course descriptions describe course topics, not personal grades; unverified numbers from the old site were removed; the owner reviews all text before launch | Medium until reviewed |
| Bias in generated text | AI text sounds boastful, stereotyped or uneven between languages | Neutral, factual wording; the same facts in all three languages; translation review by the owner (native Kazakh/Russian) | Low |
| Account security | Hosting, GitHub or site accounts are taken over | Unique long passwords and two-factor login for GitHub and InfinityFree; no passwords in the repository or the report; reviewer account is separate from the owner account and cannot read messages | Medium (depends on the owner) |
| Visitors' data | Messages leak or are kept forever | Owner-only inbox, hashed IPs, 180-day automatic deletion, privacy statement | Low |

## 5. Contact method

Public contact uses Telegram (`@anuarzholdybaev`), GitHub (`@zholdybayev`) and the on-site form. The form does not reveal any email address or phone number. The phone number is visible only to logged-in users.

# 3 · Software design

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

## 9. Diagrams and wireframes

![Sitemap (Mermaid source: docs/diagrams/sitemap.mmd)](../images/sitemap.png)

![Low-fidelity wireframe: desktop home page](../images/wireframe-desktop-home.png)

![Low-fidelity wireframe: mobile home page, menu closed and open](../images/wireframe-mobile-home.png)

![Sequence diagram: owner login and inbox (Mermaid source: docs/diagrams/sequence-login.mmd)](../images/sequence-login.png)

![Component diagram (Mermaid source: docs/diagrams/components.mmd)](../images/components.png)

# 4 · Vibe-coded implementation

## 4.1 Workflow

| Step | What happened | Evidence |
|---|---|---|
| 1. Requirements and design first | FR/NFR, user stories, acceptance criteria, sitemap, architecture and design decisions were written **before** any code was generated. | Commit `0ee9078`, `docs/01-requirements.md`, `docs/03-design.md` |
| 2. Content first | All text for the site was written into `en.json`, then `ru.json` and `kk.json`, with identical keys. | Commits `0ee9078`, `f8d6559` |
| 3. Context-engineered prompt | One prompt gave the coding agent the requirement IDs, the design, the repository map, the hosting limits, security rules, a list of files to build and a "done" checklist. | `docs/ai/E2-implementation-prompt.md` (exchange E2) |
| 4. First usable output | The coding agent (Claude, general-purpose sub-agent) produced 31 files; they were committed **unchanged** as iteration 1. | Commit `d89e4a6`, `docs/ai/E2-implementation-response.md` |
| 5. Tests | The same agent wrote 28 automated tests from the acceptance criteria; all passed. | Commit `e29e675`, exchange E3 |
| 6. Manual testing → debugging | Exploratory testing with curl and a phone-sized browser found 5 defects the tests did not cover; they were fixed with regression tests. | Commit `6531697`, exchange E4 |
| 7. Independent review → refactoring | A second, fresh agent reviewed the code; findings were verified and accepted, corrected or rejected. | Section 7, exchanges E5–E6 |

## 4.2 Exact initial prompt and first usable output

The exact initial prompt (1,207 words) is reproduced in full in `03_AI_Evidence.pdf`, exchange E2, and in `docs/ai/E2-implementation-prompt.md`. Its structure:

1. **Sources of truth:** AGENTS.md, requirements, design, `en.json`.
2. **Context:** InfinityFree limits (PHP 8.3, MyISAM, no `mail()`, no SSH, HTTPS proxy), local SQLite, "the student must explain every line".
3. **Files to build:** exact list of 31 files.
4. **Functional details:** routes, cookies, validation limits, rate limits, roles, error pages, security headers.
5. **Visual design:** minimal style, contrast, mobile menu, reduced motion.
6. **Definition of done:** lint, curl every route, test contact and login, delete local secrets, do not run git.

The first usable output is git commit `d89e4a6` ("feat: first version generated by AI coding agent (iteration 1)"), stored without manual edits so it can be compared with the final release.

## 4.3 Inspection of the generated code

| Check | Command / method | Result |
|---|---|---|
| Unused code | Every `function` name searched for at least one call | No unused functions |
| Placeholder text | `grep -i "lorem\|todo\|fixme"` in `public/` | None (one documented `sqlXXX` example inside `config.example.php`, which is not shown to visitors) |
| Fabricated claims | Every sentence in the JSON files compared with the owner's answers | Unverifiable numbers from the old website (lines of code, number of projects) were **not** used |
| Exposed secrets | `git grep` for passwords, secrets and tokens | None; `config.php` is ignored by Git; the phone number lives only in `config.php` |
| Dependencies | Looked for `package.json`, `composer.json`, CDN links | None at runtime; the only third-party tools (Playwright, Mermaid CLI) are used for testing and diagrams on the developer machine |
| Syntax | `php -l` on all PHP files | Clean (test T-22) |

## 4.4 Code structure

- **Semantic HTML:** `header`, `nav` (with `aria-label`), `main`, `footer`, `section` with headings, lists for lists, `picture` with WebP and JPEG, real `<form>` elements with `<label>`.
- **Maintainable CSS:** one file `style.css`, CSS custom properties for colours and spacing, a light and a dark set of variables, mobile rules in one media query, no inline styles.
- **JavaScript only where needed:** `theme.js` (sets the theme before the first paint), `main.js` (menu button, theme button, form validation messages in the page language, delete confirmation). The site works without JavaScript.
- **PHP:** a front controller with a route table, small function libraries (`i18n`, `http`, `view`, `db`, `csrf`, `auth`, `contact`) and one template per page.
- **Content separated from presentation:** templates contain no visitor-facing text; every string comes from `content/{lang}.json` through `t('key')`.

| Folder / file | Lines | Purpose |
|---|---|---|
| `public/index.php` | ≈ 215 | Routing and page handlers |
| `public/app/lib/*.php` | ≈ 660 | Seven small libraries |
| `public/app/templates/**` | ≈ 450 | Layout and 13 page templates |
| `public/assets/css/style.css` | ≈ 680 | All styles |
| `public/assets/js/*.js` | ≈ 200 | Theme, menu, validation, confirmation |
| `public/app/content/*.json` | 3 × ≈ 230 keys | All text in three languages |
| `tests/run_tests.py` | ≈ 1,300 | 33 automated tests |

# 5 · Multilingual and accessible experience

## 5.1 Three complete language versions

| Item | kk | ru | en | Where |
|---|---|---|---|---|
| All page text (8 public pages) | ✓ | ✓ | ✓ | `content/*.json → pages.*` |
| Navigation labels, buttons, footer, skip link | ✓ | ✓ | ✓ | `site.*`, `nav.*` |
| Form labels and 10 validation/error messages | ✓ | ✓ | ✓ | `form.*` |
| Login, private area, inbox labels, delete confirmation | ✓ | ✓ | ✓ | `pages.login.*`, `pages.private.*` |
| 404 / 403 / 500 pages | ✓ | ✓ | ✓ | `errors.*` |
| Page metadata: `<title>`, meta description, photo alt text | ✓ | ✓ | ✓ | `pages.*.title`, `.description`, `photo_alt` |

The three files have the same 230 key paths and the same `{placeholders}`; test T-22 fails if one language is missing a key.

## 5.2 Switching languages without getting lost

- The language is in the address: `/kk/courses`, `/ru/courses`, `/en/courses`.
- The switcher (Қазақша · Русский · English) is in the header of **every** page, including error pages and the login and private pages, and always links to the **same page** in the other language (tests T-02, T-16).
- The page structure, menu order and URLs are identical in all languages; only the text changes.
- The first visit to `/` uses the `lang` cookie, then the browser language, then Kazakh (T-03). Capitalised codes such as `/EN/` are redirected to `/en/` (T-31).

## 5.3 Consistent terminology

| Concept | Kazakh | Russian | English |
|---|---|---|---|
| University | Қазақстан-Британ техникалық университеті (ҚБТУ) | Казахстанско-Британский технический университет (КБТУ) | Kazakh-British Technical University (KBTU) |
| Program | Есептеуіш техника және бағдарламалық қамтамасыз ету | Вычислительная техника и программное обеспечение | Computer Technology and Software |
| School | № 119 мектеп-лицей | Школа-лицей № 119 | School-lyceum No. 119 |
| National test | Ұлттық бірыңғай тестілеу (ҰБТ) | Единое национальное тестирование (ЕНТ) | Unified National Testing (UNT) |
| Courses page | Пәндер | Курсы | Courses |
| Private area | Жеке бөлім | Закрытый раздел | Private area |
| Contact form | Кері байланыс формасы | Форма обратной связи | Contact form |
| Data analyst | Деректер талдаушысы | Аналитик данных | Data analyst |

## 5.4 Encoding and language declaration

- Every response is UTF-8 (`Content-Type: text/html; charset=utf-8`, `<meta charset="utf-8">`, `AddDefaultCharset UTF-8`); the MySQL connection uses `utf8mb4`.
- Every page declares `<html lang="kk|ru|en">` and has `hreflang` alternate links (T-24).
- Kazakh letters ә ғ қ ң ө ұ ү һ і are shown with the system font stack, which supports them on Windows, macOS, Android and iOS (no web font download). **Check on the deployed site:** launch check D-02.

## 5.5 Translation review

The Kazakh and Russian versions were drafted with AI assistance and must be reviewed by the owner (native Kazakh and Russian speaker) before launch. Review checklist:

- [ ] Every page read fully in Kazakh
- [ ] Every page read fully in Russian
- [ ] Course names match the official KBTU names in each language
- [ ] Error messages tried in each language (submit an empty form)
- [ ] Names and terms match the table in 5.3

## 5.6 Accessibility

| Feature | How | Test |
|---|---|---|
| Skip link | First element; Tab focuses it first, Enter moves to `<main>` | T-18 |
| Landmarks and headings | `header`, `nav`, `main`, `footer`; exactly one `h1` per page | T-18 |
| Alternative text | Photo alt text in each language | T-01, T-18 |
| Form labels and errors | Every field has a `<label>`; errors listed in a summary with links and connected to fields with `aria-describedby` | T-07, T-18 |
| Keyboard | All controls are links, buttons or form fields; visible focus outline | T-18 |
| Contrast | ≥ 4.5:1 for all text in light and dark themes (measured from computed styles) | T-18 |
| Motion | Fade-in disabled for `prefers-reduced-motion: reduce` | T-27 |
| Touch targets | Menu and theme buttons ≥ 44 × 44 px on phones | T-33 |
| Current page | `aria-current="page"` in the menu and `aria-current="true"` on the current language | T-16, T-02 |

# 6 · Testing, security and quality improvement

## 6.1 Approach

- **Automated:** `python3 tests/run_tests.py` starts a temporary copy of the site with its own SQLite database, creates the owner and reviewer accounts through `setup.php` and runs 40 tests over HTTP and in headless Chromium 158.0.8127.88 (PHP 8.3.6).
- **Proof that the tests can fail:** each test was also run against copies of the site that were broken on purpose (for example CSRF check removed, contrast lowered, rate limit raised); the matching test failed every time.
- **Manual:** exploratory testing with curl and a 375 px browser (section 6.5), a user test with another person (6.4), and launch checks on the deployed site (section 8).
- **Browser compatibility:** automated tests use Chromium (Chrome and Edge engine). Firefox and Safari are checked by hand during the user test and launch checks, because those engines are not installed in the test environment.

**Result of the last full run (2026-12-04 17:16 UTC): 40 of 40 tests passed, 0 failed.**

## 6.2 Requirements traceability

Every acceptance criterion maps to at least one automated test and its result.

| Acceptance criterion | Criterion (short) | Tests | Result |
|---|---|---|---|
| AC-01 | Given I open the Home page, when it loads, then I see his name, a photo with alt text, a short introduction an | T-01 | **PASS** |
| AC-02 | Given I am on /en/courses, when I choose “Қазақша”, then /kk/courses opens with navigation, headings and text  | T-02 | **PASS** |
| AC-03 | Given my browser language is Russian and I have no lang cookie, when I open the site root, then I am redirecte | T-03 | **PASS** |
| AC-04 | Given I open Education, then KBTU (program and year), School-lyceum No. 119 (2013–2024) and the UNT score are  | T-04 | **PASS** |
| AC-05 | Given I open Courses, then all 17 courses appear, each with a name and a description in the current language. | T-05 | **PASS** |
| AC-06 | Given a 375 px wide screen, when I open any page, then there is no horizontal scrolling and the Menu button op | T-06 | **PASS** |
| AC-07 | Given the form is empty or the email is invalid, when I submit, then error messages appear next to the fields  | T-07, T-36 | **PASS** |
| AC-08 | Given valid input and consent, when I submit, then I see a success message and the message is stored. | T-08, T-29, T-36 | **PASS** |
| AC-09 | Given I have sent 3 messages in the last 10 minutes, or the hidden honeypot field is filled, when I submit, th | T-09 | **PASS** |
| AC-10 | Given wrong credentials, when I log in, then a generic error appears; after 5 failures in 15 minutes, further  | T-10, T-34 | **PASS** |
| AC-11 | Given correct owner credentials, when I log in, then I see the private area with private contact details and t | T-11 | **PASS** |
| AC-12 | Given I am not logged in, when I open /en/private directly, then I am redirected to the login page and no priv | T-12 | **PASS** |
| AC-13 | Given I log in as reviewer, when I open the private area, then I see private contact details but no inbox, and | T-13 | **PASS** |
| AC-14 | Given I open Privacy (linked in the footer and next to the form), then I see what is collected, why, how long  | T-14 | **PASS** |
| AC-15 | Given I open /en/unknown-page, then I get HTTP 404 and a page in English with a link to Home. | T-15 | **PASS** |

| Requirement | Requirement (short) | Tests | Result |
|---|---|---|---|
| FR-01 | The Home page shows the name, photo, a short introduction and links to every section. | T-01 | **PASS** |
| FR-02 | Every page has a language switcher (Қазақша / Русский / English) that opens the same page in the chosen langua | T-02 | **PASS** |
| FR-03 | The root URL sends a first-time visitor to the language from the `lang` cookie, then the browser language, the | T-03 | **PASS** |
| FR-04 | The Education page shows KBTU (program, year of study, since 2024), School-lyceum No. 119 in Almaty (2013–2024 | T-04 | **PASS** |
| FR-05 | The Courses page lists 17 KBTU courses in three groups, each with a short accurate description. | T-05 | **PASS** |
| FR-06 | The Projects page lists projects with a description, year, role and a link only when the link is safe to publi | T-16, T-17 | **PASS** |
| FR-07 | The Life page shows hobbies and achievements; the Plans page shows short- and long-term career plans. | T-16, T-18 | **PASS** |
| FR-08 | The Contact page shows public links (Telegram, GitHub) and a contact form (name, email, message, consent) with | T-07, T-08, T-09, T-29, T-36 | **PASS** |
| FR-09 | The Privacy page explains what data is collected, why, for how long, and how to ask for deletion. | T-14 | **PASS** |
| FR-10 | Users with an account can log in and log out; there is no public registration. | T-10, T-12, T-26, T-34 | **PASS** |
| FR-11 | The private area is shown only to logged-in users: both roles see private contact details; only the owner sees | T-11, T-13, T-32, T-37 | **PASS** |
| FR-12 | Unknown URLs return a 404 page, forbidden actions a 403 page and server errors a 500 page, each in the current | T-15, T-30, T-38 | **PASS** |
| FR-13 | A theme button switches between light and dark mode; the default follows the system setting. | T-27 | **PASS** |
| NFR-01 | Responsiveness | T-06, T-27, T-33 | **PASS** |
| NFR-02 | Usability | T-16, T-17, T-31 | **PASS** |
| NFR-03 | Accessibility | T-18, T-27, T-36 | **PASS** |
| NFR-04 | Privacy | T-08, T-12, T-17, T-28, T-35 | **PASS** |
| NFR-05 | Security | T-19, T-20, T-25, T-34, T-40 | **PASS** |
| NFR-06 | Performance | T-21 | **PASS** |
| NFR-07 | Maintainability | T-22, T-30, T-39 | **PASS** |
| NFR-08 | Reliability | T-23, T-38 | **PASS** |
| NFR-09 | Internationalisation | T-24 | **PASS** |

## 6.3 Test log

| ID | Verifies | What is checked | Result |
|---|---|---|---|
| T-01 | AC-01 | Home page in kk/ru/en shows the name, a photo with alt text, the introduction and links to all 6 sections | **PASS** |
| T-02 | AC-02 | Language switcher opens the same page in the chosen language (en→kk and ru→en on Courses) | **PASS** |
| T-03 | AC-03 | Root / redirects by lang cookie, then browser language, then Kazakh | **PASS** |
| T-04 | AC-04 | Education shows KBTU (programme and year), School-lyceum No. 119, 2013 — 2024 and the UNT score 137 in every language | **PASS** |
| T-05 | AC-05 | Courses shows all 17 courses with name and description in every language | **PASS** |
| T-06 | AC-06, NFR-01 | No horizontal scrolling at 375×812 and 1280×800 on every public page; at 375 px the Menu button opens and closes the navigation | **PASS** |
| T-07 | AC-07 | Empty or invalid contact form: messages in the page language (with JavaScript), HTTP 422 for a direct POST (without JavaScript); nothing stored | **PASS** |
| T-08 | AC-08, NFR-04 | A valid message (browser, Russian page) shows the success message and adds exactly one row; the IP is stored only as a hash | **PASS** |
| T-09 | AC-09 | Honeypot filled → nothing stored; the fourth valid message within 10 minutes → rate-limit message, nothing stored | **PASS** |
| T-10 | AC-10 | Wrong password → generic error; after 5 failures the correct password is rejected with the lock message | **PASS** |
| T-11 | AC-11 | Owner login shows the phone and the inbox; deleting a message removes it | **PASS** |
| T-12 | AC-12, NFR-04 | Anonymous GET /{lang}/private → 303 to the login page; the response contains no private data | **PASS** |
| T-13 | AC-13 | Reviewer sees the phone but no inbox; POST /en/private/delete → 403 and nothing is deleted | **PASS** |
| T-14 | AC-14 | Privacy page is linked in the footer and next to the form; all its sections are shown in every language | **PASS** |
| T-15 | AC-15, FR-12 | Unknown page → 404 in the current language with a link home; unknown language → 404 in English | **PASS** |
| T-16 | NFR-02 | Every navigation link on every page returns 200; the current item has aria-current="page" | **PASS** |
| T-17 | NFR-04, NFR-02 | Every internal link and asset on every page returns 200; no request goes to another origin | **PASS** |
| T-18 | NFR-03 | Accessibility on every page: html lang, one h1, alt texts, labels, skip link first in Tab order, landmarks, contrast ≥ 4.5:1 in light and dark theme | **PASS** |
| T-19 | NFR-05 | Security headers on every response; app/ files are not served; session cookie HttpOnly + SameSite=Lax (+ Secure, HSTS over HTTPS) | **PASS** |
| T-20 | NFR-05 | POSTs without a valid CSRF token are rejected and change nothing (contact, login, delete, logout) | **PASS** |
| T-21 | NFR-06 | Home page transfer size < 300 KB (desktop and phone); CSS + JS < 30 KB | **PASS** |
| T-22 | NFR-07 | kk/ru/en JSON files have identical keys (and the same {placeholders}); php -l is clean and every PHP file declares strict_types | **PASS** |
| T-23 | NFR-08 | With a broken database: public pages still work; a contact POST shows form.error_generic without SQL details; the error is logged | **PASS** |
| T-24 | NFR-09 | UTF-8 everywhere (Content-Type charset, <meta charset>), correct html lang, Kazakh letters ә ғ қ ң ө ұ ү і shown | **PASS** |
| T-25 | NFR-05 | setup.php refuses a missing or wrong token, locks itself once accounts exist, and passwords are stored as bcrypt hashes | **PASS** |
| T-26 | FR-10 | Logout (POST + CSRF) ends the session; GET /logout and registration pages do not exist | **PASS** |
| T-27 | FR-13, NFR-03, NFR-01 | Theme follows the system, the button switches and remembers it; fade-in is off with reduced motion; without JavaScript the menu stays visible | **PASS** |
| T-28 | NFR-04 | Retention: messages older than 180 days are deleted when the owner opens the inbox; failed-login records older than 24 hours are deleted on the next login attempt | **PASS** |
| T-29 | AC-08 (DEF-01) | The success message appears once, only after a real send: not for a ?sent=1 link, not after a reload; the honeypot gets the identical response | **PASS** |
| T-30 | FR-12, NFR-07 (DEF-02) | /favicon.ico is a real icon (200, ICO) and /robots.txt allows public pages but disallows setup.php, login and private URLs | **PASS** |
| T-31 | NFR-02 (DEF-03) | Language codes typed in capitals redirect (301) to the lowercase URL with the query string; unknown languages still give 404 | **PASS** |
| T-32 | FR-11 (DEF-04) | Delete asks for confirmation in the page language (Cancel keeps the message, OK deletes it); without JavaScript the form still deletes | **PASS** |
| T-33 | NFR-01 (DEF-05) | At 375 px the header is ≤ 160 px with Menu on the same row as languages and theme; Menu and theme buttons ≥ 44×44 px; no horizontal scrolling at 320 px | **PASS** |
| T-34 | AC-10, NFR-05 (R-02) | Login lock under parallel requests: 10 sessions at once with a wrong password → at most 5 passwords are checked | **PASS** |
| T-35 | NFR-04 (R-01) | One clean-up on every form/login use: messages > 180 days deleted, IP hash removed after 10 minutes, login records > 24 h deleted | **PASS** |
| T-36 | NFR-03, AC-07, AC-08 (R-03) | After a page load with a server message (login error, contact success), keyboard focus is on that message | **PASS** |
| T-37 | FR-11 (R-05) | Deleting a message that no longer exists shows 'already deleted'; a ?deleted=1 link shows no notice | **PASS** |
| T-38 | FR-12, NFR-08 (R-06) | A fatal PHP error (memory exhausted in a template) gives the translated 500 page, not a blank page | **PASS** |
| T-39 | NFR-07 (R-07) | The footer 'Source code' link comes from site.source_url on every page, not from the first project | **PASS** |
| T-40 | NFR-05 (R-04) | Production safety: outside the local PHP server dev mode is off and cookies are Secure even if config says env=dev; example config defaults to prod + https; setup.php refuses a non-https base_url | **PASS** |

Full evidence for every test (measured values, URLs, counts) is in `docs/testing/results.md`.

## 6.4 Manual user test (with another person)

The automated tests cannot judge whether a real person understands the site. Ask a friend to do these tasks on **their own phone** on the deployed site, without help, and write down what happened. Fill in the table after the session (add a photo or screenshot as evidence).

Tester: ____________________ (first name only, with their permission) · Date: ____________ · Device / browser: ____________________

| ID | Task for the tester | Expected | What happened | Pass? |
|---|---|---|---|---|
| U-01 | Open the site and say in one sentence who the owner is | Understands within 30 seconds | | |
| U-02 | Switch to Russian, then to Kazakh, on the Courses page | Stays on Courses | | |
| U-03 | Find the name of the owner's school | Finds it via Education | | |
| U-04 | Find one project and open its link | Opens the project | | |
| U-05 | Send a message with a wrong email, then fix it and send | Sees an error in the page language, then the success message | | |
| U-06 | Turn on dark mode, reload the page | Dark mode is kept | | |
| U-07 | Find how the site uses personal data | Finds the Privacy page | | |
| U-08 | Any confusing words or broken text in Kazakh or Russian? | None | | |

Defects found in this session go into the defect log (6.5) with IDs DEF-10 and higher.

## 6.5 Defect log

| ID | Found by | Defect | Fix | Regression test | Status |
|---|---|---|---|---|---|
| DEF-01 | Manual exploratory test | `/contact?sent=1` showed "message sent" without sending | One-time session message | T-29 | Fixed |
| DEF-02 | Manual exploratory test | `/favicon.ico` and `/robots.txt` returned 404 pages | Added both files | T-30 | Fixed |
| DEF-03 | Manual exploratory test | `/EN/` returned 404 | 301 to lowercase | T-31 | Fixed |
| DEF-04 | Code reading | Inbox delete had no confirmation | Confirmation dialog in the page language | T-32 | Fixed |
| DEF-05 | Manual test at 375 px | Header used 219 px of a 812 px screen | Menu moved next to the switcher; header 118–138 px | T-33 | Fixed |

The defects found in the agentic code review are listed in section 7.3.

## 6.6 Security and dependability review

| Area | Implementation | Verified by |
|---|---|---|
| HTTPS | `.htaccess` redirects HTTP to HTTPS (also behind the InfinityFree proxy via `X-Forwarded-Proto`); HSTS header over HTTPS; cookies `Secure` over HTTPS | T-19 locally; launch checks D-01, D-09 |
| Input validation | Server-side length and email validation mirrors the browser checks; 422 with messages in the page language | T-07 |
| Output escaping | Every dynamic value goes through `e()` (`htmlspecialchars`); messages containing HTML are shown as text | T-11 |
| SQL injection | Only PDO prepared statements | Code review (section 7) |
| CSRF | Token in every POST form, checked with `hash_equals` | T-20 |
| Secret handling | Database password, app secret, setup token and phone number only in `config.php` (ignored by Git, denied over HTTP) | T-19, `git grep` |
| Authentication | bcrypt hashes, generic error, 5 failures per 15 minutes then lock, new session ID after login, 30-minute idle timeout, owner/reviewer roles | T-10, T-11, T-13, T-25, T-26 |
| Spam | Honeypot field, 3 messages per 10 minutes per hashed IP | T-09 |
| Graceful failure | Database down → public pages still work, form shows a friendly message, details only in the log | T-23 |
| Privacy | No third-party requests; hashed IPs; 180-day message retention; 24-hour login-attempt retention | T-17, T-08, T-28 |
| Backup of source files | Git history in the GitHub repository, tagged release `v1.0`, release zip kept by the owner | Section 8 |

### Threat model summary

**Assets:** owner and reviewer accounts, visitors' messages, the owner's phone number, configuration secrets.
**Attackers:** automated bots (spam, password guessing), curious visitors trying URLs, someone who steals a session cookie on an insecure network.
**Out of scope:** attacks on the hosting provider itself, denial of service, a compromised owner device.
**Residual risks:** the login lock counts failures per IP address and username, so an attacker with many IP addresses is slowed only by bcrypt and the password length (use a long, unique owner password); if the hosting proxy hides real visitor IP addresses, all visitors share one rate-limit counter (checked after deployment, launch check D-05).

# 7 · Repository, AI workflow and agentic code review

## 7.1 Repository

- Public repository: `https://github.com/zholdybayev/personal-website`. It contains the complete source, `README.md`, `AGENTS.md`, `LICENSE` (MIT for code, all rights reserved for text and photo), the Mermaid diagram sources in `docs/diagrams/`, the tests and all evidence in `docs/`.
- `AGENTS.md` gives AI agents the scope, a repository map, the commands (run, lint, test), the conventions (no inline JS, text only in JSON, `e()` escaping, prepared statements, CSRF) and the acceptance rule: all tests pass and the related AC still holds.
- Secrets are not in the repository: `public/app/config.php` is in `.gitignore`; `git grep` finds no passwords, tokens or the phone number.

Commit history (one commit per stage, so the history shows the process):

| Commit | Date | Message |
|---|---|---|
| `0ee9078` | 2026-12-04 02:00 | docs: requirements baseline, design, content (en) and agent instructions |
| `f8d6559` | 2026-12-04 02:21 | docs: kk/ru content, privacy review, diagrams, wireframes, deployment guide |
| `d89e4a6` | 2026-12-04 02:21 | feat: first version generated by AI coding agent (iteration 1) |
| `e29e675` | 2026-12-04 02:34 | test: automated suite of 28 tests mapped to acceptance criteria (all pass) |
| `6531697` | 2026-12-04 02:44 | fix: defects from manual exploratory testing (DEF-01..DEF-05) |
| `62c803c` | 2026-12-04 03:00 | docs: agentic code review report and verified decisions (E5 prompt, E6) |
| `cb23abd` | 2026-12-04 22:16 | refactor: apply verified review findings (iteration 2) |
| `1a9a53f` | 2026-12-04 22:19 | docs: report and AI evidence sources, build scripts, deployment notes |
| `8f210fa` | 2026-12-04 22:19 | docs: rebuild report with final history |

## 7.2 AI exchanges

| ID | Purpose | Tool and model | Sent by → to | Result | Evidence |
|---|---|---|---|---|---|
| E1 | Planning | Claude app, Claude Opus 5.5 | Student → Claude | Brief, checklist of minimum numbers, 15 questions; student's answers became the requirements | `03_AI_Evidence.pdf` E1 |
| E2 | Implementation | Claude sub-agent (general-purpose); model not shown in the interface | Main Claude session (from the student's requirements) → coding agent | First version: 31 files, all routes, login, contact form | E2, commit `d89e4a6` |
| E3 | Testing | Same coding agent | Main session → coding agent | 28 automated tests mapped to AC/NFR; mutation check with 7 deliberately broken copies | E3, commit `e29e675` |
| E4 | Debugging | Same coding agent | Main session (5 defects from manual testing) → coding agent | Root causes with file:line, fixes, regression tests T-29–T-33 | E4, commit `6531697` |
| E5 | Refactoring | Coding agent (stopped by a usage limit) → main Claude session | Main session → coding agent | One clean-up function, one-time notices, safer configuration; tests T-34–T-40 | E5, commit `cb23abd` |
| E6 | Review | Fresh Claude sub-agent that had not seen the code being written | Main session → reviewer agent | 8 findings (3 Medium, 5 Low) | E6, section 7.4 |
| E7 | Debugging on the deployed site | Claude app, Claude Opus 5.5 | Student (with the server error log) → Claude | Cause found: empty `app_secret` in `config.php` | E7, section 8.1 |

## 7.3 Context engineering

Instead of short prompts like "make me a website", every prompt gave the agent:

1. **Requirements with IDs:** FR-01–FR-13, NFR-01–NFR-09, AC-01–AC-15, so code and tests could name what they implement.
2. **A repository map** and the list of files to create or change.
3. **Constraints:** InfinityFree limits (PHP 8.3, MyISAM, no `mail()`, no SSH, HTTPS proxy), no framework, no third-party requests, "the student must be able to explain every line".
4. **Relevant files to read first:** AGENTS.md, requirements, design, content JSON, and, for the fixes, the reviewer's report.
5. **A definition of done and the reply format:** lint, run every route, run the full suite, report evidence; do not run git (commits stay under human control).
6. **Verified facts instead of opinions:** for E5, the measured results of the student's own reproduction of each finding.

## 7.4 Agentic code review: decisions

The review prompt (E6) asked a fresh agent to check the code against requirements, security, privacy, accessibility, reliability and maintainability, read-only, with file and line references and a failure scenario for each finding. Every important finding was **reproduced or tested locally before a decision**.

| Finding | Severity | Verification done by the student | Decision | Reason | Test |
|---|---|---|---|---|---|
| R-01 Data is deleted only when the site is used; IP hash kept forever | Medium | Read the code; the privacy statement promised "at the latest after 180 days" | **Accepted** | Privacy text must match the code; one clean-up function is easier to explain | T-35 |
| R-02 Login lock can be bypassed by parallel requests | Medium | Reproduced: 10 parallel sessions → 9 passwords checked (limit 5) | **Accepted** | Real weakness in a security control | T-34 |
| R-03 Screen readers do not hear server messages after a reload | Medium | Read `main.js`; focus moved only for client-side errors | **Accepted** (focus part) | Standard accessible pattern, three lines of JS | T-36 |
| R-04 A forgotten `env=dev` or http `base_url` reaches production | Low | Confirmed defaults in `config.example.php` | **Corrected** | Problem accepted, fix changed: dev mode tied to `php -S`, Secure cookies always on the host, setup refuses a non-https base_url. The reviewer's "log a warning" was replaced because nobody reads logs on free hosting | T-40 |
| R-05 "Message deleted" shown when nothing was deleted | Low | Reproduced with `?deleted=1` and id 999999 | **Accepted** | Same bug class as DEF-01 | T-37 |
| R-06 Fatal errors give a blank page | Low | Tested the reviewer's code on a copy with a forced memory error: clean 500 page | **Accepted** | FR-12 requires a translated error page | T-38 |
| R-07 Footer source link comes from the first project | Low | Read `layout.php:14` | **Accepted** | Hidden coupling between content order and footer | T-39 |
| R-08 Comment and test claim 404 for `app/` on Apache | Low | Apache authorisation runs before rewrite rules, so 403 is expected | **Accepted** | The defense explanation must match production | T-19, D-07 |
| R-02 (second part) Same race in the contact rate limit | — | Measured: 10 parallel valid messages, 3 runs → 4, 3, 3 rows (limit 3) | **Rejected** | At most one extra message; honeypot and CSRF stop simple bots; an insert-then-delete fix is harder to explain than the risk it removes | — |
| R-03 (optional) Prefix `<title>` with the message | — | Focus already moves to the message (T-36) | **Rejected** | Would add title keys for every state in three languages, and the tab title and bookmarks would change | — |

**Summary:** 7 accepted, 1 corrected, 2 rejected. Every accepted or corrected finding has a regression test, and the full suite passes 40 of 40.

# 8 · Deployment, launch evidence and reflection

## 8.1 Deployment procedure

The full step-by-step guide is in `docs/05-deployment.md`. What was done:

1. An InfinityFree account and the free subdomain `zholdybayev.fwh.is` were created. HTTPS is automatic for free subdomains.
2. A MySQL database was created in the InfinityFree control panel.
3. `htdocs/app/config.php` was written directly on the server and never committed. It contains `env = prod`, the MySQL DSN, a random 64-character `app_secret` and `setup_token`, the phone number and `base_url = https://zholdybayev.fwh.is`.
4. The contents of `public/` were uploaded to `htdocs/` with the File Manager, including both `.htaccess` files.
5. `/setup.php?token=…` was opened once to create the owner account and the reviewer test account. Opening it again shows that it is locked.
6. The launch checks below were run on the public HTTPS address. The release is tagged `v1.0` in Git.

**Problems found during deployment and how they were fixed**

| Problem | Cause | Fix |
|---|---|---|
| "This site can't be reached" | The address was typed without the domain ending; later, the new domain had not yet reached the local internet provider | Used the full address `zholdybayev.fwh.is`; waited for DNS |
| `/en/` showed InfinityFree's 404 page | The main `htdocs/.htaccess` was missing; Finder hides files that start with a dot | Created `htdocs/.htaccess` in the File Manager |
| setup.php: "Access denied … correct ?token= value" | The token in the link did not match `config.php` | Copied the token exactly from `config.php` |
| Login showed the 500 page | `app_secret` was empty; `app/data/error.log` showed "app_secret … must be at least 32 characters" (exchange E7) | Generated a secret with `openssl rand -hex 32` |

## 8.2 Launch evidence

| Item | Value |
|---|---|
| Public URL (HTTPS) | https://zholdybayev.fwh.is |
| Launch date | 5 December 2026; launch checks repeated on 6 December 2026 |
| Final commit identifier | Recorded in `04_Demo.txt` (the commit tagged `v1.0`) |
| Release tag | `v1.0` |
| Repository | https://github.com/zholdybayev/personal-website |
| Test browser | Chromium (desktop and 500 px wide window) |

| ID | Check on the deployed site | Expected | Result | Evidence |
|---|---|---|---|---|
| D-01 | Open `http://zholdybayev.fwh.is/kk/` | Redirect to `https://…` | **PASS**: the browser ended on `https://zholdybayev.fwh.is/kk/` | Address bar |
| D-02 | Pages in kk, ru and en; Kazakh letters | All open, letters correct | **PASS**: 12 page/language combinations opened with correct titles and text. Kazakh: Home, Education, Courses, Projects, Hobbies, Plans. Russian: Home, Courses. English: Home, Contact, Log in, 404. ә ғ қ ң ө ұ ү і display correctly | Figures 8.1, 8.2 |
| D-03 | Language switcher | Same page in the new language | **PASS**: on Courses, "Қазақша" opened `/kk/courses` with Kazakh text. On every page opened, the switcher links point to the same page in the other two languages | Figure 8.3 |
| D-04 | Narrow screen and Menu button | Layout fits, menu opens and closes | **PASS** at 500 px, the narrowest width of the test browser: the layout fits and Menu opens the navigation (`aria-expanded=true`) | Figures 8.4, 8.5 |
| D-05 | Contact form: validation and sending | Errors in the page language; success message | **PASS**: empty fields and `not-an-email` gave 4 English error messages. A labelled test message was accepted ("Thank you! Your message has been sent."), and focus moved to the message | Figures 8.6, 8.7 |
| D-06 | Reviewer login | Phone visible, no inbox | *(log in as `reviewer`, then write PASS or FAIL here)* | |
| D-07 | `/app/config.php` and `/app/content/en.json` | Blocked, never the file | **PASS**: `/app/config.php` showed the site's "Access denied" page (HTTP 403); `/app/content/en.json` showed the hosting's 403 page | Browser |
| D-08 | `/en/does-not-exist` | The site's 404 page | **PASS**: the "Page not found" page in English with a link home | Browser |
| D-09 | Certificate | Valid HTTPS | **PASS**: all pages loaded over HTTPS without a certificate warning | Browser |
| D-10 | Screenshots | Added below | **PASS** | Section 8.3 |

## 8.3 Screenshots of the deployed site

![Figure 8.1 · Home page in Kazakh, desktop (https://zholdybayev.fwh.is/kk/)](../images/live/d02-kk-home-desktop.png)

![Figure 8.2 · Plans page in Kazakh, desktop](../images/live/d02-kk-plans-desktop.png)

![Figure 8.3 · Courses page after switching from Russian to Kazakh](../images/live/d03-kk-courses-after-switch.png)

![Figure 8.4 · Russian home page with the menu open, 500 px wide](../images/live/d04-ru-home-menu-open-500px.png)

![Figure 8.5 · Courses page in Russian, 500 px wide](../images/live/d10-ru-courses-500px.png)

![Figure 8.6 · Contact form validation in English](../images/live/d05-en-contact-validation.png)

![Figure 8.7 · Contact form after sending a test message](../images/live/d05-en-contact-success.png)

## 8.4 Hosting limitations

- InfinityFree shows a short JavaScript browser check on the first visit. Command-line tools such as `curl` and some online validators see only that check page.
- PHP `mail()` is disabled, so messages are stored and read in the private inbox instead of being emailed.
- There are no cron jobs, so the retention clean-up runs whenever the form, the login page or the inbox is used.
- The free plan has a daily hit limit, no uptime guarantee and no SSH.
- A new domain can take some time before every internet provider can reach it.
- The rate limits rely on the visitor IP address that the hosting proxy passes on.

## 8.5 Reflection

My first prompt was the full assignment text with three words at the end: "do brief, ask questions". The answer was useful, but it also showed the first lesson of this project. The AI guessed my program and courses from earlier chats and got them wrong. It also recommended a static site without a login. I corrected the facts and chose a real login instead. That one decision changed the architecture from static pages to PHP with MySQL, and it is why design decisions DD-2 and DD-3 exist. From then on, every personal fact on the site came from my own answers.

The second change was the order of work. Before any code was generated, I wrote the requirements, the user stories with acceptance criteria and the design, and I put all the text into three JSON files. Because of this, the prompt for the coding agent could be precise. It named the files to build, the hosting limits, the security rules and a definition of done. The first version was more complete than I expected: 31 files, every route working, a login with roles and a contact form.

The most important lesson came next. The agent wrote 28 automated tests, and all of them passed. But a short session of manual testing and code reading found five defects the tests did not cover. For example, anyone could open a link that said "message sent" without sending anything, and deleting a message had no confirmation. Green tests only meant that the site did what the tests asked.

The independent review by a second agent found eight more problems. Ten parallel login requests could check nine passwords although the limit is five; I reproduced this myself before accepting it. My privacy statement also promised automatic deletion that the code did not really do, so documentation is also a claim that has to be tested. I changed one suggested fix to suit free hosting and rejected two after measuring them, because the risk was smaller than the extra complexity.

Deployment taught me that the hosting environment is part of the system. Finder hid the `.htaccess` file, so the language pages did not work at first. The setup link failed until the token matched exactly. Login failed because `app_secret` was empty, and the error log showed the cause in one line. The site never showed these errors to visitors.

What I verified myself: every review finding before deciding on it, the absence of secrets in Git, the content against my own facts, the final suite of 40 tests, and the launch checks on https://zholdybayev.fwh.is.

Some limitations remain. Automated tests ran in Chromium only. The rate limits depend on the visitor IP address that InfinityFree passes to PHP. The Kazakh and Russian texts were drafted with AI help, so small wording errors may remain.

The next improvement is content rather than code. I want to add a small data-analysis project, such as a notebook with real statistics, so the site shows evidence for my goal of becoming a data analyst. Setup.php should also refuse to run when `app_secret` is missing.
