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
