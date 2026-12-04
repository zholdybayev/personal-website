<?php
declare(strict_types=1);

/*
 * Front controller: every page request comes here.
 * Apache sends all URLs that are not real files to this file (.htaccess);
 * the local server uses it as its router: php -S 127.0.0.1:8000 -t public public/index.php
 */

// Local PHP server only: let it serve real files under /assets, the two standard root files
// and run setup.php. Anything else (including /app/...) goes through the router below and gets a 404.
// (Apache serves real files itself, see .htaccess.)
if (PHP_SAPI === 'cli-server') {
    $uriPath = explode('?', (string) ($_SERVER['REQUEST_URI'] ?? '/'), 2)[0];
    if (in_array($uriPath, ['/setup.php', '/favicon.ico', '/robots.txt'], true)) {
        return false;
    }
    $assetsDir = realpath(__DIR__ . '/assets');
    $file = realpath(__DIR__ . rawurldecode($uriPath));
    if ($file !== false && is_file($file) && str_starts_with($file, $assetsDir . DIRECTORY_SEPARATOR)) {
        return false;
    }
}

require __DIR__ . '/app/bootstrap.php';

/*
 * Routes: path after the language => [HTTP method => handler function].
 * '' is the home page. A route or method that is not listed gives a 404.
 */
const ROUTES = [
    '' => ['GET' => 'show_page'],
    'education' => ['GET' => 'show_page'],
    'courses' => ['GET' => 'show_page'],
    'projects' => ['GET' => 'show_page'],
    'life' => ['GET' => 'show_page'],
    'plans' => ['GET' => 'show_page'],
    'privacy' => ['GET' => 'show_page'],
    'contact' => ['GET' => 'contact_page', 'POST' => 'contact_submit'],
    'login' => ['GET' => 'login_page', 'POST' => 'login_submit'],
    'logout' => ['POST' => 'logout_submit'],
    'private' => ['GET' => 'private_page'],
    'private/delete' => ['POST' => 'private_delete'],
];

/** Routes that always need a session (forms with CSRF tokens and the login). */
const SESSION_ROUTES = ['contact', 'login', 'logout', 'private', 'private/delete'];

$segments = path_segments(request_path());     // '/en/courses/' => ['en', 'courses']
$lang = $segments[0] ?? '';
$route = implode('/', array_slice($segments, 1));

// An error that Apache produced itself (ErrorDocument in .htaccess): show our own page.
$apacheStatus = (int) ($_SERVER['REDIRECT_STATUS'] ?? 0);
if ($apacheStatus === 403 || $apacheStatus === 404) {
    show_error_page($apacheStatus, $lang);
}

// "/" => the visitor's language.
if ($segments === []) {
    header('Vary: Accept-Language, Cookie');
    redirect('/' . detect_language() . '/', 302);
}

// "/EN/Courses" => 301 to "/en/courses" (people type language codes in capitals). Query string is kept.
$lowerPath = strtolower(request_path());
if ($lowerPath !== request_path() && request_method() === 'GET' && language_available(strtolower($lang))) {
    $query = (string) ($_SERVER['QUERY_STRING'] ?? '');
    redirect($lowerPath . ($query !== '' ? '?' . $query : ''), 301);
}

if (!language_available($lang)) {
    show_error_page(404, FALLBACK_LANGUAGE);
}
set_language($lang);

$handler = ROUTES[$route][request_method()] ?? null;
if ($handler === null) {
    show_error_page(404, $lang);
}

// The session is started only where it is needed, or when the visitor already has one
// (so the footer can show "Private area" to a logged-in user).
if (in_array($route, SESSION_ROUTES, true) || session_cookie_exists()) {
    start_session();
}

$handler($lang, $route);


/* ---------- Page handlers ---------- */

/** Pages that only show text from the JSON file. */
function show_page(string $lang, string $route): void
{
    render($route === '' ? 'home' : $route);
}

function contact_page(string $lang): void
{
    no_store();
    // The success box is shown once, only after a real send (not because of a ?sent=1 in the URL).
    render('contact', contact_view_data(contact_empty_values(), [], null, flash_take() === 'contact_sent'));
}

/** After a successful send (or a bot's fake one, which must look the same): one-time note, back to the form. */
function contact_finish(string $lang): never
{
    flash_set('contact_sent');
    redirect(page_url($lang, 'contact'), 303);
}

/** POST /{lang}/contact: CSRF → honeypot → validation → rate limit → save → redirect. */
function contact_submit(string $lang): void
{
    no_store();
    $values = contact_input();

    if (!csrf_valid()) {
        render('contact', contact_view_data($values, [], t('form.error_csrf')), 403);
        return;
    }
    if ($values['website'] !== '') {
        // A bot filled the hidden field: pretend success, store nothing.
        contact_finish($lang);
    }
    $errors = contact_validate($values);
    if ($errors !== []) {
        render('contact', contact_view_data($values, $errors), 422);
        return;
    }
    try {
        purge_expired_data();
        $ipHash = client_ip_hash();
        if (contact_rate_limited($ipHash)) {
            render('contact', contact_view_data($values, [], t('form.rate_limited')), 429);
            return;
        }
        contact_save($values, $lang, $ipHash);
    } catch (Throwable $e) {
        log_exception($e);   // details go to the log only, never to the visitor
        render('contact', contact_view_data($values, [], t('form.error_generic')), 503);
        return;
    }
    contact_finish($lang);
}

/** Variables for the contact template. */
function contact_view_data(array $values, array $errors, ?string $formError = null, bool $sent = false): array
{
    return ['values' => $values, 'errors' => $errors, 'formError' => $formError, 'sent' => $sent];
}

function login_page(string $lang): void
{
    no_store();
    if (current_user() !== null) {
        redirect(page_url($lang, 'private'), 303);
    }
    render('login', ['error' => null, 'username' => '', 'loggedOut' => isset($_GET['out'])]);
}

/** POST /{lang}/login: CSRF → lock check → password check → new session → redirect. */
function login_submit(string $lang): void
{
    no_store();
    $username = post_string('username');
    if (!csrf_valid()) {
        render('login', ['error' => t('form.error_csrf'), 'username' => $username, 'loggedOut' => false], 403);
        return;
    }
    $result = attempt_login($username, post_string('password'));
    if ($result === 'ok') {
        redirect(page_url($lang, 'private'), 303);
    }
    $error = $result === 'locked' ? t('pages.login.error_locked') : t('pages.login.error_invalid');
    render('login', ['error' => $error, 'username' => $username, 'loggedOut' => false], $result === 'locked' ? 429 : 422);
}

/** POST /{lang}/logout */
function logout_submit(string $lang): void
{
    if (!csrf_valid()) {
        show_error_page(403, $lang);
    }
    log_out_user();
    redirect(page_url($lang, 'login') . '?out=1', 303);
}

/** GET /{lang}/private: both roles see the phone; only the owner sees the inbox. */
function private_page(string $lang): void
{
    no_store();
    $user = require_login($lang);
    $messages = [];
    if ($user['role'] === 'owner') {
        purge_expired_data();
        $messages = messages_all();
    }
    $note = flash_take();   // one-time note after a delete (not trusted from the URL; review R-05)
    render('private', ['messages' => $messages, 'note' => $note]);
}

/** POST /{lang}/private/delete: owner only. */
function private_delete(string $lang): void
{
    $user = require_login($lang);
    require_role($user, 'owner', $lang);
    if (!csrf_valid()) {
        show_error_page(403, $lang);
    }
    $id = (int) post_string('id');
    $deleted = $id > 0 && message_delete($id);
    flash_set($deleted ? 'message_deleted' : 'message_not_found');
    redirect(page_url($lang, 'private'), 303);
}
