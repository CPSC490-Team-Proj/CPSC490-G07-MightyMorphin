# Project Proposal — Online Material Database

**Department of Computer Science**
**CPSC 490 Undergraduate Seminar in Computer Science — Proposal for Capstone Project**

**Group 07 — Mighty Morphins** · Sponsor: EL-1
Authors: Nguyen Nguyen (GwenNguyen2604), Christopher Pham (cpham2005),
Bhavesh Malhi (Bhavesh1024), Fidelis Okorie (Kameo101), Liam Wilson
(liamw5265) Date: 〈2026-09-18〉

## 0. Abstract
&emsp;At Edwards Lifesciences, material information is contained in documents such as Certificates of Conformance (CoCs) received from external vendors and material test reports generated internally. Although these documents contain information about materials and their mechanical properties, the data contained within them is not currently maintained in a centralized, structured database. When users need to analyze material data across different samples or requests, they must locate the relevant reports and manually extract the necessary information. This process makes retrieving and comparing historical material information time consuming and prone to user mistakes, particularly when information from many documents is required.<br><br>
&emsp;The Online Materials Database project proposes a web application that converts information contained in these documents into structured and searchable material records. The proposed system will accept material documentation in PDF format, and extract relevant information such as material identification and mechanical properties. Extracted information will be verified where possible and hosted on AWS, but the database is Snowflake (provisional). The web application will provide authorized users with a centralized interface for accessing this information and searching or filtering records.<br><br>
&emsp;Developing such a system presents challenges beyond simply storing and displaying documents. Test documents and CoCs generated across a long period of time spanning years, with CoCs being from multiple vendors, can have inconsistent document format. This requires the system to accommodate different methods of obtaining and interpreting their contents. The accuracy of extracted information is particularly important because incorrectly interpreted material properties could affect the reliability of the resulting database. Automating this process while supporting heterogeneous documents therefore requires consideration of document processing, information extraction and verification, database design, and usability. A successful system would reduce repeated manual extraction of historical material data and make information more readily available for retrieval and analysis.
<br><br>
&emsp;The primary goals of the project are to develop a data extraction workflow for supported CoCs and test reports, establish centralized relational storage for the resulting material information, provide mechanisms for verifying extracted information, and develop an internal web application through which users can access the database. The expected outcome is a functional system that transforms supported material documents into structured records and allows authorized users to search, filter, and view historical material information. The system is intended to provide a foundation that can be expanded as additional document formats, material attributes, and analysis requirements are identified.<br><br>
&emsp;This proposal describes the problems motivating the Online Materials Database, the project's goals and objectives, and the proposed technical approach for addressing them.<br><br>
[#7](https://github.com/orgs/CPSC490-Team-Proj/projects/1/views/1?pane=issue&itemId=261452481&issue=CPSC490-Team-Proj%7CCPSC490-G07-MightyMorphin%7C7)

## 1. Introduction
&emsp;Engineering and manufacturing decisions rely heavily on accurate information for verifying material quality compliance, and performance. Important information such as vendor information, material properties and specifications is primarily recorded in the form of test reports and Certificates of Conformance (CoC). Although these documents are archived, the data itself is not stored in a structured format therefore you need to search for individual documents rather than querying a database.<br><br>
&emsp;The current method of storing documents creates several problems, Engineers need to manually locate individual documents and manually search through them to find specific data points. Comparing information across vendors or material types requires manual reviewing of multiple documents. This process becomes significantly inefficient as the number of records increases.<br><br>
&emsp;The goal of this project is to design and develop a centralized system for managing materials information contained in these CoC and test reports. The system focuses on extracting data from existing and future documents and stores them in a structured format. This data can be easily queried and analyzed to support better informed engineering decisions. The main problem that this project solves is the significant amount of manual data entry and searching required by the current process.<br><br>
&emsp;This project differs from a traditional document-management system like Dropbox or a cloud file server, because the primary focus is not simply storing documents. Instead, relevant data is extracted from the documents and stored in a structured database. The system also maintains references between the structured data and the original documents, allowing engineers to access the original PDF file whenever for further review..


### 1.1 Related Work
&emsp;Several existing technologies address parts of the problem involved with extracting and managing information from material documents. Google Cloud Document AI and Microsoft Azure Document Intelligence provide tools for extracting information from documents, while Ansys Granta ML focuses specifically on storing and managing materials data. Altho these systems function similarly to the proposed software, our approach to the problem is a more specific solution while the other softwares are more general.<br><br>
&emsp;<b>Google Cloud Document AI</b> provides document-processing tools that can extract text, key-value pairs, tables, and other structured information from PDF files and images[1]. Its Form Parser is designed to recognize information from structured documents requiring a custom model to be trained[4]. Google also provided custom extractors that allow users to define a schema containing the information they want to extract. The make Cloud Document AI useful when documents contain similar information but use different layouts. However, Cloud Document AI only provides a solution for the data extraction problem, the extracted data still needs to be stored somewhere. An additional application would still be needed to store this data after it is extracted.<br><br>
&emsp;<b>Microsoft Azure Document Intelligence</b> provides similar document-processing capabilities. It combines Optical Character Recognition (OCR) and document-analysis models to extract text, tables, key-values pairs, and document structure[2]. Microsoft also supports custom document extractions, making this service useful when extracting data from documents that have different layouts. Similar to Google Cloud Document AI these softwares are general purpose document processing softwares, the data extracted still needs to be stored somewhere.<br><br>
&emsp;<b>Ansys Granta MI</b> provides a solution to the storing of the data problem rather than data extraction. Granta MI is designed to create, store, manage, search, compare, and analyze material information[3]. It can combine an organization's material information with the built-in materials information and integrate the information with softwares like CAD or DAE. Granta MI is a solution to the materials database and analysis tool but it lacks the function of extracting information. A major feature of the proposed software is that it can extract data from different formatted documents but Granta MI can't do that.<br><br>
&emsp;<b>Shape Memory Materials Database</b> provides a reliable and accessible location for storing and displaying data on materials. The information pertains to the shape memory of the metals in the form of a chart. By utilizing a charting illustration researchers can compare the material's extremes to find the prime material for specific situations. Using the element table there are several selections to choose from and provides a simple choice board that researchers know and use. There is also a search filter to differentiate the data that is used to create the so the users know the data is reliable.<br><br>

| Existing approach | What it does | Pros | Cons | Why ours differs |
|---|---|---|---|---|
| Google Cloud Document AI / paper [1] | Extracts text, key-value pairs, tables, and structured fields from PDFs and images | Handles scanned and digital documants supports custom extraction schemas and differering document layouts | Primarly solves document extraction, a separate materials database, validations system, and user interface are key requirments | The proposed project integrates document extraction with data validation, storage, searching, and analysis |
| Microsoft Azure Document Intelligence / paper [2] | Uses OCR and document-analysis models to extract text, tables, structures and kay-value pairs. | Supports structured, semi-semi structred, and unstructured docuemnts.  Provides pretrained and customizable extraction capabilities | Primarly solves document extraction, a separate materials database, validations system, and user interface are key requirments| Our system is designed around specific feilds and workflows found in material CoCs and test repots. |
| Ansys Grnta MI / paper [3] | Centralized materials spec database, provides tools for searching, comparing, and analysis.  Allows for intrgration with custome materials inforamtion | Designed specifically for materials information.  Supports analysis and intrgration with Other softwares such as CAD and CAE | Focuses primaly on materials data management rahter than data extration. | The proposed project connects data extration with data storage for data analysis |
| Shape Memory Materials Database / product [4] | This product outputs data and structures the chart to reprsent the data on shape memory alloys | The chart proivided can compare two major attributes (temperature and structure) to find best materials for two extremes | The program is not open to providing your own data; and its all public information | The product we want to create allows for implementation of Edward's own unique documenation and data collection; which is privately accessible to Edwards affiliates |

[#6](https://github.com/orgs/CPSC490-Team-Proj/projects/1/views/1?pane=issue&itemId=261446190&issue=CPSC490-Team-Proj%7CCPSC490-G07-MightyMorphin%7C6)

### 1.2 Problem Statements
- <b>P.1 Unstructured Material Data:</b> Data from CoCs and test documents are primarily stored as either scanned documents or PDFs, making information difficult to query, analyze, and reuse.
- <b>P.2 Manual Data Extraction:</b> Extracting data from documents manually requires significant effort because there is no automated process for consistently extracting data from CoCs and testing documents.
- <b>P.3 Inconsistent Document Formats:</b> CoCs and test data documents come from many different sources, the data is not all in the same structured format.  This makes repeated extractions of data difficult.
- <b>P.4 Lack of Centralized Data Access:</b> There is no centralized materials repository that allows users to efficiently query historical records.  This causes overhead if users need to look to multiple sources for this data.
- <b>P.5 Limited Material Data Analysis:</b> Data is stored in scanned documents and PDFs rather than in a structured format.  Progress is negatively affected as users cannot efficiently query, analyze, and visualize historical data for engineering decisions.

| Problem | Addressed by |
|---|---|
| P1 Unstructured Material Data | Scanning and scraping the data from the PDFs and storing that data into a cloud database and implementing that data into a GUI that illustrates patterns in the material as well as allows users to filter search query |
| P2 Manual Data Extraction | Automated scanning programming that allows users to drag and drop file to extract metadata into database |
| P3 Inconsistent Document Formats | Take into account that there are several formats of data and forms we would first need to identify form types and keywords to extract necessary data |
| P4 Lack of Centralized Data Access | During GUI creation we will implement search filters for materials, dates, providers, and more upon stakeholder request |
| P5 Limited Material Data Analysis | Creation of this program will allow reliably and efficient work flow with centralized and organized data. Users will be able to look up material data, compare them in specific situations, and filter searches for relevant material |

[#5](https://github.com/orgs/CPSC490-Team-Proj/projects/1/views/1?pane=issue&itemId=261443686&issue=CPSC490-Team-Proj%7CCPSC490-G07-MightyMorphin%7C5)

## 2. Goals and Objectives
The Online Materials Database project aims to reduce the manual effort required to retrieve and analyze material information from Certificates of Conformance (CoCs) and material test reports. The project will accomplish this by developing an automated document-processing pipeline, establishing centralized structured storage for extracted material information, and providing an internal web application through which authorized users can access and analyze the collected data. The following goals and objectives define the primary capabilities to be developed and provide measurable criteria for evaluating the completed system. <br><br>

- **Goal 0: Design and Specification Documents** [[epic:#42]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/42)
  - Objective 0.1: Design and Architecture [[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)

- **Goal 1: Automated Material Data Extraction and Verification** [[epic:#11]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/11)
  The first goal is to process supplied digital and scanned PDF documents, extract material information, and validate the results. Extracted, validation, and review states are tracked in Snowflake; validation applies three checks and flags documents below the approximately 90% confidence threshold. Physical scanning is outside the application workflow, and the specific extraction product remains undecided. Approved structured values proceed to the material records used for storage and analysis.

  - Objective 1.1: Ingest supported CoC and material test-report PDFs for processing and Snowflake tracking [[story:#12]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/12)

  - Objective 1.2: Extract material and mechanical-property data from digital PDFs [[story:#13]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/13)

  - Objective 1.3: Extract material data from scanned PDF documents using OCR [[story:#14]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/14)

  - Objective 1.4: Support extraction from multiple CoC and test-report layouts [[story:#15]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/15)

  - Objective 1.5: Validate extraction results with three checks and flag results below approximately 90% confidence [[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)

- **Goal 2: Snowflake Material Data Ingestion, Storage, and Management** [[epic:#17]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/17)
  The second goal is to use Snowflake as the confirmed platform for ingesting, storing, retrieving, and managing structured material data. Extracted, validated, pending, and flagged information is tracked in Snowflake; only approved values become approved material records. PDF documents are processed through AWS storage (S3 proposed), while Snowflake stores structured data and document references rather than serving as the PDF file store.

  - Objective 2.1: Design and implement the Snowflake material data model [[story:#18]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/18)

  - Objective 2.2: Ingest and store approved material information in Snowflake [[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)

  - Objective 2.3: Maintain Snowflake material-record traceability to AWS-stored source documents [[story:#20]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/20)

  - Objective 2.4: Implement application-level operations for Snowflake material records [[story:#21]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/21)

- **Goal 3: Material Data Access and Analysis** [[epic:#22]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/22)
  The third goal is to provide authorized Edwards Lifesciences users with an internal web application for accessing approved material information stored in Snowflake. The application will reduce the need to manually locate and review individual reports, and will support searching, filtering, viewing, and comparing historical material data through the application backend.

  - Objective 3.1: Develop an internal web application for authorized users [[story:#23]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/23)

  - Objective 3.2: Implement material and vendor search and filtering [[story:#24]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/24)

  - Objective 3.3: Distinguish CoC data from internal test-report data [[story:#25]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/25)

  - Objective 3.4: Display material properties and source information [[story:#26]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/26)

  - Objective 3.5: Compare material-property data across stored records [[story:#27]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/27)


## 3. Proposed Approaches

The proposed system replaces manual lookup of Certificates of Conformance (CoC) and
test reports. This uses a pipeline that is made of four stages: document ingestion,
data extraction, verification, and structured storage with web access. Each
stage addresses one or more of the problems that were identified in §1.2.

**Digital and scanned documents.** All of the incoming PDFs fall into two categories which are:

- Documents generated digitally, which contain an embedded text layer

- Scanned documents, which are images of paper forms that were already scanned before they reach the system.

The system does not scan any paper itself because everything will already be scanned; users upload PDFs that already exist.
Every document, digital or scanned, is passed through optical character recognition (OCR)
before entering the same extraction step. Scanned documents will first be cleaned
up (straightened and contrast adjusted as well as other methods) before OCR to reduce errors. This
single path still supports older scanned records that may need to be added. When a
document is extracted, a copy of it is saved to the sponsor's AWS storage so every record
can point back to its source as well.

**Handling different document formats.** Because CoCs and test reports come
from many vendors, the same information appears in different positions and
under different labels. To solve this the system will first identify the type and source of
each document, then apply a field mapping for that format, falling back on
label based matching for layouts it has not seen before. All
results are normalized into a single common record with consistent field
names and units, regardless of the source format. New vendor formats can then
be supported by adding a mapping rather than changing the extraction logic. This approach may change once the team has actual test documents to reference, since some formats may already be standardized, but those documents are not yet in the team's possession.

**Verifying extracted data.** Automated extraction will not be correct every
time. To make sure no error chance is overlooked, the program will ensure no extracted value is treated as trustworthy by default. Each result
will be checked for missing required fields, incorrect data types or units,
values outside plausible ranges, and low recognition confidence. The same OCR tool
will run each document three times, and then the confidence level of each result must reach roughly 90%.
Records that fail any check or do not reach 90% confidence are flagged for review. The extracted values stay in Snowflake
as pending until they are reviewed and pass validation. A user can then compare the
extracted values against the original document, correct them, and approve the
record. Only approved records are stored as verified material data, and
each correction and approval is logged, which should minimize any and all errors the program could possibly produce.

**Storage and access.** Verified data will be stored in Snowflake, a cloud data platform that the company is already utilizing, using a relational model that represents materials, mechanical properties, documents, vendors, and lots as
related records. A relational design suits this data because it is highly
structured and repetitive, and because users need to filter and compare
values across many records. Every record keeps a reference to the copy of the original
PDF saved in the sponsor's AWS storage so that users can always trace a value back to its source and verify if highly sensitive data is included. Authorized
Edwards users will access the system through an internal web application
that supports document upload, the review queue, search and filtering by
material and vendor, and side by side comparison of material properties. A
web application was chosen because it requires no installation, centralizes
access control, and gives every user the same source of truth.

**Alternatives considered.** Four alternatives were considered. First,
general purpose cloud document extraction services [1][2] extract text and
fields well but provide no materials database, verification workflow, or
user interface, so most of the system would still need to be built. Second,
a dedicated materials data platform [3] offers strong storage and analysis
but no extraction, which leaves manual data entry (P.2) unsolved. Third,
keeping the current manual process costs nothing but addresses none of the
stated problems. Fourth, the sponsor's existing cloud data platform (Snowflake), which
includes AI-based document processing, could handle document ingestion
directly. This option is attractive because the sponsor already uses and
supports the platform, the data would stay within the sponsor's environment,
and the team would only need to build the code that verifies the ingested
results. However, the team has not yet confirmed how well the platform
handles scanned documents and varied vendor formats, and the option depends
on the sponsor's platform access and setup. After reviewing it, the team
chose Snowflake as the project's database. The team therefore proposes an integrated pipeline
that connects extraction, verification, storage, and analysis and is
tailored to the fields found in CoCs and test reports. The extraction tool has not
been decided on yet and will require testing, with Snowflake's system being the most likely. Other options include Amazon Textract or Tesseract. The ingestion step
will either be built by the team or handled by the sponsor's platform,
depending on that choice; the verification, storage, and
web application components are required in either case.

The implementation stack, hosting environment, and design diagrams are
detailed in §4.

## 4. Required Environment, Resources, and Planned Activities
The development of the Edwards Lifescience Materials Database requires various software technologies, a development environment, and technical skills. The table below outlines the planned resources and their purpose within the project.

|Category|Technology/Resource|Purpose|
|-----|-----|-----|
|Programming Language|Python| - Backend development <br>- Document extraction <br>- Data processing|
|Database Management System|Snowflake (provisional)|Store and analyze approved material data and the audit log|
|Hosting|AWS|Run the web app, backend API and services|
|Authentication|Edwards Microsoft SSO|Sign users in with their Edwards account|
|File Storage (PDFs)|Edwards' existing document system|Keep the original PDFs; the app stores only a reference to each one|
|Backend Framework|FastAPI (Python)|- Handles application logic <br>- Communication between components|
|UI/UX Design|Figma|Design wireframes and mockups of user interface [#41](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)|
|Frontend Framework|React/Vue|User interface (upload documents, view extracted data)|
|Document Processing|OCR on every document; tool not chosen (Snowflake document AI, Textract or Tesseract)|Extract data from uploaded documents|
|Development Environment|Visual Studio Code|Write, debug, test code|
|Version Control|Git and GitHub|Track sprint progress, tasks, and assignments|


![Use Case Diagram](../docs/design/use-case.png)

*Figure 1. Use Case Diagram.*

![ER Diagram](../docs/design/er-diagram.png)

*Figure 2. ER Diagram.*

Key: Two bars = exactly one; bar and circle = zero or one; circle and fork = zero or many.
For the Full Column and keys view: `docs/design/er-diagram.md`.

![System architecture showing the web UI, backend API, extraction, data review, analysis and administration modules, Edwards Microsoft SSO, Edwards' existing on-site PDF document system, and the Snowflake (provisional) materials database](../docs/design/system-architecture-diagram.png)

*Figure 3. System Architecture Diagram.*

Figure 3 shows the AWS-hosted application, the proposed S3 processing copy for supplied digital or already-scanned PDFs, the validation and review flow, and Snowflake as the confirmed platform for extracted, validated, pending, flagged, and approved structured material data. Each document is checked three times; results below approximately 90% confidence are flagged, and only approved values become material records. The team chose Snowflake over PostgreSQL/RDS for structured material data and proposed AWS/S3 staging rather than making Snowflake the PDF file store. Physical scanning is outside the application. The extraction product, S3 lifecycle and retention, exact confidence calibration, Snowflake schema, and detailed Manager permissions are not designed yet. [[task:#118]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/118) · [[feature:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)

![Data Flow Diagram](../docs/design/data-flow.png)

*Figure 4. Data Flow Diagram.*

Key: Diamond = decision; oval = user entity; cylindar = database; rectangles = process

![UI wireframes showing document upload, review, validation, material records and analysis](../docs/design/ui-wireframe.png)

*Figure 5. UI Wireframes. Screen navigation and interaction notes are included in the overview.*


<h3>Goal 1: Snowflake Setup and Document Ingestion/Validation</h3>

**Purpose**<br>
The first goal establishes the intake and verification workflow for material documentation. Edwards employees currently rely on documents such as Certificates of Conformance (CoCs) and material test reports to locate information about materials, vendors, lots, mechanical properties, and processing details. These documents can exist in multiple formats, may originate from different vendors, and may contain data in different locations or use different terminology. Goal 1 creates the process through which supported PDF documents enter the system, are processed automatically, and are reviewed before their data can be treated as approved material information.

The primary outcome of Goal 1 is not a final material database record. Its outcome is a reviewed candidate record and a documented processing result that can be handed off to the permanent-storage and Snowflake-ingestion functions in Goal 2. This separation is important because a document may be uploaded successfully while extraction, validation, approval, or later ingestion still requires attention.
Snowflake and Processing Environment
The project will establish a Snowflake account hosted on AWS. The development environment will include the database structure, schema, warehouse, security roles, and least-privilege grants needed to support approved material-data storage in later goals. The system will also use a sponsor-approved AWS EC2 environment for the application or document-processing component that communicates with Snowflake.

Access to Snowflake must be configured securely. Credentials, connection details, and other sensitive values must be supplied through secure environment configuration rather than hard-coded in the application or stored in the project repository. This protects the Snowflake environment from accidental disclosure and supports a safer deployment process.

The Goal 1 environment must be prepared to support later approved-record ingestion, but it must not treat incoming or unreviewed extraction results as approved Snowflake material records. At this stage, documents and candidate data remain part of the intake, processing, and review workflow.

**Document Intake**<br>
An authorized Employee begins the workflow by submitting a supported PDF document. The document may be a CoC, a material test report, or another source type approved for the initial release. The user may submit one document individually or submit a collection of documents through the batch-processing workflow.

When a document is submitted, the system validates the upload before it begins extraction. The system checks whether the file is a supported PDF, whether it can be opened, and whether it is suitable for the processing workflow. The system creates an intake reference that identifies the submission throughout its lifecycle. It also generates a checksum, which is a value derived from the file contents and can later help demonstrate whether two files are identical or whether a source document has changed.

The intake result must be visible to the Employee. A successful intake result should communicate that the document has been accepted for processing. It should not imply that the document has already been successfully extracted, validated, approved, or stored as an approved material record. A document can be accepted into the workflow and still later fail extraction, require review, or be rejected.

**Digital and Scanned Document Processing**<br>
The system will support two major PDF categories. A digital PDF contains an embedded text layer and is typically generated directly by a computer system. A scanned PDF is made from an image of a physical document or older record and may not contain text that can be extracted directly.

When the document contains embedded text, the system routes it to the digital extraction path. The system reads the available text and applies the extraction approach needed to identify material information. When the document is scanned, the system routes it to the OCR path. OCR converts visible page images into machine-readable text that can then be interpreted by the extraction process.

Scanned documents are expected to be more uncertain than digital documents because OCR accuracy can be affected by image quality, skewed pages, faded text, handwriting, tables, poor scan resolution, unusual fonts, or damaged documents. For this reason, the system runs Snowflake OCR three times for each scanned PDF and retains the confidence result from each run. If the document remains below the required 90 percent confidence threshold after the third run, the system flags the document for reviewer attention.

The confidence threshold is not intended to prove that every extracted value is correct. Instead, it identifies documents that require closer review because the OCR process did not achieve the expected confidence level. A document that exceeds the threshold may still contain values that need validation, while a document below the threshold may still be usable after Employee review and correction.

**Candidate Material-Record Creation**<br>
After document text is available, the system extracts material information and creates a normalized candidate material record. A candidate record is a temporary representation of the information found in a document. It is not yet an approved material record and should not be made available through the normal material search and analysis functions.

The candidate record can include the following information when present in the document:
| Candidate-record element | Purpose |
|---|---|
| Material identifier | Identifies the material described in the document. |
| Material name | Provides a human-readable material description when available. |
| Vendor information | Identifies the supplier or source associated with the material or document. |
| Lot number | Identifies the production lot associated with the material. |
| Document type | Identifies whether the source is a CoC, material test report, or another supported type. |
| Material-property values | Captures values such as tensile strength or other supported mechanical properties. |
| Units | Preserves the unit associated with each extracted property value. |
| Normalized values | Stores a standardized representation suitable for later comparison and analysis. |
| Original extracted values | Preserves the value as extracted from the document where needed for traceability. |
| Processing information | Captures available manufacturing or treatment details contained in the source document. |
| Extraction-confidence information | Identifies confidence results and supports review of uncertain extraction output. |
| Validation findings | Records missing, malformed, incompatible, or out-of-range data conditions. |

Normalization is required because source documents may use different labels, layouts, and units. For example, one vendor may list a value under “Tensile Strength,” while another may use an abbreviated label. One document may provide a value in one unit while another provides the corresponding value in a different unit. The system must organize such data into a consistent structure before it can be meaningfully searched, compared, or analyzed.

**Extraction and Validation Exceptions**<br>
The system must clearly communicate document-processing failures. A document may be unsupported, corrupt, encrypted, unreadable, incomplete, or otherwise unable to be processed. In these cases, the system records the failure and provides an actionable result to the Employee. The application must not state that the document was processed successfully when extraction did not complete.

The system also evaluates the candidate record for conditions that require review. These include missing required values, malformed information, incompatible units, values outside configured plausible ranges, and unresolved low-confidence fields. A plausible-range flag does not necessarily mean that a value is wrong. It means the value differs enough from expected conditions that a human should verify it against the source document.

A candidate record can therefore move into one of several general workflow states:
| Candidate state | Meaning |
|---|---|
| Accepted for processing | The uploaded document passed intake validation and entered the processing workflow. |
| Processing | The system is extracting text and attempting to identify material information. |
| Processed with review required | Extraction completed, but confidence, validation, or data-quality findings require review. |
| Pending review | Candidate information is available for an Employee to inspect and decide upon. |
| Approved | The Employee confirmed or corrected the candidate record and approved it for Goal 2 storage and ingestion. |
| Rejected | The Employee determined that the candidate data should not become an approved record. |
| Failed | The document could not be processed successfully and requires correction, replacement, or other action. |
| Unsupported | The document type or format is outside the supported workflow. |

**Employee Review, Correction, Approval, and Rejection**<br>
All authorized Employees can review candidate records. The Employee sees the extracted information, associated units, extraction-confidence details, validation flags, and source-document context. The purpose of the review is to ensure that automated extraction does not introduce incorrect information into the approved material dataset.

An Employee may correct a value if the source document clearly indicates that the extracted value is inaccurate. Corrections may be necessary when OCR misreads a character, when a table is interpreted incorrectly, when a decimal point is missed, when a value is attached to the wrong unit, or when different document layouts cause a field to be mapped incorrectly.

The Employee may approve the record when the material data is complete enough, accurate enough, and suitable for use as an approved record. Approval means that the candidate record is eligible to move to the storage and ingestion workflow. The Employee may reject the candidate if the document does not provide usable material data, if the extraction cannot be confidently corrected, or if the record should not be represented as an approved material record.

The system must preserve the review outcome and pass it to Goal 2. Approval, rejection, and correction are significant events because they establish the human decision that determines whether extracted data can become part of the approved dataset.

**Goal 1 Boundary**<br>
Goal 1 includes document intake, processing, digital extraction, scanned-document OCR, candidate-record normalization, error handling, validation, review, approval, and rejection. It establishes the workflow that transforms an uploaded PDF into an approved or rejected candidate.

Goal 1 does not permanently store the original PDF, permanent workflow history, candidate records, review history, or approved material records. It also does not provide the normal Employee search, record-viewing, comparison, or analytical features. These functions are addressed by Goals 2 and 3.<br>

[[task:#46]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/46)


<h3>Goal 2: Material and Source-Document Storage</h3>

**Purpose**<br>
The second goal establishes the persistent-data foundation of the Material Data Management System. Goal 1 determines whether a document and its extracted information can be approved. Goal 2 ensures that the original source document, workflow information, reviewer decision, approved data, and Snowflake ingestion outcome are retained in a reliable and traceable manner.

The central principle of Goal 2 is that every approved material record must be traceable to its supporting source document and review decision. An Employee viewing an approved record later should be able to determine what document supported it, who uploaded it, how it was processed, whether it was corrected, who approved it, and whether it was successfully added to Snowflake.

**Original Source-Document Storage**<br>
When Goal 1 accepts a document, the system stores the original PDF without modification in the approved AWS S3 bucket. Storing the original document without modification is important because it preserves the source evidence supporting the structured material data. The system does not replace the original PDF with extracted text or an altered version of the document.

For each stored source document, the system retains associated metadata. This metadata supports retrieval, integrity checking, accountability, and workflow tracking.
| Source-document information | Purpose |
|---|---|
| Document ID | Provides a unique system identifier for the source document. |
| Checksum | Supports file-integrity verification and duplicate detection. |
| Filename | Preserves the original file name supplied during upload. |
| Uploader | Identifies the Employee who submitted the document. |
| Upload time | Identifies when the document entered the system. |
| Document type | Identifies whether the file is a CoC, material test report, or another supported type. |
| S3 object key | Identifies the document’s storage location in the approved S3 bucket. |
| Storage reference | Connects workflow and material records to the stored original document. |
If the source-document storage operation fails, the system records the failure and does not report the document as successfully stored. This protects the integrity of the system because a material record should not appear fully traceable if the source evidence cannot be retrieved.

**Operational Workflow Storage**<br>
Goal 2 stores the operational history of each document. A document may require multiple processing attempts, may encounter an OCR or extraction error, may be corrected by an Employee, may be rejected, or may require a later ingestion retry. The system retains workflow status and event information so that these conditions can be understood after the initial processing session.

Operational storage includes document-processing status, processing attempts, errors, retry counts, relevant timestamps, OCR-confidence results, and responsible user information where applicable. This information supports accountability and helps Employees and Managers understand the current condition of a document.

For example, if a document is not visible as an approved record, the stored workflow information can indicate whether it is still processing, awaiting review, rejected, failed, or awaiting a retry. Without this operational history, the system would make it difficult to distinguish a missing record from an incomplete workflow.

**Candidate Material-Record Storage**<br>
The system stores candidate material information returned from Goal 1. Candidate data includes material identifiers, vendor information, lot information, source type, property values, units, normalized values, original extracted values where applicable, and validation findings.

Candidate storage is necessary because the system must retain the information used during review and approval. It also supports future investigation when an Employee needs to understand why a record was rejected, what value was originally extracted, or what change was made during review.

The candidate record remains distinct from the approved Snowflake material record. Candidate data may be incomplete, uncertain, or unapproved. It should not be treated as an ordinary approved record by search and analysis functions until the Employee has reviewed and approved it.

**Review-History Storage**<br>
When an Employee reviews a candidate record, the system stores the review decision. This includes whether the record was approved or rejected, the identity of the reviewer, the time of the decision, and corrections made during review.

Preserving review history ensures that an approved material record is not simply a collection of values without context. It records the human decision that authorized the record for operational use. This is particularly important when extracted values were corrected, when a record contained low-confidence OCR output, or when later questions arise about the origin of a material-property value.

**Snowflake Ingestion of Approved Data**<br>
Only an approved candidate record may be inserted into Snowflake as approved material data. When an Employee approves a record, the system stores the approved material information, property values, units, and source-document reference in Snowflake. The system retains the Snowflake record ID produced by the successful ingestion.

The system must prevent records from reaching Snowflake if they are still pending review, invalid, rejected, or affected by unresolved low-confidence fields. This ensures that the searchable and analyzable dataset contains reviewed material information rather than raw extraction output.

The material data inserted into Snowflake is expected to support later retrieval and analysis. It includes the structured values needed by the Goal 3 search and comparison functions, while preserving the source-document relationship required for traceability.

**Ingestion Events, Duplicate Prevention, and Retry Handling**<br>
Each Snowflake-ingestion attempt is recorded as an event. The event links the source document, candidate record, review decision, ingestion attempt, and Snowflake record ID. This gives the system a complete path from original evidence to approved database record.

The system must prevent duplicate Snowflake records when the same approved record revision is submitted more than once. A duplicate may occur if a user repeats an action, if an integration retries after a network interruption, or if a previously completed ingestion result is not recognized correctly. Duplicate prevention ensures that later searches, comparisons, trends, and property ranges are not distorted by repeated entries.

If a Snowflake-ingestion failure is temporary and eligible for retry, the system retries according to the configured retry limit and delay. Each attempt is recorded, including whether it succeeded or failed. If retries are exhausted, the system retains the failure state for later investigation rather than silently discarding the record.

**Data Integrity and Traceability**<br>
Goal 2 must preserve relationships between documents, candidate records, reviews, ingestion events, and approved Snowflake records. The operational database should enforce keys and integrity constraints that prevent incomplete or orphaned records. For example, an approved record should not point to a nonexistent source document, and an ingestion event should not exist without an associated candidate record or workflow context.

The system must also avoid partial storage states. If a multi-record write or Snowflake ingestion fails, the system should not leave behind a misleading partial approved record or a broken traceability link. The system must maintain a coherent record of what completed successfully and what requires retry or intervention.

**Goal 2 Boundary**<br>
Goal 2 includes original-document storage, metadata retention, operational workflow storage, candidate-record storage, review-history storage, approved Snowflake ingestion, duplicate prevention, retry tracking, and source-to-record traceability.

Goal 2 does not implement the document-upload interface, text extraction, OCR, validation rules, or Employee review interface defined in Goal 1. It also does not implement the Employee-facing search, filtering, comparison, or visualization features defined in Goal 3.<br>

[[task:#58]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/58)


<h3>Goal 3: Material Search, Viewing, and Analysis</h3>

**Purpose**<br>
The third goal provides the Employee-facing material-data application. The goal is to make approved material information accessible without requiring Employees to manually locate and read large collections of PDFs. It uses the approved, traceable data created by Goals 1 and 2 to provide a centralized environment for searching, filtering, viewing, comparing, and analyzing material records.

Goal 3 is intentionally limited to approved material data. Candidate records that are pending review, rejected, invalid, or otherwise not approved are not included in the normal material search and analysis dataset. This protects users from making decisions based on uncertain extraction output.

**Authentication and Authorization**<br>
An Employee must authenticate through the approved internal identity process before accessing the material-data application. The system verifies that the user is authorized before granting access to protected actions, material records, source-document references, or review-history information.

The access model does not separate R&D, Manufacturing, and Modeling into different categories for normal operational use. These groups are represented by the unified Employee actor. Any authorized Employee can access the ordinary material-management functions, including search, filtering, record viewing, comparison, analysis, and authorized result export.

A Manager retains administrative privileges for functions such as managing user access, monitoring processing jobs, and exporting the system audit log. However, regular material-data functions are shared among authorized Employees rather than restricted by department.

**Search for Approved Material Records**<br>
The Materials page allows an Employee to search approved Snowflake material records. Supported search criteria include material identifier, vendor, lot, and source type. The system displays records that match the selected criteria.

A material identifier may correspond to a material code or name that appears in a source document. Vendor information identifies the supplier or source associated with the material. Lot information supports identification of a specific production lot. Source type identifies the class of document that provided the material information, such as a CoC or material test report.

The search function must return a clear no-results message when no approved record matches the request. This is important because users need to distinguish between a valid search that found no records and a technical failure that prevented data retrieval. The system should also communicate loading conditions, permission problems, and retrieval failures clearly.

**Filtering Search Results**<br>
Employees can narrow the set of approved records through filters. Supported filters may include material-property criteria, vendor, document type, and date. The system applies all selected filters together, displaying only records that meet each active condition.

For example, an Employee may search for a material identifier and then filter the results to a particular vendor. The Employee may further narrow the dataset to records associated with a specific document type or date range. This enables users to focus on records relevant to a specific investigation rather than reviewing every historical record related to a material.

Filtering is particularly valuable for historical material data because multiple vendors, lots, document types, and dates may be associated with one material. The system should present the active filters clearly so that an Employee understands why a particular set of results is displayed.

**Material Record Detail Viewing**<br>
When an Employee selects an approved material record, the application displays the record’s available details. This allows the Employee to move from a high-level search result to the engineering and traceability information needed to understand the record.

The detail view may include:
| Record detail | Employee value |
|---|---|
| Material identity | Confirms which material the record represents. |
| Vendor information | Identifies the supplier or source. |
| Lot information | Identifies the specific production lot when available. |
| Source type | Shows whether the information came from a CoC, material test report, or supported source type. |
| Property values | Displays approved mechanical or material-property values. |
| Units | Ensures that every numeric value can be interpreted correctly. |
| Source-document reference | Connects the record to its supporting PDF. |
| Review context | Provides available information about validation and approval. |
| Ingestion context | Provides available information about approved-record storage. |
| Processing information | Displays available process steps or treatment context from the source document. |
| Specifications | Displays applicable approved material-property limits. |


The application must display numeric property values without unintended rounding or loss of precision. Each value must be shown with its unit. Precision and units are essential because engineering decisions may depend on small differences in values, and the same numeric value can have a completely different meaning when paired with a different unit.

**Multi-Record Comparison**<br>
Employees can select multiple approved material records and compare them. This function is intended to support comparisons among different lots, vendors, documents, or historical periods. The application displays corresponding property values and units side by side.

The system only performs a meaningful comparison when values are compatible. For example, the system may compare the same supported property across selected records after confirming that units are compatible or can be normalized. If a record does not contain the property, contains a missing value, uses an incompatible unit, or cannot be matched to the requested property type, the system explains why comparison is unavailable or incomplete.

This behavior protects Employees from misinterpreting unrelated values as directly comparable. A clear explanation of missing or incompatible data is preferable to displaying an incomplete comparison without context.

**Comparison to Specifications**<br>
When a material has approved specification limits for a supported property, the system can compare an approved material-property value to those limits. The system displays the measured value, the associated unit, the applicable lower and upper limit where available, and the relevant specification reference.

A property is identified as potentially out of specification when its value falls outside the approved minimum or maximum limit. If a specification has only a minimum or only a maximum, the comparison uses the available limit. If no specification exists for the material and property combination, the system must communicate that specification comparison is unavailable.

The out-of-spec result supports quality review and investigation. It should not be treated as a replacement for professional engineering judgment because a valid decision may require additional context, such as the source document, the applicable revision of a specification, unit interpretation, or an understanding of the material’s intended use.

**Historical Trends**<br>
The system supports historical trend visualization for compatible approved property values. Trend views organize property values over time using available source-document dates or other approved historical record dates. Employees can use trends to investigate whether a property has changed across lots, vendors, document periods, or other relevant dimensions.

For example, an Employee may examine whether the tensile strength of a material has varied over time, whether records associated with a vendor exhibit a shift in values, or whether a particular period contains unusual measurements. The trend function must only visualize data that is compatible and sufficiently complete for the selected property.

If the system cannot display a trend because selected records contain incompatible units, missing values, unsupported property types, or insufficient date information, it must explain the limitation. A missing or invalid visualization should not be mistaken for evidence that no trend exists.

**Mechanical-Property Ranges**<br>
The system can display the observed range of a compatible property across the selected approved records. A range identifies the minimum and maximum recorded values for a property. This helps Employees understand the span of historical results, identify unusually high or low values, and select values relevant to engineering analysis or modeling.

Range calculations must use comparable values only. The system should not combine different property types, unnormalized units, or records that lack the required information. When a valid range cannot be calculated, the application explains why the requested analysis is unavailable.

**Result Export**<br>
Employees can export authorized information from the material-data application. Supported formats include PDF, DOC, and CSV. Exportable content may include search results, record details, property values, selected comparisons, specification comparisons, historical trends, and property ranges.

The system applies the same authorization rules to exports that it applies to on-screen data. An Employee cannot use export functionality to obtain records, source references, or review information that would not be visible through the application.

Every export should be retained as an audit event. The audit information can identify the Employee, the time of export, the type of content exported, and the relevant records or data scope when appropriate. This supports accountability and traceability for use of internal material information.

**Goal 3 Boundary**<br>
Goal 3 includes Employee authentication and authorization, approved-record searching, filtering, record-detail viewing, property comparison, specification comparison, out-of-spec identification, historical trends, mechanical-property ranges, and result export.

Goal 3 does not accept uploaded documents, perform OCR, extract data, validate candidate records, permanently store original source documents, retain operational workflow state, or ingest records into Snowflake. Those earlier workflow and storage responsibilities belong to Goals 1 and 2.<br>

[[task:#59]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/59)


### Specification and design documents
| Document | Kind | Covers | Issues |
|----------|------|--------|--------|
|[Use Case Diagram](../docs/design/use-case.md)|Design|Maps interactions between external users or systems with the software application's core functions within the system| [#36](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36) |
|[ER Diagram](../docs/design/er-diagram.md)|Design|This defines the relational data model for the material data the system extracts and it verifies them as well, following the company requirements and to meet reliability. The way it works is it stores each uploaded CoC or test report, the material, lot and vendor it describes, and every mechanical property value with its unit and extraction confidence which then could be used to re-review the document to correct any mistakes. Each material record links to exactly one source document so any value can be traced back to its PDF (#20). To keep everything documented as well, every correction and approval is logged. Specification limits also support the out of spec and comparison use cases in the use case diagram, although the details may change upon receiving a test document from the company. The DBMS and the final list of properties are not decided yet; the full diagram with every column is in docs/design/er-diagram.md.|[[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38)|
|[System Architecture](../docs/design/system-architecture-diagram.md)|Design|Maps out relationships between core components within the system; exported image: [PNG](../docs/design/system-architecture-diagram.png)|[#39](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|
|[Data Flow Diagram](../docs/design/data-flow.md)|Design|Maps how information moves, transforms, and stored within the system. Diagram demonstrates how desired media is scanned, stored, and how data is scraped, reviewed, then stored.|[#40](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/40)|
|[UI Wireframes](../docs/design/ui-wireframe/ui-wireframe.md)|Design|Primary screen layouts and navigation for upload, review, stored records and analysis; [PNG](../docs/design/ui-wireframe.png) and [editable SVG](../docs/design/ui-wireframe/ui-wireframe.svg)|[#41](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)|
|[Processing and Review Queue Sequence Diagram](../docs/design/sequence-review-queue/sequence-review-queue.md)|Design|Page 2 queue, processing status, review handoff, and retry flows; [PNG](../docs/design/sequence-review-queue/sequence-review-queue.png) and [editable PlantUML](../docs/design/sequence-review-queue/sequence-review-queue.puml)|[#92](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92)|
|[Technology Stack and System Decisions](../docs/design/technology-stack-decision.md)|Design|Records which technology and system-behavior choices the team selected, left provisional or deferred, with the alternatives and reasons; every design document follows it|[[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)|
|[Goal 1 Specification Document](../docs/specs/data-extraction-spec.md)|Specification|Specification document for Goal 1: Automated Material Data Extraction and Verification|[#46](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/46)|
|[Goal 2 Specification Document](../docs/specs/data-storage-spec.md)|Specification|Specification document for Goal 2: Centralized Material Data Storage and Management|[#58](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/58)|
|[Goal 3 Specification Document](../docs/specs/data-analysis-spec.md)|Specification|Specification document for Goal 3: Material Data Access and Analysis|[#59](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/59)|

### Planned activities — the work items

| Issue | Type | Activity | Parent | Owner | Sprint |
|---|---|---|---|---|---|
|[#5](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/5)|Task|Draft §1 Introduction Problem Statements|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)<br>[@cpham2005](https://github.com/cpham2005)|Sprint 1|
|[#6](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/6)|Task|Draft §1 Introduction Background|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 1|
|[#7](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/7)|Task|Draft §0 Abstract|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)<br>[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 1|
|[#37](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/37)|Task|Draft §2 Goals and Objectives|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 1|
|[#52](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/52)|Task|Complete §3 Proposed Approaches|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 1|
|[#53](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/53)|Task|Complete §4 Required Environment, Resources, and Planned Activities|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 1|
|[#29](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/29)|Task|Synchronize `develop` with `main`|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 1|
|[#54](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/54)|Task|Synchronize §2 Goals and Objectives with GitHub Issues|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 1|
|[#34](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/34)|Task|Add Hyperlinks and Credits to `proposal.md`|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)<br>[@cpham2005](https://github.com/cpham2005)<br>[@Bhavesh1024](https://github.com/Bhavesh1024)<br>[@liamw5265](https://github.com/liamw5265)|Sprint 1|
|[#51](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/51)|Task|Fix Typed Hyperlink References in `proposal.md`|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 1|
|[#57](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/57)|Task|Update `README.md` with Project Information and Sprint Board|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 1|
|[#55](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/55)|Task|Complete Sprint 1 Review|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 1|
|[#36](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36)|Task|Create Use-Case Diagram|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38)|Task|Create ER Diagram|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 2|
|[#39](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|Task|Create System Architecture Diagram|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 2|
|[#77](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/77)|Bug|Architecture.png needs to be fixed|[#39](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|[@Kameo101](https://github.com/Kameo101)|Sprint 2|
|[#40](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/40)|Task|Create Data-Flow Diagram|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 2|
|[#41](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)|Task|Create UI Wireframe|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 2|
|[#46](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/46)|Task|Complete Goal 1 Specification Document|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[#58](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/58)|Task|Complete Goal 2 Specification Document|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[#59](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/59)|Task|Complete Goal 3 Specification Document|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[#67](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/67)|Task|Port Typed Issue-Link Fixes to `main` and Reconcile §2|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 2|
|[#63](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/63)|Bug|Cherry pick develop revision to main branch|[#1](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/1)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 1|
|[#47](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/47)|Task|Define Technology Stack and AWS Services|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 2|
|[#77](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/77)|Bug|Architecture.png needs to be fixed|[#39](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|[@Kameo101](https://github.com/Kameo101)|Sprint 2|
|[#43](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/43)|Task|Complete Project Intake Form|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[#44](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/44)|Task|Complete Solution Architecture Form|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)|Task|Reconcile technology stack across proposal, architecture and specifications|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#84]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/84)|Task|Complete Sprint 2 review report|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#85]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/85)|Task|Create sequence diagram for page 1 — Document upload|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[feature:#86]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/86)|Feature|Prototype page 1 — Document upload|[[story:#12]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/12)|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)|Task|Create sequence diagram for page 3 — Validate extracted information|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)|Feature|Prototype page 3 — Validate extracted information|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#89]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/89)|Task|Create sequence diagram for page 4 — Search and view material records|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[feature:#90]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/90)|Feature|Prototype page 4 — Search and view material records|[[story:#24]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/24)|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#91]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/91)|Task|Fix proposal consistency, links and project status|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#92]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92)|Task|Create sequence diagram for page 2 — Processing and review queue|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[feature:#93]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/93)|Feature|Prototype page 2 — Processing and review queue|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94)|Task|Create sequence diagram for page 5 — Analysis results|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)|Feature|Prototype page 5 — Analysis results|[[story:#27]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/27)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#103]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/103)|Task|Remove remaining proposal placeholders from Word deliverable|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#104]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/104)|Task|Implement digital PDF extraction with source traceability|[[story:#13]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/13)|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#105]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/105)|Task|Implement scanned PDF OCR extraction checks|[[story:#14]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/14)|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#106]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/106)|Task|Add document-layout fixtures and unsupported-layout handling|[[story:#15]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/15)|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#107]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/107)|Task|Finalize Snowflake material and property model|[[story:#18]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/18)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#108]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/108)|Task|Implement persistent Snowflake material-record storage|[[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109)|Task|Persist AWS document references with Snowflake material records|[[story:#20]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/20)|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#110]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/110)|Task|Implement Snowflake-backed material-record operations|[[story:#21]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/21)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#111]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/111)|Task|Implement authorized access to Snowflake-backed material records|[[story:#23]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/23)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#112]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/112)|Task|Expose Snowflake material-record source categories|[[story:#25]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/25)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113)|Task|Implement Snowflake-backed material details and source information|[[story:#26]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/26)|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#114]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/114)|Task|Add missing typed proposal references for issues #49, #45, #28, and #4|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#115]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/115)|Task|Fix missing fields on child tasks and the issue label|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#116]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/116)|Task|Link missing work items in proposal §4|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[bug:#117]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/117)|Bug / Task|Update Goal 2 child tasks for Snowflake and the team call|[[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#118]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/118)|Task|Update the architecture diagram and explain Figure 3|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#119]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/119)|Task|Make Goal 2 epic, stories and proposal §2 agree on Snowflake|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#120]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/120)|Task|Fix board and card fields flagged by the readiness page|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#121]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/121)|Task|Expand §1 Introduction with motivation, scope and a reading guide|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122)|Task|Update the UI wireframe and explain Figure 5|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[bug:#123]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/123)|Bug / Task|Fix Goal 2 spec to match Snowflake and the team call|[[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#124]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/124)|Task|Summarize the Goal 2 spec in proposal §4|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#125]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/125)|Task|Fix the §4 planned-activities table and task links in §0–§1|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#126]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/126)|Task|Update the use case diagram for the Manager role and explain Figure 1|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#127]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/127)|Task|Add Closes lines to pull requests|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#128]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/128)|Task|Explain §4 environment choices and update them for the call|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#129]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/129)|Task|Update the data flow diagram and explain Figure 4|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#130]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/130)|Task|Update proposal goals and objectives to mention Snowflake|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#134]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/134)|Task|Align the Goal 1 extraction specification with the Snowflake team decisions|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#135]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/135)|Task|Align the Goal 3 access and analysis specification with the Snowflake decisions|[[story:#27]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/27)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#136]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/136)|Task|Add Goal 1 and Goal 3 specification summaries to proposal §4|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#137]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/137)|Task|Link the readiness fix tasks in proposal §4|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#138]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/138)|Task|Correct the stale §3 approach and the #52 link|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#139]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/139)|Task|Fix the #78 issue type in the proposal|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|



## 5. Project Outcomes

> Describe the outcomes or deliverables, e.g., final project report, user
> manuals, source code, data or database files, etc.
>
> Note: the deliverables always include the team GitHub repository, which
> must already contain prototype v0 (a thin end-to-end proof-of-concept,
> however small, running when this proposal is submitted). Briefly describe
> what your v0 demonstrates and how to run it.

〈**One or two paragraphs** explaining the project outcome overall — what will
exist when the project is finished, and what it will let someone do. Keep it
prose, not a checklist; name the deliverables inside the paragraphs, and say
briefly what prototype v0 demonstrates today and how to run it.〉

## 6. Project Timeline

> Identifies tasks (project objectives) to be performed, milestones to be
> met, and the estimated number of hours for each task.

〈**This is the plan for CPSC 491 next semester — the implementation timeline,
not this semester's proposal work.** Identify the tasks (your objectives from
§2), the milestones, and the estimated hours for each, in the order they will
be built. State the assumptions it rests on (sponsor availability, data
access, hardware).〉

| Task (objective) | Milestone | Owner | Est. hours | Sprint phase |
|---|---|---|---|---|
| 〈…〉 | 〈…〉 | 〈…〉 | 〈…〉 | 〈…〉 |
| 〈…〉 | 〈…〉 | 〈…〉 | 〈…〉 | 〈…〉 |

〈Do **not** put this fall's four proposal sprints here — those live on the
project board and in `docs/sprint-reviews/`. This section answers "how does
the system actually get built next semester?"〉

## 7. AI Usage

> Per the course AI policy (see the syllabus, Use of AI Tools), disclose the
> AI tools used in preparing this proposal and the prototype: which tools,
> for what tasks (e.g., code generation, test writing, debugging,
> diagramming), and approximately what fraction of each artifact was
> AI-assisted.
>
> Reminder: the prose of this proposal must be your own writing. You remain
> fully responsible for the correctness of all AI-assisted work, including
> the prototype code.

〈Your disclosure. Naming the tool is not disclosure — name what it drafted,
what fraction of each artifact was AI-assisted, and how you verified it.〉

## 8. References

[1] Google Cloud Document AI Documentation.
    <https://docs.cloud.google.com/document-ai/docs/overview?hl=en>. [Accessed: Oct. 3, 2026].<br><br>
[2] Microsoft, "General Document Model," Azure AI Document
    Intelligence Documentation.<https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/general-document?view=doc-intel-4.0.0&utm_source=chatgpt.com>.
    [Accessed: Oct. 3, 2026].<br><br>
[3] Ansys, "Granta MI Pro," Ansys Materials.
    <https://ansys.synopsys.com/products/materials/granta-mi>. [Accessed: Oct. 3, 2026].<br><br>
[4] Google Cloud "Form Parser" Document AI Documentation.
  <https://docs.cloud.google.com/document-ai/docs/processors-list?hl=en#processor_form-parser>. [Accessed: Oct. 3, 2026].<br><br>
