<?php
declare(strict_types=1);
/** 500: server error (the details are only in the error log). @var string $lang */
?>
<h1><?= e(t('errors.500.h1')) ?></h1>
<p class="lead"><?= e(t('errors.500.text')) ?></p>
<p><a href="<?= e(page_url($lang, 'home')) ?>"><?= e(t('errors.500.home')) ?></a></p>
