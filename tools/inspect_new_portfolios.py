import json
from pathlib import Path

from pypdf import PdfReader


SOURCES = [
    Path(r"C:\Users\Administrator\Desktop\（已压缩）24.项文浩-作品集.pdf"),
    Path(r"C:\Users\Administrator\Desktop\（已压缩）美妆个护23-24作品集.pdf"),
]
OUTPUT_PATH = Path("content/new-portfolios.json")


def clean_text(value: str) -> str:
    return " ".join(value.replace("\x00", " ").split())


def inspect_pdf(path: Path) -> dict:
    reader = PdfReader(path)
    pages = []

    for index, page in enumerate(reader.pages):
        images = []
        for image in page.images:
            images.append(
                {
                    "name": image.name,
                    "width": image.image.width,
                    "height": image.image.height,
                    "mode": image.image.mode,
                }
            )

        pages.append(
            {
                "page": index + 1,
                "width": float(page.mediabox.width),
                "height": float(page.mediabox.height),
                "text": clean_text(page.extract_text() or "")[:5000],
                "images": images,
            }
        )

    return {
        "file": path.name,
        "path": str(path),
        "page_count": len(reader.pages),
        "metadata": {
            key.strip("/"): str(value)
            for key, value in (reader.metadata or {}).items()
            if value is not None
        },
        "pages": pages,
    }


def main() -> None:
    output = {"documents": []}
    for source in SOURCES:
        print(f"Inspecting {source.name}...")
        output["documents"].append(inspect_pdf(source))

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
