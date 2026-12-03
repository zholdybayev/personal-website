<?php
declare(strict_types=1);
/** Home page: photo, introduction and links to every section. @var string $lang */
?>
<div class="intro">
  <picture class="portrait">
    <source type="image/webp" srcset="/assets/img/anuar-320.webp 320w, /assets/img/anuar-640.webp 640w" sizes="(min-width: 760px) 220px, 200px">
    <img src="/assets/img/anuar-640.jpg" srcset="/assets/img/anuar-320.jpg 320w, /assets/img/anuar-640.jpg 640w" sizes="(min-width: 760px) 220px, 200px" width="640" height="793" alt="<?= e(t('pages.home.photo_alt')) ?>" fetchpriority="high">
  </picture>
  <div class="intro-text">
    <h1><?= e(t('pages.home.h1')) ?></h1>
    <p class="lead"><?= e(t('pages.home.lead')) ?></p>
    <p><?= e(t('pages.home.text')) ?></p>
  </div>
</div>

<section class="section" aria-labelledby="sections-heading">
  <h2 id="sections-heading"><?= e(t('pages.home.sections_heading')) ?></h2>
  <ul class="section-list">
    <?php foreach (t_list('pages.home.sections') as $sectionPage => $description): ?>
    <li>
      <a href="<?= e(page_url($lang, (string) $sectionPage)) ?>"><?= e(t('nav.' . $sectionPage)) ?></a>
      <span class="muted"><?= e($description) ?></span>
    </li>
    <?php endforeach; ?>
  </ul>
</section>
