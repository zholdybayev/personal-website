<?php
declare(strict_types=1);
/**
 * Login form. There is no registration; accounts are created once by setup.php.
 * @var string  $lang
 * @var ?string $error      generic error text, or null
 * @var string  $username   username typed before (never the password)
 * @var bool    $loggedOut  true after logout (?out=1)
 */
?>
<h1><?= e(t('pages.login.h1')) ?></h1>
<p class="lead"><?= e(t('pages.login.intro')) ?></p>

<?php if ($loggedOut): ?>
<div class="notice notice-success" role="status"><?= e(t('pages.login.logged_out')) ?></div>
<?php endif; ?>

<?php if ($error !== null): ?>
<div class="notice notice-error" role="alert"><?= e($error) ?></div>
<?php endif; ?>

<form class="form form-narrow" method="post" action="<?= e(page_url($lang, 'login')) ?>">
  <?= csrf_field() ?>
  <div class="field">
    <label for="login-username"><?= e(t('pages.login.username')) ?></label>
    <input id="login-username" name="username" type="text" autocomplete="username" autocapitalize="none" spellcheck="false"
           required maxlength="<?= USERNAME_MAX_LENGTH ?>" value="<?= e($username) ?>">
  </div>
  <div class="field">
    <label for="login-password"><?= e(t('pages.login.password')) ?></label>
    <input id="login-password" name="password" type="password" autocomplete="current-password" required>
  </div>
  <button type="submit" class="button"><?= e(t('pages.login.submit')) ?></button>
</form>
