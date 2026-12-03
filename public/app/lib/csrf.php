<?php
declare(strict_types=1);

/*
 * CSRF protection: every POST form carries a random token that must match the one in the session.
 */

/** The token for this session (created on first use). */
function csrf_token(): string
{
    if (empty($_SESSION['csrf'])) {
        $_SESSION['csrf'] = bin2hex(random_bytes(32));
    }
    return $_SESSION['csrf'];
}

/** Hidden form field with the token. */
function csrf_field(): string
{
    return '<input type="hidden" name="csrf" value="' . e(csrf_token()) . '">';
}

/** True when the POSTed token matches the session token (constant-time comparison). */
function csrf_valid(): bool
{
    $sent = post_string('csrf');
    $expected = $_SESSION['csrf'] ?? '';
    return $sent !== '' && is_string($expected) && $expected !== '' && hash_equals($expected, $sent);
}
