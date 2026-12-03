/*
 * Loaded in <head> without "defer", so it runs before the page is drawn
 * and there is no flash of the wrong theme.
 */
(function () {
  'use strict';
  var root = document.documentElement;

  // CSS shows the theme and menu buttons only when JavaScript works.
  root.classList.add('js');

  // A saved choice wins; without one, the CSS follows the system setting.
  var saved = null;
  try {
    saved = window.localStorage.getItem('theme');
  } catch (error) {
    // Storage can be blocked (private mode); then the system setting is used.
  }
  if (saved === 'light' || saved === 'dark') {
    root.setAttribute('data-theme', saved);
  }
})();
