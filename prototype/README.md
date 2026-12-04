# Prototype

Proof-of-concept code for 〈project title〉. **Prototype v0 is due Sep 27** with
the proposal, and it grows every sprint; the Week-8 in-class check demos from
this folder.

This example implements the login slice behind story
[#3](../../../issues/3) and task [#5](../../../issues/5) — deliberately tiny,
because a prototype exists to answer one risky question, not to be the
product. **Replace it with yours** and keep the shape: a small module, a test
per acceptance criterion, and run instructions below that work on a machine
that has never seen your project.

## How to run

```bash
cd prototype
python login.py                 # smoke run: prints a truncated session token
```

**Page 3 validation screen (#88):**

```bash
cd prototype
python3 -m venv ~/.venvs/materials-db && source ~/.venvs/materials-db/bin/activate
# Windows: py -m venv %USERPROFILE%\.venvs\materials-db, then %USERPROFILE%\.venvs\materials-db\Scripts\activate
pip install -r requirements.txt
uvicorn validation.app:create_app --factory
```

Then open http://127.0.0.1:8000/ui-tabs/validation.html and stop the server with Ctrl+C. Keep the
virtual environment **outside the repository** (as above): the harness's secret
scan (G5) reads every file in the repo folder, including a `.venv` inside it, and
reports false alarms in the installed packages. The demo
script and the list of mocked services are in
[Page 3 validation prototype (#88)](#page-3-validation-prototype-88) below.

## How to test

```bash
cd prototype
pip install -r requirements.txt pytest   # once
python -m pytest -q             # login example + page 3 tests
```

CI runs exactly these tests on every pull request (job **Prototype build &
tests**). If you use Node instead of Python, put a `package.json` here with a
`test` script and CI will detect and run that instead.

## What it proves

That credentials can be checked and a session token issued, with unknown-user
and wrong-password failures indistinguishable to the caller — the riskiest
assumption in 〈the epic this belongs to〉.

## Status

| Sprint | Increment |
|---|---|
| v0 (Sep 27) | login check + 4 tests (this example) |
| Sprint 1 | 〈what you added〉 |


## Page 5 analysis prototype (#95)

From the repository root, run `python3 -m http.server 8000 --directory prototype`
and open `http://localhost:8000/ui-tabs/analysis.html`. Node.js 18+ runs the
dependency-free behavioral checks: `node --test prototype/ui-tabs/analysis.test.js`.
The existing login example above is unrelated to analysis and remains unchanged.

This screen uses synthetic records only, with values, units, dates and approval
states in `ui-tabs/analysis.js`. Snowflake, API authorization, Microsoft SSO,
document access, audit logging and export are mocked or unavailable. It performs
no network data retrieval or storage and makes no specification/compliance claims.
Plain HTML/JavaScript follows the existing prototype style; it does not settle
the production React/Vue decision.

Select at least two compatible approved values for comparison or trend; range
supports one value. Use the property/view controls to change the table and chart.
Record 3 demonstrates incompatible units, record 4 a missing strength, and record
5 an unapproved record. Clear the selection to see an empty state. Toggle
Simulate service failure to test retry without losing selection. No conversion
is performed; the table retains the underlying numeric value without display
rounding. JavaScript numbers have normal floating-point limitations, so the
production decimal precision contract remains an integration requirement.

The Materials page now forwards selected IDs using `?ids=1,2`. Only fixture IDs
1–5 resolve; unknown incoming IDs are reported instead of invented data. The
Page 4 demo's display labels are separate fixtures; shared-record integration
with the Materials owner is still required. Trend uses source dates; table rows
identify the record for each point. Backend permission enforcement, production
validation, persistent data, manager-only auditing and export require follow-up.

## Page 2 processing and review queue prototype (#93)

From the repository root, run `python3 -m http.server 8000 --directory prototype`
and open `http://localhost:8000/ui-tabs/review-queue.html`. The page uses the
wireframe's document, status, feedback and action columns, with search by
filename/material ID/vendor and filters for Processing, Failed, Unsupported,
Pending, Flagged and Approved. Approved is an explicit no-match queue state and
links to Materials; an approved record is never shown as waiting for review.

The queue contains synthetic records only. Refreshing a processing row can
finish as Pending or simulate extraction failure; failed rows offer retry and
PDF replacement with request locking, validation and success/error feedback.
Pending and Flagged open an in-page page-3 handoff carrying the document ID and
context. The page-3 workflow is not implemented here, and the handoff does not
approve data. The service-error toggle, loading state, empty queue, no-match
state and processing details are all local demonstrations. The original illustrative queue has no API, database, authentication or file storage connected; the Uploaded documents section separately reads Page 1 intake from the backend.

Node.js 18+ runs the dependency-free behavioral checks with
`node --test prototype/ui-tabs/review-queue.test.js`. The existing Python login
prototype and its tests are unchanged.

## Page 3 validation prototype (#88)

Wireframe page 3, "Validate extracted information", with a working backend. It
follows the page 3 sequence diagram
([#87](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87),
`docs/design/sequence-validation/`): load a pending or flagged record beside its
source PDF, save corrections as a draft, resolve flags, and approve. Every rule
is enforced by the backend, and each write is one transaction.

### Run it

Needs Python 3.12 or newer (CI uses 3.12). From the repository root:

```bash
cd prototype
python3 -m venv ~/.venvs/materials-db             # Windows: py -m venv %USERPROFILE%\.venvs\materials-db
source ~/.venvs/materials-db/bin/activate         # Windows: %USERPROFILE%\.venvs\materials-db\Scripts\activate
pip install -r requirements.txt
uvicorn validation.app:create_app --factory
```

Open http://127.0.0.1:8000/ui-tabs/validation.html. The root URL now opens Upload. The
interactive API documentation is at http://127.0.0.1:8000/docs. The demo
data is rebuilt from fixtures on every start and by **Reset demo data**.
Settings are in `.env.example` (one optional setting, no secrets). The app
refuses a non-empty data folder that it did not create (one without its marker
file). In its own folder it deletes and rebuilds only the database file and the
`s3/` subfolder.

### Test it

```bash
cd prototype
pip install -r requirements.txt pytest
python -m pytest -q
```

`tests/test_validation.py` holds the page 3 tests. Each test name starts with
`test_acN_`, where N is the position (1–9) of the #88 acceptance criterion it
checks. CI runs them in the **Prototype build &
tests** job.

### Demo script

| Record | Shows |
|---|---|
| #1 `vendor-coc-001.pdf`, Flagged | The wireframe example: tensile strength has low confidence, elongation is missing. Click **Approve record**: refused with both flags listed. Type `18` for elongation, tick **Checked against PDF** on tensile strength, **Save draft**, then **Approve record**. |
| #2 `vendor-test-report-002.pdf`, Pending | No flags, so it can be approved directly. Type `abc` or `5000` in a value and **Save draft** to see the automatic checks reject it (HTTP 422, nothing saved). |
| #3 `vendor-coc-003.pdf`, Flagged | Its PDF copy is missing from storage: the preview shows the problem and **Approve record** is disabled. The backend also refuses it (HTTP 409). |
| #4 `vendor-coc-004.pdf`, Approved | Opens read-only; draft and approve requests return HTTP 409. Click **View material details** to open its detail view (#113). |
| #5 `internal-test-report-005.pdf`, Pending | An internal test report with no vendor and no lot. Approve it, then open its material details: vendor and lot show "Not recorded" (#113). |

A draft never changes the review status (as in the sequence diagram); only
approval does. Storage failure: click **Simulate storage failure on next write**, then save a
draft, or approve a record that is ready (for example #2). The write fails inside its transaction (HTTP 503), is rolled back, and the
record keeps its values and its Pending or Flagged status. Retrying works.

### Code layout

The files follow the participants in the sequence diagram.

| Path | Diagram participant | Stand-in for |
|---|---|---|
| `ui-tabs/validation.html`, `validation.js` | Web UI (page 3) | Front-end framework (React or Vue, deferred) |
| `ui-tabs/material-detail.html`, `material-detail.js` | Web UI (material detail, #113) | Front-end framework (React or Vue, deferred) |
| `validation/app.py` | Backend API | FastAPI, provisional under #78 |
| `validation/checks.py` | Automatic checks | Required fields, number format, unit and plausible range |
| `validation/store.py` | Snowflake | SQLite, using the ER diagram's table and column names |
| `validation/documents.py` | AWS S3 (proposed) | A local folder; SHA-256 checksum per PDF |
| `validation/fixtures.py` | (none) | Synthetic records and generated PDFs |

### What is mocked or not built

- **Edwards Microsoft SSO** is mocked as one fixed "Demo Reviewer". There are no
  roles or permissions, so the Manager audit-event endpoint
  (`/manager/records/{id}/audit-events`) has no access control.
- **Snowflake** is replaced by SQLite. Only the tables page 3 needs are created.
  `SOURCE_DOCUMENT.filename` is added because the ER diagram has no file name column.
- **AWS S3** is replaced by a folder under `.data/`. The load response gives the
  screen a PDF address (`/records/{id}/pdf`) instead of the PDF itself, and the
  backend re-checks the checksum when serving it. Streaming versus a short-lived
  S3 link is still undecided.
- **OCR extraction** is mocked: the fixture values and their confidence numbers
  stand in for the three OCR passes. Aggregating confidence, and the about-90%
  threshold, are not implemented.
- **Data is synthetic.** Material IDs, lots, vendors and values are invented,
  and each generated PDF is stamped "SYNTHETIC SAMPLE - NOT A REAL CERTIFICATE".
  The plausible ranges in `checks.py` are broad sanity limits, not material
  specifications.
- **Not built:** rejecting a record, Re-extract / replace (the button is
  disabled), highlighting where a value appears in the PDF, two reviewers
  editing one draft at once, and the page 2 queue handoff (use the record
  picker). Units are not converted, so only each property's standard unit is
  accepted.
- `GET /materials` returns approved records only. It is the data that search
  (page 4) and analysis (page 5) should read. Those pages still use their own
  fixtures, so an approval here does not appear in them yet.
- `/demo/reset`, `/demo/fail-next-write` and `/demo/state` exist only for the demo.
- **Not secured:** writes must be JSON requests, which blocks plain cross-site
  form posts, but there is no login, CSRF token or rate limit. Run it on
  127.0.0.1 only.
- The shared navigation opens Upload, Review Queue, Validate, Materials and
  Analysis under the same server. Navigation is connected, but the independent
  queue/materials/analysis fixture datasets are not connected to page 3 approvals.

### Source-document traceability (#109)

Every material record keeps a permanent link to the PDF it was extracted from:

- `SOURCE_DOCUMENT` stores the S3 object key (unique), the checksum and whether
  the document is a CoC or a test report.
- The extraction hand-off, `Store.add_extracted_record`, always links the new
  record to an existing source document. The fixtures use it in place of real OCR.
- Database triggers stop the link from breaking, even for a connection that
  leaves foreign keys off. A record cannot be moved to another document,
  replaced (`REPLACE INTO`) or deleted. A document's id, key, checksum and type
  cannot be edited, and a document cannot be replaced or deleted while records
  point at it. Other document columns, such as the file name, can still change.
  Replacing a PDF is meant to create a new document row, but replacement is not
  built yet. An extracted record must have at least one property value.
- `GET /records/{id}/source` returns a record's source: file name, CoC or test
  report, vendor, S3 key, checksum, and `copy_check` (`ok`, `missing` or
  `checksum mismatch`). `GET /materials` includes each approved record's
  source (without `copy_check`). For a record still under review, page 3 shows
  the stored copy's key under the PDF preview.

`tests/test_source_references.py` checks the four "Definition of done" items
of #109. Each test name starts with `test_dodN_`. The tests show that the
reference is unchanged after rejected edits, corrections, a failed approval
and approval, and that it is still there when the database file is reopened.
It is still SQLite, not Snowflake. Standard Snowflake tables do not enforce
unique or foreign keys and have no triggers, so production needs these rules
in the backend, the extraction service and table privileges (see proposal §4).

### Material detail view (#113)

`ui-tabs/material-detail.html` shows one **approved** material record: its
material ID, lot and vendor, its mechanical properties, and its source
document. Open it from page 3 with **View material details** on an approved
record, or directly at http://127.0.0.1:8000/ui-tabs/material-detail.html
(it lists every approved record on the left). Choosing a record updates the
address (`?id=N`) without adding a browser history entry, so Back returns to
the previous page rather than the previous record.

- `GET /materials/{id}` returns the detail. It reads the record only if it is
  approved, so pending and flagged values never reach the view. Pending,
  flagged, rejected and unknown ids all get the same 404, so the response does
  not reveal that candidate data exists.
- Vendor and lot are optional: when they are missing the API returns `null`
  and the page shows "Not recorded". A property with no value is left out
  rather than shown as zero.
- The source section shows the category (Certificate of Conformance or test
  report), file name, S3 object key and checksum from #109, and whether the
  stored copy still matches its checksum. The **Open source PDF** link appears
  only when it does.
- `tests/test_material_detail.py` checks the five "Definition of done" items
  of #113. Each test name starts with `test_dodN_`.

The Materials tab still opens the page 4 prototype (#90), which uses its own
fixtures and does not link here yet. Linking each search result to
`material-detail.html?id=N` is part of joining the prototype pages.

## Shared design and page navigation (#195)

All current screens load `ui-tabs/shared/theme.css` for the burgundy palette,
Arial typography, header, page layout and tab appearance. `shared/navigation.js`
defines the same Upload, Review Queue, Validate, Materials and Analysis links
and marks the current screen. Change these shared files for future design work;
keep workflow-specific styles beside each page. New pages should load both shared
files and include `<nav data-app-navigation="materials"></nav>` (use the relevant
page key). The material detail view (#113) loads both and marks Materials
active.

From the repository root, use `python3 -m http.server 8000 --bind 127.0.0.1 --directory prototype`.
Open `/index.html` (redirects to Upload), `/ui-tabs/review-queue.html` (queue),
`/ui-tabs/search-view.html` (Materials), or `/ui-tabs/analysis.html` (Analysis)
at `http://127.0.0.1:8000`. The static server previews Upload, but submissions require the FastAPI server described below.
Validate requires the FastAPI server and dependencies described above, not just
the static server. Stop the static server, start FastAPI from `prototype/`, and
open `/ui-tabs/validation.html`; its navigation also serves the other screens.
These links connect screens, not their independent fixture datasets.


## Page 1 document upload prototype (#86)

Use Python 3.12+ and the existing FastAPI application, not `http.server`, for uploads.
From the repository root:

```bash
python3 -m venv ~/.venvs/materials-db
source ~/.venvs/materials-db/bin/activate
python3 -m pip install -r prototype/requirements.txt pytest
cd prototype
python3 -m uvicorn validation.app:create_app --factory --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/` or `/ui-tabs/upload.html`. The existing
`/index.html` bookmark redirects to Upload. Use Validate in the shared navigation
for Page 3. Install the new multipart/PDF dependencies even if the validation
prototype was set up previously. Keep the virtual environment outside the repository.

### Demonstrate success and failure

1. Download the synthetic sample PDF from Upload. Select it once or select
   several synthetic PDFs (multiple files per batch, up to 25,000 KB per PDF).
2. Submit the PDFs; there are no vendor or
   document-type inputs. Readable PDF text supplies these automatically. Each successful row shows its
   document ID and processing job ID.
3. Open Review Queue. Its new Uploaded documents section reads the stored
   upload/job references from the backend; the older illustrative queue below
   remains a separate fixture demonstration. Uploaded documents are Processing
   with a Queued job, not extracted candidates or approved materials.
4. Upload uses the normal success path. Simulated storage/handoff outcomes are
   not exposed on the page. If an actual request fails, Retry failed files
   resubmits only the unsuccessful rows.
5. Try a text file, an empty PDF, a malformed PDF, an encrypted PDF or an
   oversized file. Client-side checks give early feedback; the server independently
   validates size, PDF structure, type, filename and metadata.

Each file is one multipart request, so a batch can succeed partially and only its
failed files need retrying. Retry keys prevent duplicate document/job creation when
the response is lost; metadata/content changes with an already-used key return a
conflict. Removing/reselecting a file is a new upload, not global checksum deduplication.

### Storage and integration boundaries

Upload metadata detection reads embedded PDF text: explicit Vendor/Supplier/Manufacturer
labels and certificate/test-report indicators. It does not perform OCR or infer
material categories. Missing vendors stay blank; unrecognized document types stay
unresolved and connected processing fails safely without creating a candidate.
Scanned PDFs need the future OCR integration. Mechanical-property extraction in
connected mode remains an explicit synthetic simulation.


`validation/uploads.py` adds local document storage and a SQLite intake/job database
under `VALIDATION_DATA_DIR/uploads/`. Uploaded PDFs are kept byte-for-byte with
SHA-256 checksums and generated object keys; filenames never determine storage paths.
The folder substitutes for S3, and SQLite holds the workflow metadata that belongs
in Snowflake in production. Each accepted PDF has a registered local processing job;
there is **no OCR worker, broker or real Snowflake/AWS integration**. No material
record is created or approved. A fixed Demo Uploader substitutes for enterprise
authentication; this is a loopback-only synthetic-data demonstration, not an
authenticated production upload service.

Uploads persist across server restarts and Page 3's Reset demo data, unlike the
validation fixtures. The latter rebuilds its own database and `s3/` folder only.
Storage and queue failures roll back metadata and clean up the attempted PDF in
ordinary error paths; crash recovery, retention, malware scanning and production
authorization remain integration work. The list endpoint shows the latest 100
uploads. No upload/delete credentials or sponsor documents belong in the repository.

Feature #86 follows the intake, storage, handoff and failure branches required by
sequence task #85. That task's actual sequence source/export is not present on main;
conformance with its eventual diagram and independent teammate review remain pending.

From `prototype`, run `python3 -m pytest -q`. `tests/test_uploads.py` exercises
valid and invalid PDFs, per-file batch outcomes, metadata, storage/queue rollback,
retries, concurrent duplicate requests, persistence and the approved-data boundary.
The existing validation, queue and analysis tests are retained.


## Connected workflow mockup (local branch)

The connected mockup shares record identifiers and approved values across Upload,
Review Queue, Validate, Materials, material details and Analysis. It does not run
OCR: simulation creates illustrative strength/elongation values, clearly marked
in the UI. No live Snowflake, AWS or company sign-in is used.

After activating the Python environment and installing `prototype/requirements.txt`,
run from the repository root:

```bash
python3 prototype/run_mockup.py
```

Open `http://127.0.0.1:8000/`. Use `--port 8001` if port 8000 is already occupied.
The equivalent command from `prototype/` is
`CONNECTED_DEMO=1 python3 -m uvicorn validation.app:create_app --factory --host 127.0.0.1 --port 8000`.

1. Download the synthetic sample PDF and upload it with a vendor/type.
2. Follow the Review Queue link. Choose **Flagged values**, **Ready for review**,
   or **Simulate processing failure**, then **Simulate extraction**. Failed
   processing can be retried; repeat requests cannot overwrite an existing candidate.
3. Open **Review extracted values**. For the flagged profile, enter `18` for
   Elongation, check the tensile-strength confirmation, save the draft, then approve.
   Approval remains blocked while required flags are unresolved or the PDF is altered.
4. Open Materials, search by the generated `DEMO-…` material code or vendor, and
   view its detail/source PDF. Pending/flagged records never appear in this dataset.
5. Select the new approved record and another approved record (seed examples are
   included), then Compare Selected. Analysis reads those exact IDs and stored
   values; range supports one value, comparison/trend require two compatible values.

Materials and Analysis now load the approved backend dataset rather than silently
substituting separate page fixtures. Backend failures display an error/retry state.
The old standalone Analysis fixtures remain explicitly accessible with `?fixtures=1`.
The legacy queue fixtures stay available in the original server mode; connected
mode hides them so they cannot be confused with uploaded documents.

Connected review data and source copies persist in `prototype/.connected-data/`
(ignored by Git) together with the upload subfolder. Page 3's destructive fixture
reset is disabled, and the ordinary fixture server refuses a connected data folder.
For a fresh demo use a new empty `VALIDATION_DATA_DIR`; existing demo folders are
not deleted. The ordinary `validation.app:create_app` mode keeps its previous
fixture-reset behavior and existing tests. Test both modes with
`cd prototype && python3 -m pytest -q`.


## Report-based mockup

Run `python3 prototype/run_mockup.py`. The saved specimen values are private local
inputs in ignored `prototype/.report-examples/records.json`; no screenshot PDF is
linked or needed. Data and review edits persist in `prototype/.report-data/`.

Stop the server before resetting. `python3 prototype/reset_mockup.py` archives
the app-owned data folder without deleting it. Restart the mockup to begin fresh;
refresh browser files with Ctrl+Shift+R. Previous placeholder records are not shown.

### Current report mock behavior

The saved Synthetic data is a preset extraction result, not a queue of missing PDFs.
Before upload the queue shows one expandable mock result. Each PDF submitted in
report mode receives a separate copy of those specimen results, grouped into one
queue row for that uploaded document. The source preview is the actual uploaded
PDF, never the screenshot snippets. These are mocked extraction outputs regardless
of PDF contents; this mode does not claim to read those values from arbitrary PDFs.
Repeated processing of one upload is idempotent; separate uploads have independent
reviews. Historical placeholder records are hidden, and no approval is automatic.


For a quick demo, each report has only two flagged values on its first specimen
(tensile strength and uniform elongation); other specimens start Pending. Check
the two values and click Approve. Approval saves edits/checks automatically,
so a separate Save draft click and a correction note are optional. Unresolved
flags, invalid values or an unavailable source still prevent approval.


## Browser-only presentation demo (no Python on the presentation computer)

The separate browser package uses the existing screens, invented report data and
an IndexedDB adapter. PDFs and edits remain in the current browser profile; no
application server, API account, Python or Node is needed to run the finished
package. Uploads receive preset synthetic results, not OCR. Two fields on the
first specimen require checking, then Approve saves the checks without a note.
Only approved records reach Materials and Analysis. Reset browser demo clears
the demo's local PDFs and records after confirmation.

To rebuild on a development computer with Node installed:

```bash
node prototype/build_browser_demo.cjs
```

Transfer the complete generated `prototype/browser-demo/` folder to the VM,
extract it if zipped, and open its `index.html` in Edge or Chrome. Keep all files
together. The same folder can be uploaded to an approved static HTTPS host;
it supports hosting below a path prefix and needs no server routes. A change of
URL, browser or profile uses separate browser storage. If company browser policy
blocks local-file storage, use the approved static-hosted URL instead.

The build reads only `ui-tabs/`, the logo, and `browser-only/`. It does not read
private report inputs, uploaded PDFs, environment settings or SQLite files.
Generated output is ignored by Git; canonical source is `browser-only/` plus
`build_browser_demo.cjs`. The Python-backed version remains available separately.

With Playwright installed in a development environment, the offline smoke check is:

```bash
node prototype/browser-only/smoke.cjs
```

It verifies local-file operation with networking disabled, PDF byte integrity,
idempotent processing, rejection of invalid edits, two-value review, note-free
approval, approved-only search, comparison/trend/range, details, reload persistence
and reset. `PLAYWRIGHT_MODULE` and `BROWSER_EXECUTABLE` may select installed tools.


### Upload limits for bulk demos

Each PDF may be up to **25,000 KB = 25,600,000 bytes** (inclusive), using 1 KB
= 1,024 bytes for the requested limit. Larger PDFs are rejected before storage
in both the browser-only and Python-backed demos. Bulk selection has no
application file-count limit, and the queue lists all stored uploads.

The browser-only demo persists accepted PDFs and review changes in IndexedDB.
Browser storage quotas and available resources still apply to the total batch.
No multi-gigabyte session mode is needed at this per-file limit. Rebuild with
`node prototype/build_browser_demo.cjs`; the packaged ZIP is kept at
`prototype/browser-demo/browser-only/materials-browser-demo.zip`.

The browser boundary check is `node prototype/browser-only/cap.smoke.cjs`
(with Playwright installed). It verifies the exact 25,000 KB boundary, rejection
of a PDF one byte over the cap in both the UI and browser adapter, and an
11-file batch. Python tests cover the same size boundary and streamed uploads.
