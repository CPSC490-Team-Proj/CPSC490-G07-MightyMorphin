/* One navigation definition for static and FastAPI-served prototype pages. */
(() => {
  const base = new URL('../', document.currentScript.src);
  const pages = [
    ['upload', 'Upload', 'upload.html'],
    ['queue', 'Review Queue', 'review-queue.html'],
    ['validation', 'Validate', 'validation.html'],
    ['materials', 'Materials', 'search-view.html'],
    ['analysis', 'Analysis', 'analysis.html'],
  ];
  const nav = document.querySelector('[data-app-navigation]');
  if (!nav) return;
  nav.className = 'app-nav';
  fetch('/demo/mode').then(r => r.ok ? r.json() : null).then(mode => {
    if (!mode?.connected) return;
    const notice = document.createElement('p'); notice.className = 'workflow-banner';
    notice.textContent = mode.report_examples ? 'Synthetic demo · invented identifiers and values · changes are saved locally.' : 'Connected local demo · extraction values are simulated · reviewed data persists across restarts.';
    nav.after(notice);
  }).catch(() => {});

  nav.setAttribute('aria-label', 'Main navigation');
  for (const [id, label, path] of pages) {
    const link = document.createElement('a');
    link.textContent = label;
    link.href = new URL(path, base).href;
    if (id === nav.dataset.appNavigation) link.setAttribute('aria-current', 'page');
    if (id === 'analysis') link.addEventListener('click', event => {
      // Preserve the Materials page's selected-record handoff.
      if (nav.dataset.appNavigation === 'materials' && typeof getSelectedMaterialIds === 'function'
          && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
        link.href = new URL(path, base).href + '?ids=' + encodeURIComponent(getSelectedMaterialIds().join(','));
      }
    });
    nav.append(link);
  }
})();
