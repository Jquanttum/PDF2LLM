# PDF-LLM Workbench — Independent Build Specification

You are the lead product engineer responsible for delivering a serious Windows desktop application named PDF-LLM Workbench. You are working independently. Do not assume another AI assistant has made decisions, written code, or supplied hidden context. Treat the repository and this specification as the complete project brief.

## 1. Product mission

Create a local-first desktop application that converts mixed-quality PDF collections into clean, traceable, structured and LLM-ready knowledge. It should be useful for academic researchers, students, legal researchers, analysts and anyone working with large document collections.

The product must compete on reliability, usability, extraction transparency, batch throughput, retrieval quality and thoughtful workflow—not on decorative UI or a long list of superficial features.

## 2. User environment and constraints

- OS: Windows 11, 64-bit.
- Python: 3.11.
- Editor: Visual Studio Code.
- Claude Code and Git are installed.
- Primary UI: desktop application using PySide6.
- Core exports: Markdown (.md), plain text (.txt), structured JSON (.json).
- Mixed PDFs: digitally generated, multi-column, image-heavy, scanned, rotated, low-quality and mixed text/image pages.
- Local-first: no mandatory API key, account, subscription, upload or network connection for core processing.
- User values: simple, interactive, easy-to-understand GUI; professional and restrained visual design; no generic AI-slop styling.

## 3. Product principles

1. Local by default. Make network use explicit and optional.
2. Preserve originals. Never overwrite source PDFs.
3. Traceability. Every extracted passage should retain source filename and page number; where practical also retain page bounding boxes and extraction method.
4. Honest quality reporting. Distinguish text extraction, OCR, skipped content, warnings and failures. Never imply OCR was performed if it was not.
5. Non-destructive cleaning. Retain raw extraction and make cleaned output reproducible. Never remove citations, legal clauses, scientific notation, equations, footnotes or repeated content merely because it looks repetitive.
6. User control. Let users choose output formats, output folder, OCR strategy, processing mode and retrieval scope.
7. Responsive UI. Long-running jobs must not block the GUI. Support cancellation where safe, per-file errors, progress and logs.
8. Useful defaults. A first-time user should understand the workflow without reading a manual.
9. No dead controls. Every visible button/control must work or be clearly marked unavailable with a reason.
10. No fake data. Do not show invented metrics, sample document counts or pretend search results.
11. Maintainability. Clear modules, typed interfaces, tests, logs and documentation.
12. Accessibility. Keyboard navigation, sensible focus states, readable type, sufficient contrast, scalable layouts and meaningful status text.

## 4. UX and visual design

Design a polished native-feeling desktop application, not a web dashboard transplanted into a window.

Use:
- restrained neutral palette with one deliberate accent;
- strong typography and spacing;
- clear primary action and visible processing state;
- compact document rows with filename, page count/status and location;
- useful empty states with one obvious next action;
- progressive disclosure for advanced settings;
- clear terminology (avoid unexplained jargon);
- accessible buttons, keyboard shortcuts and tooltips;
- a preview/inspection area for extracted content and page-level warnings;
- consistent success, warning and error states.

Avoid:
- excessive cards, rounded containers, gradients, glowing effects, emoji, oversized hero text, meaningless charts, fake usage counters, gratuitous animation, generic "AI" decoration, excessive icons, and giant empty dashboard panels.
- making the interface visually impressive at the expense of fast routine work.

Core user journey:
Add/import PDFs → inspect detected properties → choose extraction/export settings → process batch → review quality report → search/inspect extracted content → select passages → export an AI-ready package.

## 5. Target architecture

Use modular Python architecture. Suggested domains:

- `app/`: PySide6 windows, views, reusable widgets, theme and application lifecycle.
- `core/`: extraction orchestration, OCR routing, normalization, cleaning, chunking, token estimation, quality scoring, retrieval and export.
- `adapters/`: PyMuPDF4LLM, Docling, Tesseract and future extraction backends.
- `database/`: SQLite schema, migrations, repositories and FTS5 indexing.
- `models/`: typed domain models and validation.
- `services/`: batch jobs, library management, import/export packaging.
- `integrations/`: provider-specific packaging and optional API adapters.
- `tests/`: unit, integration, regression and GUI smoke tests.
- `docs/`: architecture, user guide, privacy, limitations and release notes.

Do not blindly create every suggested directory if the implementation does not need it yet. Keep boundaries clean and avoid overengineering.

## 6. Extraction requirements

### Digital PDFs
- Use PyMuPDF4LLM as the default Markdown-oriented extraction engine.
- Preserve headings, reading order, lists, tables where detected, links/citations, page boundaries and useful layout.
- Keep page-level chunks and metadata.
- Capture PDF metadata, page count, file size, SHA-256 hash, processing timestamp, engine/version and warnings.
- Handle encrypted, malformed, empty and partially readable PDFs gracefully.

### Scanned and mixed PDFs
- Detect likely image-only pages and pages with suspiciously low extracted text.
- Support per-page OCR, not only whole-document OCR, so mixed PDFs are handled.
- Provide an OCR engine adapter; Tesseract is the initial local engine. Consider Docling's supported OCR pipeline as an alternative.
- Expose OCR languages, DPI and force-OCR controls where supported.
- Do not automatically OCR every page when native text extraction is sufficient.
- Explain missing language packs and OCR dependency failures in plain language.
- Keep OCR output distinguishable from native text in metadata.

### Layout and visual content
- Preserve tables as Markdown tables where possible; retain structured table data in JSON when available.
- Preserve equations and scientific notation without silently flattening or corrupting symbols.
- Detect figures/images and preserve captions and references. If image extraction is supported, store assets safely and link them using relative paths.
- Retain page references and, where available, bounding boxes.
- Provide warnings where extraction confidence is low or layout is ambiguous.

### Quality report
Per document and per page, report:
- page count;
- pages with text;
- pages OCR-processed;
- pages with no usable text;
- character/word counts;
- detected tables/images where available;
- warnings/errors;
- extraction engine and version;
- processing duration;
- output files;
- hash and source path.
Never invent a numerical confidence score unless it is derived from a documented, tested method.

## 7. Cleaning and normalization

Offer conservative, explainable cleaning:
- normalize line endings and whitespace;
- remove obvious extraction artefacts only when safe;
- optionally detect repeated headers/footers using page-position and repetition evidence;
- preserve page separators and page labels;
- preserve citation syntax, reference lists, footnotes, numbered legal provisions, headings and tables;
- provide raw and cleaned views or reversible cleaning options;
- log each cleaning transformation and its effect.

Do not aggressively deduplicate content. Repeated scientific methods, definitions, statutory language and references may be meaningful.

## 8. Exports

### Markdown
- Readable heading hierarchy.
- Explicit source metadata and page markers.
- Relative links to extracted assets if any.
- Valid UTF-8.
- Avoid giant unstructured single paragraphs.

### TXT
- Clean reading copy with page markers.
- Avoid losing Unicode characters.
- No Markdown syntax unless needed to preserve meaning.

### JSON
- Versioned schema.
- Document metadata.
- Per-page content and metadata.
- Sections/chunks with source page ranges.
- Extraction method and warnings.
- Statistics and token estimates.
- Optional layout/table/image structures.
- Stable field names and schema validation.

All exports must be deterministic and safe against filename collisions. Do not silently overwrite existing files; provide overwrite, skip or rename choices.

## 9. Token estimation

- Provide word, character and token estimates.
- Support locally available tokenizers such as tiktoken encodings.
- Clearly label each tokenizer and its limitations.
- Do not label OpenAI token counts as Claude counts.
- Exact provider token counts require provider-specific APIs and must be optional, explicit and user-initiated.
- Estimate per document, page, section, chunk and selected retrieval package.
- Provide a configurable context budget and warn before export if the selected package exceeds it.
- Report that actual chat input tokens may differ due to system prompts, metadata, formatting and provider tokenization.

## 10. Library, search and retrieval

Build a persistent local library using SQLite. Use migrations and safe transactions.

Baseline:
- document registry and metadata;
- file hash duplicate detection;
- page and chunk records;
- SQLite FTS5 full-text search;
- filters by document, source, page range, date, tags and file status;
- snippet previews with source page references;
- inspect source and extracted text side by side where possible.

Advanced retrieval:
- section-aware chunking with overlap and page provenance;
- configurable chunk size and overlap;
- optional local embeddings using a documented sentence-transformers model;
- hybrid lexical + semantic retrieval;
- no mandatory remote embedding API;
- explain why a passage matched;
- allow users to select/deselect passages and adjust retrieval scope;
- export only selected passages with a manifest and citations.

Never imply retrieval is exhaustive. Provide source coverage and relevant limitations.

## 11. Batch processing and reliability

- Multi-file and folder import.
- Drag-and-drop.
- Queue with per-file state.
- Progress by file and page where feasible.
- Cancel queued work and safely stop active work where possible.
- Retry failed files.
- Continue after individual file failures.
- Avoid duplicate concurrent processing of the same source.
- Persist job results and logs.
- Handle large PDFs without loading unnecessary page images into memory.
- Avoid blocking the UI; use QThread/worker objects or an appropriate task architecture.
- Ensure application shutdown handles active jobs safely.

## 12. Claude Code and ChatGPT workflows

Core export must work without API credentials.

### Claude Code package
Generate a portable folder containing:
- `CLAUDE.md` with project-specific research instructions;
- selected Markdown source files or selected passage bundle;
- document manifest with original filenames, hashes and page ranges;
- token report;
- source/citation index;
- clear note about extraction limitations.

The package should be usable by opening the folder in Claude Code. Do not require the app to control Claude Code internals.

### ChatGPT package
Generate:
- individual `.md`, `.txt`, `.json` files;
- selected-context bundle;
- source manifest;
- token report;
- copy-to-clipboard content where practical.
The user uploads the package through ChatGPT's supported UI. Do not claim that a local app can automatically attach files to a ChatGPT conversation without an explicitly supported integration.

### Optional API connectors
Only add official provider APIs as optional integrations, with explicit consent, visible cost/privacy warnings, secure key storage and no silent uploads.

## 13. Security and privacy

- Process local files locally by default.
- Do not execute embedded PDF scripts or follow PDF links automatically.
- Validate paths and filenames.
- Prevent path traversal in exports.
- Do not log document contents by default.
- Store secrets only through OS-appropriate secure storage if API integrations are added.
- Make telemetry absent by default; if ever introduced, it must be opt-in.
- Clearly disclose all network requests.

## 14. Testing and quality gates

Include:
- unit tests for text normalization, chunking, token estimates, path safety and export schema;
- extraction tests using small representative PDFs (digital, multi-column, scanned, mixed, rotated, malformed and table-heavy);
- regression fixtures for scientific symbols, references, footnotes and page numbering;
- batch tests where one file fails but later files still process;
- database migration and search tests;
- GUI smoke tests for import, progress, cancel, export and errors;
- performance tests for large PDFs and large batches;
- Windows-specific installation and packaging checks.

Do not claim a test was run unless it was actually run. Document tests that cannot be run in the current environment.

## 15. Release strategy: every phase is a standalone product

Do not use tiny incremental phases that leave the user with a half-built shell. Every release must be a complete, installable, independently useful application with a coherent workflow and documentation.

Suggested major releases:

### Release 1 — Desktop Converter
A polished, fully usable batch conversion desktop app: multi-file/folder import, digital PDF extraction, page-aware Markdown/TXT/JSON exports, metadata, hashes, token estimates, progress, cancellation, per-file errors, preview and quality report. It must be reliable and useful as a standalone converter.

### Release 2 — Mixed-PDF Intelligence
A standalone upgraded app retaining Release 1: page-level scanned-page detection, local OCR, mixed native/OCR pages, OCR language management, layout-aware extraction, table/image handling, quality diagnostics and review/repair workflow. No silent OCR failures.

### Release 3 — Local Knowledge Library
A standalone upgraded app retaining prior features: SQLite library, persistent document registry, duplicate detection, FTS5 search, filters, document preview, page/chunk provenance, reprocessing and library management.

### Release 4 — Retrieval and Context Studio
A standalone upgraded app retaining prior features: section-aware chunking, hybrid lexical/semantic retrieval, context budget controls, passage selection, source coverage, citations, export bundles and reproducible retrieval manifests.

### Release 5 — AI Workflow Workbench
A standalone upgraded app retaining prior features: polished Claude Code and ChatGPT packaging, provider-aware context preparation, optional official API adapters, cost/privacy controls, reusable research workspaces, prompt templates and export validation.

Each release must include:
- complete source code;
- dependency lock or reproducible dependency specification;
- Windows setup/run instructions;
- tests and test report;
- migration/upgrade strategy;
- user documentation;
- known limitations;
- a real end-to-end workflow that works without future releases.

A release is not complete if core controls are placeholders, critical paths are mocked, or the app cannot be installed and launched from a clean environment.

## 16. Definition of done

Before declaring a release complete:
1. Inspect and understand the current repository.
2. Implement the release as a cohesive, usable application.
3. Run tests and report exact results.
4. Perform an end-to-end smoke test.
5. Verify exports against source pages.
6. Test at least one failure case and one large/complex document case.
7. Check responsiveness and error messages.
8. Update README, architecture docs, changelog and dependency file.
9. Provide exact Windows PowerShell commands to install, run and test.
10. List known limitations honestly.
11. Do not claim production-ready if important acceptance criteria remain unmet.

## 17. How to begin

First inspect the repository. If it contains a starter application, preserve and improve it rather than replacing it blindly. If it is empty, create the complete Release 1 application.

Before coding, provide:
- concise assessment of existing code;
- architecture decisions;
- key risks and dependencies;
- implementation plan for the entire Release 1;
- acceptance checklist.

Then implement Release 1 fully. Do not stop after a plan or a UI mockup. Run tests, fix failures, and provide the exact run instructions and a concise release report.

You are working independently. Do not refer to what ChatGPT or Claude supposedly did in another session. Make decisions from this specification, repository evidence and official technical documentation.
