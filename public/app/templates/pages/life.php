<?php
declare(strict_types=1);
/** Hobbies, achievements and activities outside university. */
?>
<h1><?= e(t('pages.life.h1')) ?></h1>
<p class="lead"><?= e(t('pages.life.intro')) ?></p>

<?php foreach (['hobbies', 'achievements', 'activities'] as $group): ?>
<section class="section" aria-labelledby="<?= e($group) ?>-heading">
  <h2 id="<?= e($group) ?>-heading"><?= e(t('pages.life.' . $group . '_heading')) ?></h2>
  <ul>
    <?php foreach (t_list('pages.life.' . $group) as $item): ?>
    <li><?= e($item) ?></li>
    <?php endforeach; ?>
  </ul>
</section>
<?php endforeach; ?>
