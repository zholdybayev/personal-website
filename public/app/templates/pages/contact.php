<?php
declare(strict_types=1);
/**
 * Contact: public links and the contact form.
 * @var string  $lang
 * @var array   $values     form values (re-filled after an error)
 * @var array   $errors     [field => message] from server-side validation
 * @var ?string $formError  message for the whole form (expired form, rate limit, database error)
 * @var bool    $sent       true after a successful send (?sent=1)
 */
$labels = ['name' => t('form.name'), 'email' => t('form.email'), 'message' => t('form.message')];

// Consent text with the privacy link placed where {link} stands (word order differs by language).
// The text is escaped first, so the only HTML added is our own link.
$consentLink = '<a href="' . e(page_url($lang, 'privacy')) . '">' . e(t('form.consent_link')) . '</a>';
$consentText = e(t('form.consent'));
$consentHtml = str_contains($consentText, '{link}')
    ? str_replace('{link}', $consentLink, $consentText)
    : $consentText . ' ' . $consentLink;

/** Attributes that connect a field with its error message (only when there is an error). */
$errorAttributes = function (string $field) use ($errors): string {
    return isset($errors[$field]) ? ' aria-invalid="true" aria-describedby="contact-' . $field . '-error"' : '';
};
?>
<h1><?= e(t('pages.contact.h1')) ?></h1>
<p class="lead"><?= e(t('pages.contact.intro')) ?></p>

<section class="section" aria-labelledby="links-heading">
  <h2 id="links-heading"><?= e(t('pages.contact.links_heading')) ?></h2>
  <ul class="link-list">
    <?php foreach (t_list('pages.contact.links') as $link): ?>
    <li><span class="link-label"><?= e($link['label']) ?></span> <a href="<?= e($link['url']) ?>" rel="me"><?= e($link['text']) ?></a></li>
    <?php endforeach; ?>
  </ul>
</section>

<section class="section" aria-labelledby="form-heading">
  <h2 id="form-heading"><?= e(t('pages.contact.form_heading')) ?></h2>

  <?php if ($sent): ?>
  <div class="notice notice-success" role="status"><?= e(t('pages.contact.success')) ?></div>
  <?php endif; ?>

  <?php if ($formError !== null): ?>
  <div class="notice notice-error" role="alert"><?= e($formError) ?></div>
  <?php endif; ?>

  <div id="error-summary" class="notice notice-error error-summary" role="alert" tabindex="-1"<?= $errors === [] ? ' hidden' : '' ?>>
    <h3><?= e(t('form.errors_heading')) ?></h3>
    <ul>
      <?php foreach ($errors as $field => $message): ?>
      <li><a href="#contact-<?= e($field) ?>"><?= e(isset($labels[$field]) ? $labels[$field] . ': ' . $message : $message) ?></a></li>
      <?php endforeach; ?>
    </ul>
  </div>

  <form class="form" method="post" action="<?= e(page_url($lang, 'contact')) ?>" novalidate data-validate
        data-msg-required="<?= e(t('form.required')) ?>"
        data-msg-email="<?= e(t('form.invalid_email')) ?>"
        data-msg-too-short="<?= e(t('form.too_short')) ?>"
        data-msg-too-long="<?= e(t('form.too_long')) ?>"
        data-msg-consent="<?= e(t('form.consent_required')) ?>">
    <?= csrf_field() ?>

    <div class="field">
      <label for="contact-name"><?= e($labels['name']) ?></label>
      <input id="contact-name" name="name" type="text" autocomplete="name" required
             minlength="<?= CONTACT_LIMITS['name']['min'] ?>" maxlength="<?= CONTACT_LIMITS['name']['max'] ?>"
             value="<?= e($values['name']) ?>"<?= $errorAttributes('name') ?>>
      <p id="contact-name-error" class="field-error"<?= isset($errors['name']) ? '' : ' hidden' ?>><?= e($errors['name'] ?? '') ?></p>
    </div>

    <div class="field">
      <label for="contact-email"><?= e($labels['email']) ?></label>
      <input id="contact-email" name="email" type="email" autocomplete="email" required
             maxlength="<?= CONTACT_LIMITS['email']['max'] ?>"
             value="<?= e($values['email']) ?>"<?= $errorAttributes('email') ?>>
      <p id="contact-email-error" class="field-error"<?= isset($errors['email']) ? '' : ' hidden' ?>><?= e($errors['email'] ?? '') ?></p>
    </div>

    <div class="field">
      <label for="contact-message"><?= e($labels['message']) ?></label>
      <textarea id="contact-message" name="message" rows="7" required
                minlength="<?= CONTACT_LIMITS['message']['min'] ?>" maxlength="<?= CONTACT_LIMITS['message']['max'] ?>"<?= $errorAttributes('message') ?>><?= e($values['message']) ?></textarea>
      <p id="contact-message-error" class="field-error"<?= isset($errors['message']) ? '' : ' hidden' ?>><?= e($errors['message'] ?? '') ?></p>
    </div>

    <div class="field">
      <div class="check">
        <input id="contact-consent" name="consent" type="checkbox" value="1" required<?= $values['consent'] ? ' checked' : '' ?><?= $errorAttributes('consent') ?>>
        <label for="contact-consent"><?= $consentHtml ?></label>
      </div>
      <p id="contact-consent-error" class="field-error"<?= isset($errors['consent']) ? '' : ' hidden' ?>><?= e($errors['consent'] ?? '') ?></p>
    </div>

    <?php /* Honeypot: hidden from people; a bot that fills it gets a fake "sent" page. */ ?>
    <div class="hp">
      <input id="contact-website" name="website" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" value="">
    </div>

    <button type="submit" class="button"><?= e(t('form.submit')) ?></button>
  </form>
</section>
