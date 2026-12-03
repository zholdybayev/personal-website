<?php
declare(strict_types=1);

/*
 * Contact messages: validation, spam limit, saving, inbox list, delete, automatic clean-up.
 */

/** Length limits (in characters) for the text fields. The form and main.js use the same numbers. */
const CONTACT_LIMITS = [
    'name' => ['min' => 2, 'max' => 80],
    'email' => ['min' => 1, 'max' => 120],
    'message' => ['min' => 10, 'max' => 2000],
];
const CONTACT_MAX_MESSAGES = 3;                   // stored messages per IP hash ...
const CONTACT_WINDOW_SECONDS = 10 * 60;           // ... per 10 minutes
const MESSAGE_KEEP_SECONDS = 180 * 24 * 60 * 60;  // messages are deleted after 180 days

/** Empty form values (first visit). */
function contact_empty_values(): array
{
    return ['name' => '', 'email' => '', 'message' => '', 'consent' => false, 'website' => ''];
}

/** Reads the form fields from $_POST. */
function contact_input(): array
{
    return [
        'name' => trim(post_string('name')),
        'email' => trim(post_string('email')),
        'message' => trim(str_replace("\r\n", "\n", post_string('message'))),
        'consent' => post_string('consent') === '1',
        'website' => trim(post_string('website')),   // honeypot: people never see this field
    ];
}

/** Returns [field => error text] in the page language; empty array when everything is valid. */
function contact_validate(array $values): array
{
    $errors = [];   // in form order, so the error summary follows the form
    foreach (CONTACT_LIMITS as $field => $limit) {
        $error = text_length_error($values[$field], $limit['min'], $limit['max']);
        if ($error === null && $field === 'email' && filter_var($values['email'], FILTER_VALIDATE_EMAIL) === false) {
            $error = t('form.invalid_email');
        }
        if ($error !== null) {
            $errors[$field] = $error;
        }
    }
    if (!$values['consent']) {
        $errors['consent'] = t('form.consent_required');
    }
    return $errors;
}

/** Error text for an empty, too short or too long value, or null when the length is fine. */
function text_length_error(string $value, int $min, int $max): ?string
{
    $length = mb_strlen($value);
    if ($length === 0) {
        return t('form.required');
    }
    if ($length < $min) {
        return t('form.too_short', ['min' => $min]);
    }
    if ($length > $max) {
        return t('form.too_long', ['max' => $max]);
    }
    return null;
}

/** True when this IP hash already stored 3 messages in the last 10 minutes. */
function contact_rate_limited(string $ipHash): bool
{
    $stmt = db()->prepare('SELECT COUNT(*) FROM messages WHERE ip_hash = ? AND created_at >= ?');
    $stmt->execute([$ipHash, db_time_ago(CONTACT_WINDOW_SECONDS)]);
    return (int) $stmt->fetchColumn() >= CONTACT_MAX_MESSAGES;
}

/** Stores a valid message. */
function contact_save(array $values, string $lang, string $ipHash): void
{
    $stmt = db()->prepare('INSERT INTO messages (name, email, body, lang, ip_hash, created_at) VALUES (?, ?, ?, ?, ?, ?)');
    $stmt->execute([$values['name'], $values['email'], $values['message'], $lang, $ipHash, db_now()]);
}

/** All messages for the inbox, newest first. */
function messages_all(): array
{
    return db()->query('SELECT id, name, email, body, lang, created_at FROM messages ORDER BY created_at DESC, id DESC')->fetchAll();
}

function message_delete(int $id): void
{
    $stmt = db()->prepare('DELETE FROM messages WHERE id = ?');
    $stmt->execute([$id]);
}

/** Deletes messages older than 180 days (runs when the owner opens the inbox; there is no cron). */
function messages_purge_old(): void
{
    $stmt = db()->prepare('DELETE FROM messages WHERE created_at < ?');
    $stmt->execute([db_time_ago(MESSAGE_KEEP_SECONDS)]);
}
