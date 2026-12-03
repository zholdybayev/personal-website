<?php
declare(strict_types=1);
/** Education: university and school, newest first. */
?>
<h1><?= e(t('pages.education.h1')) ?></h1>
<p class="lead"><?= e(t('pages.education.intro')) ?></p>

<?php foreach (t_list('pages.education.items') as $item): ?>
<section class="entry">
  <h2><?= e($item['title']) ?></h2>
  <p class="meta"><?= e($item['period']) ?> · <?= e($item['place']) ?></p>
  <ul>
    <?php foreach ($item['details'] as $detail): ?>
    <li><?= e($detail) ?></li>
    <?php endforeach; ?>
  </ul>
</section>
<?php endforeach; ?>
