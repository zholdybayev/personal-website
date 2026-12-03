<?php
declare(strict_types=1);

/*
 * Rendering: a page template is placed inside templates/layout.php.
 */

/** Pages in the main navigation, in order. */
const NAV_PAGES = ['home', 'education', 'courses', 'projects', 'life', 'plans', 'contact'];

/** Error pages (their texts live under "errors" in the JSON files). */
const ERROR_PAGES = ['404', '403', '500'];

/** Escapes a value for HTML text and attributes. Use it for every dynamic value. */
function e(string|int|float|null $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

/**
 * Renders templates/pages/{page}.php inside the layout and sends it with the HTTP status.
 * The whole page is built in memory first, so an error never leaves half a page.
 */
function render(string $page, array $data = [], int $status = 200): void
{
    $data['page'] = $page;
    $data['lang'] = current_language();
    $data['user'] = current_user();

    $data['content'] = render_template('pages/' . $page, $data);
    $html = render_template('layout', $data);

    http_response_code($status);
    if ($status < 400) {
        remember_language($data['lang']);
    }
    header('Content-Type: text/html; charset=utf-8');
    echo $html;
}

/** Runs one template file with the given variables and returns the HTML it printed. */
function render_template(string $template, array $data): string
{
    extract($data, EXTR_SKIP);
    ob_start();
    require APP_DIR . '/templates/' . $template . '.php';
    return (string) ob_get_clean();
}
