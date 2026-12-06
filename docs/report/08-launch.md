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

REFLECTION_PLACEHOLDER
