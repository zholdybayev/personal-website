<?php
declare(strict_types=1);

/*
 * Accounts and login: password check, brute-force lock, session user, role checks.
 */

const LOGIN_MAX_FAILURES = 5;                    // failures allowed ...
const LOGIN_WINDOW_SECONDS = 15 * 60;            // ... within 15 minutes, then locked
const LOGIN_ATTEMPTS_KEEP_SECONDS = 24 * 60 * 60;
const USERNAME_MAX_LENGTH = 50;

// A real bcrypt hash of a random password. Checked when the username does not exist,
// so a wrong username takes as long as a wrong password and does not reveal valid names.
const DUMMY_PASSWORD_HASH = '$2y$10$G9eUKLLuynaHQFnNHJDxCezOrI9a25AHJo.NZYe4KQxSstxt6myxi';

/** Tries to log in. Returns 'ok', 'invalid' or 'locked'. */
function attempt_login(string $username, string $password): string
{
    $username = mb_substr(trim($username), 0, USERNAME_MAX_LENGTH);
    $ipHash = client_ip_hash();

    login_purge_old_attempts();
    if (login_failures($ipHash, $username) >= LOGIN_MAX_FAILURES) {
        return 'locked';   // checked before the password, so the right password does not help
    }

    $user = find_user($username);
    $hash = $user['password_hash'] ?? DUMMY_PASSWORD_HASH;
    if (!password_verify($password, $hash) || $user === null) {
        login_record_failure($ipHash, $username);
        return 'invalid';
    }

    login_clear_failures($ipHash, $username);
    log_in_user($user);
    return 'ok';
}

/** Number of failed logins for this IP hash and username in the last 15 minutes. */
function login_failures(string $ipHash, string $username): int
{
    $stmt = db()->prepare('SELECT COUNT(*) FROM login_attempts WHERE ip_hash = ? AND username = ? AND created_at >= ?');
    $stmt->execute([$ipHash, $username, db_time_ago(LOGIN_WINDOW_SECONDS)]);
    return (int) $stmt->fetchColumn();
}

function login_record_failure(string $ipHash, string $username): void
{
    $stmt = db()->prepare('INSERT INTO login_attempts (ip_hash, username, created_at) VALUES (?, ?, ?)');
    $stmt->execute([$ipHash, $username, db_now()]);
}

function login_clear_failures(string $ipHash, string $username): void
{
    $stmt = db()->prepare('DELETE FROM login_attempts WHERE ip_hash = ? AND username = ?');
    $stmt->execute([$ipHash, $username]);
}

/** Failed attempts are kept for 24 hours only (privacy statement). */
function login_purge_old_attempts(): void
{
    $stmt = db()->prepare('DELETE FROM login_attempts WHERE created_at < ?');
    $stmt->execute([db_time_ago(LOGIN_ATTEMPTS_KEEP_SECONDS)]);
}

/** The user row for a username, or null. */
function find_user(string $username): ?array
{
    $stmt = db()->prepare('SELECT id, username, password_hash, role FROM users WHERE username = ?');
    $stmt->execute([$username]);
    $user = $stmt->fetch();
    return $user === false ? null : $user;
}

/** Stores the user in a fresh session (new ID against session fixation). */
function log_in_user(array $user): void
{
    session_regenerate_id(true);
    $_SESSION['user_id'] = (int) $user['id'];
    $_SESSION['username'] = (string) $user['username'];
    $_SESSION['role'] = (string) $user['role'];
    $_SESSION['last_activity'] = time();
    unset($_SESSION['csrf']);   // a new CSRF token after login
}

/** Ends the session completely and deletes the session cookie. */
function log_out_user(): void
{
    $_SESSION = [];
    $cookie = session_get_cookie_params();
    setcookie(session_name(), '', [
        'expires' => time() - 3600,
        'path' => $cookie['path'],
        'secure' => $cookie['secure'],
        'httponly' => true,
        'samesite' => 'Lax',
    ]);
    session_destroy();
}

/**
 * The logged-in user as ['id', 'username', 'role'], or null.
 * After 30 minutes without activity the login is forgotten.
 */
function current_user(): ?array
{
    if (session_status() !== PHP_SESSION_ACTIVE || empty($_SESSION['user_id'])) {
        return null;
    }
    if (time() - (int) ($_SESSION['last_activity'] ?? 0) > SESSION_IDLE_SECONDS) {
        unset($_SESSION['user_id'], $_SESSION['username'], $_SESSION['role'], $_SESSION['last_activity']);
        return null;
    }
    $_SESSION['last_activity'] = time();
    return [
        'id' => (int) $_SESSION['user_id'],
        'username' => (string) $_SESSION['username'],
        'role' => (string) $_SESSION['role'],
    ];
}

/** Returns the logged-in user, or sends the visitor to the login page. */
function require_login(string $lang): array
{
    $user = current_user();
    if ($user === null) {
        redirect(page_url($lang, 'login'), 303);
    }
    return $user;
}

/** Shows the 403 page unless the user has the given role. */
function require_role(array $user, string $role, string $lang): void
{
    if ($user['role'] !== $role) {
        show_error_page(403, $lang);
    }
}

/** Number of accounts (setup.php locks itself when this is not 0). */
function users_count(): int
{
    return (int) db()->query('SELECT COUNT(*) FROM users')->fetchColumn();
}

/** Creates an account with a bcrypt password hash. */
function user_create(string $username, string $password, string $role): void
{
    $stmt = db()->prepare('INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)');
    $stmt->execute([$username, password_hash($password, PASSWORD_DEFAULT), $role, db_now()]);
}
