<?php
declare(strict_types=1);
/** Privacy statement: what is collected, why, for how long, and how to ask for deletion. */
?>
<h1><?= e(t('pages.privacy.h1')) ?></h1>
<p class="meta"><?= e(t('pages.privacy.updated')) ?></p>

<?php foreach (t_list('pages.privacy.sections') as $section): ?>
<section class="section">
  <h2><?= e($section['heading']) ?></h2>
  <?php foreach ($section['paragraphs'] as $paragraph): ?>
  <p><?= e($paragraph) ?></p>
  <?php endforeach; ?>
</section>
<?php endforeach; ?>
