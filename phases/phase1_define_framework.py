from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
METHODOLOGY = ROOT / "docs" / "rag_methodology.md"
OUTPUT_DIR = ROOT / "deliverables" / "phase1_methodology"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    text = METHODOLOGY.read_text(encoding="utf-8")
    (OUTPUT_DIR / "one_page_rag_methodology.md").write_text(text, encoding="utf-8")
    print("Phase 1 complete: RAG methodology created.")
    print(f"Output: {OUTPUT_DIR / 'one_page_rag_methodology.md'}")
    print()
    print(text)


if __name__ == "__main__":
    main()
