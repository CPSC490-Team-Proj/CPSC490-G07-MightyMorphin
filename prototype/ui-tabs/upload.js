/* Upload UI owns selection only. The server validates, stores and queues PDFs. */
'use strict';
const byId = id => document.getElementById(id);
let rows = [], busy = false, connected = false;
let configuration = {max_files: 10, max_bytes: 10 * 1024 * 1024, document_types: {COC: 'Certificate of Conformance', TEST_REPORT: 'Material test report'}};

function validation(file) {
  if (!/\.pdf$/i.test(file.name)) return 'Only PDF documents are accepted.';
  if (!file.size) return 'This file is empty.';
  if (file.size > configuration.max_bytes) return 'This PDF exceeds 10 MiB.';
  return '';
}
function addFiles(files) {
  if (busy) return;
  let skipped = 0;
  for (const file of files) {
    if (rows.length >= configuration.max_files) { skipped++; continue; }
    const error = validation(file);
    rows.push({id: crypto.randomUUID(), file, type: 'COC', vendor: '', status: error ? 'invalid' : 'ready', message: error || 'Ready to upload', result: null});
  }
  byId('selection-feedback').textContent = skipped ? `${skipped} file(s) not added: a batch holds at most ${configuration.max_files}. Remove a file before adding more.` : '';
  render();
}
function controls() {
  byId('files').disabled = busy;
  byId('clear').disabled = busy || !rows.length;
  byId('demo-outcome').disabled = busy;
  byId('submit').disabled = busy || !connected || !rows.some(r => ['ready', 'failed'].includes(r.status));
  byId('submit').textContent = busy ? 'Uploading…' : 'Upload and process';
  byId('retry').hidden = !rows.some(r => r.status === 'failed');
  byId('retry').disabled = busy || !connected;
}
function render() {
  const body = byId('file-rows'); body.replaceChildren();
  byId('selection-count').textContent = rows.length ? `${rows.length} selected document${rows.length === 1 ? '' : 's'}` : 'No files selected';
  for (const row of rows) {
    const tr = body.insertRow();
    const name = tr.insertCell(); name.textContent = row.file.name;
    const size = document.createElement('small'); size.textContent = `${(row.file.size / 1024).toFixed(1)} KiB`; name.append(size);
    const type = document.createElement('select'); type.setAttribute('aria-label', `Document type for ${row.file.name}`);
    for (const [value, label] of Object.entries(configuration.document_types)) type.add(new Option(label, value));
    type.value = row.type; type.disabled = busy || row.status === 'success';
    type.onchange = () => { row.type = type.value; row.id = crypto.randomUUID(); row.status = validation(row.file) ? 'invalid' : 'ready'; row.message = validation(row.file) || 'Ready to upload'; render(); };
    tr.insertCell().append(type);
    const vendor = document.createElement('input'); vendor.type = 'text'; vendor.maxLength = 120; vendor.value = row.vendor; vendor.placeholder = 'Optional vendor'; vendor.setAttribute('aria-label', `Vendor for ${row.file.name}`); vendor.disabled = busy || row.status === 'success';
    vendor.oninput = () => { row.vendor = vendor.value; row.id = crypto.randomUUID(); if (row.status === 'failed') {row.status = 'ready'; row.message = 'Ready to upload'; const message = tr.querySelector('.status'); message.textContent = row.message; message.className = 'status'; controls();} };
    tr.insertCell().append(vendor);
    const status = document.createElement('span'); status.className = 'status' + (['failed', 'invalid'].includes(row.status) ? ' error' : row.status === 'success' ? ' success' : ''); status.textContent = row.message; status.setAttribute('role', 'status');
    const statusCell = tr.insertCell(); statusCell.append(status);
    if (row.result) {const refs = document.createElement('span'); refs.className = 'references'; refs.textContent = `Document: ${row.result.document_id}\nJob: ${row.result.job_id}`; statusCell.append(refs);}
    const remove = document.createElement('button'); remove.type = 'button'; remove.className = 'secondary'; remove.textContent = 'Remove'; remove.disabled = busy; remove.setAttribute('aria-label', `Remove ${row.file.name}`); remove.onclick = () => {rows = rows.filter(r => r !== row); render();}; tr.insertCell().append(remove);
  }
  controls();
}
async function submit(failedOnly = false) {
  if (busy || !connected) return;
  const selected = rows.filter(r => failedOnly ? r.status === 'failed' : ['ready', 'failed'].includes(r.status));
  if (!selected.length) return;
  busy = true; render();
  byId('batch-feedback').textContent = 'Submitting PDFs. Keep this page open until each file has a result.';
  for (const row of selected) {
    row.status = 'uploading'; row.message = 'Uploading and registering processing job…'; render();
    const form = new FormData(); form.append('file', row.file); form.append('document_type', row.type); form.append('vendor', row.vendor); form.append('demo_failure', byId('demo-outcome').value);
    try {
      const response = await fetch('/uploads', {method: 'POST', headers: {'Idempotency-Key': row.id}, body: form});
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'The upload was rejected. Check the file details and retry.');
      row.result = data; row.status = 'success'; row.message = 'Queued for processing (demo)';
    } catch (error) {
      row.status = 'failed'; row.message = error instanceof TypeError || error instanceof SyntaxError ? 'Upload response unavailable. Retry to confirm the result safely.' : error.message;
    }
    render();
  }
  busy = false; render();
  const success = rows.filter(r => r.status === 'success').length, failed = rows.filter(r => r.status === 'failed').length, invalid = rows.filter(r => r.status === 'invalid').length;
  byId('batch-feedback').textContent = `${success} queued, ${failed} failed, ${invalid} invalid. ${failed ? 'Choose the successful demo outcome before retrying simulated failures. Successful files will not be resubmitted.' : 'Queued files are waiting for the demo processor; no extraction or approval has occurred.'}`;
  if (success) {byId('queue-link').hidden = false; byId('queue-link').href = 'review-queue.html?uploaded=' + encodeURIComponent(rows.filter(r => r.result).map(r => r.result.document_id).join(','));}
}
byId('files').onchange = event => {addFiles(event.target.files); event.target.value = '';};
byId('clear').onclick = () => {if (!busy) {rows = []; render(); byId('batch-feedback').textContent = ''; byId('queue-link').hidden = true;}};
byId('submit').onclick = () => submit(); byId('retry').onclick = () => submit(true);
const drop = byId('drop-zone');
for (const name of ['dragenter', 'dragover']) drop.addEventListener(name, event => {event.preventDefault(); if (!busy) drop.classList.add('dragging');});
for (const name of ['dragleave', 'drop']) drop.addEventListener(name, event => {event.preventDefault(); drop.classList.remove('dragging');});
drop.addEventListener('drop', event => addFiles(event.dataTransfer.files));
render();
(async () => {
  try {
    const response = await fetch('/uploads/config'); if (!response.ok) throw Error(); configuration = await response.json(); connected = true;
    byId('connection').textContent = 'Local upload service ready. Originals and job references are stored locally.';
    byId('current-user').textContent = `${configuration.user} · no live sign-in`;
  } catch {
    byId('connection').className = 'error'; byId('connection').textContent = 'Upload service unavailable. Start the FastAPI server using the prototype README; a static file server cannot accept uploads.'; byId('sample').hidden = true;
  }
  render();
})();
