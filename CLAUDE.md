# PDF-LLM Workbench — Project Guide

This file is a project brief for assistants and contributors. The user works with **ordinary Claude chat**, not Claude Code. Do not assume shell access or direct access to the user's Windows filesystem.

## Project goal

A local-first Windows 11 desktop app that prepares mixed PDF collections for LLM-assisted reading and research, with page-level traceability and honest extraction-quality reporting.

## Environment

- Windows 11, 64-bit
- Python 3.11
- Visual Studio Code
- Project intended to live on the user's Desktop

## Ground rules

- Preserve original PDFs.
- Do not upload documents or call external APIs without explicit user consent.
- Keep source/page provenance attached to extracted text.
- Distinguish native PDF text from OCR output.
- Never claim OCR, retrieval, API integration, or other features work unless implemented and tested.
- Avoid fake progress, placeholder buttons, and decorative AI-themed UI.
- Make each planned release a complete, independently useful application.
- When working through regular Claude chat, ask the user to upload the project ZIP or relevant files. Return complete replacement files or a ZIP. The user must download the result and place it in the local project folder.
- Do not claim to have run commands on the user's PC. Provide commands for the user to run and ask for the full terminal output when troubleshooting.

## Build instructions

See:
- `prompts/MASTER_SPECIFICATION.md` for the product requirements and release plan.
- `prompts/CHATGPT_INDEPENDENT_BUILD_PROMPT.md` for an independent ChatGPT implementation prompt.
- `prompts/CLAUDE_INDEPENDENT_CHAT_PROMPT.md` for an independent prompt intended for regular Claude chat.
- `docs/ROADMAP.md` for the major release sequence.

## Current starter status

Treat the source code as the authority. The starter is intended to provide a basic digital-PDF conversion workflow and Markdown/TXT/JSON exports. It is not a claim that OCR, persistent library management, semantic retrieval, or direct provider integrations are complete.
