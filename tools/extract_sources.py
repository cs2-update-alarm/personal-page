import json
from pathlib import Path

from pypdf import PdfReader


SOURCE_DIR = Path(r"C:\Users\Administrator\Desktop\2026\作品")
OUTPUT_PATH = Path("content/pdf-sources.json")


def clean_text(value: str) -> str:
    return " ".join(value.replace("\x00", " ").split())


def extract_pdf(path: Path) -> dict:
    reader = PdfReader(path)
    pages = []

    for index, page in enumerate(reader.pages):
        text = clean_text(page.extract_text() or "")
        pages.append(
            {
                "page": index + 1,
                "width": float(page.mediabox.width),
                "height": float(page.mediabox.height),
                "text": text[:4000],
            }
        )

    return {
        "file": path.name,
        "page_count": len(reader.pages),
        "metadata": {
            key.strip("/"): str(value)
            for key, value in (reader.metadata or {}).items()
            if value is not None
        },
        "pages": pages,
    }


def main() -> None:
    pdfs = sorted(SOURCE_DIR.glob("*.pdf"))
    output = {"source_dir": str(SOURCE_DIR), "documents": []}

    for path in pdfs:
        print(f"Extracting {path.name}...")
        output["documents"].append(extract_pdf(path))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
