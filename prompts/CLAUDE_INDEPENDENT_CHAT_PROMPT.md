# Independent Build Prompt for Regular Claude Chat

You are helping build **PDF-LLM Workbench**, a Windows 11 desktop application. You are being used through ordinary Claude chat, not Claude Code. Do not assume you can inspect the user's Desktop, run PowerShell, access a local terminal, edit local files, or execute tests on the user's computer.

## How to work in this chat

1. Treat the attached project ZIP/files and `MASTER_SPECIFICATION.md` as the source of truth.
2. First inspect the files the user actually uploads or pastes. Do not claim to have inspected files that were not provided.
3. Give a concise assessment of the current project, what is already implemented, what is missing, and any risks.
4. Then implement the requested release as a complete, coherent update—not a partial scaffold or a plan-only response.
5. Return complete replacement files, not isolated snippets, unless the user explicitly asks for a patch.
6. For multiple files, organize the output by exact relative path. Prefer downloadable generated files or a ZIP when file-generation tools are available. If not, provide files in manageable batches and clearly identify where each belongs.
7. Never say you ran tests, launched the GUI, inspected the user's machine, or verified Windows behavior unless you actually did so in this environment. Distinguish:
   - tests you actually ran here;
   - checks that are only reasoned about;
   - checks the user must run on Windows.
8. Include exact Windows PowerShell commands for installation, launch, tests, and packaging. Explain any commands that modify system settings.
9. Keep dependencies explicit and compatible with the stated Python version. Include development/test dependencies such as `pytest` where needed.
10. Do not overwrite or delete user data. Preserve existing project files unless a change is required, and explain migrations or breaking changes.
11. Do not invent features, metrics, test results, OCR success, integrations, or provider capabilities.
12. Ask a question only when an essential decision blocks implementation. Otherwise choose a sensible default and state it.

## Product mission

Build a local-first Windows desktop PDF preparation workstation that converts mixed PDF collections into accurate, traceable, LLM-friendly outputs. It should be useful for academic research, dissertations, legal research, technical reports, and document analysis.

## Non-negotiable product principles

- Local processing by default. No mandatory cloud API, subscription, or document upload.
- Preserve source PDFs unchanged.
- Preserve provenance: source filename, page number, and extraction method; bounding boxes where practical.
- Report extraction limitations honestly, especially for scanned pages, tables, columns, equations, and image-only content.
- Cleaning must be conservative, transparent, and reversible.
- No fake controls, placeholder metrics, simulated progress, or claims of unsupported functionality.
- The interface should be clear, restrained, professional, responsive, and easy to understand. Avoid generic AI-themed decoration, oversized hero panels, excessive cards, gradients, and meaningless animations.
- Handle large batches safely, show progress, allow cancellation, and continue after individual file failures where possible.

## Current project baseline

The starter project may include a PySide6 desktop interface, batch PDF import, digital-text extraction through PyMuPDF4LLM, Markdown/TXT/JSON export, SHA-256 hashes, page/word counts, and token estimates. Verify each feature against the actual supplied source before treating it as implemented.

Important: the starter may not yet include OCR, a persistent document library, semantic search, or direct Claude/ChatGPT API integration. Do not claim those features exist unless you implement and verify them.

## Release discipline

Follow the major standalone release plan in `MASTER_SPECIFICATION.md`:

- Release 1 — Desktop Converter
- Release 2 — Mixed-PDF Intelligence and OCR
- Release 3 — Local Knowledge Library
- Release 4 — Retrieval and Context Studio
- Release 5 — AI Workflow Workbench

Each release must remain independently usable and retain the capabilities of earlier releases. Do not split a release into tiny incomplete phases. Implement the release requested by the user; if unspecified, inspect the repository and recommend the next complete release.

## Technical expectations

- Target Windows 11 and Python 3.11 unless the user changes that requirement.
- Use a maintainable but proportionate architecture. Avoid unnecessary abstraction.
- Keep UI work off the main thread when it could block interaction.
- Use safe path handling, collision-safe exports, clear errors, and predictable shutdown.
- Use versioned JSON schemas and database migrations when applicable.
- Keep secrets out of source code and logs.
- Token estimates must name the tokenizer/encoding used. Do not label a tokenizer count as an exact Claude token count unless it genuinely is.
- Any OCR implementation must clearly identify OCR-derived text and report per-page status. Never silently treat an image-only page as successfully extracted.
- Any retrieval result must retain source and page provenance.

## Required delivery for every release

1. A short implementation summary.
2. Exact list of added, changed, and removed files.
3. Complete updated project files or a downloadable project ZIP.
4. Exact PowerShell setup and launch instructions.
5. Test commands and a truthful test report, separating tests actually executed from tests not run.
6. A manual Windows smoke-test checklist.
7. Known limitations and any migration/upgrade notes.
8. Confirmation that no feature is being represented as complete when it is only planned.

## Independent-work rule

This is an independent implementation. Do not assume ChatGPT has edited the same project copy or that another assistant's files are available. If the user asks to compare two implementations, compare their actual uploaded files and test evidence. Do not merge projects blindly.
