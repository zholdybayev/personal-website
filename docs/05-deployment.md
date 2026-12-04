# 05 · Deployment to InfinityFree (step by step)

You do these steps yourself: they need your own accounts and passwords. Never write your real passwords in the repository, the report or `04_Demo.txt`.

## 1. Create the hosting account and subdomain
1. Go to infinityfree.com → **Register**. Use a long unique password and turn on two-factor login if offered.
2. In the client area: **Create Account** → choose **Free subdomain** (for example `anuar-zh.free.nf` or another free domain offered in the list) → finish.
3. Free subdomains get HTTPS automatically. Open `https://YOUR-SUBDOMAIN` after a few minutes; if the browser warns about the certificate, wait and try again later.

## 2. Create the MySQL database
1. Client area → your hosting account → **MySQL Databases** → create a database (any name, e.g. `site`).
2. Note the values shown on that page: **MySQL hostname** (like `sqlXXX.infinityfree.com`), **database name** (like `if0_12345678_site`), **username** (like `if0_12345678`) and the **password** (shown in the account details as "vPanel / MySQL password").

## 3. Prepare `config.php` on your computer
1. Copy `public/app/config.example.php` to `public/app/config.php`.
2. Fill in:
   - `env` → keep `'prod'` (development mode only works on the local PHP server anyway)
   - `db_dsn` → `'mysql:host=sqlXXX.infinityfree.com;dbname=if0_12345678_site;charset=utf8mb4'`
   - `db_user`, `db_pass` → from step 2
   - `app_secret` → a long random string (e.g. 40+ random letters and digits)
   - `setup_token` → another long random string
   - `private_phone` → your phone number (it is shown only after login)
   - `base_url` → `'https://YOUR-SUBDOMAIN'` (must start with `https://`, otherwise `setup.php` stops)
3. `config.php` is in `.gitignore`. Do not commit it and do not send it to anyone.

## 4. Upload the files
1. Client area → **File Manager** (or FileZilla: host, user and password from "FTP details").
2. Open the `htdocs` folder. Delete the default `index2.html` if it exists.
3. Upload **the contents** of `public/` into `htdocs/` (not the `public` folder itself), including the hidden files `.htaccess` and `app/.htaccess`. In FileZilla, turn on *Server → Force showing hidden files*.

## 5. Create the two accounts
1. Open `https://YOUR-SUBDOMAIN/setup.php?token=YOUR_SETUP_TOKEN`.
2. Create the **owner** account (your username and a long password; only you know it).
3. Create the **reviewer** account with the username and password written in `04_Demo.txt` (a test account for the teacher; it can see the private contact details but not the visitors' messages).
4. Open `setup.php` again: it must now say it is locked (HTTP 403). Optionally delete `setup.php` from `htdocs`.

## 6. Launch checks (record results in the report, section "Launch evidence")
| ID | Check | Expected |
|---|---|---|
| D-01 | Open `http://YOUR-SUBDOMAIN` | Redirects to `https://…` |
| D-02 | Open `/`, `/kk/`, `/ru/`, `/en/` and every page in the menu | All open; Kazakh letters ә ғ қ ң ө ұ ү і display correctly |
| D-03 | Switch language on 3 different pages | Same page opens in the chosen language |
| D-04 | Phone (real device): open Home and use the Menu button | No sideways scrolling; menu opens and closes |
| D-05 | Send a test message from the contact form | Success message; message visible in the owner inbox |
| D-06 | Log in as reviewer | Phone visible, inbox not visible |
| D-07 | Open `/app/config.php` and `/app/content/en.json` | 403 or 404, never the file contents |
| D-08 | Open `/en/does-not-exist` | Custom 404 page in English |
| D-09 | Check the padlock / certificate in the browser | Valid HTTPS |
| D-10 | Take screenshots of Home (kk, desktop), Courses (ru, mobile), Contact (en), private area | Add them to the report |

## 7. Tag the release
```bash
git tag -a v1.0 -m "Launch on InfinityFree"
git push origin main --tags
git rev-parse --short HEAD    # write this commit ID into 04_Demo.txt
```

## Known hosting limitations
- InfinityFree shows a short browser check on the first visit (it needs JavaScript and cookies). Command-line tools such as `curl` and some online validators may only see that check page.
- PHP `mail()` is disabled, so messages are stored in the database instead of being emailed.
- No cron jobs: old messages are deleted when the owner opens the inbox.
- Free hosting has daily hit limits and no uptime guarantee.
