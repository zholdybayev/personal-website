<?php
declare(strict_types=1);
/**
 * Private area (login required). Both roles see the phone; only the owner sees the inbox.
 * @var string $lang
 * @var array  $user      ['id', 'username', 'role']
 * @var array  $messages  inbox rows (owner only), newest first
 * @var ?string $note    one-time note: 'message_deleted', 'message_not_found' or null
 */
$isOwner = $user['role'] === 'owner';
$roleName = t($isOwner ? 'pages.private.role_owner' : 'pages.private.role_reviewer');
$phone = config('private_phone');
?>
<h1><?= e(t('pages.private.h1')) ?></h1>
<p class="lead"><?= e(t('pages.private.signed_in', ['user' => $user['username'], 'role' => $roleName])) ?></p>

<?php if ($note === 'message_deleted'): ?>
<div class="notice notice-success" role="status"><?= e(t('pages.private.inbox_deleted')) ?></div>
<?php elseif ($note === 'message_not_found'): ?>
<div class="notice notice-error" role="alert"><?= e(t('pages.private.inbox_not_found')) ?></div>
<?php endif; ?>

<section class="section" aria-labelledby="private-contact-heading">
  <h2 id="private-contact-heading"><?= e(t('pages.private.contact_heading')) ?></h2>
  <dl class="details">
    <dt><?= e(t('pages.private.phone_label')) ?></dt>
    <dd><a href="tel:<?= e(preg_replace('/[^0-9+]/', '', $phone)) ?>"><?= e($phone) ?></a></dd>
  </dl>
</section>

<section class="section" aria-labelledby="inbox-heading">
  <h2 id="inbox-heading"><?= e(t('pages.private.inbox_heading')) ?></h2>
  <?php if (!$isOwner): ?>
  <p><?= e(t('pages.private.inbox_owner_only')) ?></p>
  <?php else: ?>
  <p class="meta"><?= e(t('pages.private.inbox_retention')) ?></p>
    <?php if ($messages === []): ?>
  <p><?= e(t('pages.private.inbox_empty')) ?></p>
    <?php else: ?>
  <ol class="inbox">
      <?php foreach ($messages as $message): ?>
    <li class="message">
      <dl class="details">
        <dt><?= e(t('pages.private.inbox_from')) ?></dt>
        <dd id="message-<?= (int) $message['id'] ?>-from"><?= e($message['name']) ?></dd>
        <dt><?= e(t('pages.private.inbox_email')) ?></dt>
        <dd><a href="mailto:<?= e($message['email']) ?>"><?= e($message['email']) ?></a></dd>
        <dt><?= e(t('pages.private.inbox_date')) ?></dt>
        <dd><time datetime="<?= e(str_replace(' ', 'T', $message['created_at'])) ?>"><?= e(substr($message['created_at'], 0, 16)) ?></time></dd>
        <dt><?= e(t('pages.private.inbox_lang')) ?></dt>
        <dd><?= e(language_name($message['lang'])) ?></dd>
      </dl>
      <p class="message-body"><?= e($message['body']) ?></p>
      <form method="post" action="<?= e(page_url($lang, 'private/delete')) ?>" data-confirm="<?= e(t('pages.private.inbox_confirm')) ?>">
        <?= csrf_field() ?>
        <input type="hidden" name="id" value="<?= (int) $message['id'] ?>">
        <button type="submit" class="button button-secondary" aria-describedby="message-<?= (int) $message['id'] ?>-from"><?= e(t('pages.private.inbox_delete')) ?></button>
      </form>
    </li>
      <?php endforeach; ?>
  </ol>
    <?php endif; ?>
  <?php endif; ?>
</section>

<form method="post" action="<?= e(page_url($lang, 'logout')) ?>">
  <?= csrf_field() ?>
  <button type="submit" class="button button-secondary"><?= e(t('pages.private.logout')) ?></button>
</form>
