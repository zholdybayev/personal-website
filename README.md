# Anuar Zholdybayev — personal website

A personal website in **Kazakh, Russian and English** for a KBTU Computer Technology and Software student, built through a documented AI-assisted ("vibe-coding") workflow and hosted on **InfinityFree** over HTTPS.

- Public pages: Home, Education, Courses, Projects, Hobbies, Plans, Contact, Privacy
- Language switcher on every page (`/kk/…`, `/ru/…`, `/en/…`), same page in the other language
- Contact form stored in MySQL (InfinityFree has no `mail()`), with validation messages in all three languages
- Real authentication: owner and reviewer roles, private area, owner-only inbox
- Plain PHP 8.3 + MySQL, no framework, no third-party requests, light/dark theme

## Quick start (local)
```bash
php -S 127.0.0.1:8000 -t public public/index.php     # uses SQLite automatically in dev
# open http://127.0.0.1:8000/ ; create accounts at /setup.php?token=<setup_token from config>
python3 tests/run_tests.py                             # automated tests (needs Python Playwright + Chromium)
```

## Deploy
See [`docs/05-deployment.md`](docs/05-deployment.md): create the InfinityFree account and database, fill in `public/app/config.php`, upload the **contents** of `public/` to `htdocs/`, run `setup.php` once.

## Repository map
| Path | What |
|---|---|
| `public/` | Web root (upload its contents to `htdocs/`) |
| `public/app/content/` | All text: `kk.json`, `ru.json`, `en.json` |
| `public/app/templates/` | Layout and page templates |
| `public/app/lib/` | i18n, http, view, db, csrf, auth, contact |
| `tests/run_tests.py` | Automated tests mapped to acceptance criteria |
| `docs/01-requirements.md` | Requirements, user stories, acceptance criteria, backlog |
| `docs/02-content-privacy.md` | Content inventory, data classification, privacy and ethics |
| `docs/03-design.md` | Sitemap, architecture, language switching, storage, design decisions |
| `docs/diagrams/*.mmd` | Mermaid sources (sitemap, component diagram, login sequence diagram) |
| `docs/wireframes/` | Low-fidelity wireframes (desktop and mobile) |
| `docs/testing/` | Test results and traceability |
| `docs/ai/` | Exact prompts and responses of the AI exchanges |
| `AGENTS.md` | Instructions for AI coding agents |

## Licence
Code: MIT (see `LICENSE`). Text and photo: © 2026 Anuar Zholdybayev, all rights reserved.
