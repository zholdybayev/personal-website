# AGENTS.md — instructions for AI coding agents

## Scope
Personal website of Anuar Zholdybayev (KBTU student) in Kazakh, Russian and English, hosted on InfinityFree (PHP 8.3, MySQL/MyISAM, Apache `.htaccess`, no `mail()`, no SSH, no Composer).
Requirements: `docs/01-requirements.md` (FR-xx, NFR-xx, US-xx, AC-xx). Design: `docs/03-design.md`. Privacy rules: `docs/02-content-privacy.md`.

## Repository map
```
public/            deployable web root (upload its contents to htdocs/)
public/app/        private PHP code, content and config (denied over HTTP)
public/app/content/{kk,ru,en}.json   all user-facing text
public/app/templates/                layout + one template per page
public/assets/                       css, js, img
tests/run_tests.py                   automated tests
docs/                                requirements, design, diagrams, AI evidence, test results
```

## Commands
```bash
php -S 127.0.0.1:8000 -t public public/index.php            # run locally: without config.php it uses dev mode + SQLite
# production: copy public/app/config.example.php to public/app/config.php on the host and fill it in (docs/05-deployment.md)
find public -name '*.php' -exec php -l {} \;                # lint
python3 tests/run_tests.py                                  # all automated tests (starts its own server)
```

## Conventions
- Plain PHP 8.3, no framework, no external packages. `declare(strict_types=1);` in every PHP file.
- UTF-8 everywhere. Every page sets `<html lang="{kk|ru|en}">`.
- **No user-facing text in PHP or HTML templates.** All text comes from `content/{lang}.json` through `t('dot.path')`. The three JSON files must have identical keys.
- Escape every dynamic value with `e()`. Database access only with PDO prepared statements.
- Every POST form has a CSRF token. Every POST handler redirects after success (Post/Redirect/Get).
- No inline `<script>` or `style=""` (Content-Security-Policy is `self` only). No CDNs, web fonts, analytics or other third-party requests.
- Secrets live only in `public/app/config.php`, which is in `.gitignore`. Never commit it. The phone number is a secret-level private detail and lives only in config.
- Keep functions small and named by what they do; the student must be able to explain every file.

## Acceptance
A change is done when `python3 tests/run_tests.py` passes, `php -l` is clean, the three JSON files have identical keys, and the related AC-xx in `docs/01-requirements.md` is still met.

## Do not
- Do not invent facts about the owner. Use only `content/*.json` and the docs.
- Do not add placeholder text such as "Lorem ipsum" or "TODO" to public pages.
- Do not weaken security controls (CSRF, rate limits, cookie flags, headers) to make a test pass.
