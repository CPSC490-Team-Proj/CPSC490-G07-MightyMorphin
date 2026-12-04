> Epic: [#42](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/42) · Story: [#48](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48) · Task: [#39](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)
> Original diagram owner: Bhavesh Malhi · View: intended system architecture

# System Architecture Diagram

This diagram describes the intended Edwards Lifesciences Materials Database system. It is a design view, not a claim that the cloud services have already been deployed. The web application and backend are hosted in AWS; existing PDF documents are retained in AWS S3, and Snowflake is the confirmed platform for structured material information. Pending candidates and approved material data belong to the same Snowflake platform but have distinct publication and access rules.

![Materials Database system architecture](system-architecture-diagram.png)

```mermaid
%%{init: {"theme": "default", "flowchart": {"nodeSpacing": 32, "rankSpacing": 24, "curve": "basis"}}}%%
flowchart LR
    user["Authorized<br/>Edwards employee"]
    sso["Edwards<br/>Microsoft SSO"]
    s3[("AWS S3<br/>Original PDFs")]
    subgraph aws["AWS application environment"]
        ui["Web UI<br/>Upload · review<br/>Search · analysis"]
        api["Backend API<br/>Access control<br/>Request routing"]
        subgraph services["Application services"]
            extract["Document processing<br/>Extract · normalize<br/>Validate"]
            review["Human review<br/>Correct · approve"]
            analysis["Material analysis<br/>Compare · trends<br/>Ranges"]
        end
    end
    db[("Snowflake<br/>Candidates · review status<br/>Approved materials<br/>Units · source links · audit")]
    user -->|Uses| ui
    ui -->|Requests| api
    api -.->|Verify identity| sso
    api --> extract
    api --> review
    api --> analysis
    extract -->|Save PDF| s3
    review -->|Read source PDF| s3
    extract -->|Candidates| db
    review <-->|Review / approval| db
    analysis -->|Query approved data| db
```

## Component responsibilities

| Component | Responsibility |
|---|---|
| Internal web application | Provides upload, processing/review queue, source-assisted validation, material search, detail and comparison/visualization screens for authorized employees. |
| Microsoft SSO | Supplies the enterprise sign-in identity. The backend validates identity and applies the application's permission rules before protected operations; an identity alone does not authorize every action. |
| Backend API / access control | Receives requests, enforces authorization, validates request parameters and coordinates the application services. Browsers do not access Snowflake or the S3 bucket directly. |
| Document intake and processing | Accepts single/batch existing PDFs, validates intake, retains source metadata/checksums and document/job references, hands off processing, and normalizes and flags candidate values. Upload acceptance is distinct from extraction completion. |
| Human review and approval | Retrieves the authorized source PDF and pending/flagged values, validates corrections, retains reviewer decisions and publishes eligible approved material data. Saving a correction draft does not itself approve a record. |
| Search and material analysis | Reads the approved dataset for filtering, source-aware detail views, comparisons and compatible property trend/range views. Pending, rejected and unresolved flagged candidates are excluded from normal material analysis. |
| Data access / storage interfaces | Represents the backend's logical data-access boundary, rather than an additional deployed product. It mediates source-document access, workflow/candidate persistence, approval-gated publication and audit recording. |
| AWS S3 | Retains the original PDFs. Object references and checksums link structured material data to its supporting source. Final bucket configuration and retention/lifecycle rules require sponsor confirmation. |
| Snowflake operational/candidate data | Stores source-document metadata, processing attempts/status, extracted candidates, validation results, review state and audit events. Candidates are persisted before approval. |
| Snowflake approved material dataset | Contains published approved properties, units, dates, source references and approval context. Candidate and approved data are distinct logical datasets within Snowflake; physical schema/table separation is not finalized. |

## Main interactions

1. An employee signs in through the enterprise identity flow and uses the web application. Every protected API request is subject to server-side access checks.
2. The intake service accepts existing digital or already-scanned PDFs; physical scanning is outside the application. It stores the original in S3, records metadata/checksums and a processing reference, and hands the document to extraction.
3. Extraction normalizes candidate fields and records validation/confidence results in Snowflake's operational data. The team's working policy calls for three passes/checks and approximately 90% confidence; scoring, aggregation and calibration remain to be specified. Low-confidence and invalid values require review rather than automatic approval.
4. An authorized reviewer compares the values with their source PDF, saves corrections, resolves required flags and approves eligible records. Publication to the approved dataset happens after this decision; it is not the first persistence of the candidate.
5. Search, detail, comparison and visualization services query approved data through the backend. Values retain units and source context; missing or incompatible data is explained. Specification-limit conclusions require sponsor-supplied limits and compatible units.

The arrows show request/data-access responsibilities; ordinary service responses return through the same backend boundary. The figure is a component architecture, not a detailed upload or review sequence diagram. The API and data-access interfaces enforce the approved-only boundary even though all structured information is hosted on Snowflake.

## Remaining design decisions

The OCR/extraction product, processing worker/queue integration, confidence aggregation, final frontend/backend framework choices, detailed role matrix, physical Snowflake schema, S3 retention/lifecycle rules and export controls remain to be finalized. No local demonstration adapters are represented in this system architecture.

## Editable source and export

The Mermaid block above is the editable topology source. The matching [SVG](system-architecture-diagram.svg) supports vector editing, and the PNG remains at `docs/design/system-architecture-diagram.png` so the proposal's Figure 3 link is preserved. Regenerate the SVG and PNG from the Mermaid source when changing the architecture.

Related requirements: [Goal 1 ingestion and validation](../specs/goal-1-snowflake-ingestion-validation.md), [Goal 2 storage](../specs/goal-2-storage-management.md), [Goal 3 access and analysis](../specs/goal-3-material-search-viewing-analysis.md), and [wireframe interactions](ui-wireframe/ui-wireframe.md). The current storage requirements supersede older wording that treated Snowflake as provisional or S3 as only a temporary processing copy.
