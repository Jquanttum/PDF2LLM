from __future__ import annotations

import json
import re
import traceback
from datetime import datetime, timezone
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from core.extractor import extract_pdf
from core.exporter import write_exports


class BatchWorker(QThread):
    progress = Signal(int)
    status = Signal(str)
    log = Signal(str)
    finished_batch = Signal(int, int)

    def __init__(self, files: list[Path], output_dir: Path, formats: list[str]):
        super().__init__()
        self.files = files
        self.output_dir = output_dir
        self.formats = formats

    def run(self):
        successes = 0
        failures = 0
        total = len(self.files)

        for index, pdf_path in enumerate(self.files, start=1):
            self.status.emit(f"Processing {index} of {total}: {pdf_path.name}")
            try:
                result = extract_pdf(pdf_path)
                paths = write_exports(result, self.output_dir, self.formats)
                successes += 1
                self.log.emit(
                    f"✓ {pdf_path.name} — {result['metadata']['page_count']} pages; "
                    f"{result['statistics']['word_count']:,} words; "
                    f"{result['statistics']['estimated_tokens']['cl100k_base']:,} estimated tokens."
                )
                for path in paths:
                    self.log.emit(f"   Saved: {path.name}")
            except Exception as exc:
                failures += 1
                self.log.emit(f"✗ {pdf_path.name}: {exc}")
                self.log.emit(traceback.format_exc())
            self.progress.emit(round(index / total * 100))

        self.finished_batch.emit(successes, failures)
