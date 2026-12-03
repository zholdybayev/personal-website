<?php
declare(strict_types=1);
/** Plans: short- and long-term goals in order. */
?>
<h1><?= e(t('pages.plans.h1')) ?></h1>
<p class="lead"><?= e(t('pages.plans.intro')) ?></p>

<ol class="timeline">
  <?php foreach (t_list('pages.plans.items') as $plan): ?>
  <li>
    <p class="meta"><?= e($plan['when']) ?></p>
    <h2><?= e($plan['title']) ?></h2>
    <p><?= e($plan['text']) ?></p>
  </li>
  <?php endforeach; ?>
</ol>
