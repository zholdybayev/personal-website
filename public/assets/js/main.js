/*
 * Small enhancements. The site works without this file:
 * 1. mobile menu button, 2. theme button, 3. contact form checks in the page language,
 * 4. a confirmation question before deleting a message.
 */
(function () {
  'use strict';

  /* ---------- 1. Mobile menu ---------- */
  var menuButton = document.querySelector('.menu-toggle');
  var nav = document.getElementById('site-nav');

  function setMenuOpen(open) {
    menuButton.setAttribute('aria-expanded', open ? 'true' : 'false');
    nav.classList.toggle('is-open', open);
  }

  if (menuButton && nav) {
    menuButton.addEventListener('click', function () {
      setMenuOpen(menuButton.getAttribute('aria-expanded') !== 'true');
    });
    // Escape closes the open menu and returns focus to the button.
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && nav.classList.contains('is-open')) {
        setMenuOpen(false);
        menuButton.focus();
      }
    });
  }

  /* ---------- 2. Theme button ---------- */
  var themeButton = document.querySelector('.theme-toggle');

  function currentTheme() {
    var chosen = document.documentElement.getAttribute('data-theme');
    if (chosen === 'light' || chosen === 'dark') {
      return chosen;
    }
    var systemDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    return systemDark ? 'dark' : 'light';
  }

  if (themeButton) {
    themeButton.addEventListener('click', function () {
      var next = currentTheme() === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      try {
        window.localStorage.setItem('theme', next);
      } catch (error) {
        // Not saved, but the theme still changes for this page.
      }
    });
  }

  /* ---------- 3. Contact form validation ---------- */
  // Messages come from data-* attributes on the form, so they are in the page language.
  // The server checks everything again; this only gives faster feedback.
  var form = document.querySelector('form[data-validate]');
  var summary = document.getElementById('error-summary');

  // Length in characters (Array.from counts emoji as one, like PHP mb_strlen).
  function textLength(value) {
    return Array.from(value).length;
  }

  function fieldError(field) {
    var messages = form.dataset;
    if (field.type === 'checkbox') {
      return field.checked ? '' : messages.msgConsent;
    }
    var value = field.value.trim();
    var min = parseInt(field.getAttribute('minlength') || '0', 10);
    var max = parseInt(field.getAttribute('maxlength') || '0', 10);
    if (value === '') {
      return messages.msgRequired;
    }
    if (min && textLength(value) < min) {
      return messages.msgTooShort.replace('{min}', String(min));
    }
    if (max && textLength(value) > max) {
      return messages.msgTooLong.replace('{max}', String(max));
    }
    if (field.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
      return messages.msgEmail;
    }
    return '';
  }

  // Shows or clears the message under one field.
  function showFieldError(field, message) {
    var box = document.getElementById(field.id + '-error');
    if (message) {
      box.textContent = message;
      box.hidden = false;
      field.setAttribute('aria-invalid', 'true');
      field.setAttribute('aria-describedby', box.id);
    } else {
      box.textContent = '';
      box.hidden = true;
      field.removeAttribute('aria-invalid');
      field.removeAttribute('aria-describedby');
    }
  }

  // Rebuilds the error summary with one link per invalid field.
  function showSummary(problems) {
    var list = summary.querySelector('ul');
    list.textContent = '';
    problems.forEach(function (problem) {
      var link = document.createElement('a');
      link.href = '#' + problem.field.id;
      link.textContent = problem.label ? problem.label + ': ' + problem.message : problem.message;
      var item = document.createElement('li');
      item.appendChild(link);
      list.appendChild(item);
    });
    summary.hidden = problems.length === 0;
  }

  function labelText(field) {
    if (field.type === 'checkbox') {
      return '';   // the consent message is already clear on its own
    }
    var label = form.querySelector('label[for="' + field.id + '"]');
    return label ? label.textContent.trim() : '';
  }

  if (form && summary) {
    var fields = Array.prototype.slice.call(form.querySelectorAll('[required]'));

    form.addEventListener('submit', function (event) {
      var problems = [];
      fields.forEach(function (field) {
        var message = fieldError(field);
        showFieldError(field, message);
        if (message) {
          problems.push({ field: field, label: labelText(field), message: message });
        }
      });
      if (problems.length > 0) {
        event.preventDefault();
        showSummary(problems);
        summary.focus();
      }
    });

    // When a field with an error is corrected, its message disappears.
    fields.forEach(function (field) {
      var eventName = field.type === 'checkbox' ? 'change' : 'input';
      field.addEventListener(eventName, function () {
        if (field.getAttribute('aria-invalid') === 'true' && fieldError(field) === '') {
          showFieldError(field, '');
        }
      });
    });

    // Links in the summary move keyboard focus into the field, not only scroll to it.
    summary.addEventListener('click', function (event) {
      var link = event.target.closest('a');
      var target = link && document.getElementById(link.getAttribute('href').slice(1));
      if (target) {
        event.preventDefault();
        target.focus();
      }
    });
  }

  /* ---------- 4. Confirm before deleting ---------- */
  // The question comes from data-confirm (page language). "Cancel" stops the form.
  /* ---------- Focus on messages from the server (review R-03) ---------- */
  // After a page load with a success or error note from the server, move focus to it,
  // so screen readers read it at once.
  var serverNote = document.querySelector('#error-summary:not([hidden]), main .notice');
  if (serverNote) {
    serverNote.setAttribute('tabindex', '-1');
    serverNote.focus();
  }

  // Without JavaScript the form is sent directly, as before.
  Array.prototype.forEach.call(document.querySelectorAll('form[data-confirm]'), function (confirmForm) {
    confirmForm.addEventListener('submit', function (event) {
      if (!window.confirm(confirmForm.getAttribute('data-confirm'))) {
        event.preventDefault();
      }
    });
  });
})();
