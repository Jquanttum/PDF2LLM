from __future__ import annotations

import json
import re
from pathlib import Path


def safe_stem(filename: str) -> str:
    stem = Path(filename).stem
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", stem)
    stem = re.sub(r"\s+", " ", stem).strip(" .")
    return stem or "document"


def write_exports(result: dict, output_dir: Path, formats: list[str]) -> list[Path]:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = safe_stem(result["metadata"]["filename"])
    written = []

    if "md" in formats:
        path = output_dir / f"{stem}.md"
        header = (
            f"<!-- Source: {result['metadata']['filename']} | "
            f"Pages: {result['metadata']['page_count']} | "
            f"SHA-256: {result['metadata']['sha256']} -->\n\n"
        )
        path.write_text(header + result["content"]["markdown"] + "\n", encoding="utf-8")
        written.append(path)

    if "txt" in formats:
        path = output_dir / f"{stem}.txt"
        path.write_text(result["content"]["text"] + "\n", encoding="utf-8")
        written.append(path)

    if "json" in formats:
        path = output_dir / f"{stem}.json"
        path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        written.append(path)

    return written
