# 7 · Repository, AI workflow and agentic code review

## 7.1 Repository

- Public repository: `https://github.com/zholdybayev/personal-website`. It contains the complete source, `README.md`, `AGENTS.md`, `LICENSE` (MIT for code, all rights reserved for text and photo), the Mermaid diagram sources in `docs/diagrams/`, the tests and all evidence in `docs/`.
- `AGENTS.md` gives AI agents the scope, a repository map, the commands (run, lint, test), the conventions (no inline JS, text only in JSON, `e()` escaping, prepared statements, CSRF) and the acceptance rule: all tests pass and the related AC still holds.
- Secrets are not in the repository: `public/app/config.php` is in `.gitignore`; `git grep` finds no passwords, tokens or the phone number.

Commit history (one commit per stage, so the history shows the process):

GIT_LOG_PLACEHOLDER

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
