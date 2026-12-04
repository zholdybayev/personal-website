<?php
declare(strict_types=1);

/*
 * One-time installer: creates the tables and the two accounts (owner and reviewer).
 * Open it as /setup.php?token=YOUR_SETUP_TOKEN (setup_token from app/config.php).
 * It locks itself (403) as soon as any account exists. Delete this file after use.
 * This admin-only page is in English only.
 */

require __DIR__ . '/app/bootstrap.php';

const SETUP_MIN_TOKEN_LENGTH = 32;
const SETUP_MIN_PASSWORD_LENGTH = 12;
const SETUP_MAX_PASSWORD_BYTES = 72;   // bcrypt ignores everything after 72 bytes

no_store();

// 1. Only with a real config.php and the right token.
$token = $_GET['token'] ?? '';
$expected = config('setup_token');
if (!config_file_exists() || strlen($expected) < SETUP_MIN_TOKEN_LENGTH
    || !is_string($token) || !hash_equals($expected, $token)) {
    setup_stop(403, 'Access denied: setup needs app/config.php and the correct ?token= value.');
}

// 1b. On the real host the address must be HTTPS, otherwise canonical links and cookies are wrong (review R-04).
if (PHP_SAPI !== 'cli-server' && !str_starts_with(config('base_url'), 'https://')) {
    setup_stop(500, 'Setup stopped: set base_url in app/config.php to your https:// address first.');
}

// 2. Tables first (safe to repeat), then lock if accounts already exist.
db_create_tables(db());
if (users_count() > 0) {
    setup_stop(403, 'Setup is locked because accounts already exist. Delete setup.php from the server.');
}

// 3. The form (GET) or creating the accounts (POST).
start_session();
$errors = [];
$input = ['owner_username' => '', 'reviewer_username' => ''];

if (request_method() === 'POST') {
    $input['owner_username'] = trim(post_string('owner_username'));
    $input['reviewer_username'] = trim(post_string('reviewer_username'));
    $ownerPassword = post_string('owner_password');
    $reviewerPassword = post_string('reviewer_password');

    if (!csrf_valid()) {
        $errors[] = 'The form has expired. Reload the page and try again.';
    } else {
        $errors = array_merge(
            setup_account_errors('Owner', $input['owner_username'], $ownerPassword),
            setup_account_errors('Reviewer', $input['reviewer_username'], $reviewerPassword)
        );
        if (strcasecmp($input['owner_username'], $input['reviewer_username']) === 0) {
            $errors[] = 'The two usernames must be different.';
        }
    }

    if ($errors === []) {
        user_create($input['owner_username'], $ownerPassword, 'owner');
        user_create($input['reviewer_username'], $reviewerPassword, 'reviewer');
        redirect('/en/login', 303);
    }
    http_response_code(422);
}

/** Validation messages for one account. */
function setup_account_errors(string $label, string $username, string $password): array
{
    $errors = [];
    if (!preg_match('/^[A-Za-z0-9_.-]{3,50}$/', $username)) {
        $errors[] = $label . ' username: 3–50 characters, only letters, digits, dot, dash and underscore.';
    }
    if (mb_strlen($password) < SETUP_MIN_PASSWORD_LENGTH) {
        $errors[] = $label . ' password: at least ' . SETUP_MIN_PASSWORD_LENGTH . ' characters.';
    }
    if (strlen($password) > SETUP_MAX_PASSWORD_BYTES) {
        $errors[] = $label . ' password: at most ' . SETUP_MAX_PASSWORD_BYTES . ' bytes.';
    }
    return $errors;
}

/** Shows a short plain page with a status code and stops. */
function setup_stop(int $status, string $message): never
{
    http_response_code($status);
    header('Content-Type: text/html; charset=utf-8');
    echo '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        . '<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">'
        . '<title>Setup</title><link rel="stylesheet" href="/assets/css/style.css"></head>'
        . '<body><main id="main" class="wrap"><h1>Setup</h1><p>' . e($message) . '</p></main></body></html>';
    exit;
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Setup</title>
<link rel="stylesheet" href="/assets/css/style.css">
</head>
<body>
<main id="main" class="wrap">
  <h1>One-time setup</h1>
  <p>Create the owner account and the reviewer account. Passwords need at least <?= SETUP_MIN_PASSWORD_LENGTH ?> characters.
     After saving you are sent to the login page. Then delete <code>setup.php</code> from the server.</p>

  <?php if ($errors !== []): ?>
  <div class="notice notice-error" role="alert">
    <ul>
      <?php foreach ($errors as $error): ?>
      <li><?= e($error) ?></li>
      <?php endforeach; ?>
    </ul>
  </div>
  <?php endif; ?>

  <form class="form form-narrow" method="post" action="/setup.php?token=<?= e(rawurlencode($token)) ?>">
    <?= csrf_field() ?>
    <fieldset>
      <legend>Owner account (reads and deletes messages)</legend>
      <div class="field">
        <label for="owner-username">Username</label>
        <input id="owner-username" name="owner_username" type="text" autocomplete="off" required value="<?= e($input['owner_username']) ?>">
      </div>
      <div class="field">
        <label for="owner-password">Password</label>
        <input id="owner-password" name="owner_password" type="password" autocomplete="new-password" required minlength="<?= SETUP_MIN_PASSWORD_LENGTH ?>">
      </div>
    </fieldset>
    <fieldset>
      <legend>Reviewer account (sees the private area, not the inbox)</legend>
      <div class="field">
        <label for="reviewer-username">Username</label>
        <input id="reviewer-username" name="reviewer_username" type="text" autocomplete="off" required value="<?= e($input['reviewer_username']) ?>">
      </div>
      <div class="field">
        <label for="reviewer-password">Password</label>
        <input id="reviewer-password" name="reviewer_password" type="password" autocomplete="new-password" required minlength="<?= SETUP_MIN_PASSWORD_LENGTH ?>">
      </div>
    </fieldset>
    <button type="submit" class="button">Create accounts</button>
  </form>
</main>
</body>
</html>
