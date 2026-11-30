// Material detail view (#113). Reads approved records only, from
// GET /materials and GET /materials/{id} in prototype/validation/app.py.
// Every value is written with textContent, never as HTML.
'use strict';

const el = (id) => document.getElementById(id);
const COPY_TEXT = { ok: 'Checksum verified', missing: 'Stored copy missing', 'checksum mismatch': 'Stored copy does not match its checksum' };

function text(tag, value, className) {
    const node = document.createElement(tag);
    node.textContent = value;
    if (className) node.className = className;
    return node;
}

async function getJson(path) {
    const response = await fetch(path);
    let data = null;
    try { data = await response.json(); } catch (_) { data = null; }
    return { status: response.status, data };
}

let latestRequest = 0;   // only the newest detail request may update the page

// Returns the id from ?id=, null when there is none, or false when it is not a number.
function selectedId() {
    const id = new URLSearchParams(window.location.search).get('id');
    if (id === null) return null;
    return /^\d+$/.test(id) ? id : false;
}

function showMessage(message, isError) {
    el('message').textContent = message;
    el('message').className = isError ? 'message err' : 'message';
    el('message').classList.remove('hidden');
    el('detail').classList.add('hidden');
}

// Optional values (vendor, lot) show "Not recorded" instead of failing.
function addRow(list, label, value, asCode) {
    list.appendChild(text('dt', label));
    const dd = document.createElement('dd');
    if (value === null || value === undefined || value === '') {
        dd.appendChild(text('span', 'Not recorded', 'absent'));
    } else {
        dd.appendChild(text(asCode ? 'code' : 'span', String(value)));
    }
    list.appendChild(dd);
}

function render(detail) {
    el('title').textContent = `Material ${detail.material_code}`;
    const approval = detail.approval;
    el('subline').replaceChildren(
        text('span', 'Approved', 'badge'),
        `  Record #${detail.record_id}  |  approved by ${approval.approved_by || 'unknown'} at ${approval.approved_at}`,
    );

    const ident = el('identification');
    ident.replaceChildren();
    addRow(ident, 'Material ID', detail.material_code);
    addRow(ident, 'Lot number', detail.lot_number);
    addRow(ident, 'Vendor', detail.vendor);

    const rows = el('property-rows');
    rows.replaceChildren(...detail.properties.map((p) => {
        const tr = document.createElement('tr');
        tr.append(text('td', p.property_name), text('td', p.value), text('td', p.unit));
        return tr;
    }));
    el('no-properties').classList.toggle('hidden', detail.properties.length > 0);

    const source = detail.source;
    const src = el('source');
    src.replaceChildren();
    addRow(src, 'Source category', source.category);
    addRow(src, 'File name', source.filename);
    addRow(src, 'S3 object key', source.s3_object_key, true);
    addRow(src, 'Checksum', source.checksum, true);
    src.appendChild(text('dt', 'Stored copy'));
    const copy = document.createElement('dd');
    copy.appendChild(text('span', COPY_TEXT[source.copy_check] || source.copy_check,
        source.copy_check === 'ok' ? 'copy-ok' : 'copy-bad'));
    src.appendChild(copy);

    const link = el('open-pdf');
    link.classList.toggle('hidden', !source.pdf_url);
    if (source.pdf_url) link.href = source.pdf_url; else link.removeAttribute('href');

    el('message').classList.add('hidden');
    el('detail').classList.remove('hidden');
}

function markCurrent(id) {
    document.querySelectorAll('#material-list button').forEach((button) => {
        button.setAttribute('aria-current', button.dataset.id === String(id) ? 'true' : 'false');
    });
}

async function showDetail(id) {
    const request = ++latestRequest;
    markCurrent(id);
    showMessage(`Loading record #${id}...`);
    const { status, data } = await getJson(`/materials/${id}`);
    if (request !== latestRequest) return;   // a newer click has replaced this one
    if (status === 200 && data) {
        render(data);
    } else if (status === 404) {
        showMessage(`Record #${id} is not an approved material record. Pending and flagged records `
            + 'are reviewed on the review screen and appear here only after approval.', true);
    } else {
        showMessage((data && data.message) || `Could not load record #${id} (HTTP ${status}).`, true);
    }
}

function choose(id) {
    history.replaceState(null, '', `?id=${id}`);
    showDetail(id).catch(() => showMessage('The backend is not reachable.', true));
}

async function start() {
    let materials;
    try {
        const { status, data } = await getJson('/materials');
        if (status !== 200) throw new Error('materials');
        materials = data;
    } catch (_) {
        showMessage('The backend is not reachable. Start it from prototype/ with: '
            + 'uvicorn validation.app:create_app --factory', true);
        return;
    }

    const list = el('material-list');
    list.replaceChildren(...materials.map((m) => {
        const li = document.createElement('li');
        const button = text('button', m.material_code);
        button.type = 'button';
        button.dataset.id = String(m.record_id);
        button.appendChild(text('span', `Record #${m.record_id}  |  lot ${m.lot_number || 'not recorded'}`, 'meta'));
        button.addEventListener('click', () => choose(m.record_id));
        li.appendChild(button);
        return li;
    }));
    el('list-empty').classList.toggle('hidden', materials.length > 0);

    const requested = selectedId();
    if (requested === false) {
        showMessage('The record id in the address is not a number. Choose a record from the list.', true);
        return;
    }
    const id = requested || (materials[0] && materials[0].record_id);
    if (id) {
        await showDetail(id).catch(() => showMessage('The backend is not reachable.', true));
    } else {
        el('message').classList.add('hidden');   // the list panel already says there are none
    }
}

start();
