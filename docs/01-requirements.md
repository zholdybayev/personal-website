# 01 · Requirements baseline and Agile plan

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
