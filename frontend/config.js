// AgriVeda Runtime API Configuration
// - Locally (localhost / 127.0.0.1), uses same-origin relative API paths ("").
// - On Vercel static hosting, replace the URL below with your deployed Render backend URL (no trailing slash).
(function () {
  var h = (window.location && window.location.hostname) || '';
  var isLocal = !h || h === 'localhost' || h === '127.0.0.1';
  window.AGRIVEDA_API_BASE = isLocal
    ? ''
    : 'https://YOUR-RENDER-SERVICE.onrender.com';
})();
