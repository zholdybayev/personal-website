<?php
declare(strict_types=1);
/**
 * Page frame: <head>, header with navigation and language switcher, <main>, footer.
 * @var string $page     page key, e.g. 'courses' or '404'
 * @var string $lang     current language
 * @var string $content  HTML of the page template
 * @var ?array $user     logged-in user or null
 */
$isError = in_array($page, ERROR_PAGES, true);
$textKey = $isError ? 'errors.' . $page : 'pages.' . $page;
$noIndex = $isError || $page === 'login' || $page === 'private';
$sourceUrl = (string) t('site.source_url');   // explicit key, not the first project (review R-07)
?>
<!DOCTYPE html>
<html lang="<?= e($lang) ?>">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title><?= e(t($textKey . '.title')) ?></title>
<meta name="description" content="<?= e(t($isError ? $textKey . '.text' : $textKey . '.description')) ?>">
<?php if ($noIndex): ?>
<meta name="robots" content="noindex">
<?php endif; ?>
<?php if (!$isError): ?>
<link rel="canonical" href="<?= e(absolute_url(page_url($lang, $page))) ?>">
<?php foreach (LANGUAGES as $code): ?>
<link rel="alternate" hreflang="<?= e($code) ?>" href="<?= e(absolute_url(page_url($code, $page))) ?>">
<?php endforeach; ?>
<link rel="alternate" hreflang="x-default" href="<?= e(absolute_url(page_url(DEFAULT_LANGUAGE, $page))) ?>">
<?php endif; ?>
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/css/style.css">
<script src="/assets/js/theme.js"></script>
<script src="/assets/js/main.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main"><?= e(t('site.skip')) ?></a>

<header class="site-header">
  <div class="wrap header-inner">
    <div class="brand">
      <a class="site-name" href="<?= e(page_url($lang, 'home')) ?>"><?= e(t('site.name')) ?></a>
      <p class="site-role"><?= e(t('site.role')) ?></p>
    </div>

    <div class="header-tools">
      <nav class="lang-switch" aria-label="<?= e(t('site.lang_label')) ?>">
        <ul>
          <?php foreach (LANGUAGES as $code): ?>
          <li><a href="<?= e(page_url($code, $page)) ?>" hreflang="<?= e($code) ?>" lang="<?= e($code) ?>"<?= $code === $lang ? ' aria-current="true"' : '' ?>><?= e(language_name($code)) ?></a></li>
          <?php endforeach; ?>
        </ul>
      </nav>
      <button type="button" class="theme-toggle" aria-label="<?= e(t('site.theme_toggle')) ?>" title="<?= e(t('site.theme_toggle')) ?>">
        <svg aria-hidden="true" focusable="false" width="20" height="20" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 3a9 9 0 0 0 0 18z" fill="currentColor"/></svg>
      </button>
      <button type="button" class="menu-toggle" aria-expanded="false" aria-controls="site-nav"><?= e(t('site.menu')) ?></button>
    </div>

    <nav id="site-nav" class="site-nav" aria-label="<?= e(t('site.nav_label')) ?>">
      <ul>
        <?php foreach (NAV_PAGES as $navPage): ?>
        <li><a href="<?= e(page_url($lang, $navPage)) ?>"<?= $navPage === $page ? ' aria-current="page"' : '' ?>><?= e(t('nav.' . $navPage)) ?></a></li>
        <?php endforeach; ?>
      </ul>
    </nav>
  </div>
</header>

<main id="main" class="wrap" tabindex="-1">
<?= $content ?>
</main>

<footer class="site-footer">
  <div class="wrap">
    <p><?= e(t('site.footer_rights')) ?></p>
    <ul class="footer-links">
      <li><a href="<?= e(page_url($lang, 'privacy')) ?>"<?= $page === 'privacy' ? ' aria-current="page"' : '' ?>><?= e(t('site.footer_privacy')) ?></a></li>
      <?php if ($user === null): ?>
      <li><a href="<?= e(page_url($lang, 'login')) ?>"<?= $page === 'login' ? ' aria-current="page"' : '' ?>><?= e(t('site.footer_login')) ?></a></li>
      <?php else: ?>
      <li><a href="<?= e(page_url($lang, 'private')) ?>"<?= $page === 'private' ? ' aria-current="page"' : '' ?>><?= e(t('site.footer_private')) ?></a></li>
      <li>
        <form class="inline-form" method="post" action="<?= e(page_url($lang, 'logout')) ?>">
          <?= csrf_field() ?>
          <button type="submit" class="link-button"><?= e(t('site.footer_logout')) ?></button>
        </form>
      </li>
      <?php endif; ?>
      <?php if ($sourceUrl !== ''): ?>
      <li><a href="<?= e($sourceUrl) ?>"><?= e(t('site.footer_source')) ?></a></li>
      <?php endif; ?>
    </ul>
  </div>
</footer>
</body>
</html>
