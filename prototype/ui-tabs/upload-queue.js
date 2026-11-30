/* Backend upload intake is kept separate from the existing illustrative queue. */
(() => {
  const section = document.getElementById('uploaded-intake');
  const message = document.getElementById('uploaded-feedback');
  async function refresh() {
    try {
      const response = await fetch('/uploads');
      if (!response.ok) throw Error();
      const documents = await response.json();
      const requested = new URLSearchParams(location.search).get('uploaded');
      const selected = new Set((requested || '').split(','));
      const body = document.getElementById('uploaded-rows'); body.replaceChildren();
      for (const d of documents) {
        const row = body.insertRow();
        for (const value of [d.filename, d.document_type, d.vendor || '—', `${d.status} / ${d.job_status} (demo)`, d.document_id, d.job_id]) row.insertCell().textContent = value;
        if (selected.has(d.document_id)) row.setAttribute('data-just-uploaded', 'true');
      }
      section.hidden = !documents.length && !requested;
      const missing = [...selected].filter(id => id && !documents.some(d => d.document_id === id));
      message.textContent = missing.length ? 'Some incoming document references are unavailable in this local store.' : `${documents.length} uploaded document(s) in the local demo queue. Extraction is not connected; no candidate values or approved records have been created.`;
    } catch {
      section.hidden = !new URLSearchParams(location.search).has('uploaded');
      message.textContent = 'Uploaded documents could not be loaded. Start or reconnect to the FastAPI server, then refresh this section.';
    }
  }
  document.getElementById('refresh-uploads').onclick = refresh;
  refresh();
})();
