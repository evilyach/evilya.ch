(function () {
  var THEMES = ['auto', 'light', 'dark'];
  var ICONS  = { auto: '\u2299', light: '\u2600', dark: '\u263d' }; // ⊙ ☀ ☽
  var LABELS = { auto: 'Auto (system)', light: 'Light', dark: 'Dark' };

  function getTheme() {
    return localStorage.getItem('theme') || 'auto';
  }

  function setTheme(t) {
    if (t === 'auto') {
      localStorage.removeItem('theme');
      document.documentElement.removeAttribute('data-theme');
    } else {
      localStorage.setItem('theme', t);
      document.documentElement.setAttribute('data-theme', t);
    }
    updateBtn();
  }

  function updateBtn() {
    var t = getTheme();
    var btn = document.getElementById('theme-toggle');
    if (btn) {
      btn.textContent = ICONS[t];
      btn.title = LABELS[t];
    }
  }

  window.cycleTheme = function () {
    var t = getTheme();
    setTheme(THEMES[(THEMES.indexOf(t) + 1) % THEMES.length]);
  };

  document.addEventListener('DOMContentLoaded', updateBtn);
}());
