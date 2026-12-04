<?php
declare(strict_types=1);

/*
 * Loaded first by index.php and setup.php.
 * Loads the libraries and config, sets error handling, session settings and security headers.
 */

const APP_DIR = __DIR__;
const SESSION_NAME = 'AZSESS';
const SESSION_IDLE_SECONDS = 30 * 60;

// Installed before the libraries are loaded, so even a broken library file gives the 500 page (review R-06).
set_exception_handler('handle_exception');
// Fatal errors (out of memory, time limit, syntax errors) are not exceptions: catch them at shutdown.
register_shutdown_function(function (): void {
    $error = error_get_last();
    if ($error !== null && in_array($error['type'], [E_ERROR, E_PARSE, E_CORE_ERROR, E_COMPILE_ERROR], true)) {
        handle_exception(new ErrorException($error['message'], 0, $error['type'], $error['file'], $error['line']));
    }
});

require APP_DIR . '/lib/i18n.php';
require APP_DIR . '/lib/http.php';
require APP_DIR . '/lib/view.php';
require APP_DIR . '/lib/db.php';
require APP_DIR . '/lib/csrf.php';
require APP_DIR . '/lib/auth.php';
require APP_DIR . '/lib/contact.php';

// Errors are logged, never shown, until we know we are in development.
error_reporting(E_ALL);
ini_set('display_errors', '0');
ini_set('log_errors', '1');
if (PHP_SAPI !== 'cli-server') {
    // On the host, write the log inside app/ (denied over HTTP). Locally it goes to the terminal.
    ensure_directory(APP_DIR . '/data');
    ini_set('error_log', APP_DIR . '/data/error.log');
}
date_default_timezone_set('Asia/Almaty');
mb_internal_encoding('UTF-8');
send_security_headers();

if (is_dev_mode()) {
    ini_set('display_errors', '1');
}

/** Returns one value from the config file as a string ('' when it is not set). */
function config(string $key): string
{
    static $config = null;
    $config ??= load_config();
    return (string) ($config[$key] ?? '');
}

/** Reads app/config.php. Under the local PHP server it falls back to the example values. */
function load_config(): array
{
    if (is_file(APP_DIR . '/config.php')) {
        return require APP_DIR . '/config.php';
    }
    if (PHP_SAPI !== 'cli-server') {
        throw new RuntimeException('app/config.php is missing');
    }
    // Local development without config.php: example values, dev mode, SQLite.
    $config = require APP_DIR . '/config.example.php';
    $config['env'] = 'dev';
    $config['db_dsn'] = 'sqlite:' . APP_DIR . '/data/dev.sqlite';
    $config['db_user'] = '';
    $config['db_pass'] = '';
    $config['app_secret'] = 'local-development-secret-do-not-use-in-production';
    $config['setup_token'] = '';
    return $config;
}

/**
 * Development mode only on the local PHP server AND with env = 'dev' (review R-04).
 * On the real host a forgotten 'dev' value can never show errors to visitors.
 */
function is_dev_mode(): bool
{
    return PHP_SAPI === 'cli-server' && config('env') === 'dev';
}

/** True when a real config.php exists (setup.php refuses to run without it). */
function config_file_exists(): bool
{
    return is_file(APP_DIR . '/config.php');
}

/** Creates a folder if it does not exist yet. */
function ensure_directory(string $dir): void
{
    if (!is_dir($dir)) {
        mkdir($dir, 0775, true);
    }
}

/** Starts the session with safe cookie settings (only on pages that need it). */
function start_session(): void
{
    if (session_status() === PHP_SESSION_ACTIVE) {
        return;
    }
    ini_set('session.use_strict_mode', '1');      // reject session IDs the server did not create
    ini_set('session.use_only_cookies', '1');     // never accept the ID from the URL
    ini_set('session.gc_maxlifetime', (string) SESSION_IDLE_SECONDS);
    session_name(SESSION_NAME);
    session_set_cookie_params([
        'lifetime' => 0,          // until the browser is closed
        'path' => '/',
        'secure' => cookie_secure(),
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
    session_start();
}

/** True when the browser already sent a session cookie. */
function session_cookie_exists(): bool
{
    return isset($_COOKIE[SESSION_NAME]);
}

/** Remembers a one-time note (e.g. 'contact_sent') for the next page only. */
function flash_set(string $note): void
{
    $_SESSION['flash'] = $note;
}

/** Returns the one-time note and forgets it, so a reload or a shared link does not show it again. */
function flash_take(): ?string
{
    $note = $_SESSION['flash'] ?? null;
    unset($_SESSION['flash']);
    return is_string($note) ? $note : null;
}

/** Security headers sent with every PHP response. */
function send_security_headers(): void
{
    header_remove('X-Powered-By');   // do not advertise the PHP version
    header("Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; "
        . "script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'");
    header('X-Content-Type-Options: nosniff');
    header('Referrer-Policy: strict-origin-when-cross-origin');
    header('Permissions-Policy: camera=(), microphone=(), geolocation=()');
    if (is_https()) {
        header('Strict-Transport-Security: max-age=31536000');
    }
}

/** Writes an exception to the error log (never to the visitor). */
function log_exception(Throwable $e): void
{
    error_log(sprintf('%s: %s in %s:%d', get_class($e), $e->getMessage(), $e->getFile(), $e->getLine()));
}

/** Last line of defence: log the error and show the 500 page. */
function handle_exception(Throwable $e): void
{
    log_exception($e);
    while (ob_get_level() > 0) {
        ob_end_clean();
    }
    try {
        show_error_page(500, current_language());
    } catch (Throwable $inner) {
        // Even the error page failed (for example a broken JSON file): plain text fallback.
        log_exception($inner);
        if (!headers_sent()) {
            http_response_code(500);
            header('Content-Type: text/plain; charset=utf-8');
        }
        echo 'Server error. Please try again later.';
    }
}
