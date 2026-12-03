<?php
declare(strict_types=1);

/*
 * Languages and texts. All user-facing text lives in app/content/{kk,ru,en}.json.
 */

const LANGUAGES = ['kk', 'ru', 'en'];
const DEFAULT_LANGUAGE = 'kk';      // used by "/" when nothing else is known
const FALLBACK_LANGUAGE = 'en';     // used for error pages when the language is unknown

/** Path of the JSON file for one language. */
function content_file(string $lang): string
{
    return APP_DIR . '/content/' . $lang . '.json';
}

/** True when the language is supported and its JSON file exists. */
function language_available(string $lang): bool
{
    return in_array($lang, LANGUAGES, true) && is_file(content_file($lang));
}

/** Reads and decodes a language file once per request. */
function load_texts(string $lang): array
{
    static $cache = [];
    if (!isset($cache[$lang])) {
        $json = file_get_contents(content_file($lang));
        $cache[$lang] = json_decode((string) $json, true, 512, JSON_THROW_ON_ERROR);
    }
    return $cache[$lang];
}

/** Chooses the language of the current page. */
function set_language(string $lang): void
{
    $GLOBALS['current_language'] = $lang;
}

/** Language of the current page (English until a page sets it). */
function current_language(): string
{
    return $GLOBALS['current_language'] ?? FALLBACK_LANGUAGE;
}

/**
 * Text for a dot path such as 'pages.home.h1'. {name} placeholders are replaced from $replace.
 * Arrays (lists of items) are returned as arrays. A missing key is logged and the key is returned.
 */
function t(string $key, array $replace = []): string|array
{
    $node = load_texts(current_language());
    foreach (explode('.', $key) as $part) {
        if (!is_array($node) || !array_key_exists($part, $node)) {
            error_log('Missing text key "' . $key . '" in ' . current_language() . '.json');
            return $key;
        }
        $node = $node[$part];
    }
    if (is_array($node)) {
        return $node;
    }
    $pairs = [];
    foreach ($replace as $name => $value) {
        $pairs['{' . $name . '}'] = (string) $value;
    }
    return strtr((string) $node, $pairs);
}

/** Like t(), but always returns an array (empty when the key is missing or not a list). */
function t_list(string $key): array
{
    $value = t($key);
    return is_array($value) ? $value : [];
}

/** Name of a language in that language itself, e.g. "Қазақша", from meta.name of its file. */
function language_name(string $lang): string
{
    if (!language_available($lang)) {
        return strtoupper($lang);
    }
    return (string) (load_texts($lang)['meta']['name'] ?? strtoupper($lang));
}

/** Language for the root redirect: lang cookie, then browser language, then Kazakh. */
function detect_language(): string
{
    $cookie = $_COOKIE['lang'] ?? '';
    if (is_string($cookie) && language_available($cookie)) {
        return $cookie;
    }
    foreach (accept_language_codes((string) ($_SERVER['HTTP_ACCEPT_LANGUAGE'] ?? '')) as $code) {
        if (language_available($code)) {
            return $code;
        }
    }
    return DEFAULT_LANGUAGE;
}

/** Turns "ru-RU,ru;q=0.9,en;q=0.7" into ['ru', 'en'], best first. */
function accept_language_codes(string $header): array
{
    $weights = [];
    foreach (explode(',', $header) as $part) {
        $pieces = explode(';', trim($part));
        $code = strtolower(substr(trim($pieces[0]), 0, 2));
        $quality = 1.0;
        if (isset($pieces[1]) && preg_match('/q=([0-9.]+)/', $pieces[1], $match)) {
            $quality = (float) $match[1];
        }
        if ($code !== '' && $quality > 0 && !isset($weights[$code])) {
            $weights[$code] = $quality;
        }
    }
    arsort($weights);   // highest quality first (equal values keep their order)
    return array_keys($weights);
}
