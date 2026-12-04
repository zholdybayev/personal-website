<?php
declare(strict_types=1);

/*
 * Request and response helpers: path parsing, redirects, cookies, status pages.
 */

/** Path part of the URL, without the query string, e.g. '/en/courses/'. */
function request_path(): string
{
    $uri = (string) ($_SERVER['REQUEST_URI'] ?? '/');
    return explode('?', $uri, 2)[0];
}

/** Splits '/en/courses/' into ['en', 'courses'] (empty parts are dropped, so a trailing slash is fine). */
function path_segments(string $path): array
{
    return array_values(array_filter(explode('/', $path), fn (string $part): bool => $part !== ''));
}

/** GET, POST, ... (HEAD is answered like GET). */
function request_method(): string
{
    $method = strtoupper((string) ($_SERVER['REQUEST_METHOD'] ?? 'GET'));
    return $method === 'HEAD' ? 'GET' : $method;
}

/** True when the visitor uses HTTPS (directly or through the hosting proxy). */
function is_https(): bool
{
    $https = strtolower((string) ($_SERVER['HTTPS'] ?? ''));
    $proto = strtolower((string) ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? ''));
    return ($https !== '' && $https !== 'off') || $proto === 'https';
}

/**
 * Secure flag for cookies: always on the real host (it is HTTPS-only), and on the
 * local PHP server only when the request is HTTPS (review R-04).
 */
function cookie_secure(): bool
{
    return PHP_SAPI !== 'cli-server' || is_https();
}

/** A POST field as a string ('' when it is missing or not a string). */
function post_string(string $key): string
{
    $value = $_POST[$key] ?? '';
    return is_string($value) ? $value : '';
}

/** Sends a redirect and stops. 303 is used after a POST (Post/Redirect/Get). */
function redirect(string $url, int $status = 302): never
{
    header('Location: ' . $url, true, $status);
    exit;
}

/** Tells browsers and proxies not to store this response (forms, login, private area). */
function no_store(): void
{
    header('Cache-Control: no-store');
}

/** Remembers the page language for one year (used by the "/" redirect). */
function remember_language(string $lang): void
{
    setcookie('lang', $lang, [
        'expires' => time() + 365 * 24 * 60 * 60,
        'path' => '/',
        'secure' => cookie_secure(),
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
}

/** URL of a page in a language: page_url('en', 'home') = '/en/', page_url('ru', 'courses') = '/ru/courses'. */
function page_url(string $lang, string $page): string
{
    if ($page === 'home' || in_array($page, ERROR_PAGES, true)) {
        return '/' . $lang . '/';
    }
    return '/' . $lang . '/' . $page;
}

/** Full address for canonical and hreflang links, using base_url from the config. */
function absolute_url(string $path): string
{
    return rtrim(config('base_url'), '/') . $path;
}

/** HMAC of the visitor's IP address. The raw IP address is never stored. */
function client_ip_hash(): string
{
    $secret = config('app_secret');
    if (strlen($secret) < 32) {
        throw new RuntimeException('app_secret in config.php must be at least 32 characters');
    }
    return hash_hmac('sha256', (string) ($_SERVER['REMOTE_ADDR'] ?? ''), $secret);
}

/** Shows the 404, 403 or 500 page in the given language (English if unknown) and stops. */
function show_error_page(int $status, string $lang = FALLBACK_LANGUAGE): never
{
    set_language(language_available($lang) ? $lang : FALLBACK_LANGUAGE);
    render((string) $status, [], $status);
    exit;
}
