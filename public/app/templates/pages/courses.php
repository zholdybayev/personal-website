<?php
declare(strict_types=1);
/** Courses: groups of KBTU courses, each with a short description. */
?>
<h1><?= e(t('pages.courses.h1')) ?></h1>
<p class="lead"><?= e(t('pages.courses.intro')) ?></p>

<?php foreach (t_list('pages.courses.groups') as $group): ?>
<section class="section">
  <h2><?= e($group['title']) ?></h2>
  <ul class="course-list">
    <?php foreach ($group['items'] as $course): ?>
    <li>
      <h3><?= e($course['name']) ?></h3>
      <p><?= e($course['text']) ?></p>
    </li>
    <?php endforeach; ?>
  </ul>
</section>
<?php endforeach; ?>
