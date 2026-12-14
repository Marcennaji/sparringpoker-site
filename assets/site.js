(function () {
  function init() {
    var lang = document.documentElement.lang;
    document.querySelectorAll('[data-current-year]').forEach(function (element) {
      element.textContent = new Date().getFullYear();
    });
    fetch('/assets/version.json').then(function (response) {
      return response.json();
    }).then(function (release) {
      if (!release.latest_version) return;
      document.querySelectorAll('.version-badge').forEach(function (badge) {
        var version = document.createElement('strong');
        version.textContent = 'v' + release.latest_version;
        badge.appendChild(version);
        if (release.release_date) {
          var date = new Date(release.release_date + 'T12:00:00');
          badge.appendChild(document.createElement('br'));
          badge.appendChild(document.createTextNode(date.toLocaleDateString(
            lang === 'fr' ? 'fr-FR' : 'en-US', {month: 'short', day: 'numeric', year: 'numeric'}
          )));
        }
        badge.appendChild(document.createElement('br'));
        badge.appendChild(document.createTextNode(lang === 'fr' ? 'Nouveautés →' : 'What’s new? →'));
        badge.style.display = 'inline-block';
      });
    }).catch(function () {});
    var platform = navigator.userAgentData && navigator.userAgentData.platform;
    if (/android/i.test(platform || '') || /android/i.test(navigator.userAgent)) {
      document.body.classList.add('is-android-phone');
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
