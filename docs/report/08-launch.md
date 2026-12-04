# 8 · Deployment, launch evidence and reflection

## 8.1 Deployment procedure

The full step-by-step guide is in `docs/05-deployment.md`. Summary:

1. Create the InfinityFree account and a free subdomain (HTTPS is automatic for free subdomains).
2. Create a MySQL database; copy hostname, database name, user and password.
3. Fill in `public/app/config.php` (never committed): `env = prod`, MySQL DSN, a long random `app_secret` and `setup_token`, the phone number, `base_url = https://…`.
4. Upload the **contents** of `public/` to `htdocs/` with the File Manager or FileZilla (show hidden files so both `.htaccess` files are uploaded).
5. Open `/setup.php?token=…` once, create the owner account (private password) and the reviewer test account (credentials in `04_Demo.txt`); setup then locks itself.
6. Run the launch checks below, take screenshots, tag the release `v1.0`.

## 8.2 Launch evidence

Fill in after uploading.

| Item | Value |
|---|---|
| Public URL (HTTPS) | |
| Launch date | |
| Final commit identifier | |
| Release tag | `v1.0` |
| Repository | https://github.com/zholdybayev/personal-website |

| ID | Check on the deployed site | Expected | Result | Evidence |
|---|---|---|---|---|
| D-01 | Open `http://…` | 301 to `https://…` | | |
| D-02 | Every page in kk, ru and en; Kazakh letters | All open, letters correct | | |
| D-03 | Language switch on 3 pages | Same page, new language | | |
| D-04 | Phone: Home + Menu | No sideways scroll, menu works | | |
| D-05 | Contact form from two different networks (Wi-Fi and mobile data) | Both messages arrive; neither is rate-limited by the other (confirms the visitor IP is seen) | | |
| D-06 | Reviewer login | Phone visible, no inbox | | |
| D-07 | `/app/config.php`, `/app/content/en.json` | 403 "Access denied" page (Apache) or 404 — never the file | | |
| D-08 | `/en/does-not-exist` | Custom 404 page | | |
| D-09 | Certificate / padlock | Valid HTTPS | | |
| D-10 | Screenshots (Home kk desktop, Courses ru phone, Contact en, private area) | Added below | | |

## 8.3 Screenshots before deployment (local test server)

These screenshots were taken automatically by the test suite (Chromium, reduced motion). Replace or add the deployed-site screenshots after launch.

![Home page, Kazakh, 1280 px](../images/screens/kk-1280-home.png)

![Courses page, Kazakh, 1280 px](../images/screens/kk-1280-courses.png)

![Home page, English, 375 px](../images/screens/en-375-home.png)

![Contact page, Kazakh, 1280 px](../images/screens/kk-1280-contact.png)

![Private area (owner, test data), English, 375 px](../images/screens/en-375-private.png)

## 8.4 Hosting limitations

- InfinityFree shows a short JavaScript browser check on the first visit; command-line tools and some online validators only see that check page.
- PHP `mail()` is disabled, so messages are stored and read in the private inbox instead of being emailed.
- No cron jobs: the retention clean-up runs when the form, the login page or the inbox is used.
- Free plan: daily hit limit, no uptime guarantee, no SSH.
- The rate limits rely on the visitor IP address that the hosting proxy passes on (checked in D-05).

## 8.5 Reflection

*Draft — rewrite it in your own words before submitting; you will need to defend it.*

REFLECTION_PLACEHOLDER
