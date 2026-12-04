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
