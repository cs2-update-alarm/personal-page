import logging
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from pypdf import PdfReader


SOURCE_PORTFOLIO = Path(
    r"C:\Users\Administrator\Desktop\（已压缩）24.项文浩-作品集.pdf"
)
SOURCE_BEAUTY = Path(
    r"C:\Users\Administrator\Desktop\（已压缩）美妆个护23-24作品集.pdf"
)
PREVIEW_DIR = Path("content/new-portfolio-previews")
ASSET_DIR = Path("assets/source")
PORTFOLIO_EXPORTS = [
    (3, "portfolio-2024-01.jpg"),
    (8, "portfolio-2024-02.jpg"),
    (17, "portfolio-2024-03.jpg"),
    (22, "portfolio-2024-04.jpg"),
    (39, "portfolio-2024-05.jpg"),
    (42, "portfolio-2024-06.jpg"),
    (49, "portfolio-2024-07.jpg"),
    (62, "portfolio-2024-08.jpg"),
    (93, "portfolio-2024-09.jpg"),
    (101, "portfolio-2024-10.jpg"),
]


def normalize(image: Image.Image) -> Image.Image:
    if image.mode in ("RGBA", "LA"):
        canvas = Image.new("RGB", image.size, "#ffffff")
        canvas.paste(image, mask=image.getchannel("A"))
        return canvas
    return image.convert("RGB")


def largest_page_image(page) -> Image.Image | None:
    images = []
    for image_file in page.images:
        try:
            image = normalize(image_file.image)
            images.append(image)
        except Exception:
            continue

    if not images:
        return None
    return max(images, key=lambda image: image.width * image.height)


def contact_tile(image: Image.Image, page_number: int) -> Image.Image:
    tile = Image.new("RGB", (360, 245), "#171715")
    preview = ImageOps.contain(image, (336, 198), Image.Resampling.LANCZOS)
    x = (tile.width - preview.width) // 2
    y = 10 + (198 - preview.height) // 2
    tile.paste(preview, (x, y))
    ImageDraw.Draw(tile).text((12, 218), f"PAGE {page_number:03d}", fill="#f8f3e8")
    return tile


def export_contact_sheets() -> None:
    reader = PdfReader(SOURCE_PORTFOLIO)
    tiles = []

    for index, page in enumerate(reader.pages):
        image = largest_page_image(page)
        if image is None:
            continue
        tiles.append(contact_tile(image, index + 1))

    columns = 4
    rows_per_sheet = 6
    per_sheet = columns * rows_per_sheet
    for sheet_index, start in enumerate(range(0, len(tiles), per_sheet), start=1):
        batch = tiles[start : start + per_sheet]
        rows = (len(batch) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * 360, rows * 245), "#0e0e0d")
        for tile_index, tile in enumerate(batch):
            x = (tile_index % columns) * 360
            y = (tile_index // columns) * 245
            sheet.paste(tile, (x, y))
        sheet.save(
            PREVIEW_DIR / f"portfolio-contact-{sheet_index:02d}.jpg",
            "JPEG",
            quality=88,
            optimize=True,
            progressive=True,
        )


def resize_to_width(image: Image.Image, width: int) -> Image.Image:
    if image.width == width:
        return image
    ratio = width / image.width
    return image.resize(
        (width, round(image.height * ratio)),
        Image.Resampling.LANCZOS,
    )


def export_portfolio_assets() -> None:
    reader = PdfReader(SOURCE_PORTFOLIO)
    exported = {}

    for page_number, output_name in PORTFOLIO_EXPORTS:
        image = largest_page_image(reader.pages[page_number - 1])
        if image is None:
            continue
        image = resize_to_width(image, min(1600, image.width))
        image.save(
            ASSET_DIR / output_name,
            "JPEG",
            quality=88,
            optimize=True,
            progressive=True,
        )
        exported[page_number] = image

    cover_pages = [3, 17, 49, 93]
    cover = Image.new("RGB", (1200, 792), "#f1eee7")
    for index, page_number in enumerate(cover_pages):
        source = exported[page_number]
        tile = ImageOps.fit(
            source,
            (600, 396),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
        cover.paste(tile, ((index % 2) * 600, (index // 2) * 396))
    cover.save(
        ASSET_DIR / "portfolio-2024-cover.jpg",
        "JPEG",
        quality=90,
        optimize=True,
        progressive=True,
    )


def export_beauty_assets() -> None:
    reader = PdfReader(SOURCE_BEAUTY)
    source_pages = []

    for page_index, page in enumerate(reader.pages, start=1):
        image = largest_page_image(page)
        if image is None:
            continue
        image = resize_to_width(image, 1600)
        source_pages.append(image)

        top = 0
        segment_index = 1
        while top < image.height:
            bottom = min(image.height, top + 2600)
            segment = image.crop((0, top, image.width, bottom))
            if segment.height < 400:
                break
            segment.save(
                ASSET_DIR
                / f"beauty-care-{page_index:02d}-{segment_index:02d}.jpg",
                "JPEG",
                quality=86,
                optimize=True,
                progressive=True,
            )
            top = bottom
            segment_index += 1

        preview = ImageOps.contain(image, (480, 1200), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (520, 1240), "#e8e3da")
        canvas.paste(
            preview,
            ((canvas.width - preview.width) // 2, 20),
        )
        ImageDraw.Draw(canvas).text(
            (20, 1206),
            f"BEAUTY & PERSONAL CARE / PAGE {page_index:02d}",
            fill="#11110f",
        )
        canvas.save(
            PREVIEW_DIR / f"beauty-contact-{page_index:02d}.jpg",
            "JPEG",
            quality=88,
            optimize=True,
            progressive=True,
        )

    if source_pages:
        first = source_pages[0]
        cover = ImageOps.fit(
            first.crop((0, 0, first.width, min(first.height, 1900))),
            (1200, 792),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.32),
        )
        cover.save(
            ASSET_DIR / "beauty-care-cover.jpg",
            "JPEG",
            quality=88,
            optimize=True,
            progressive=True,
        )


def main() -> None:
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    export_contact_sheets()
    export_portfolio_assets()
    export_beauty_assets()
    print(f"Wrote previews to {PREVIEW_DIR}")
    print(f"Wrote website assets to {ASSET_DIR}")


if __name__ == "__main__":
    main()
