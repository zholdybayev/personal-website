<?php
declare(strict_types=1);
/** Projects: a link is shown only when the project has a URL. */
?>
<h1><?= e(t('pages.projects.h1')) ?></h1>
<p class="lead"><?= e(t('pages.projects.intro')) ?></p>

<?php foreach (t_list('pages.projects.items') as $project): ?>
<article class="entry">
  <h2><?= e($project['name']) ?></h2>
  <p class="meta"><?= e($project['year']) ?></p>
  <p><strong><?= e(t('pages.projects.role_label')) ?>:</strong> <?= e($project['role']) ?></p>
  <p><?= e($project['text']) ?></p>
  <?php if ($project['url'] !== ''): ?>
  <p><a href="<?= e($project['url']) ?>"><?= e($project['link_text'] !== '' ? $project['link_text'] : t('pages.projects.link_label')) ?></a></p>
  <?php endif; ?>
</article>
<?php endforeach; ?>
