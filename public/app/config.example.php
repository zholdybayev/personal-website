<?php
declare(strict_types=1);

/*
 * Example configuration. Copy this file to config.php and fill in real values.
 * config.php is listed in .gitignore and must never be committed.
 *
 * Make a random secret with:  php -r "echo bin2hex(random_bytes(32)), PHP_EOL;"
 */
return [
    // 'dev' shows PHP errors in the browser and creates tables automatically; 'prod' only logs errors.
    'env' => 'prod',

    // Local: SQLite file. InfinityFree: 'mysql:host=sqlXXX.infinityfree.com;dbname=if0_XXXXXXX_site;charset=utf8mb4'
    'db_dsn' => 'sqlite:' . __DIR__ . '/data/dev.sqlite',
    'db_user' => '',
    'db_pass' => '',

    // At least 32 random characters. Used for HMAC of IP addresses (raw IPs are never stored).
    'app_secret' => '',

    // At least 32 random characters. Needed once to open setup.php?token=...
    'setup_token' => '',

    // Shown only in the private area after login. Never put it in the JSON content files.
    'private_phone' => '+7 (700) 000-00-00',

    // Address of the site without a trailing slash, used for canonical and hreflang links.
    'base_url' => 'https://YOUR-SUBDOMAIN',
];
