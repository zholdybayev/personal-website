REFACTORING + REVIEW FIXES. An independent reviewer (a different agent) reviewed the code; its full report is in docs/ai/E6-review-response.md. The student verified the findings locally:
- R-02 reproduced: 10 parallel sessions with a wrong password → 9 passwords checked and 9 failure rows (limit 5).
- R-05 reproduced: GET /en/private?deleted=1 as owner shows "The message has been deleted." with nothing deleted.
- R-04 confirmed: config.example.php has 'env' => 'dev' and base_url http://127.0.0.1:8000.
- R-06 tested: the reviewer's register_shutdown_function code, applied to a copy with a forced memory-exhaustion error in a template, produced a clean HTTP 500 page in English (one <html>, h1 "Something went wrong").
- Contact rate-limit race (second half of R-02) measured: 10 parallel valid messages, 3 runs → 4, 3 and 3 rows stored (limit 3).

Implement exactly these decisions. Keep every change small and explainable; follow AGENTS.md; do not run git.

ACCEPTED
1. R-01 (privacy retention) — Refactor all clean-up into ONE function `purge_expired_data()` in app/lib/db.php that (a) deletes messages older than 180 days, (b) sets ip_hash = '' on messages older than 10 minutes, (c) deletes login_attempts older than 24 hours. Call it on contact POST, login POST and when the inbox is shown. Remove the old separate purge functions so there is a single place. Replace these JSON texts (same keys, all three languages):
   - pages.privacy.sections[1].paragraphs[0]
     en: "Contact form: your name, email address, message, the page language and the date. A one-way scrambled (hashed) form of your IP address is kept for 10 minutes only, to stop spam."
     ru: "Форма обратной связи: ваше имя, адрес электронной почты, сообщение, язык страницы и дата. Необратимо преобразованный (хешированный) вид вашего IP-адреса хранится только 10 минут для защиты от спама."
     kk: "Кері байланыс формасы: атыңыз, электрондық пошта мекенжайыңыз, хабарламаңыз, беттің тілі және күні. IP-мекенжайыңыздың қайтымсыз түрлендірілген (хештелген) түрі спамнан қорғау үшін тек 10 минут сақталады."
   - pages.privacy.sections[2].paragraphs[0]
     en: "Messages are used only to answer you. I delete them after answering. Messages older than 180 days and login records older than 24 hours are deleted automatically by a clean-up that runs every time the contact form, the login page or the inbox is used."
     ru: "Сообщения используются только для ответа вам. Я удаляю их после ответа. Сообщения старше 180 дней и записи о входе старше 24 часов удаляются автоматически при очистке, которая запускается каждый раз, когда используется форма обратной связи, страница входа или список сообщений."
     kk: "Хабарламалар тек сізге жауап беру үшін қолданылады. Жауап бергеннен кейін оларды өшіремін. 180 күннен ескі хабарламалар мен 24 сағаттан ескі кіру жазбалары кері байланыс формасы, кіру беті немесе хабарламалар тізімі қолданылған сайын іске қосылатын тазалау арқылы автоматты түрде өшіріледі."
2. R-02 (login race) — record the attempt first, then count, as in the reviewer's sketch (lock when count > 5). Keep the generic error and the dummy hash.
3. R-03 (accessibility) — focus part only: on page load, main.js moves focus (tabindex="-1") to a server-rendered error summary or notice (success, rate-limit, expired form, database error, login error, deleted message). Do NOT change the <title> (see REJECTED).
4. R-05 — message_delete() returns whether a row was deleted; use the existing one-time session message helpers instead of ?deleted=1, with a new key pages.private.inbox_not_found:
   en "This message was already deleted." · ru "Это сообщение уже удалено." · kk "Бұл хабарлама бұрын өшірілген."
   For consistency (refactoring), also replace ?out=1 on the login page with the same one-time message helper.
5. R-06 — move set_exception_handler() above the require lines and add the reviewer's register_shutdown_function for fatal errors.
6. R-07 — new key site.source_url (same value https://github.com/zholdybayev/personal-website in all three files); the footer uses it instead of projects item 0.
7. R-08 — fix the .htaccess comment for rule 3 (it is a backup; Apache normally answers 403 from app/.htaccess first). In the T-19 evidence text, say that 404 is the php -S result and that Apache is expected to answer 403 (launch check D-07).

CORRECTED (student's version instead of the reviewer's)
8. R-04 — The problem is accepted, but instead of runtime log warnings: (a) config.example.php defaults to 'env' => 'prod' and base_url 'https://YOUR-SUBDOMAIN'; (b) development behaviour (display_errors, automatic CREATE TABLE) is enabled only when PHP_SAPI === 'cli-server' AND env === 'dev', so a forgotten 'dev' value can never show errors on the real host; (c) cookies always get Secure = true when not running under cli-server; (d) setup.php refuses to run on the real host (not cli-server) when base_url does not start with "https://", with a clear English message — the mistake is caught once during installation instead of being written to a log nobody reads on free hosting.

REJECTED (do not implement)
- The contact-form part of R-02 (insert-then-count for messages): measured excess is at most one extra message in 10 parallel requests; the honeypot and CSRF already stop simple bots; the fix would add an insert-then-delete path that is harder to explain.
- The optional <title> prefix in R-03: the focus change already makes screen readers read the notice, and changing titles would add more keys per state in three languages.

Tests: add regression tests from T-34 (login race with 10 parallel sessions → at most 5 failure rows/password checks; purge_expired_data effects; ip_hash cleared after 10 minutes; focus on server notices; delete of a non-existing id shows inbox_not_found; ?deleted=1 / ?out=1 links show nothing; fatal error → translated 500 page; footer source link uses site.source_url; prod-mode behaviour with env='dev' outside cli-server cannot be tested with php -S, so test the decision function directly). Update existing tests only where the expected URL/text legitimately changed. Run the FULL suite.

Reply with a table: finding, decision, files and lines changed, test ID, result — then the full-suite summary.
