<?php
declare(strict_types=1);

/*
 * Database: one PDO connection (MySQL on InfinityFree, SQLite locally) and the table definitions.
 * Times are stored as 'Y-m-d H:i:s' text made by PHP, so the same queries work in MySQL and SQLite.
 */

/** The shared PDO connection, opened on first use. */
function db(): PDO
{
    static $pdo = null;
    if ($pdo !== null) {
        return $pdo;
    }
    $dsn = config('db_dsn');
    if (str_starts_with($dsn, 'sqlite:')) {
        ensure_directory(dirname(substr($dsn, strlen('sqlite:'))));
    }
    $pdo = new PDO($dsn, config('db_user'), config('db_pass'), [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
        PDO::ATTR_TIMEOUT => 5,
    ]);
    if (is_dev_mode()) {
        db_create_tables($pdo);   // local convenience; on the host setup.php creates the tables
    }
    return $pdo;
}

/** Creates the tables if they do not exist yet. */
function db_create_tables(PDO $pdo): void
{
    foreach (db_schema((string) $pdo->getAttribute(PDO::ATTR_DRIVER_NAME)) as $sql) {
        $pdo->exec($sql);
    }
}

/** CREATE statements for 'mysql' (MyISAM: no foreign keys) or 'sqlite'. */
function db_schema(string $driver): array
{
    if ($driver === 'mysql') {
        $table = ' ENGINE=MyISAM DEFAULT CHARSET=utf8mb4';
        return [
            "CREATE TABLE IF NOT EXISTS users (
                id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role ENUM('owner', 'reviewer') NOT NULL,
                created_at DATETIME NOT NULL
            )" . $table,
            "CREATE TABLE IF NOT EXISTS messages (
                id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(80) NOT NULL,
                email VARCHAR(120) NOT NULL,
                body TEXT NOT NULL,
                lang CHAR(2) NOT NULL,
                ip_hash CHAR(64) NOT NULL,
                created_at DATETIME NOT NULL,
                KEY messages_ip_time (ip_hash, created_at),
                KEY messages_time (created_at)
            )" . $table,
            "CREATE TABLE IF NOT EXISTS login_attempts (
                id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                ip_hash CHAR(64) NOT NULL,
                username VARCHAR(50) NOT NULL,
                created_at DATETIME NOT NULL,
                KEY attempts_lookup (ip_hash, username, created_at)
            )" . $table,
        ];
    }
    return [
        "CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('owner', 'reviewer')),
            created_at TEXT NOT NULL
        )",
        "CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            body TEXT NOT NULL,
            lang TEXT NOT NULL,
            ip_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )",
        "CREATE TABLE IF NOT EXISTS login_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_hash TEXT NOT NULL,
            username TEXT NOT NULL,
            created_at TEXT NOT NULL
        )",
        'CREATE INDEX IF NOT EXISTS messages_ip_time ON messages (ip_hash, created_at)',
        'CREATE INDEX IF NOT EXISTS messages_time ON messages (created_at)',
        'CREATE INDEX IF NOT EXISTS attempts_lookup ON login_attempts (ip_hash, username, created_at)',
    ];
}

/** Current time in the format stored in the database. */
function db_now(): string
{
    return date('Y-m-d H:i:s');
}

/** The time $seconds ago, in the same format (for "newer than" and "older than" queries). */
function db_time_ago(int $seconds): string
{
    return date('Y-m-d H:i:s', time() - $seconds);
}

/**
 * Retention clean-up in ONE place (review R-01). There is no cron on free hosting, so it runs
 * on every contact POST, login POST and when the owner opens the inbox:
 *  - messages older than 180 days are deleted,
 *  - the IP hash is removed from messages once the 10-minute spam window is over,
 *  - failed-login records older than 24 hours are deleted.
 */
function purge_expired_data(): void
{
    db()->prepare('DELETE FROM messages WHERE created_at < ?')->execute([db_time_ago(MESSAGE_KEEP_SECONDS)]);
    db()->prepare("UPDATE messages SET ip_hash = '' WHERE ip_hash <> '' AND created_at < ?")->execute([db_time_ago(CONTACT_WINDOW_SECONDS)]);
    db()->prepare('DELETE FROM login_attempts WHERE created_at < ?')->execute([db_time_ago(LOGIN_ATTEMPTS_KEEP_SECONDS)]);
}
