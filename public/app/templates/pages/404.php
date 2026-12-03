<?php
declare(strict_types=1);
/** 404: page not found. @var string $lang */
?>
<h1><?= e(t('errors.404.h1')) ?></h1>
<p class="lead"><?= e(t('errors.404.text')) ?></p>
<p><a href="<?= e(page_url($lang, 'home')) ?>"><?= e(t('errors.404.home')) ?></a></p>
