#!/usr/bin/env python3
"""Create anonymized copies of project docs for the clean knowledge pack.

Reads docs/, reports/, exploit/, README.md and writes copies under
knowledge/clean/ with handles replaced by role labels from an external
mapping file that is not stored in the repo.
"""
from pathlib import Path
import json
import os
import shutil

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "knowledge" / "clean"
REPL = json.loads(Path(os.environ.get("SANITIZE_MAP", "knowledge/sanitize-map.json")).read_text(encoding="utf-8"))

def clean(text: str) -> str:
    for old, new in REPL:
        text = text.replace(old, new)
    return text

def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    files = []
    for pattern in ("README.md", "docs/*.md", "docs/*.txt", "reports/*.md",
                    "exploit/*.md", "scripts/README.md"):
        files.extend(sorted(ROOT.glob(pattern)))
    for src in files:
        rel = src.relative_to(ROOT)
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(clean(src.read_text(errors="replace")), encoding="utf-8")
        print("wrote", rel)

if __name__ == "__main__":
    main()
