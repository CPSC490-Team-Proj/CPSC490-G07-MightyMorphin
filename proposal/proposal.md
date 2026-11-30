# Project Proposal — Online Materials Database

**Department of Computer Science**
**CPSC 490 Undergraduate Seminar in Computer Science — Proposal for Capstone Project**

**Group 07 — Mighty Morphins** · Sponsor: EL-1
Authors: Nguyen Nguyen (GwenNguyen2604), Christopher Pham (cpham2005),
Bhavesh Malhi (Bhavesh1024), Fidelis Okorie (Kameo101), Liam Wilson
(liamw5265) Date: 2026-09-18

## 0. Abstract
&emsp;At Edwards Lifesciences, material information is contained in documents such as Certificates of Conformance (CoCs) received from external vendors and material test reports generated internally. Although these documents contain information about materials and their mechanical properties, the data contained within them is not currently maintained in a centralized, structured database. When users need to analyze material data across different samples or requests, they must locate the relevant reports and manually extract the necessary information. This process makes retrieving and comparing historical material information time consuming and prone to user mistakes, particularly when information from many documents is required.<br><br>
&emsp;The Online Materials Database project proposes a web application that converts information contained in these documents into structured and searchable material records. The proposed system will accept material documentation in PDF format, and extract relevant information such as material identification and mechanical properties. Extracted information will be verified where possible and hosted on AWS, but the database is Snowflake. The web application will provide authorized users with a centralized interface for accessing this information and searching or filtering records.<br><br>
&emsp;Developing such a system presents challenges beyond simply storing and displaying documents. Test documents and CoCs generated across a long period of time spanning years, with CoCs being from multiple vendors, can have inconsistent document format. This requires the system to accommodate different methods of obtaining and interpreting their contents. The accuracy of extracted information is particularly important because incorrectly interpreted material properties could affect the reliability of the resulting database. Automating this process while supporting heterogeneous documents therefore requires consideration of document processing, information extraction and verification, database design, and usability. A successful system would reduce repeated manual extraction of historical material data and make information more readily available for retrieval and analysis.
<br><br>
&emsp;The primary goals of the project are to develop a data extraction workflow for supported CoCs and test reports, establish centralized relational storage for the resulting material information, provide mechanisms for verifying extracted information, and develop an internal web application through which users can access the database. The expected outcome is a functional system that transforms supported material documents into structured records and allows authorized users to search, filter, and view historical material information. The system is intended to provide a foundation that can be expanded as additional document formats, material attributes, and analysis requirements are identified.<br><br>
&emsp;This proposal describes the problems motivating the Online Materials Database, the project's goals and objectives, and the proposed technical approach for addressing them.<br><br>
[[task:#7]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/7)

## 1. Introduction
&emsp;Engineering and manufacturing decisions rely heavily on accurate information for verifying material quality, compliance, and performance. Important information such as vendor information, material properties and specifications is primarily recorded in the form of test reports and Certificates of Conformance (CoC). Although these documents are archived, the data itself is not stored in a structured format; therefore you need to search for individual documents rather than querying a database.<br><br>
&emsp;The current method of storing documents creates several problems. Engineers need to manually locate individual documents and manually search through them to find specific data points. Comparing information across vendors or material types requires manual reviewing of multiple documents. This process becomes significantly inefficient as the number of records increases.<br><br>
&emsp;The goal of this project is to design and develop a centralized system for managing materials information contained in these CoC and test reports. The system focuses on extracting data from existing and future documents and stores them in a structured format. This data can be easily queried and analyzed to support better informed engineering decisions. The main problem that this project solves is the significant amount of manual data entry and searching required by the current process.<br><br>
&emsp;This project differs from a traditional document-management system like Dropbox or a cloud file server, because the primary focus is not simply storing documents. Instead, relevant data is extracted from the documents and stored in a structured database. The system also maintains references between the structured data and the original documents, allowing engineers to access the original PDF file whenever needed for further review.


&emsp;The Materials Extractor accepts PDF documents rather than physical documents, extracts relevant fields, and stores the resulting information in a database. Missing or uncertain values are flagged for review, so an authorized reviewer can compare them with the original PDF, correct them, and approve the record before it is used in normal analysis. When an employee needs information about a material, they can search for it through the web application or apply filters to narrow the results. They can then compare material properties, such as tensile strength, across relevant approved records.<br><br>
&emsp;This semester's prototype demonstrates the user interface elements that support these workflows. It illustrates how users will interact with the application. The implemented screens use synthetic records and mocked or local services; they do not demonstrate live sponsor database or document-processing integrations.<br><br>
&emsp;Section 1.1 reviews related work, and Section 1.2 identifies the problems addressed by the project. Section 2 presents the goals and objectives, while Section 3 explains the proposed approach. Section 4 describes the environment, specifications, designs, implementation, and planned activities. Sections 5 and 6 present the expected outcomes and project timeline. Sections 7 and 8 document AI usage and references, respectively.<br><br>
[[task:#121]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/121)


### 1.1 Related Work
&emsp;Several existing technologies address parts of the problem involved with extracting and managing information from material documents. Google Cloud Document AI and Microsoft Azure Document Intelligence provide tools for extracting information from documents, while Ansys Granta MI focuses specifically on storing and managing materials data. Although these systems function similarly to the proposed software, our approach to the problem is a more specific solution while the other software is more general.<br><br>
&emsp;<b>Google Cloud Document AI</b> provides document-processing tools that can extract text, key-value pairs, tables, and other structured information from PDF files and images[1]. Its Form Parser is designed to recognize information from structured documents; the Form Parser is pre-trained[4]. Google also provides custom extractors that allow users to define a schema containing the information they want to extract. This makes Cloud Document AI useful when documents contain similar information but use different layouts. However, Cloud Document AI only provides a solution for the data extraction problem. The extracted data still needs to be stored somewhere. An additional application would still be needed to store this data after it is extracted.<br><br>
&emsp;<b>Microsoft Azure Document Intelligence</b> provides similar document-processing capabilities. It combines Optical Character Recognition (OCR) and document-analysis models to extract text, tables, key-value pairs, and document structure[2]. Microsoft also supports custom extraction models, making this service useful when extracting data from documents that have different layouts. Similar to Google Cloud Document AI, this is a general-purpose document-processing service so the data extracted still needs to be stored somewhere.<br><br>
&emsp;<b>Ansys Granta MI</b> provides a solution to the storing of the data problem rather than data extraction. Granta MI is designed to create, store, manage, search, compare, and analyze material information[3]. It can combine an organization's material information with the built-in materials information and integrate the information with software like CAD or CAE. Granta MI is a solution to the materials database and analysis tool but it lacks the function of extracting information. A major feature of the proposed software is that it can extract data from different formatted documents but Granta MI can't do that.<br><br>
&emsp;<b>Shape Memory Materials Database</b> provides a reliable and accessible location for storing and displaying data on materials[5]. The information pertains to the shape memory of the metals in the form of a chart. By utilizing a charting illustration researchers can compare the material's extremes to find the prime material for specific situations. The program uses a periodic table a user can sleect elements from. It provides a simple choice board that researchers are familiar with. There is also a search filter to differentiate the data and filter relevant information.<br><br>

| Existing approach | What it does | Pros | Cons | Why ours differs |
|---|---|---|---|---|
| Google Cloud Document AI / documentation [1] | Extracts text, key-value pairs, tables, and structured fields from PDFs and images | Handles scanned and digital documents, supports custom extraction schemas and differing document layouts | Primarily solves document extraction, a separate materials database, validation system, and user interface are key requirements | The proposed project integrates document extraction with data validation, storage, searching, and analysis |
| Microsoft Azure Document Intelligence / documentation [2] | Uses OCR and document-analysis models to extract text, tables, structures and key-value pairs. | Supports structured, semi-structured, and unstructured documents. Provides pretrained and customizable extraction capabilities | Primarily solves document extraction, a separate materials database, validation system, and user interface are key requirements | Our system is designed around specific fields and workflows found in material CoCs and test reports. |
| Ansys Granta MI / documentation [3] | Centralized materials spec database, provides tools for searching, comparing, and analysis. Allows for integration with custom materials information | Designed specifically for materials information. Supports analysis and integration with other software such as CAD and CAE | Focuses primarily on materials data management rather than data extraction. | The proposed project connects data extraction with data storage for data analysis |
| Shape Memory Materials Database / product [5] | This product outputs data and structures the chart to represent the data on shape memory alloys | The chart provided can compare two major attributes (temperature and structure) to find best materials for two extremes | The database holds in-house test data alongside literature data | The product we want to create allows for implementation of Edwards' own unique documentation and data collection, which is privately accessible to Edwards affiliates |

[[task:#6]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/6)

### 1.2 Problem Statements
- <b>P.1 Unstructured Material Data:</b> Data from CoCs and test documents are primarily stored as either scanned documents or PDFs, making information difficult to query, analyze, and reuse.
- <b>P.2 Manual Data Extraction:</b> Extracting data from documents manually requires significant effort because there is no automated process for consistently extracting data from CoCs and testing documents.
- <b>P.3 Inconsistent Document Formats:</b> CoCs and test data documents come from many different sources and the data is not all in the same structured format. This makes repeated extractions of data difficult.
- <b>P.4 Lack of Centralized Data Access:</b> There is no centralized materials repository that allows users to efficiently query historical records. This causes overhead if users need to look to multiple sources for this data.
- <b>P.5 Limited Material Data Analysis:</b> Data is stored in scanned documents and PDFs rather than in a structured format. Progress is negatively affected as users cannot efficiently query, analyze, and visualize historical data for engineering decisions.

| Problem | Addressed by |
|---|---|
| P.1 Unstructured Material Data | Scanning and scraping the data from the PDFs and storing that data into a cloud database and implementing that data into a GUI that illustrates patterns in the material as well as allows users to filter search query |
| P.2 Manual Data Extraction | Automated scanning programming that allows users to drag and drop file to extract metadata into database |
| P.3 Inconsistent Document Formats | Take into account that there are several formats of data and forms we would first need to identify form types and keywords to extract necessary data |
| P.4 Lack of Centralized Data Access | During GUI creation we will implement search filters for materials, dates, providers, and more upon stakeholder request |
| P.5 Limited Material Data Analysis | Creation of this program will allow a reliable and efficient workflow with centralized and organized data. Users will be able to look up material data, compare them in specific situations, and filter searches for relevant material |

[[task:#5]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/5)

## 2. Goals and Objectives
The Online Materials Database project aims to reduce the manual effort required to retrieve and analyze material information from Certificates of Conformance (CoCs) and material test reports. The project will establish a Snowflake environment, process and validate submitted documents, preserve the source documents and workflow history, and provide authorized users with tools to search, review, compare, and visualize approved data. The following goals and objectives define the primary capabilities to be developed and provide measurable criteria for evaluating the completed system. <br><br>

- **Goal 0: Design and Specification Documents** [[epic:#42]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/42)
  
  - Objective 0.1: Design and Architecture [[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)
  - Objective 0.2: Epic Specification Documents [[story:#49]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/49)

- **Goal 1: Snowflake Setup and Document Ingestion/Validation** [[epic:#11]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/11)
  The first goal establishes Snowflake for approved material-data storage and provides the intake, extraction, normalization, failure-handling, validation, and review workflow for supported CoCs and material test reports.
  
  - Objective 1.1: Configure Snowflake for material-data ingestion [[story:#12]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/12)
  - Objective 1.2: Accept and initiate processing for supported material documents [[story:#13]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/13)
  - Objective 1.3: Extract and normalize candidate material data [[story:#14]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/14)
  - Objective 1.4: Handle unsupported documents and processing failures [[story:#15]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/15)
  - Objective 1.5: Validate and approve candidate material data [[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)

- **Goal 2: Material and Source-Document Storage** [[epic:#17]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/17)
  The second goal preserves original PDFs in AWS S3 and stores source metadata, candidate values, pending workflow state, validation results and review history in Snowflake. Only approved material data is published to the approved-record dataset for search and analysis; candidate persistence is distinct from approval. Source references and ingestion outcomes maintain end-to-end traceability.

  - Objective 2.1: Store original source documents and document metadata [[story:#18]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/18)
  - Objective 2.2: Store candidate records, workflow status, and review history [[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)
  - Objective 2.3: Store approved material data in Snowflake [[story:#20]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/20)
  - Objective 2.4: Maintain storage reliability and source-to-record traceability [[story:#21]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/21)

- **Goal 3: Material Search, Viewing, and Analysis** [[epic:#22]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/22)
  The third goal provides authorized users with a secure internal application to search, view, compare, and visualize approved material data while preserving the source and review context for each record.

  - Objective 3.1: Authenticate and authorize application users [[story:#23]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/23)
  - Objective 3.2: Search and filter approved material records [[story:#24]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/24)
  - Objective 3.3: View approved material-record details and source context [[story:#25]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/25)
  - Objective 3.4: Compare approved material records [[story:#26]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/26)
  - Objective 3.5: Visualize compatible material-property data [[story:#27]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/27)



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
time. To make sure no chance of error is overlooked, the program will ensure no extracted value is treated as trustworthy by default. Each result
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
The development of the Edwards Lifesciences Materials Database requires various software technologies, a development environment, and technical skills. The table below outlines the planned resources and their purpose within the project.

|Category|Technology/Resource|Purpose|
|-----|-----|-----|
|Programming Language|Python| - Backend development <br>- Document extraction <br>- Data processing|
|Database Management System|Snowflake|Store and analyze approved material data and the audit log|
|Hosting|AWS|Run the web app, backend API and services|
|Authentication|Edwards Microsoft SSO|Sign users in with their Edwards account|
|File Storage (PDFs)|AWS|Original PDFs are saved to the sponsor's AWS storage and records point to that copy|
|Backend Framework|FastAPI (Python)|- Handles application logic <br>- Communication between components|
|UI/UX Design|Figma|Design wireframes and mockups of user interface [[task:#41]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)|
|Frontend Framework|React/Vue|User interface (upload documents, view extracted data)|
|Document Processing|OCR on every document; tool not chosen (Snowflake document AI, Textract or Tesseract)|Extract data from uploaded documents|
|Development Environment|Visual Studio Code|Write, debug, test code|
|Version Control|Git and GitHub|Track sprint progress, tasks, and assignments|

**Alternatives confirmed**

Python was chosen as the primary programming language because it is widely known by the entire group and is easily reviewable. Database Management System is now officially run on Snowflake. This decision was made with reasoning that Edwards already uses and supports Snowflake. The alternative (PostgreSQL) was rejected due to the substantial benefits that come from using Snowflake. AWS was chosen for hosting because it is a platform recognized by Edwards. Authentication utilizes Edwards Microsoft SSO because the software can be used by any authorized employee. Additionally, this can help with logging viewership and changes made by each account. File Storage (PDFs) now officially uses AWS to store the original documents. There were no alternatives, and the choice has confirmed by the sponsor. The Development environment utilized is Visual Studio Code. Version Control is maintained by Git and GitHub.

**Undecided Technology/Resource(s)**

Technology for extraction tool will be decided after snowflake trial. Alternatives for extraction tool include Snowflake, Textract, and Tesseract. Frontend area tool has not been decided as of November 16, 2026. Options for frontend include React and Vue.

<h3>Use Case Diagram</h3>

*Figure 1 - Use Case Diagram.*

![Use Case Diagram](../docs/design/use-case.png)

The Material Data Management System is an internal web application designed to centralize material information currently contained in Certificates of Conformance (CoCs), material test reports, and other supported material documents. The system will reduce the manual effort required to locate, extract, verify, compare, and analyze material information by converting approved document data into structured material records.

The system has two primary actor types: Employees and Managers. The Employee actor represents all regular system users, including employees from R&D, Manufacturing, Modeling, and other authorized Edwards Lifesciences groups. These users are intentionally treated as one actor because the proposed system does not restrict normal material-data functions based on departmental affiliation. Any authorized Employee may use the same document-processing, record-viewing, and analysis capabilities. The Manager actor represents users responsible for administrative oversight, including permission management, processing-job monitoring, and audit-log export.

All Employees will access the application through Edwards’ approved internal authentication process. After authentication, Employees can import supported PDFs individually or in batches. These documents may include CoCs and material test reports containing material identifiers, vendor information, lot information, mechanical-property values, units, and processing details. The system will validate uploaded files, create an intake reference, and begin automated processing.

The system will support both digital PDFs with embedded text and scanned PDFs requiring optical character recognition (OCR). Digital documents will follow a text-extraction process, while scanned documents will follow an OCR process. Extracted information will be normalized into a common candidate-record format so that documents from different vendors and layouts can be represented consistently. The candidate record may include material identifiers, vendor and lot information, document type, material-property values, normalized units, source-document references, extraction-confidence information, and available processing details.

Because automated extraction may produce incomplete or inaccurate results, the system will validate candidate records before treating them as approved material data. The system will identify missing values, malformed values, incompatible units, out-of-range values, unsupported files, unreadable documents, extraction failures, and low-confidence OCR results. Any authorized Employee may review the candidate record, correct extracted values when necessary, approve the record, or reject it. Only approved records will be imported into the approved material dataset. Records that remain pending, contain unresolved validation issues, or are rejected will not be treated as approved material information.

The system will preserve traceability between approved material records and their original source documents. For each processed document, the system will retain relevant document metadata, processing status, extraction outcome, validation findings, review decisions, corrections, and ingestion results. This traceability will allow Employees to verify where a value originated and support later investigation of material records.

Employees will be able to search the approved material dataset using supported fields such as material identifier, lot number, vendor, source-document type, date, and material-property criteria. They will also be able to filter results to identify records relevant to a specific engineering, manufacturing, or modeling task. When an Employee selects a material record, the system will display available material identity information, vendor and lot information, source-document references, property values, units, processing information, and applicable specifications.

The system will also provide analysis capabilities to all Employees. Users will be able to select multiple approved records and compare compatible material-property values side by side. When material specifications are available, the system will compare measured values with the applicable specification limits and identify values that may be outside the approved range. Employees will also be able to view historical material trends and mechanical-property ranges for compatible data. These capabilities are intended to support historical investigation, supplier comparison, material selection, quality review, and data-driven engineering decisions.

Employees will be able to export authorized search, record, comparison, and analysis results in supported formats such as PDF, DOC, and CSV. Export actions will be recorded as part of the system’s audit history.

Managers will use the administrative functions of the system. They will manage user permissions by determining whether a user is authorized as an Employee or has Manager-level administrative access. The system does not distinguish between R&D, Manufacturing, and Modeling permissions for normal material-data functions; all authorized Employees have the same operational access. Managers will also monitor document-processing jobs to identify queued, completed, failed, unsupported, low-confidence, pending-review, or retry-required documents. Finally, Managers will be able to export audit logs containing significant system activity, including uploads, validations, corrections, approvals, exports, and administrative changes.

This use-case model ensures that the system provides broad and consistent access to material-management functions for authorized Employees while maintaining separate administrative controls for user access, operational oversight, and audit-log management.

<h4>Document Processing</h4>

**UC1 — Import PDF Documents**<br>
An Employee uploads an individual supported PDF, such as a Certificate of Conformance (CoC) or material test report. The system verifies that the file is usable and supported, creates an intake reference, records the uploader and upload time, and begins the processing workflow. If the PDF is corrupt, encrypted, unreadable, or unsupported, the system provides an actionable error rather than treating the upload as successful.

**UC2 — Batch Process Documents**<br>
An Employee submits multiple supported PDFs for processing as one batch. This use case supports the import of historical document collections or large groups of newly received material documents. The system creates a processing job and tracks the status of the batch and its individual documents. A document may fail independently without incorrectly marking every document in the batch as failed.

**UC3 — Extract Material Data**<br>
The system extracts relevant information from a supported document after upload. This includes material identifiers, vendor information, lot numbers, document type, mechanical-property values, units, and available processing information. Digital PDFs with embedded text follow a text-extraction process, while scanned PDFs use OCR. The extracted information is normalized into a candidate material record, but it is not considered approved material data until it has been reviewed.

**UC4 — Validate Extracted Data**<br>
An Employee reviews a candidate material record produced through extraction. The employee can inspect extracted values, units, confidence information, validation flags, and source-document context. The employee may correct inaccurate values, resolve unit issues, approve the record, or reject it. The system flags missing, malformed, incompatible, implausible, or low-confidence values for attention. Validation ensures that unverified extraction output is not used as approved engineering data.

**UC5 — Import Material Records**<br>
After a candidate record is approved, an Employee imports the approved material information into the structured material-data store. The system stores approved material identity, vendor, lot, property values, normalized units, source-document reference, and approval context. The system prevents pending, invalid, rejected, or unresolved records from being imported as approved material data. It also records the ingestion outcome and prevents duplicate approved record revisions from being inserted.

<h4>Material Information Records</h4>

**UC6 — Search Material Records**<br>
An Employee searches the approved material dataset using supported criteria, such as material identifier, lot number, vendor, or source-document type. The system returns matching approved material records. If no approved record matches the search, the system clearly displays a no-results message. Search results do not include unreviewed or unapproved candidate records.

**UC7 — Filter Material Records**<br>
An Employee narrows a material-record result set using supported filters. Filters may include material-property criteria, vendor, source-document type, and date. When several filters are applied, the system displays only approved records that meet all selected criteria. This allows Employees to focus on the material records relevant to a specific investigation, supplier, lot, time period, or engineering question.

**UC8 — View Material Specifications**<br>
An Employee views the approved specification limits associated with a material and property type. A specification may include a minimum value, maximum value, or both, along with a specification reference. This use case provides the limits needed to determine whether a material-property value is compliant. It depends on approved specification information being available from Edwards.

**UC9 — View Material Properties**<br>
An Employee opens an approved material record to view its property values and associated units. The system displays material identity, vendor, lot information, source type, property values, and available source-document and review context. Units and numeric precision are shown clearly because engineering decisions require accurate interpretation of each value.

**UC10 — View Material Processing Information**<br>
An Employee views the available material-processing information associated with an approved record. This information may include ordered processing steps, treatments, or other process details present in the original source document. It supports investigation into relationships between processing history and material behavior or properties.

<h4>Material Analysis</h4>

**UC11 — Compare Data to Specifications**<br>
An Employee compares an approved material-property value with the applicable specification limit for the material and property type. The system displays the measured value, unit, relevant lower or upper limit, specification reference, and comparison result. The system should not perform a compliance comparison when no matching specification exists or when units cannot be compared reliably.

**UC12 — View Historical Material Trends**<br>
An Employee views compatible material-property values over time. The system organizes approved property values using available historical information, such as the source-document issue date. This use case helps Employees identify changes in material behavior, supplier variation, lot-to-lot variation, or possible long-term trends.

**UC13 — Identify Out-of-Spec Materials**<br>
An Employee identifies approved material records that contain property values outside applicable specification limits. The system determines this by comparing approved values with the minimum and maximum limits for the relevant material and property type. This result is intended to support investigation and quality review; it does not replace engineering judgment.

**UC14 — View Mechanical Property Ranges**<br>
An Employee views the observed range of compatible values for a selected mechanical property. The system calculates and displays the minimum and maximum approved values for the selected dataset. This helps Employees understand historical variation and select appropriate data for engineering analysis or modeling. Values with incompatible units or unmatched property types are excluded from the range calculation.

**UC17 — Export Results**<br>
An Employee exports authorized material information in PDF, DOC, or CSV format. Exportable information may include search results, selected records, material-property values, comparisons, trends, or ranges. The system applies the same access rules used in the application and records the export as an audit event.

<h4>System Administration</h4>

**UC15 — Manage User Permissions**<br>
A Manager manages user access to the Material Data Management System. This includes authorizing or deactivating users and assigning Manager-level administrative access when appropriate. Normal Employees are not divided into R&D, Modeling, or Manufacturing permission groups; all authorized Employees have the same operational use cases.

**UC16 — Monitor Processing Jobs**<br>
A Manager monitors document-processing activity and job status. The system provides information about documents and batches that are queued, running, completed, failed, unsupported, low-confidence, pending validation, rejected, or awaiting retry. This allows the Manager to identify problems in the document-processing workflow and ensure that records requiring attention are not overlooked.

**UC18 — Export Audit Logs**<br>
A Manager exports the system audit log. The audit log records significant activity, including uploads, processing events, validation actions, corrections, approvals, record access where required, exports, and administrative changes. Audit-log export supports accountability, traceability, quality review, and investigation of system activity.
<br>[[task:#36]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36) · [[task:#126]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/126)<br>

*Figure 2 - ER Diagram.*

![ER Diagram](../docs/design/er-diagram.png)

Key: Two bars = exactly one; bar and circle = zero or one; circle and fork = zero or many.
For the Full Column and keys view: `docs/design/er-diagram.md`.

Figure 2 shows the data model behind the materials database. A `MATERIAL` is identified by the material ID printed on the document, and it can be produced in many `LOT`s. A `VENDOR` supplies lots and issues documents, but both links are optional because not every CoC or test report names its vendor or lot. Each uploaded PDF becomes one `SOURCE_DOCUMENT`, which records whether it is a CoC or a test report, who uploaded it, and how far processing has gone. Extraction turns a document into one or more `MATERIAL_RECORD`s, and each record holds one `PROPERTY_VALUE` per mechanical property it reports. Every value points to a shared `PROPERTY_TYPE`, which gives the property one name and one standard unit, so values from different vendors, and the limits in `MATERIAL_SPEC`, can be compared directly. Each value also keeps the unit as it was printed and the extraction confidence, which the review step uses. [[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38) · [[task:#107]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/107) · [[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172)

The remaining tables describe who uses the system and how work moves through it. Each `APP_USER` is an Edwards employee who signs in through Edwards' Microsoft single sign-on, and each user holds exactly one `ROLE`, matching the separate groups of actors in the use case diagram (Figure 1). A user can upload a single document or start a `PROCESSING_JOB` that handles a batch of documents together; a document uploaded on its own simply has no job. Each `SOURCE_DOCUMENT` carries a processing status (uploaded, processing, failed, unsupported or done), so the Monitor Processing Jobs use case can show where every file is without a separate tracking table. `PROCESSING_STEP` stores the processing information printed on a document, such as heat treatment, as ordered text, because the team has not yet seen enough real documents to give it a more detailed structure. [[task:#36]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36) · [[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38)

A short example shows how one document moves through these tables. The values here are illustrative only and are not taken from any sponsor document. Suppose a user uploads a CoC for one lot of a material. The upload creates a `SOURCE_DOCUMENT` row marked as a CoC, and the PDF is saved to S3 with its object key and checksum. If the vendor and material are new to the system, extraction adds a `VENDOR` and a `MATERIAL` row, plus a `LOT` row for the lot number printed on the certificate. It then creates one `MATERIAL_RECORD` that ties the document, material and lot together, and one `PROPERTY_VALUE` for each mechanical property reported on the certificate. If the certificate prints a value in a different unit from the standard unit for that `PROPERTY_TYPE`, the value is converted to the standard unit, and the unit as printed is kept in `unit_as_printed` so a reviewer can check the conversion against the PDF. When a second certificate for the same material arrives later from another vendor, it reuses the same `MATERIAL` and `PROPERTY_TYPE` rows, which is what lets the two vendors' results be compared side by side. [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163) · [[task:#107]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/107) · [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109)

The diagram is built so that every value can be traced back to the file it came from. A property value belongs to exactly one material record, and a material record has exactly one source document, which the design marks as required. The source document then stores the AWS S3 object key and a checksum of the PDF, so a reviewer can open the exact file and confirm it has not been replaced. Alongside that chain, every upload, view, correction, approval, edit, delete and export is written to `AUDIT_EVENT` with the user who did it, which gives the Manager a full history of how each record reached its current state. [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109) · [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163)

Snowflake is the confirmed platform for all of the structured data in Figure 2, including the audit log. Extracted values are written to Snowflake as soon as extraction finishes, with a `review_status` of pending, or flagged when a check fails or the confidence is below about 90%. Only records a user has approved are shown in search and analysis, so those are the verified material data. Snowflake does not store the PDF files themselves. When processing starts, the PDF is saved to the proposed AWS S3 processing storage, and Snowflake keeps only its object key and checksum. [[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78) · [[feature:#152]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/152) · [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163) · [[task:#108]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/108)

The review process is part of the data model, not something kept outside it. Every new `MATERIAL_RECORD` starts as pending. During verification, the system runs the same OCR tool on each document three times and checks the results for missing required fields, wrong data types or units, values outside plausible ranges, and low confidence. A record that fails any check, or whose confidence stays below about 90%, is marked flagged, and the reason is stored in `flag_reason` on the affected `PROPERTY_VALUE`. A user with permission then compares the values with the PDF, corrects any mistakes, and approves the record; the record's status becomes approved, and the user and time are saved in `approved_by` and `approved_at`. A record can also be rejected. Every correction is written to `AUDIT_EVENT` with the field name and the old and new values, so the history of a value is never lost even after it is fixed. The uploader is notified when their document needs review, and it stays in the review queue until it is resolved. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#160]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/160) · [[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161) · [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162)

Several features in Goal 3 do not need tables of their own because they are queries over the tables in Figure 2. Search and filtering read `MATERIAL`, `VENDOR`, `LOT` and the document type, limited to approved records. Comparing data to specifications joins each `PROPERTY_VALUE` to the `MATERIAL_SPEC` row with the same material and property type, and a value is out of spec when it falls below `min_value` or above `max_value`. Historical trends order a property's values by the date printed on their source documents, and property ranges are the minimum and maximum of the values for one property type. Exporting results reuses these same queries and adds an `AUDIT_EVENT` with the export action. Only the specification limits need data the team does not have yet: `MATERIAL_SPEC` assumes Edwards can supply an allowed range for each material and property, and that has not been confirmed with the sponsor. [[feature:#90]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/90) · [[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113) · [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95) · [[task:#36]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36)

Several design choices in Figure 2 were made over specific alternatives. Property values are stored one row per value in `PROPERTY_VALUE` instead of one column per property on the record, because CoCs and test reports from different vendors list different properties, and a new property should not require changing the schema. Property names live in the shared `PROPERTY_TYPE` table instead of as free text on each value, because a value and a specification limit can only be compared if they name the same property in the same unit. The link to the source is stored once on each `MATERIAL_RECORD` instead of on every property value, which meets the traceability requirement without repeating the same reference many times. Out-of-spec status is calculated when it is needed instead of being stored as a flag, because a stored flag would become wrong whenever a specification limit changed. Unapproved records are stored in Snowflake with a status instead of being kept out of the database until approval; the earlier design left the review screen with nowhere to read pending values from. Original PDFs are copied to S3 instead of being stored inside Snowflake or referenced only in Edwards' own document system, because the team decided to save each document to S3 at the OCR step and to keep Snowflake for structured data only. Finally, every user action is logged instead of only corrections and approvals, so Edwards can trace each upload, view, change and export. [[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38) · [[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78) · [[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172)

Some parts of the model are not decided yet. The column types in the diagram are generic SQL types, and the final Snowflake schema will be set when the tables are built. Standard Snowflake tables record primary and foreign keys but do not enforce them, so the application will have to check those links itself, and how it does that is still open. Which fields are optional or must be unique depends on real CoCs and test reports, which the team does not have yet. The retention policy, how long the S3 copy is kept, and the S3 lifecycle rules depend on the sponsor. [[feature:#152]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/152) · [[task:#107]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/107) · [[task:#110]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/110) · [[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172) · [[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38)

*Figure 3 - System Architecture Diagram.*

![System architecture showing the AWS application, Edwards Microsoft SSO, proposed S3 PDF-processing storage, extraction and validation services, review queue, Snowflake structured-data platform, analysis services, and Manager tools](../docs/design/system-architecture-diagram.png)

Figure 3 shows how an authorized Edwards employee uses the web UI and how requests pass through the backend API to application services. Edwards Microsoft SSO supplies the sign-in and access decision. The API coordinates document intake, extraction, review, and data access; users do not connect directly to Snowflake. A Manager uses the same application to manage permissions, monitor job status, and inspect audit events when investigating a failure.

Documents enter as digital or already-scanned PDFs; physical scanning is outside the application. The application stages a processing copy in AWS storage, with S3 proposed, and passes it to the extraction service. The extraction product has not been selected. Extracted values and workflow states, including validated, pending, and flagged results, are tracked in Snowflake. Validation checks each document three times and uses an approximately 90% confidence threshold; results below that threshold are flagged for review. An authorized reviewer can inspect and correct pending or flagged values. Only after approval do the values become approved material records in Snowflake. The original PDF is not stored in Snowflake; the record keeps a source reference to the AWS processing copy.

Search, filtering, comparison, and historical analysis use approved material records from Snowflake through the application services. The team selected Snowflake for structured material-data ingestion, storage, and analysis over PostgreSQL on Amazon RDS, and chose AWS/S3 processing storage rather than treating Snowflake as a PDF file store. The exact extraction tool, S3 lifecycle and retention policy, confidence-scoring calibration, final Snowflake schema details, and detailed Manager permissions remain undecided; the diagram describes the agreed direction, not a fully deployed integration. [[task:#173]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/173) · [[task:#118]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/118) · [[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78) · [[task:#39]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)

*Figure 4 - Data Flow Diagram.*

![Data Flow Diagram](../docs/design/data-flow.png)

Key: Diamond = decision; oval = user entity; cylinder = database; rectangles = process

Figure 4 follows a document's data from upload to analysis. The key shows ovals are people, cylinders are databases, rectangles are the steps and data items, and the diamond is a decision. The authorized employee appears twice, as the uploader and the analyst. The Snowflake box groups the steps that hold data inside the database: ingested data, extracted data, validation and the pending/flagged queue.

An Authorized employee uploads an already-scanned or digital PDF. The original is kept in the Edwards Document System and the system stores a reference to it. The OCR extraction will read the PDF from there, saves a copy of the document to AWS document storage (an S3 bucket), and stores the extracted data in Snowflake. The raw data becomes extracted data and goes to validation, which makes three checks per document and returns a confidence result.

A decision then asks whether confidence meets the approximately 90% threshold. A record below it is flagged and placed in the pending/flagged queue. From there a reviewer can correct the values, and the record returns to validation. If the extraction was bad, the document goes back to the Edwards Document System to be re-extracted. If the PDF is of poor quality, the uploader is told and asked for a replacement, and the uploader is also notified when a document needs review. Corrections and approvals are written to the audit log.

A record that meets the threshold passes through the filter engine, which produces cleaned data for the filtered output. The Authorized employee, now acting as an analyst, views results from the filtered output. When the analyst submits a query, the query process retrieves the already-filtered data. The analyst can also create reports through the analysis, reporting and export step. Each view and each export is written to the audit log, and the Manager reads that log to investigate issues.

Some parts remain design assumptions. The Edwards Document System and the separate filter engine are assumptions. How the three checks combine into one confidence value, the exact threshold, and the retention of the audit log are not decided. [[task:#40]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/40) · [[task:#129]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/129) · [[task:#197]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/197)

*Figure 6.5 - Analysis Results Sequence Diagram.*

![Page 5 analysis sequence showing authorization, approved-record retrieval and result/error paths](../docs/design/sequence-analysis/analysis-sequence.png)

Figure 6.5 continues the record-selection interaction in Figure 6.4. An authorized user chooses records on the Materials screen and opens Analysis with their identifiers; the analysis screen requests the active property and the comparison, trend or range view. The request runs on entry and is repeated when the property or view changes, so the displayed result corresponds to the current controls. Passing identifiers rather than treating values supplied by the browser as authoritative allows the service to retrieve the permitted source values. The [editable sequence source](../docs/design/sequence-analysis/analysis-sequence.md) accompanies the exported figure. [[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94)

The backend checks the session, permissions and request before delegating to the analysis service. This separates access control from drawing a table or chart: a selected identifier is not itself permission to read a record. The analysis service reads only selected approved records within the user's authorized scope. The Materials store in this figure represents Snowflake, including its approved-material dataset; pending and flagged candidates may exist in Snowflake's operational storage but are not eligible for normal analysis. An expired session, denied access or invalid request returns an explanation to the screen while preserving the selection. [[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94) · [[task:#119]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/119)

On the successful path, the store returns matching values with their units and dates. The service checks whether the requested view has enough compatible data before constructing the result. Comparison presents corresponding values side by side, a trend uses dated points, and a range reports minimum and maximum values. The design preserves stored precision rather than silently rounding intermediate values. It also avoids combining incompatible units as though their numeric values were directly comparable; conversion rules and API contracts remain open design decisions. Specification-limit conclusions are permitted only when sponsor-supplied limits exist and the units are compatible. [[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94) · [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)

The alternative branches distinguish a failed read from a valid request with too little usable data. A store failure travels back through the service and API as an unavailable result, and the screen offers retry without discarding the user's choices. A successful read containing no eligible records or insufficient compatible values instead returns an empty result with its reason, allowing the user to change the selection, property or view. When some values are excluded but enough remain, results include warnings so the table or chart can explain the omissions. This avoids presenting an empty chart as a successful comparison or encouraging repeated retries when the actual problem is missing data. [[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94)

The figure is the intended service interaction, not evidence that the production integrations are deployed. The current Page 5 prototype exercises selection, eligibility checks, result rendering and simulated failure feedback using synthetic JavaScript records. Its authentication, Snowflake retrieval and backend service boundary are not connected, so production authorization must still be enforced on the server when those integrations are built. The diagram intentionally leaves final routes, unit conversion and later export behavior unspecified. Its correspondence with the prototype is described in the Page 5 implementation subsection below. [[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94) · [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)

*Figure 5.1 - Page 1: Document Upload.*

![Page 1 document upload wireframe](../docs/design/ui-wireframe/ui-wireframe-upload.png)

The Upload screen in Figure 5.1 begins with existing digital or already-scanned PDF Certificates of Conformance and material test reports; physical scanning is outside the application. It provides single or batch selection, document type per file, an optional vendor and an explicit action to begin processing. File-level feedback lets the user identify an invalid document or unsuccessful handoff without assuming that every selected file became a usable record. Keeping intake focused on document submission avoids placing extraction correction and approval inside the upload form. These are wireframe interactions: the current Page 1 implementation is still a navigation shell, and the runnable upload workflow is separate work under feature 86. [[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122) · [[feature:#86]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/86)

*Figure 5.2 - Page 2: Processing and Review Queue.*

![Page 2 processing and review queue wireframe](../docs/design/ui-wireframe/ui-wireframe-review-queue.png)

The Processing and Review Queue screen makes the distinction between processing status and review status visible. A document can be processing, failed or unsupported before it produces candidate data; a candidate awaiting human action can be pending or flagged. The queue places document identity, status, feedback and the next relevant action together, so a user can open a candidate for validation or investigate a failed attempt. This separate screen was chosen over a single upload-and-edit page because processing may finish after submission and different documents can need different actions. An approved record belongs in Materials rather than continuing to appear as an item waiting for review. [[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122) · [[feature:#93]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/93)

*Figure 5.3 - Page 3: Validate Extracted Information.*

![Page 3 validation wireframe](../docs/design/ui-wireframe/ui-wireframe-validation.png)

The Validation screen places extracted fields beside the source PDF so a reviewer can check a value in context, correct it and resolve required flags. Saving a draft and approving a record are separate actions: a saved correction does not itself make the candidate approved. The intended storage boundary keeps structured candidate values, pending items, validation results and review events in Snowflake, while the original PDF is retained in AWS storage, with S3 proposed. The team's three-check and approximately 90 percent confidence rule determines when extraction requires attention; the aggregation method and exact confidence calibration remain unspecified. Corrections and approvals retain their user and timestamp, but the removed ordinary-user history panels do not imply a general audit-log browser. Audit investigation and export belong to the Manager workflow. [[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122) · [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)

*Figure 5.4 - Page 4: Search and View Material Records.*

![Page 4 materials search and view wireframe](../docs/design/ui-wireframe/ui-wireframe-materials.png)

The Materials screen is the entry point for finding and inspecting approved information. Its material/lot, vendor and source-type controls sit above the results so the user can see which criteria a search is intended to apply. A selected result exposes material properties, units and its source-document reference; selecting records for comparison passes their identifiers to Analysis. Retaining the source reference was preferred to presenting extracted numbers without supporting evidence. The wireframe describes the intended search and detail behavior; the current Page 4 prototype still uses its own fixtures and does not yet implement server-backed filtering or the shared approved-record dataset. [[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122) · [[feature:#90]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/90)

*Figure 5.5 - Page 5: Analysis Results.*

![Page 5 analysis results wireframe](../docs/design/ui-wireframe/ui-wireframe-analysis.png)

The Analysis screen keeps the selected materials, property values and units visible alongside the comparison and visualization controls. Comparison, trend and range are separate view choices, and missing or incompatible values require an explanation instead of an apparently complete chart. The screen does not assume sponsor specification limits have been supplied and therefore cannot make a compliance conclusion from an illustrative value alone. The wireframe uses a persistent navigation bar across the screens to make the longer upload-to-analysis journey understandable. Exact role permissions, the Manager interface, confidence aggregation and the later export workflow remain undesigned; the shared-layout task turns the navigation concept into a consistent prototype shell without settling those production decisions. [[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122) · [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95) · [[task:#195]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/195)

[[task:#41]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)

*Figure 6.2 - Processing and Review Queue Sequence Diagram.*

![Sequence diagram for requesting, filtering and refreshing the review queue, opening review, and retrying or replacing a failed document](../docs/design/sequence-review-queue/sequence-review-queue.png)

Figure 6.2 shows an employee requesting and filtering the processing and review queue, refreshing its results, opening a pending or flagged record for review, and retrying or replacing a failed document. It distinguishes document-processing status from review status; the Approved filter returns no queue entries because approved records are accessed in Materials. The flow is conceptual, and the final storage choice, replacement behavior and API contracts remain open. [[task:#92]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92) · [[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)

*Figure 6.3 - Validate Extracted Information Sequence Diagram.*

![Sequence diagram for page 3: loading a pending or flagged record with its source PDF, saving a correction draft, and approving the record, with validation, conflict and storage-failure paths](../docs/design/sequence-validation/sequence-validation.png)

Figure 6.3 follows page 3 of the wireframe, the screen where a person checks the values the system extracted from a document before they become trusted material data. The reviewer reaches this screen by opening a record from the page 2 review queue, and the diagram assumes they are already signed in; the prototype replaces the Edwards single sign-on step with a fixed demo reviewer. Besides the reviewer, the diagram has five participants: the page 3 web interface, the FastAPI backend, the automatic checks, Snowflake and the AWS S3 copy of the original PDF. Snowflake holds the record itself, its property values, its review flags and the audit events. [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87) · [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)

These participants are the components of the system architecture in Figure 3, which reflects the team's November 15 decisions: Snowflake is the confirmed platform for structured data, and the PDF processing copy is kept in AWS storage, with an S3 bucket proposed. The architecture's data review module is drawn here as part of the backend. Figure 6.3 also adds two interactions that Figure 3 does not show: the backend reads the PDF copy back from S3 so the reviewer can see it, and the automatic checks run again whenever a draft is saved. FastAPI is still a provisional choice, so the backend participant is labeled that way. [[task:#39]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39) · [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)

The first part of the diagram loads the record. The web interface asks the backend for the record, and the backend reads its fields, flags and review status from Snowflake. If the record has already been approved or rejected, the backend returns it as read-only and the screen offers no edit or approve actions. Otherwise the backend fetches the PDF from S3 using the object key stored with the document. If the PDF is missing, or its checksum no longer matches the one stored with the document, the reviewer still sees the extracted values, but the screen disables Approve. When the PDF is available, the screen shows it beside the editable fields, which is the side-by-side layout the wireframe calls for. [[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161) · [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)

The second part covers saving a draft. When the reviewer edits values, adds a correction note and clicks Save draft, the backend first confirms that the record is still pending or flagged, then runs the automatic checks: required fields, data types, units and plausible ranges. If a check fails, nothing is saved and the screen highlights the fields that need attention. If the checks pass, the backend writes the new values, the updated flags and one audit event per correction in a single Snowflake transaction, recording the reviewer, the time, and the old and new values. If that write fails, the transaction is rolled back and the record keeps its previous values. Saving a draft never changes the review status. [[feature:#160]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/160) · [[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161)

The third part is the human approval step. When the reviewer clicks Approve, the backend checks three things before it changes anything: the record must still be pending or flagged, its source PDF must be present with a matching checksum, and no required flag may still be open. If any check fails, the backend refuses and says which one, and the feedback bar shows the reason. The screen already disables Approve when the source is missing, but the backend repeats every check, so a page left open too long, a second browser tab or a direct request to the backend cannot approve a record that should not be approved. When all three checks pass, the backend sets the record to approved, stores the approving user and time, and adds an approval audit event in one transaction. If that write fails, the record stays pending or flagged. After a successful approval, the record leaves the review queue. [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162) · [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)

The wireframe's own sample record shows how these steps fit together. It is an illustrative certificate of conformance, not a sponsor document. Its record arrives on page 3 flagged, with two fields that need attention: a strength value read with low confidence, and an elongation value marked as missing. When the reviewer opens the record, the PDF appears beside the field table, and each flagged field shows its reason in the review flag column. The reviewer checks the strength value against the PDF, confirms or corrects it, enters the missing elongation value, explains the change in the correction note, and saves a draft. The automatic checks run on the new values, and if both pass, their flags clear. The record is still pending at this point, because saving a draft does not approve it. The reviewer then clicks Approve, and this time the request succeeds. Had the reviewer clicked Approve before entering the elongation value, the backend would have refused and the feedback bar would have named the missing field. [[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161) · [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162) · [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)

Each part of the page 3 wireframe matches a step in Figure 6.3. The screen's title names the document, and the line beneath it shows the material, document type, review status and number of fields that need attention; both are filled from the record the backend returns in the loading step. The original PDF preview, with its page controls and the Open source PDF button, shows the copy fetched from S3. The field table, with its editable value and review flag columns, holds the values and flags read from Snowflake, and selecting a value is meant to point the reviewer to where it appears in the source. The correction note is recorded in the audit events with each corrected or confirmed value. The Save draft and Approve record buttons start the second and third parts of the diagram, and the feedback bar at the bottom of the screen shows the backend's responses, such as the list of flags that must be resolved before approval. [[task:#41]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41) · [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)

Figure 6.3 is one step in a longer path through the system. Before it, the page 2 review queue lists documents that are still being processed or waiting for review, and only records whose review status is pending or flagged can be opened on page 3. After it, approved records become available to the search and comparison flow shown in Figure 6.4, which works only with approved data. Underneath, every step reads or writes the tables in the ER diagram (Figure 2): the source document row holds the S3 object key and checksum used to fetch and verify the PDF, the material record holds the review status and the approving user and time, each property value holds its value, unit, confidence and flag reason, and every correction or approval adds an audit event. [[task:#92]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92) · [[task:#89]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/89) · [[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38) · [[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172)

The diagram gives each failure its own response so the screen can tell the reviewer exactly what happened. A refusal because the record has already been decided, because its source cannot be checked, or because a required flag is still open is a conflict with the record's current state, so the reviewer needs to act on the record rather than try again. A rejected draft lists the fields that failed the automatic checks, so the reviewer knows which values to fix. A failed database write is a temporary storage problem, so the record is left exactly as it was and the reviewer can simply retry. Keeping these cases separate also makes them testable: the page 3 prototype includes tests for the main path and the failure paths, including a forced storage failure during approval, which leaves the record pending or flagged. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#160]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/160) · [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162)

The main design choices in Figure 6.3 were made over specific alternatives. The automatic checks run on every draft save instead of only once after extraction, because a correction can itself introduce a wrong unit or an out-of-range value. Saving and approving are two separate actions instead of a single "save and approve" button, because the wireframe's interaction rules state that saving a draft does not approve a record. Each change is written as one transaction instead of writing the values and the status separately, because a partial write could leave a record approved with old values or corrected with no history. Approval with open flags is refused rather than allowed with a warning, because the interaction rules require every required flag to be resolved first. Approval is also refused when the source PDF is missing or altered, rather than allowed from the extracted values alone, because reviewing means comparing values with their source, and the Goal 2 specification keeps a checksum precisely so users can verify that the stored PDF has not been replaced. The backend enforces all of these rules on every request instead of leaving them to the screen, and records that are already approved or rejected open read-only instead of being editable on page 3, so a finished record cannot be changed or approved twice. [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87) · [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)

Several parts of this flow are not designed yet. Authentication through Edwards single sign-on, and which roles are allowed to approve, are still open. Rejecting a record is required, since the approval feature asks that reviewers be able to approve or reject candidate records and the Goal 2 specification stores the rejection decision, and the data model already has a rejected status; the reject action, its control on the screen and who may use it are deferred. What happens after the wireframe's Re-extract / replace button is not designed here; the page 2 diagram covers retrying or replacing failed documents only. The request and response formats are proposed for the prototype and are not final, and the front-end framework is deferred. Whether the backend streams the PDF or gives the browser a short-lived S3 link is undecided, as is how two reviewers editing the same draft at the same time are handled, and how the three OCR passes are combined into a single confidence value. [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87) · [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162) · [[task:#92]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92)

*Figure 6.4 - Search, View, and Record Selection Sequence Diagram.*

![Sequence Diagram - Search and View](../docs/design/sequence-search-view.png)

Figure 6.4 shows an employee entering search criteria in the GUI and the request passing through the Query Service and Database Driver to retrieve matching records for the results table. Selecting one record opens its details; selecting two enables Compare and passes those records to the comparison view. [[task:#89]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/89)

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

### Feature Descriptions

### Goal 1 — Snowflake Setup and Document Ingestion/Validation

### Objective 1.1 — Configure Snowflake for material-data ingestion

#### Feature 1.1.1 — Provision Snowflake development environment

This Feature establishes the AWS-hosted Snowflake development environment used by the application. It creates the project database, schemas, warehouse, and secure connection configuration so later Features can process, store, search, and analyze material data. The environment must be reproducible for the team without committing passwords, keys, or other credentials to the repository.

[[feature:#151]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/151)

#### Feature 1.1.2 — Create Snowflake material-data schema

This Feature defines the shared Snowflake table structure for approved materials, material-property values, units, source-document references, and ingestion events. It creates identifiers, table relationships, and constraints that keep approved records consistent and queryable. This Feature creates the structure for material data; it does not itself upload a PDF or insert approved business records.

[[feature:#152]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/152)

### Objective 1.2 — Accept and initiate processing for supported material documents

#### Feature 1.2.1 — Implement supported-document upload

This Feature provides the authorized application interface or API through which users submit CoCs and material test-report PDFs. It validates supported file types and configured size limits, rejects invalid submissions with actionable feedback, and confirms when a document has been accepted for processing. Acceptance means that the document may enter the workflow; it does not mean that its data has been extracted, reviewed, or approved.

[[feature:#153]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/153)

#### Feature 1.2.2 — Create document-processing handoff

This Feature connects a valid upload to the document-processing workflow. It creates an intake reference that identifies the processing request and a checksum that identifies the exact file contents. The checksum supports duplicate detection and later integrity checks, while the handoff sends the document to extraction or OCR processing and returns a result that later workflow stages can track.

[[feature:#154]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/154)

### Objective 1.3 — Extract and normalize candidate material data

#### Feature 1.3.1 — Extract data with Snowflake OCR

This Feature processes scanned PDFs that do not contain a usable embedded text layer. It runs Snowflake OCR three times for each scanned document and retains the output and confidence result from every run. The resulting extracted text and confidence evidence are supplied to normalization, validation, and human review; they are not automatically treated as approved material data.

[[feature:#155]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/155)

#### Feature 1.3.2 — Normalize candidate material records

This Feature converts raw extracted values into a consistent candidate-record format. It standardizes material names, vendor names, lot identifiers, dates, property labels, numeric formats, and supported units so records from different document layouts can be reviewed and compared consistently. When it converts or normalizes a value, it retains the original extracted value to preserve traceability to the source document.

[[feature:#156]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/156)

### Objective 1.4 — Handle unsupported documents and processing failures

#### Feature 1.4.1 — Detect unsupported documents

This Feature identifies documents that cannot safely continue through automated processing, including corrupt, encrypted, password-protected, unreadable, or unsupported-layout PDFs. Rather than allowing unreliable output, it stops processing and returns a meaningful failure reason. Users can then replace the document, request review, or wait for support for a new document layout.

[[feature:#157]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/157)

#### Feature 1.4.2 — Handle extraction and OCR failures

This Feature handles technical failures after a document enters processing, such as OCR errors, text-extraction failures, timeouts, invalid responses, or parser errors. It records and returns a clear failure state, separating retryable failures from failures requiring manual intervention or a replacement document. This prevents incomplete extraction output from appearing to be valid candidate data.

[[feature:#158]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/158)

#### Feature 1.4.3 — Flag low-confidence OCR documents

This Feature evaluates the confidence results produced by the three Snowflake OCR runs. If the document does not meet the agreed 90% confidence threshold after the third run, it is flagged for reviewer attention. The flag does not automatically reject the document, but it prevents the OCR result from being automatically trusted or published as approved material data.

[[feature:#159]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/159)

### Objective 1.5 — Validate and approve candidate material data

#### Feature 1.5.1 — Implement candidate-data validation

This Feature applies data-quality rules to normalized candidate records before a reviewer approves them. It detects missing fields, malformed values, incompatible units, implausible ranges, and low-confidence OCR results. Field-level errors and warnings allow the reviewer to see exactly which values require correction or verification instead of receiving only a document-level pass or fail result.

[[feature:#160]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/160)

#### Feature 1.5.2 — Implement candidate-record review

This Feature provides the review interface or service used by authorized reviewers to inspect candidate data. It presents extracted and normalized values, validation warnings, OCR confidence information, and available source-document context together. Reviewers can correct values and resolve warnings before making a final decision, creating the human verification step required before data is published as approved.

[[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161)

#### Feature 1.5.3 — Implement candidate approval decisions

This Feature records the authorized reviewer’s approval or rejection decision for a candidate record. Approval permits the record to move to Goal 2 for publication in the approved-material dataset, while rejected, pending, invalid, or unresolved low-confidence records remain outside that dataset. It is the business-rule boundary between workflow data and trusted material data.

[[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162)

[[task:#199]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/199)

### Goal 2 — Material and Source-Document Storage

### Objective 2.1 — Store original source documents and document metadata

#### Feature 2.1.1 — Store original documents in AWS S3

This Feature stores original accepted CoCs and material test-report PDFs in the approved AWS S3 bucket without modification. The stored PDF remains the evidence supporting any extracted or approved value later displayed by the application. Storage failures must be reported so the system does not claim that a source document exists when it was not successfully retained.

[[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163)

#### Feature 2.1.2 — Store source-document metadata

This Feature stores the structured information that identifies and locates each original PDF. Metadata includes the document ID, checksum, filename, uploader, upload timestamp, document type, and S3 object key. The S3 object key links the Snowflake metadata record to the actual PDF in S3, supporting traceability, document retrieval, and duplicate detection without placing PDF bytes in Snowflake.

[[feature:#164]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/164)

#### Feature 2.1.3 — Secure source-document retrieval

This Feature lets authorized users retrieve a source-document reference or open the original PDF when source verification is needed. It applies authentication and role-based authorization so source documents are not exposed through public S3 links. Depending on implementation, retrieval may use an application endpoint or a time-limited secure S3 access link.

[[feature:#165]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/165)

### Objective 2.2 — Store candidate records, workflow status, and review history

#### Feature 2.2.1 — Persist workflow status

This Feature retains the lifecycle state and history of each document in the shared Snowflake workflow data. It records statuses such as uploaded, processing, failed, pending review, approved, and rejected, along with attempts, retry counts, errors, timestamps, and responsible users or services. This information supports queue displays, troubleshooting, and auditability because users can see what happened to a document over time.

[[feature:#166]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/166)

#### Feature 2.2.2 — Persist candidate material records

This Feature stores normalized candidate material data before it becomes approved material data. It retains material identifiers, vendor and lot details, properties, units, source type, document links, OCR confidence, and validation results. Candidate records remain logically separated from the approved-material dataset so unfinished, rejected, or uncertain data is excluded from normal search, comparison, and analysis.

[[feature:#167]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/167)

### Objective 2.3 — Store approved material data in Snowflake

#### Feature 2.3.1 — Persist reviewer decisions

This Feature stores reviewer corrections, approvals, rejections, reviewer identity, and decision timestamps. It links every decision to the related candidate record so the system can explain how extracted data became approved or why it was rejected. The retained history provides an audit trail and allows authorized users to determine whether a value was changed during review.

[[feature:#212]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/212)

#### Feature 2.3.2 — Prepare approved records for Snowflake

This Feature maps approved candidate data into the structure required by the approved-material Snowflake tables. It transforms the approved material identity, vendor, lot, properties, units, and source-document reference into the appropriate rows and relationships. The original PDF remains in S3; this Feature maps only the S3 reference and relevant document metadata into Snowflake.

[[feature:#213]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/213)

#### Feature 2.3.3 — Insert approved records into Snowflake

This Feature writes approved material records and related property values into the approved Snowflake dataset. It uses the mapped output from Feature 2.3.2, inserts material identity, property values, units, and source-document references, then returns the resulting Snowflake record ID. That ID is retained with the related workflow and source-document records so the system can prove which approved record resulted from a specific reviewed candidate.

[[feature:#216]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/216)

#### Feature 2.3.4 — Enforce approved-data storage

This Feature is the final policy gate before a record enters the approved-material dataset. It prevents pending, invalid, rejected, incomplete, and unresolved low-confidence records from being published as approved data. When a record does not satisfy approval rules, the feature returns a clear reason rather than allowing unreliable workflow data into search and analysis.

[[feature:#218]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/218)

### Objective 2.4 — Maintain storage reliability and source-to-record traceability

#### Feature 2.4.1 — Record Snowflake ingestion events

This Feature records every attempt to publish an approved record to the Snowflake approved-material dataset. It retains attempt time, result status, errors when applicable, and the Snowflake record ID after success. Each event links back to the source document and candidate record, providing evidence that a reviewed record was or was not successfully published.

[[feature:#219]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/219)

#### Feature 2.4.2 — Prevent duplicate Snowflake storage

This Feature prevents repeated publication of the same approved document revision. It uses a key based on the document checksum and record revision to recognize repeated requests caused by retries, network uncertainty, or accidental duplicate user actions. Instead of inserting a duplicate, the system identifies or returns the existing approved record, protecting later search and analysis from duplicate values.

[[feature:#220]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/220)

#### Feature 2.4.3 — Provide source-to-record traceability

This Feature supports authorized tracing from an approved material record back to its evidence. Users can follow the relationships from an approved Snowflake record to the candidate record, reviewer decision, ingestion event, document metadata, and original S3 PDF. This makes it possible to verify a displayed property value against its source document and investigate questions about its review history.

[[feature:#221]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/221)

[[task:#215]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/215)

### Goal 3 — Material Search, Viewing, and Analysis

### Objective 3.1 — Authenticate and authorize application users

#### Feature 3.1.1 — Implement internal application authentication

This Feature requires users to authenticate before protected material-data functions are available. It manages login, sessions, expired sessions, and safe handling of invalid authentication states. Authentication establishes who a user is and is required before the application can safely display protected records, source-document references, or analysis functions.

[[feature:#222]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/222)

#### Feature 3.1.2 — Implement role-based authorization

This Feature determines what an authenticated user is permitted to view or change. A viewer may search approved records, while a reviewer or administrator may receive additional access to source documents, review history, or protected actions. The Feature enforces these role boundaries and provides understandable feedback when a user attempts an action outside their permissions.

[[feature:#223]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/223)

### Objective 3.2 — Search and filter approved material records

#### Feature 3.2.1 — Implement material-record search

This Feature queries the approved Snowflake material dataset using supported criteria such as material name or identifier, vendor, lot, and source type. It excludes candidate, pending, rejected, invalid, and failed workflow records so users see only trusted approved data. Search is the main way users locate historical material information without manually reading individual PDFs.

[[feature:#225]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/225)

#### Feature 3.2.2 — Implement material-record filters

This Feature narrows approved search results using supported criteria such as material property, vendor, document type, and date. Users can combine filters to identify a relevant subset of records instead of inspecting a large result set. Filter behavior must preserve the approved-record boundary and never cause candidate or rejected records to appear in results.

[[feature:#226]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/226)

#### Feature 3.2.3 — Handle search feedback

This Feature communicates the state and outcome of a search. It shows loading feedback while data is being retrieved, a no-results message when no approved records match, and safe error feedback when retrieval fails. The distinction between no results and a system failure helps users decide whether to change search criteria or retry later.

[[feature:#227]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/227)

### Objective 3.3 — View approved material-record details and source context

#### Feature 3.3.1 — Build material-detail view

This Feature displays the complete approved material record selected by a user. It shows material identity, vendor, lot, source type, approved property values, and units in one coherent view. Numeric values must preserve stored Snowflake precision, since unintended rounding or missing units could cause engineering misinterpretation.

[[feature:#228]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/228)

#### Feature 3.3.2 — Display source and review context

This Feature adds provenance information to the material-detail view. Authorized users can see the source-document reference and available review or ingestion history for the selected approved record. It helps users understand where the record came from and how it reached approved status while enforcing role restrictions on sensitive document or review information.

[[feature:#229]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/229)

### Objective 3.4 — Compare approved material records

#### Feature 3.4.1 — Implement comparison record selection

This Feature lets users choose multiple eligible approved records for comparison. It supports adding and removing records from a selection while preventing pending, invalid, rejected, and failed records from being included. The selected set becomes the trusted input for comparison tables and visual analysis.

[[feature:#230]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/230)

#### Feature 3.4.2 — Build side-by-side comparison view

This Feature displays corresponding property values from selected approved records in a common comparison table. It shows values and units side by side so users can compare materials, vendors, lots, or other differences. Missing values and incompatible units are clearly identified rather than being presented as directly comparable data.

[[feature:#231]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/231)

### Objective 3.5 — Visualize compatible material-property data

#### Feature 3.5.1 — Create trend visualizations

This Feature creates supported trend charts for compatible approved property values. Users select a material property, and the system displays how values vary across the selected records, such as across lots, vendors, or dates when applicable. Charts must clearly label the property and units and must not imply causal relationships or specification compliance without approved supporting rules.

[[feature:#232]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/232)

#### Feature 3.5.2 — Create range visualizations

This Feature creates range-oriented visualizations for compatible approved material-property values. It can show the minimum, maximum, spread, or distribution of selected values, helping users see variation that may be difficult to identify in a table. The visualization uses compatible units only and handles missing values explicitly.

[[feature:#233]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/233)

#### Feature 3.5.3 — Validate visualization inputs and feedback

This Feature verifies that selected values can safely be shown in a chart. It detects incompatible units, missing values, invalid data, insufficient records, and unsupported property combinations. When a chart should not be generated, the Feature explains why instead of displaying a misleading visualization, preserving the reliability of analysis results.

[[feature:#234]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/234)

[[task:#217]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/217)


### Specification and design documents
| Document | Kind | Covers | Issues |
|----------|------|--------|--------|
|[Use Case Diagram](../docs/design/use-case.md)|Design|Maps interactions between external users or systems and the application's core functions within the system| [[task:#36]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36) |
|[ER Diagram](../docs/design/er-diagram.md)|Design|This defines the relational data model for the material data the system extracts and verifies. It stores each uploaded CoC or test report as a source document, the material, lot and vendor it describes, and every mechanical property value with its unit and extraction confidence. Each material record links to exactly one source document, and the document keeps the AWS S3 object key and checksum of its PDF, so any value can be traced back to the original file. Snowflake is the confirmed platform for all of this structured data, including records that are still pending or flagged for review; only approved records count as verified material data, and the PDFs stay in S3, not in Snowflake. Every user action, including each correction and approval, is logged. Specification limits support the out-of-spec and comparison use cases in the use case diagram. The final Snowflake schema, optional fields and constraints, and the retention and S3 lifecycle rules are not decided yet; the full diagram with every column is in docs/design/er-diagram.md.|[[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38) · [[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172)|
|[System Architecture](../docs/design/system-architecture-diagram.md)|Design|Maps out relationships between core components within the system; exported image: [PNG](../docs/design/system-architecture-diagram.png)|[[task:#39]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|
|[Data Flow Diagram](../docs/design/data-flow.md)|Design|Maps how information moves, transforms, and is stored within the system. Diagram demonstrates how desired media is stored, and how data is scraped, reviewed, then stored.|[[task:#40]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/40)|
|[UI Wireframes](../docs/design/ui-wireframe/ui-wireframe.md)|Design|Primary screen layouts and navigation for upload, review, stored records and analysis; [PNG](../docs/design/ui-wireframe.png) and [editable SVG](../docs/design/ui-wireframe/ui-wireframe.svg)|[[task:#41]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)|
|[Sequence Diagram - Search and View](../docs/design/sequence-search-view.md)|Design|This diagram shows how users search for records, view search results, and select two records to enable comparison.|[[task:#89]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/89)|
|[Validate Extracted Information Sequence Diagram](../docs/design/sequence-validation/sequence-validation.md)|Design|Page 3 flow: loading a pending or flagged record with its source PDF, saving correction drafts with automatic checks, and human approval, including the open-flag, missing-PDF and failed-write paths. Each write is one transaction, so a failed save never approves a record.|[[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)|
|[Processing and Review Queue Sequence Diagram](../docs/design/sequence-review-queue/sequence-review-queue.md)|Design|Page 2 queue, processing status, review handoff, and retry flows; [PNG](../docs/design/sequence-review-queue/sequence-review-queue.png) and [editable PlantUML](../docs/design/sequence-review-queue/sequence-review-queue.puml)|[[task:#92]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92)|
|[Technology Stack and System Decisions](../docs/design/technology-stack-decision.md)|Design|Records which technology and system-behavior choices the team selected, left provisional or deferred, with the alternatives and reasons; every design document follows it|[[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)|
|[Specification — Goal 1: Snowflake Setup and Document Ingestion/Validation](../docs/specs/goal-1-snowflake-ingestion-validation.md)|Specification|Specification document for Goal 1: Automated Material Data Extraction and Verification|[[task:#46]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/46)|
|[Specification — Goal 2: Material and Source-Document Storage](../docs/specs/goal-2-storage-management.md)|Specification|Specification document for Goal 2: Centralized Material Data Storage and Management|[[task:#58]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/58)|
|[Specification — Goal 3: Material Search, Viewing, and Analysis](../docs/specs/goal-3-material-search-viewing-analysis.md)|Specification|Specification document for Goal 3: Material Data Access and Analysis|[[task:#59]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/59)|
|[Page 5 Analysis Sequence](../docs/design/sequence-analysis/analysis-sequence.md)|Design|Shows approved-record comparison, trend/range requests, and empty/error responses.|[[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94)|

### Shared prototype layout and navigation

The prototype pages use one application shell so that moving between workflows does not also change the visual language. The shared theme restores the original Analysis page's burgundy accent, Arial typography, outlined inactive tabs, solid active tab and light page background. Header spacing, the page width, focus outlines and mobile tab wrapping are defined once instead of being copied independently into every screen. Status and validation colors remain distinct where they convey success, warning or failure; the common burgundy branding does not replace those meanings. [[task:#195]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/195)

The implementation keeps those shared decisions in [theme.css](../prototype/ui-tabs/shared/theme.css) and the navigation destinations in [navigation.js](../prototype/ui-tabs/shared/navigation.js). Each current page loads both files and identifies its active destination. The same navigation exposes Upload, Review Queue, Validate, Materials and Analysis, with the active page identified for assistive technology as well as by color. Using ordinary links allows direct access to a screen and avoids the previous Materials tabs opening empty placeholder panels. The Upload shell is also served by the validation backend so its relative destination does not return a missing-page error under the documented FastAPI run mode. [[task:#195]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/195)

Workflow logic remains with its page: the queue keeps its status transitions, validation keeps its backend rules, and analysis keeps its local eligibility and visualization behavior. The Materials-to-Analysis handoff still carries selected IDs. Shared navigation connects the screens but does not join their independent synthetic datasets, add enterprise sign-in or change whether a record is approved. Future upload work can reuse these files instead of choosing another palette or duplicating the navigation. The new material-detail page must adopt the same hooks after its separate PR is integrated; that page is not yet on main. [[task:#195]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/195) · [[feature:#86]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/86) · [[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113)

Verification covers both the shell and the existing workflows. The Python suite checks that the backend serves every current screen and shared asset, while the existing controls test checks the extracted navigation and theme rather than expecting them inline. All 58 Python tests and 14 queue/analysis JavaScript tests passed for this change. Browser checks confirmed consistent header colors and tab fonts, one active tab per screen, all 25 navigation destinations, preservation of selected IDs and no horizontal page overflow at a 390-pixel mobile width. The [README](../prototype/README.md#shared-design-and-page-navigation-195) records the static and backend run modes and how a new page opts into the shared files. [[task:#195]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/195)

### Planned activities — the work items

Proposal preparation is tracked under [[epic:#4]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/4),
including abstract work [[task:#28]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/28).
Sponsor intake and architecture forms are tracked under
[[epic:#45]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/45); confidential form contents are
not included in this repository. Specification documents are coordinated through
Objective 0.2.
In the activity table, work that advances a proposal objective names that
objective in the Parent column; foundational or documentation-only work is
marked standalone, while issue-backed parent relationships retain typed links.


| Issue | Type | Activity | Parent | Owner | Sprint |
|---|---|---|---|---|---|
|[[task:#28]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/28)|Task|Complete the abstract|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)<br>[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 1|
|[[task:#37]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/37)|Task|Draft §2 Goals and Objectives|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 1|
|[[task:#52]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/52)|Task|Complete §3 Proposed Approaches|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 1|
|[[task:#53]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/53)|Task|Complete §4 Required Environment, Resources, and Planned Activities|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 1|
|[[task:#29]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/29)|Task|Synchronize `develop` with `main`|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 1|
|[[task:#54]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/54)|Task|Synchronize §2 Goals and Objectives with GitHub Issues|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 1|
|[[task:#34]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/34)|Task|Add Hyperlinks and Credits to `proposal.md`|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)<br>[@cpham2005](https://github.com/cpham2005)<br>[@Bhavesh1024](https://github.com/Bhavesh1024)<br>[@liamw5265](https://github.com/liamw5265)|Sprint 1|
|[[task:#51]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/51)|Task|Fix Typed Hyperlink References in `proposal.md`|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 1|
|[[task:#57]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/57)|Task|Update `README.md` with Project Information and Sprint Board|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 1|
|[[task:#55]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/55)|Task|Complete Sprint 1 Review|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 1|
|[[task:#36]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/36)|Task|Create Use-Case Diagram|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[[task:#38]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/38)|Task|Create ER Diagram|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 2|
|[[task:#39]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|Task|Create System Architecture Diagram|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 2|
|[[task:#40]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/40)|Task|Create Data-Flow Diagram|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 2|
|[[task:#41]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/41)|Task|Create UI Wireframe|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 2|
|[[task:#46]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/46)|Task|Complete Goal 1 Specification Document|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[[task:#58]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/58)|Task|Complete Goal 2 Specification Document|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[[task:#59]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/59)|Task|Complete Goal 3 Specification Document|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 2|
|[[task:#67]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/67)|Task|Port Typed Issue-Link Fixes to `main` and Reconcile §2|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 2|
|[[task:#63]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/63)|Task|Cherry pick develop revision to main branch|[[epic:#1]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/1)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 1|
|[[task:#47]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/47)|Task|Define Technology Stack and AWS Services|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 2|
|[[bug:#77]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/77)|Bug|Architecture.png needs to be fixed|[[task:#39]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/39)|[@Kameo101](https://github.com/Kameo101)|Sprint 2|
|[[task:#43]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/43)|Task|Complete Project Intake Form|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#44]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/44)|Task|Complete Solution Architecture Form|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)|Task|Reconcile technology stack across proposal, architecture and specifications|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#84]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/84)|Task|Complete Sprint 2 review report|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#85]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/85)|Task|Create sequence diagram for page 1 — Document upload|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[feature:#86]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/86)|Feature|Prototype page 1 — Document upload|[[story:#12]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/12)|[@cpham2005](https://github.com/cpham2005)|Sprint 3|
|[[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)|Task|Create sequence diagram for page 3 — Validate extracted information|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)|Feature|Prototype page 3 — Validate extracted information|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#89]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/89)|Task|Create sequence diagram for page 4 — Search and view material records|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[feature:#90]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/90)|Feature|Prototype page 4 — Search and view material records|[[story:#24]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/24)|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#91]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/91)|Task|Fix proposal consistency, links and project status|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#92]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/92)|Task|Create sequence diagram for page 2 — Processing and review queue|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[feature:#93]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/93)|Feature|Prototype page 2 — Processing and review queue|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94)|Task|Create sequence diagram for page 5 — Analysis results|[[story:#48]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/48)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)|Feature|Prototype page 5 — Analysis results|[[story:#27]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/27)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#103]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/103)|Task|Remove remaining proposal placeholders from Word deliverable|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
|[[task:#104]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/104)|Task|Implement digital PDF extraction with source traceability|Objective 1.2|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#105]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/105)|Task|Implement scanned PDF OCR extraction checks|Objective 1.3|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#106]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/106)|Task|Add document-layout fixtures and unsupported-layout handling|Objective 1.4|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#107]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/107)|Task|Finalize Snowflake material and property model|Objective 2.1|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#108]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/108)|Task|Implement persistent Snowflake material-record storage|Objective 2.2|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109)|Task|Persist AWS document references with Snowflake material records|Objective 2.3|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#110]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/110)|Task|Implement Snowflake-backed material-record operations|Objective 2.4|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#111]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/111)|Task|Implement authorized access to Snowflake-backed material records|Objective 3.1|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#112]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/112)|Task|Expose Snowflake material-record source categories|Objective 3.3|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113)|Task|Implement Snowflake-backed material details and source information|Objective 3.4|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#114]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/114)|Task|Add missing typed proposal references for [[story:#49]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/49), [[epic:#45]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/45), [[task:#28]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/28), and [[epic:#4]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/4)|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#115]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/115)|Task|Fix missing fields on child tasks and the issue label|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#116]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/116)|Task|Link missing work items in proposal §4|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#117]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/117)|Task|Update Goal 2 child tasks for Snowflake and the team call|Objective 2.2|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#118]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/118)|Task|Update the architecture diagram and explain Figure 3|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 3|
|[[task:#119]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/119)|Task|Make Goal 2 epic, stories and proposal §2 agree on Snowflake|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#120]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/120)|Task|Fix board and card fields flagged by the readiness page|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#121]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/121)|Task|Expand §1 Introduction with motivation, scope and a reading guide|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[task:#122]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/122)|Task|Update the UI wireframe and explain Figure 5|Standalone Documentation Task|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 3|
|[[bug:#123]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/123)|Bug / Task|Fix Goal 2 spec to match Snowflake and the team call|Objective 2.2|[@liamw5265](https://github.com/liamw5265)|Sprint 3|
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
|[[task:#137]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/137)|Task|Link the readiness fix tasks in proposal §4|Objective 0.2|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#138]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/138)|Task|Correct the stale §3 approach and the #52 link|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#139]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/139)|Task|Fix the #78 issue type in the proposal|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 3|
|[[task:#146]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/146)|Task|Complete proposal §5 — Project Outcomes|[[epic:#4]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/4)|[@](https://github.com/)|Sprint 4|
|[[task:#147]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/147)|Task|Complete proposal §6 — Project Timeline|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#148]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/148)|Task|Complete proposal §7 — AI Usage Disclosure|[[epic:#4]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/4)|[@](https://github.com/)|Sprint 4|
|[[task:#149]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/149)|Task|Complete proposal §8 — References|[[epic:#4]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/4)|[@](https://github.com/)|Sprint 4|
|[[task:#150]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/150)|Task|Sprint 3 Review|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#170]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/170)|Task|Audit and normalize typed issue links throughout the proposal|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#171]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/171)|Task|Document the page 4 search and view prototype in proposal §4|[[feature:#90]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/90)|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172)|Task|Explain the ER diagram in proposal Figure 2|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#173]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/173)|Task|Explain the System Architecture diagram in proposal Figure 3|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 4|
|[[task:#177]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/177)|Task|Correct the proposal date and Figure 3 issue type; normalize §4 issue references and map affected activity parents to proposal objectives|Standalone Documentation Task|[@Bhavesh1024](https://github.com/Bhavesh1024)|Sprint 4|
|[[task:#181]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/181)|Task|Link task 177 in proposal §4|Standalone Documentation Task|[@Kameo101](https://github.com/Kameo101)|Sprint 4|
|[[task:#191]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/191)|Task|Finish PR #180 sequence-parent reference cleanup|[[task:#170]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/170)|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 4|
|[[feature:#151]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/151)|Feature|Provision Snowflake development environment|[[story:#12]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/12)|[@](https://github.com/)|Sprint 4|
|[[feature:#152]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/152)|Feature|Create Snowflake material-data schema|[[story:#12]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/12)|[@](https://github.com/)|Sprint 4|
|[[feature:#153]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/153)|Feature|Implement supported-document upload|[[story:#13]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/13)|[@](https://github.com/)|Sprint 4|
|[[feature:#154]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/154)|Feature|Create document-processing handoff|[[story:#13]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/13)|[@](https://github.com/)|Sprint 4|
|[[feature:#155]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/155)|Feature|Extract data with Snowflake OCR|[[story:#14]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/14)|[@](https://github.com/)|Sprint 4|
|[[feature:#156]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/156)|Feature|Normalize candidate material records|[[story:#14]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/14)|[@](https://github.com/)|Sprint 4|
|[[feature:#157]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/157)|Feature|Detect unsupported documents|[[story:#15]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/15)|[@](https://github.com/)|Sprint 4|
|[[feature:#158]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/158)|Feature|Handle extraction and OCR failures|[[story:#15]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/15)|[@](https://github.com/)|Sprint 4|
|[[feature:#159]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/159)|Feature|Flag low-confidence OCR documents|[[story:#15]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/15)|[@](https://github.com/)|Sprint 4|
|[[feature:#160]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/160)|Feature|Implement candidate-data validation|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@](https://github.com/)|Sprint 4|
|[[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161)|Feature|Implement candidate-record review|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@](https://github.com/)|Sprint 4|
|[[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162)|Feature|Implement candidate approval decisions|[[story:#16]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/16)|[@](https://github.com/)|Sprint 4|
|[[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163)|Feature|Store original documents in AWS S3|[[story:#18]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/18)|[@](https://github.com/)|Sprint 4|
|[[feature:#164]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/164)|Feature|Store source-document metadata|[[story:#18]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/18)|[@](https://github.com/)|Sprint 4|
|[[feature:#165]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/165)|Feature|Secure source-document retrieval|[[story:#18]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/18)|[@](https://github.com/)|Sprint 4|
|[[feature:#166]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/166)|Feature|Persist workflow status|[[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)|[@](https://github.com/)|Sprint 4|
|[[feature:#167]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/167)|Feature|Persist candidate material records|[[story:#19]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/19)|[@](https://github.com/)|Sprint 4|
|[[task:#195]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/195)|Task|Unify the prototype pages' layout and navigation|Objective 3.1|[@GwenNguyen2604](https://github.com/GwenNguyen2604)|Sprint 4|
|[[task:#197]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/197)|Task|Explain the data-flow diagram (Figure 4) in the proposal|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#198]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/198)|Task|Write one environment paragraph per technology choice|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#199]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/199)|Task|Replace the Goal 1 planned-activities rows with paragraphs|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#200]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/200)|Task|Link tasks#195 and task#197-#199 in proposal §4|Standalone Documentation Task|[@cpham2005](https://github.com/cpham2005)|Sprint 4|
|[[task:#203]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/203)|Task|Task: Update `proposal/to-word.lua` to the November 18 version|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 4|
|[[task:#224]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/224)|Task|Task: Review proposal DOCX formatting after planned-activities updates|Standalone Documentation Task|[@liamw5265](https://github.com/liamw5265)|Sprint 4|

### Prototype page 5 — Analysis results

The [Page 5 analysis prototype](../prototype/ui-tabs/analysis.html) implements the analysis interaction using plain HTML and JavaScript and illustrates the result paths described in Figure 6.5. The screen contains a selected-record area, a material-property selector, comparison/trend/range controls, a values table and a chart area. The browser receives record IDs from the Materials page through the query string and resolves them against local synthetic fixtures; unknown IDs produce a warning rather than invented material values. This is a demonstrator of the interaction and analysis rules, not a deployed backend or an engineering approval tool. [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95) · [[task:#94]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/94)

Eligibility is checked before values enter the normal analysis result. The local analysis function excludes unapproved records, missing property values and values whose units do not match the selected property, then returns explanations for those omissions. It removes repeated selected identifiers so one record is not counted twice. Comparison and trend require at least two eligible records, while range can report one eligible value. The result table retains each record's identity, date, value and unit so users can inspect what was actually included. No unit conversion or specification-limit assessment is performed. [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)

The three views expose different interpretations of the same eligible values. Comparison displays corresponding properties side by side; trend sorts usable dated points and excludes records without a usable date; range reports the selected values' minimum and maximum. Values are returned without intentional rounding, although JavaScript numbers still have normal floating-point limitations and the production precision contract remains an integration requirement. Changing the property or view recomputes the result, and clearing the selection shows an explanatory empty state instead of leaving the previous chart visible. [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)

The demonstration also includes a service-failure toggle and retry action. A simulated failure replaces the result with feedback but retains the selection so the user can clear the failure and try again. This illustrates the interaction expected when the future service is unavailable; it does not test a real network outage. Snowflake retrieval, backend authorization, enterprise sign-in, source-PDF access, audit logging and export are mocked or unavailable. Page 3 approvals do not update this page's fixtures, and the Materials page's display fixtures are not yet a shared record model. These boundaries prevent a local successful interaction from being reported as completed end-to-end storage or authorization. [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)

From the repository root, run `python3 -m http.server 8000 --bind 127.0.0.1 --directory prototype` and open `http://127.0.0.1:8000/ui-tabs/analysis.html`. The [prototype README](../prototype/README.md#page-5-analysis-prototype-95) explains fixture examples and the failure demonstration. With Node.js 18 or newer, `node --test prototype/ui-tabs/analysis.test.js` runs six behavior checks covering approved values and precision, excluded records, empty and insufficient selections, range extrema, dated trends and duplicate/unsupported requests. Production service integration and final teammate acceptance remain separate from these local checks. [[feature:#95]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/95)

### Prototype page 3 — Validate extracted information

The page 3 prototype turns Figure 6.3 into working software. It is a small web application with a real backend: the [validation screen](../prototype/ui-tabs/validation.html) runs in the browser, and a FastAPI service in `prototype/validation/` holds the records, runs the automatic checks and enforces every review rule. A reviewer can open a pending or flagged record beside its source PDF, correct values, save the corrections as a draft, resolve the review flags and approve the record, and every correction, confirmation and approval is stored as an audit event with the reviewer and the time. The prototype is run from the `prototype` folder by installing `requirements.txt` and starting `uvicorn validation.app:create_app --factory`, after which the screen is available at `http://127.0.0.1:8000/`; the steps, a demonstration script and the list of mocked services are in `prototype/README.md`. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87)

The code is divided the same way as the participants in Figure 6.3, so a reader can move from the diagram to the code directly. The browser page and its script play the role of the web interface; `app.py` is the backend API and contains one function for each of the diagram's three requests (load a record, save a draft and approve), plus one that serves the PDF; `checks.py` contains the automatic checks; `store.py` stands in for Snowflake; and `documents.py` stands in for the AWS S3 copy of the PDF. A further module, `fixtures.py`, creates the demonstration data. FastAPI was used because it is the backend framework listed in the environment table earlier in this section, although it remains provisional, and the screen is written in plain HTML and JavaScript like the team's other prototype pages, so it does not settle the deferred choice between React and Vue. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[task:#78]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/78)

The data layer follows the ER diagram in Figure 2 rather than inventing its own structure. The Snowflake stand-in is an SQLite database whose tables and columns use the ER diagram's names, including `MATERIAL_RECORD.review_status`, `approved_by` and `approved_at`, `PROPERTY_VALUE.flag_reason` and `confidence`, `SOURCE_DOCUMENT.s3_object_key` and `checksum`, and `AUDIT_EVENT` with its action, field name, old value, new value and note. Only the tables and columns page 3 needs are created, and the processing job, processing step and specification tables are left out. Using the same names means that replacing SQLite with Snowflake later changes the connection, the SQL dialect and some column types (the prototype stores property values and timestamps as text and confidence as a floating-point number, where the ER diagram uses decimal and timestamp types) but not the meaning of any field. Building the screen on the data model also tested it: every value, flag and history event already had a column to go into, with two small gaps. The page title shows the document's file name, which the ER diagram does not store, so the prototype adds a `filename` column to `SOURCE_DOCUMENT`. A missing value is stored as an empty (null) value, which the ER diagram does not yet mark as nullable. The ER diagram should gain both changes. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[task:#172]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/172) · [[feature:#166]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/166) · [[feature:#167]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/167)

Loading a record follows the first part of Figure 6.3. The backend reads the record, its property values and their flags, and then fetches the PDF copy by its object key and compares the file's checksum with the one stored when the document was saved. Instead of placing the PDF inside the load response, as drawn, the response gives the screen an address for the PDF, and the backend checks the checksum again when the browser requests it; this is a prototype choice, because how the PDF is delivered is still an open question. If the file is missing, or its checksum does not match, the screen still shows the extracted values but explains that the source cannot be checked and disables the Approve button. For a pending or flagged record, the source PDF is shown in the preview panel and can also be opened in a new tab. A record that is already approved or rejected opens read-only, with editing and approval disabled and without its PDF, as in the diagram. As in the page 3 wireframe, the field table shows each value with its unit and its review flag; it also shows the extraction confidence, which the wireframe does not. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161) · [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163) · [[feature:#164]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/164)

Saving a draft follows the second part of the diagram. The backend first checks that the record is still pending or flagged, and then runs the automatic checks on every field the screen submits: the material identifier must be present, each property value must be a plain decimal number, its unit must be the property's standard unit, and the number must fall within a broad plausible range for that property. If any check fails, the backend saves nothing and returns the list of fields to fix, and the screen highlights them. If the checks pass, the new values, the updated flags and one correction audit event per changed value are written in a single transaction. A flag is resolved either when the reviewer saves a corrected value or when they tick "Checked against PDF" to confirm that the extracted value is right; a confirmation is also recorded in the history, with the old and new values the same. A value left blank is saved with a "Missing value" flag. As the diagram specifies, saving a draft never changes the record's review status, so it never approves the record; the response says which flags remain open. A correction note is stored with the corrections or confirmations it explains, so a draft that changes nothing records nothing, and the screen says so. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#160]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/160) · [[feature:#161]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/161)

Approval follows the third part of the diagram and is the only action that can change a record to approved. The backend checks, in the diagram's order, that the record is still undecided, that its source PDF can be checked, and that no flag is still open; if any check fails, it refuses with a specific reason, and the screen shows that reason, including the list of open flags. When every check passes, the backend sets the record to approved, records the approving user and time, and adds an approval audit event in one transaction. The status and the flags are checked again inside that transaction, so a record cannot be approved twice or approved while a flag is open, even if two requests arrive close together. The screen also refuses to approve while the reviewer has unsaved changes, because approval applies to the saved values. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162)

Failure handling was built so that it could be shown and tested rather than only described. A demonstration control injects a failure into the next save or approval, inside its transaction, after all of its writes have been made but before they are committed. The tests and the screen both show that the failed change is rolled back completely: the record keeps its earlier values and its pending or flagged status, no audit event or new material or lot entry is left behind, a failed approval does not make the record appear among approved records, and the same action succeeds when it is retried. This tests the criterion that failed saves must not approve records against the real transaction code; only the failure itself is simulated. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#166]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/166)

Pending and flagged data is kept separate from approved data. The backend exposes an approved-records endpoint, `GET /materials`, that returns only records whose review status is approved; it is the data that search and analysis should read. A test confirms that a flagged record is absent from it, that it is still absent after its flags are resolved, and that it appears only after approval. The search and analysis prototypes still use their own sample data, so connecting them to this endpoint is left for later integration work. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[feature:#90]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/90)

The prototype is covered by automated tests in `prototype/tests/test_validation.py`, and each test name starts with `test_acN_`, where N is the position of the feature's acceptance criterion that it checks. They cover loading a record with its PDF, a missing PDF and a replaced PDF; draft saves that correct, confirm or blank a value, or change the material or lot; the automatic checks rejecting text, signs, exponents, values out of range and wrong units; approval with open flags, with a missing source, of an already approved or rejected record and twice in a row; the re-checks inside each transaction that stop a stale page or second tab; the review history with reviewer and timestamp; the rollback cases; unknown records; and the approved-records endpoint. The tests run in the repository's continuous integration job for the prototype, so a later change that breaks a review rule fails the build. The screen itself was also checked by an automated script that drove it in a headless browser through the demonstration script, including a phone-sized window; that script is not part of the repository. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88)

Several parts are deliberately mocked or left out, and the README lists them. Sign-in through Edwards single sign-on is replaced by one fixed demonstration reviewer, so there are no roles or permissions yet, and the Manager's audit-history endpoint has no access control. Snowflake is replaced by SQLite and AWS S3 by a local folder, and the PDF is served through the backend because the choice between streaming it and handing out a short-lived S3 link is still open. The backend accepts changes only as JSON requests, which blocks plain cross-site form posts, but it has no other protection yet. Extraction is mocked: the demonstration records and their confidence values stand in for the three OCR passes, and the records and PDFs are synthetic, so no Edwards data is used. Rejecting a record, re-extracting or replacing a document, highlighting where a value appears in the PDF, converting units, two reviewers editing the same draft, and opening a record from the page 2 queue (a demonstration record picker replaces it) are not built; most of these are on the "not designed yet" list for Figure 6.3. [[feature:#88]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/88) · [[task:#87]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/87) · [[feature:#162]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/162)

The prototype also keeps every material record traceable to the document it came from. Each source document row stores the S3 object key of the saved PDF, its checksum and whether it is a certificate of conformance or a test report. When the extraction step stores its results, it always links the new record to an existing document. Rules inside the database keep that link from breaking: a record cannot be moved to a different document, replaced or deleted, a document's key, checksum and type cannot be edited, and a document that records still point to cannot be deleted. Replacing a PDF is therefore meant to add a new document rather than overwrite the old one, although replacement itself is not built yet. The backend returns a record's source on request, including whether the stored copy still matches its checksum, and includes the source with every approved record it returns for search and analysis; for a record still under review, page 3 shows the stored copy's key beneath the PDF preview. Tests check that the reference stays the same after rejected edits, corrections, a failed approval and the final approval, and that it is still present when the database file is reopened. As with the rest of the prototype, the database is SQLite standing in for Snowflake and the storage is a local folder standing in for S3. [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109) · [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163) · [[feature:#164]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/164)

Several choices in the traceability design were made over specific alternatives. In the prototype the link is protected inside the database rather than only by the backend's code, so that a script or a direct SQL correction that bypasses the backend still cannot break it; production would keep the same rule at the lowest layer Snowflake allows, as described below. A replaced PDF is planned as a new document row instead of an update to the old row, because overwriting the key or checksum would silently change the source of values that were already approved against the earlier file. Each S3 object key may belong to only one document, so two documents can never claim the same stored file. Finally, the checksum is checked again every time a record or its PDF is loaded, rather than trusted from the moment of upload, so a stored copy that has gone missing or been replaced is reported instead of being shown as if it were the original. [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109) · [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163) · [[feature:#164]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/164)

A short example shows how the link is used. In the design, when a certificate of conformance is processed, its PDF is saved to storage under a new key, and the database records that key, the file's checksum and the document type; in the prototype, the demonstration data performs this step. The extraction step then creates a pending or flagged record that points to that document. A reviewer may correct the material identifier, the lot and several property values, and finally approve the record; none of these steps changes which document the record points to. When the approved record is later returned for search, it carries the same key, checksum and document type, so the search page can request the record's source, which re-checks the stored copy against its checksum before the file is shown; the search prototype does not use this yet. If anyone tries to point the record at another document or edit the stored key, the database refuses the change. [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109) · [[feature:#164]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/164) · [[feature:#165]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/165)

Moving this design from the prototype to Snowflake will need more than a change of connection. On standard Snowflake tables, primary, unique and foreign keys can be declared but are not enforced; only NOT NULL and CHECK constraints are, while Snowflake's hybrid tables do enforce keys [6]. Snowflake also has no triggers that can reject a change. The uniqueness of keys and the rules that keep the link fixed would therefore have to be enforced elsewhere, unless hybrid tables are used for the key constraints: in the backend's write path, in the extraction service that creates records, and through database roles. Snowflake grants privileges per table rather than per column, so the roles used by the application and by import jobs would be given permission to insert and read source documents but not to update, delete or truncate them, and changes to material records would be allowed only through the backend's own role. The prototype's tests describe the required behavior and can be kept as checks against that production code. Several parts are not designed yet: how replacing a PDF is presented to the reviewer, whether the S3 bucket uses versioning or write-once retention to protect the stored files themselves, how long source documents are kept, and which users may open them; the last belongs to secure source-document retrieval. [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109) · [[feature:#163]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/163) · [[feature:#165]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/165)

### Prototype material detail view

Once a record is approved, the prototype can show it as material data in a [material detail view](../prototype/ui-tabs/material-detail.html). The view lists every approved record and, for the one selected, shows three groups of information: identification (the material ID, lot number and vendor), the mechanical properties with their values and units, and the source document. The source group gives the document's category (certificate of conformance or test report), its file name, the S3 object key and checksum stored for it, and whether the stored copy still matches that checksum; a link opens the PDF only when it does. Vendor and lot are optional, because an internal test report may have no vendor and a document may not state a lot, so the view shows "Not recorded" for them instead of failing. A property for which the extraction reported no value is left out rather than shown as zero. Page 3 links an approved record to its detail view, and a fifth demonstration record, an internal test report with no vendor and no lot, shows the missing-data case once it is approved. [[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113) · [[task:#109]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/109)

The detail view reads from its own backend endpoint, `GET /materials/{id}`, which selects a record only if its review status is approved; the same condition is applied when its property values are read. This was chosen over loading the record through page 3's endpoint and hiding fields in the browser, because that endpoint also returns confidence scores and flags, and a mistake in the screen would then show candidate values as material data. Pending, flagged, rejected and unknown records all receive the same "not found" answer, so the endpoint does not reveal that unapproved data exists for a record. The view is per record rather than per material, because two lots of one material can come from different documents with different values, and each value must stay tied to its own source. This view is the prototype's part of Objective 3.3, viewing approved material-record details and source context; comparing approved records, Objective 3.4, is left to the comparison work in Goal 3 and can build on it. [[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113)

The tests in `prototype/tests/test_material_detail.py` are named after the five items in the task's Definition of done. They check the identification and property values of an approved record, including values corrected during review; the source category, S3 key and checksum for both a certificate of conformance and a test report; the stored-copy check when the copy has been replaced; that pending, flagged, rejected and failed-approval records return no detail, and that a storage failure returns an error instead of a crash; and records with and without a vendor and lot side by side. Removing the approved-only condition from the record query makes seven of these tests fail, which shows that they catch the leak they were written for; the same condition on the property-value query is a second safeguard that these tests do not exercise separately. Several parts are not built yet: the page 4 search results do not link to the detail view, because that page still uses its own fixtures; there is no access control on the endpoint, because sign-in is mocked; and each value is shown in its property's standard unit, which the automatic checks require, because unit conversion is not designed. [[task:#113]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/113)

### Prototype page 2 — Processing and review queue

[[feature:#93]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/93) implements the [processing and review queue prototype](../prototype/ui-tabs/review-queue.html) from the page 2 wireframe. The screen presents each illustrative document's filename, material ID, vendor, processing or review status, feedback, and context-appropriate action. Users can search by filename, material ID, vendor, or document ID and filter Processing, Failed, Unsupported, Pending, Flagged, or Approved. Loading, empty-queue, no-match, and service-error states are included. Approved records are not retained in the queue; selecting Approved returns an explanatory no-match state and directs users to Materials.

Processing details show the current step and progress and let the user simulate a successful transition to Pending or a failed extraction. Pending and Flagged entries open an in-page page 3 validation handoff with the document reference; it does not approve or persist candidate data, because the page 3 workflow is a separate prototype. Failed entries support retry and PDF replacement, including file-type checks, duplicate-request protection, and simulated success and service-failure feedback. All records and service behavior are local fixtures; Snowflake, backend APIs, authentication, durable storage, and source-document upload are not connected. Run it from the repository root with `python3 -m http.server 8000 --directory prototype` and open `http://localhost:8000/ui-tabs/review-queue.html`. The behavior checks are in `prototype/ui-tabs/review-queue.test.js` and run with Node.js 18+ using `node --test prototype/ui-tabs/review-queue.test.js`.

[[task:#208]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/208)

[[task:#210]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/210)

[[task:#214]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/214)


## 5. Project Outcomes

The completed Materials Database system will allow authorized Edwards Lifesciences employees to retrieve and analyze material information through an internal web application. Users will upload existing PDF Certificates of Conformance and material test reports, and the system will extract relevant material identifiers, property values, and units for validation and human review. Original PDFs will be retained in AWS S3, while Snowflake will store structured material data, processing status, and review information. Approved records will support search, filtering, side-by-side comparison, and compatible property trend and range visualizations. Source document references will allow users to trace material values back to the supporting reports. Expected deliverables include the application source code, deployment-ready components and configuration guidance, database schema artifacts, technical and user documentation, test results, and the final project report, maintained in the team's GitHub repository.

The CPSC 490 deliverable demonstrates the five planned screens through separate prototype components. Page 1 currently provides the application header and Upload navigation shell; document selection, upload, and extraction are not implemented in that shell. Page 2 demonstrates a processing and review queue with synthetic statuses, search and filtering, simulated failures and retries, and a review handoff placeholder. Page 3 provides a FastAPI-backed validation workflow for inspecting synthetic extracted values beside generated source PDFs, saving corrections, resolving flags, and approving eligible records, including transaction rollback on simulated write failure. It uses SQLite and a local PDF folder as substitutes for Snowflake and AWS S3. Page 4 displays synthetic material records, search/filter controls, and selection for comparison; its search handler currently logs the entered criteria rather than filtering the records. Page 5 demonstrates comparison, trend and range views, and feedback for missing, incompatible, unapproved, or unavailable data. These components are not yet one integrated pipeline: Page 3 approvals do not update the separate Page 4 and Page 5 fixtures, and navigation and record-ID handoffs remain incomplete. Live Snowflake, AWS, enterprise authentication, and document extraction are not demonstrated by these components; production integration, representative sponsor-document testing, and sponsor acceptance remain work for CPSC 491.

To start the prototype at Page 1 (Upload), run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root, then open `http://localhost:8000/prototype/index.html`. This Upload shell is the starting page. The other static screens can be opened directly at `http://localhost:8000/prototype/ui-tabs/review-queue.html` for Page 2, `http://localhost:8000/prototype/ui-tabs/search-view.html` for Page 4, and `http://localhost:8000/prototype/ui-tabs/analysis.html` for Page 5. Page 3 requires its backend instead of this static server: stop the static server, follow the Python 3.12+ virtual-environment and dependency setup in the [prototype README](../prototype/README.md#page-3-validation-prototype-88), then run `python3 -m uvicorn validation.app:create_app --factory --host 127.0.0.1 --port 8000` from the `prototype` directory. Open `http://127.0.0.1:8000/` for validation. With its dependencies and pytest installed in that environment, run `python3 -m pytest -q` from `prototype` for the Python tests. The separate queue and analysis logic checks require Node.js 18+; from the repository root, run `node --test prototype/ui-tabs/review-queue.test.js prototype/ui-tabs/analysis.test.js`. Python alone cannot run those JavaScript tests.

[[task:#146]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/146)

## 6. Project Timeline

> Identifies tasks (project objectives) to be performed, milestones to be
> met, and the estimated number of hours for each task.

This timeline is the plan for building the system in CPSC 491 during the Spring 2027 semester. It does not repeat this semester's proposal sprints, which are recorded on the project board and in the sprint reviews. California State University, Fullerton's Spring 2027 classes run from January 23 to May 14, 2027, with spring recess from March 29 to April 4 and final examinations from May 15 to 21 [7]. The plan divides the semester into seven two-week sprints, S1 to S7, followed by a final week, and sets a milestone, M1 to M7, that is described after the table. Sprint 5 spans spring recess, so it has three calendar weeks but only two weeks of work. The estimates assume that each of the five team members works about 10 hours per week for the 15 weeks of classes, or about 150 hours each and 750 hours in total. The table plans 650 hours, 130 for each member, which leaves about 100 hours, roughly 13 percent, for delays, rework and sponsor requests. No member is planned for more than about 25 hours in any one sprint, and each feature's estimate includes its own unit and acceptance tests.

| Task (objective) | Milestone | Owner | Est. hours | Sprint phase |
|-------------------------|---------|----------------|--------|-------------|
| Confirm sponsor access, accounts and representative documents (Obj 1.1, 1.3) | M1 | Nguyen Nguyen | 10 | S1: Jan 25–Feb 5 |
| Set up Snowflake account, roles and schema from Figure 2 (Obj 1.1) | M1 | Liam Wilson | 20 | S1 |
| Set up the S3 bucket and the deployment pipeline (CI/CD) (Obj 2.1) | M1 | Christopher Pham | 20 | S1 |
| Evaluate extraction tools on representative documents (Obj 1.3) | M1 | Bhavesh Malhi | 20 | S1 |
| Backend service and Snowflake data-access layer (Obj 1.5, 2.3) | M1 | Fidelis Okorie | 20 | S1 |
| Front-end framework, starting from the prototype's shared layout (Obj 3.2–3.5) | M1 | Nguyen Nguyen | 15 | S1 |
| Document upload (Obj 1.2) | M2 | Christopher Pham | 10 | S2: Feb 8–Feb 19 |
| Processing handoff and unsupported-document checks (Obj 1.2, 1.4) | M2 | Nguyen Nguyen | 15 | S2–S3 |
| Candidate records, workflow status and review history (Obj 2.2) | M2 | Liam Wilson | 20 | S2 |
| Source-document metadata (Obj 2.1) | M2 | Fidelis Okorie | 10 | S2 |
| Digital PDF extraction and normalization (Obj 1.3) | M2 | Christopher Pham | 35 | S2–S3 |
| OCR for scanned PDFs with confidence scoring (Obj 1.3) | M2 | Bhavesh Malhi | 35 | S2–S3 |
| Storage reliability and backups (Obj 2.4) | M3 | Liam Wilson | 15 | S3: Feb 22–Mar 5 |
| Secure retrieval and display of stored PDFs (Obj 2.1) | M3 | Nguyen Nguyen | 10 | S3 |
| Validation and approval on Snowflake data (Obj 1.5) | M3 | Fidelis Okorie | 40 | S3–S4 |
| Multiple layouts, CoCs and test reports (Obj 1.4) | M3 | Christopher Pham | 20 | S4: Mar 8–Mar 19 |
| Processing queue, extraction failures and low-confidence flags (Obj 1.4) | M4 | Bhavesh Malhi | 40 | S4–S5 |
| Sign-in with Edwards SSO, user roles and access rules (Obj 3.1) | M4 | Liam Wilson | 25 | S4 |
| Approved records and source traceability (Obj 2.3, 2.4) | M4 | Fidelis Okorie | 15 | S5: Mar 22–Apr 9 |
| Extraction accuracy check on sponsor documents (Obj 1.3) | M4 | Christopher Pham | 10 | S5 |
| Material detail view with source context (Obj 3.3) | M4 | Fidelis Okorie | 10 | S5 |
| Search and filter approved records (Obj 3.2) | M5 | Liam Wilson | 30 | S5–S6 |
| Compare approved records (Obj 3.4) | M5 | Fidelis Okorie | 25 | S6: Apr 12–Apr 23 |
| Visualize compatible property data (Obj 3.5) | M5 | Nguyen Nguyen | 35 | S5–S6 |
| End-to-end integration and automated tests (all objectives) | M6 | Christopher Pham | 25 | S6–S7 |
| Security, performance and accessibility review (all objectives) | M6 | Bhavesh Malhi | 25 | S6–S7 |
| Sponsor acceptance testing and fixes (all objectives) | M6 | Nguyen Nguyen | 20 | S7: Apr 26–May 7 |
| Documentation and deployment handoff (all objectives) | M7 | Liam Wilson | 10 | Final: May 10–May 14 |
| Sprint planning, reviews and sponsor meetings (all objectives) | Every sprint | Nguyen Nguyen | 15 | S1–Final |
| Final demonstration, one share per member (all objectives) | M7 | All members | 50 | Final |
| **Total** | | | **650** | |

Each milestone is planned as a demonstration for the sponsor at the end of a sprint. M1, on February 5, is a working foundation: Snowflake and cloud storage are set up, the continuous integration and deployment (CI/CD) pipeline deploys the application, the pages share one layout, and the extraction tools are chosen. M2, on March 5, is the upload-to-extraction demonstration: digital and scanned documents are uploaded, stored and extracted into candidate records. M3, on March 19, adds review: a reviewer corrects and approves an extracted record. M4, on April 9, completes Goals 1 and 2: failed or unsupported documents appear in the processing queue, users sign in, and an approved record is stored in Snowflake, traced back to its original PDF and shown in its detail view. M5, on April 23, is planned to complete the application's features with search, comparison and visualization. M6, on May 7, is sponsor acceptance, after integration testing, the security and performance review and the fixes that follow. M7, by May 14, the last day of classes, is the final demonstration and the handoff of the code, documentation and deployment steps to Edwards Lifesciences; if the course schedules the final presentation during examination week, the demonstration moves there.

The order follows the dependencies between the goals. Nothing can be stored or tested against real conditions until the sponsor has granted access and Snowflake, cloud storage and the deployment pipeline exist, so these come first. The extraction tools are evaluated in the first sprint because the extraction work in the next two sprints depends on them. Candidate records are stored before validation is built, because the review screen reviews those records, and validation is finished before search and analysis, because only approved records may be searched, compared or visualized. Sign-in, user roles and access rules are built in the fourth sprint, before the detail, search and comparison pages that show sponsor data to users. Integration and automated end-to-end testing run through the last two sprints, in addition to the tests that each feature includes, and documentation and the final demonstration close the semester.

Each objective in §2 already has an owner on the project board who remains responsible for it, and most rows go to that owner or to the member who built the matching part of the prototype. Where the table differs, the change spreads the work evenly: one member owns four of the extraction objectives, so the processing handoff and the checks for unsupported documents go to the member who builds the shared front end, and the scanned-document work and the processing queue go to other members. Secure retrieval of the stored PDFs also goes to the front-end member, because the review and detail pages display those PDFs, and the detail view is built by the member who built it in the prototype. The team will confirm or change these assignments at the first CPSC 491 planning meeting.

The plan rests on several assumptions, each of which is also a risk. It assumes that the sponsor can meet every two weeks to review milestones and answer questions; if not, questions will be batched and sent by email, and decisions will be recorded on the issue they affect. It assumes that the team will receive representative CoCs and test reports, including scanned ones, that it may use under its confidentiality agreement with the sponsor. Until they arrive, the team will keep using synthetic documents, and accuracy measured on them will be reported as unconfirmed. It assumes access to Snowflake and AWS by the end of the first sprint. If access is delayed, the team will keep building against the prototype's local substitutes, an SQLite database in place of Snowflake and a local folder in place of S3, and switch once access is granted; that delay would move M1 and every milestone after it. Edwards single sign-on may not be available to students, in which case sign-in will be built against a test identity provider and connected to Edwards' system during handoff. Finally, the extraction tools have not been chosen. If representative documents have not arrived by February 5, the first choice will be made on synthetic documents and checked again on sponsor documents in the fifth sprint, and if no tool reaches acceptable accuracy on scanned documents, more extracted values will be flagged for manual review instead of delaying the rest of the plan.

[[task:#147]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/147)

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

The team used GitHub Copilot, Claude, and OpenAI Codex as assistants while
preparing proposal text, prototype work, and design materials. These tools
supported specific tasks; they did not choose the project's goals, approve
requirements, or replace decisions made by the team. The following summary is
based on contributor reports, AI-assistance commit trailers, and the recorded
design provenance. It describes assistance to the submitted artifacts rather
than every suggestion produced during drafting:

| Tool | Artifacts and assistance | Approximate assistance |
|---|---|---|
| GitHub Copilot | Proposal wording and consistency edits; small prototype code and test changes, including work on the page 2 review-queue prototype; GitHub issue and pull-request support, repository workflow and automation assistance, and recommendations for documentation. It was used for bounded assistance such as small code changes and suggestions, not as the source of project requirements or approvals. | About 5–10% of the final proposal text and 10–20% of prototype code and tests. GitHub workflow and automation assistance is not included in either artifact estimate. |
| Claude | Drafting and editing proposal passages; implementation and test-writing assistance for the page 3 validation prototype; and editing or consistency-check assistance for design diagrams, specifications, and supporting documentation. | About 10–20% of the final proposal text, 20–30% of prototype code and tests, and 10–20% of the affected design and specification text. |
| OpenAI Codex | First-pass UI wireframe layouts and sample content, along with editable source and image exports for the wireframe package. The generated material was a starting point for the team's later revisions, not a final design decision. | About half of the first-pass wireframe package; the team revised and visually checked the resulting artifacts. |

The percentages are estimates of the portions of the final artifact that
received material AI assistance, not counts of generated words or lines. They
are intentionally expressed as ranges because contributors revised generated
material, and more than one tool assisted some artifacts. The estimates for
the proposal refer to its final prose; those for the prototype refer to code
and tests; and the wireframe estimate refers to the first-pass wireframe
package rather than the finished interface. Repository workflow assistance is
listed separately because it helped with project coordination but is not a
portion of the proposal or prototype deliverable.

Human verification was applied differently to each kind of work. For proposal
prose, contributors reviewed and edited suggestions against the assignment
requirements, the surrounding proposal, and the team's recorded decisions.
For prototype code and tests, team members reviewed the changes, ran the
automated checks, and exercised the screens in a browser, including at a
phone-sized viewport. For the wireframes, the team revised the first-pass
layouts and checked the visual results rather than treating generated exports
as approved designs. For diagrams and specifications, contributors checked
the descriptions and relationships against project requirements and decisions
recorded by the team; AI-generated suggestions were not treated as authority
when a design choice was still open.

The disclosure has been assembled from repository provenance and the
contributor notes currently available. Since usage varied by contributor and
artifact, each team member should review the tool names, descriptions, and
estimates and identify any omission or correction before the proposal is
submitted. The ranges should be updated if that review changes the team's
account of how the artifacts were prepared.

The team remains responsible for the correctness, originality, and compliance
with course and repository policies of every submitted artifact, whether or
not an AI tool assisted with it.

[[task:#148]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/148)

## 8. References

[1] Google, "Document AI overview", Cloud Document AI Documentation.
    <https://docs.cloud.google.com/document-ai/docs/overview>. [Accessed: Nov. 28, 2026].<br><br>
[2] Microsoft, "General Document Model", Azure AI Document Intelligence Documentation.
    <https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/general-document?view=doc-intel-4.0.0>. [Accessed: Nov. 28, 2026].<br><br>
[3] Ansys, "Granta MI Pro", Ansys Materials.
    <https://ansys.synopsys.com/products/materials/granta-mi>. [Accessed: Nov. 28, 2026].<br><br>
[4] Google Cloud, "Form Parser", Document AI Documentation.
    <https://docs.cloud.google.com/document-ai/docs/processors-list#processor_form-parser>. [Accessed: Nov. 29, 2026].<br><br>
[5] NASA Glenn Research Center, "Shape Memory Materials Database." 
    <https://shapememory.grc.nasa.gov/>. [Accessed: Nov. 28, 2026].<br><br>
[6] Snowflake, "Overview of constraints," Snowflake Documentation.
    <https://docs.snowflake.com/en/sql-reference/constraints-overview>. [Accessed: Nov. 27, 2026].<br><br>
[7] California State University, Fullerton, "Academic Calendar 2026–2027," Office of the University Registrar.
  <https://apps.fullerton.edu/AcademicCalendar/AcademicYear.aspx?Year=2026>. [Accessed: Nov. 28, 2026].<br><br>

  [[task:#149]](https://github.com/CPSC490-Team-Proj/CPSC490-G07-MightyMorphin/issues/149)
