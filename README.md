# PDF-LLM Workbench

A local-first Windows desktop starter for preparing PDF documents for LLM-assisted reading and research.

## Current starter scope

The starter is intended to provide:
- a PySide6 desktop interface;
- multi-PDF selection and batch processing;
- digital-text extraction using PyMuPDF4LLM;
- Markdown, TXT, and JSON exports;
- basic document metadata, SHA-256 hashes, and word/page counts;
- tokenizer-based token estimates where the required tokenizer is available.

**Important:** This starter is not yet the complete product described in `prompts/MASTER_SPECIFICATION.md`. In particular, do not assume scanned-PDF OCR, persistent library management, semantic retrieval, or direct Claude/ChatGPT API integrations are implemented. Check the actual app and its test results.

## Requirements

- Windows 11, 64-bit
- Python 3.11
- Internet access for the initial Python package installation

## Install and run (PowerShell)

Open PowerShell and run:

```powershell
cd "$HOME\Desktop\PDF-LLM-Workbench"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

If PowerShell blocks virtual-environment activation, you can avoid changing the execution policy by invoking the environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

If you choose to change the current user's PowerShell execution policy, the command is:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Only run that if you understand and want the setting change.

## Working with regular Claude chat

You are using ordinary Claude chat, not Claude Code. Claude chat should not be assumed to have direct access to your Desktop, local project folder, PowerShell, or VS Code.

A practical independent workflow:

1. Upload the project ZIP (or the specific files Claude asks for) into a Claude chat.
2. Upload `prompts/MASTER_SPECIFICATION.md` and `prompts/CLAUDE_INDEPENDENT_CHAT_PROMPT.md` with it.
3. Ask Claude to inspect the supplied project and implement the next complete release.
4. Have Claude return a ZIP or complete replacement files with their exact relative paths.
5. Download the result and extract it into a separate test folder first. Do not overwrite your working copy until you have checked the changes.
6. Run the provided PowerShell commands on Windows. Share the full error output with Claude if something fails.

For an independent comparison, give ChatGPT and Claude separate copies of the same starting project. Do not let either assistant assume it can see the other assistant's work.

## Project documents

- `prompts/MASTER_SPECIFICATION.md` — full product requirements and major release plan.
- `prompts/CHATGPT_INDEPENDENT_BUILD_PROMPT.md` — independent ChatGPT build prompt.
- `prompts/CLAUDE_INDEPENDENT_CHAT_PROMPT.md` — independent prompt for ordinary Claude chat.
- `CLAUDE.md` — project guide and working rules.
- `docs/ROADMAP.md` — release sequence.

## Testing

The repository includes a small test suite. Install the test runner if it is not already included:

```powershell
python -m pip install pytest
python -m pytest -q
```

A passing unit test suite does not replace a manual Windows GUI smoke test. Verify that the application launches, imports a representative PDF, exports each selected format, handles an unreadable PDF, and remains responsive during batch processing.

## Output location

The starter app's default export location is intended to be:

`Documents\PDF-LLM-Workbench-Exports`

Check the application's settings and actual output path after launch.
