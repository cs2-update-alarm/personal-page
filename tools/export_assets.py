from pathlib import Path

from PIL import Image, ImageDraw, ImageOps
from pypdf import PdfReader


SOURCE_DIR = Path(r"C:\Users\Administrator\Desktop\2026\作品")
OUTPUT_DIR = Path("assets/source")

EXPORTS = [
    ("1.pdf", 1, 0, "portfolio-overview.jpg", 1800),
    ("2.pdf", 5, 0, "zhangliang-visual.jpg", 1760),
    ("2.pdf", 13, 0, "upwoo-visual.jpg", 1760),
    ("3.pdf", 1, 0, "annual-01.jpg", 1600),
    ("3.pdf", 2, 0, "annual-02.jpg", 1600),
    ("3.pdf", 3, 0, "annual-03.jpg", 1600),
    ("3.pdf", 4, 0, "annual-04.jpg", 1600),
    ("3.pdf", 5, 0, "annual-05.jpg", 1600),
    ("3.pdf", 6, 0, "annual-06.jpg", 1600),
    ("3.pdf", 7, 0, "annual-07.jpg", 1600),
    ("3.pdf", 8, 0, "annual-08.jpg", 1600),
    ("3.pdf", 9, 0, "annual-09.jpg", 1600),
    ("3.pdf", 10, 0, "annual-10.jpg", 1600),
    ("Biowell品牌介绍手卡.pdf", 1, 0, "biowell-cover.jpg", 1800),
    ("Biowell品牌介绍手卡.pdf", 24, 1, "biowell-ending.jpg", 1800),
    ("nidar品牌手册.pdf", 1, 0, "nidar-cover.jpg", 1800),
    ("nidar品牌手册.pdf", 16, 0, "nidar-ending.jpg", 1800),
    ("品牌经理-项文浩_五年.pdf", 1, 0, "resume-01.jpg", 1400),
    ("品牌经理-项文浩_五年.pdf", 2, 0, "resume-02.jpg", 1400),
]


def normalize(image: Image.Image, max_width: int) -> Image.Image:
    image = image.convert("RGB")
    if image.width > max_width:
        ratio = max_width / image.width
        image = image.resize(
            (max_width, round(image.height * ratio)),
            Image.Resampling.LANCZOS,
        )
    return image


def export_image(
    pdf_name: str,
    page_number: int,
    image_index: int,
    output_name: str,
    max_width: int,
) -> None:
    reader = PdfReader(SOURCE_DIR / pdf_name)
    images = list(reader.pages[page_number - 1].images)
    image = normalize(images[image_index].image, max_width)
    output_path = OUTPUT_DIR / output_name
    image.save(output_path, "JPEG", quality=86, optimize=True, progressive=True)
    print(f"{output_path}: {image.width}x{image.height}")


def create_thumbnail(source_name: str, output_name: str, position: str) -> None:
    source = Image.open(OUTPUT_DIR / source_name).convert("RGB")
    width = min(source.width, 1440)
    target_height = round(width * 0.66)

    if position == "top":
        top = 0
    elif position == "middle":
        top = max(0, (source.height - target_height) // 2)
    else:
        top = max(0, source.height - target_height)

    crop = source.crop((0, top, width, min(source.height, top + target_height)))
    thumb = ImageOps.fit(
        crop,
        (1200, 792),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5),
    )
    thumb.save(
        OUTPUT_DIR / output_name,
        "JPEG",
        quality=86,
        optimize=True,
        progressive=True,
    )


def create_annual_contact_sheet() -> None:
    tiles = []
    for index in range(1, 11):
        source = Image.open(OUTPUT_DIR / f"annual-{index:02d}.jpg").convert("RGB")
        crop_height = min(source.height, round(source.width * 0.72))
        crop = source.crop((0, 0, source.width, crop_height))
        tile = ImageOps.fit(
            crop,
            (600, 420),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.25),
        )
        canvas = Image.new("RGB", (600, 468), "#f3f1ed")
        canvas.paste(tile, (0, 48))
        ImageDraw.Draw(canvas).text((20, 14), f"WORK {index:02d}", fill="#111111")
        tile.save(
            OUTPUT_DIR / f"thumb-work-{index:02d}.jpg",
            "JPEG",
            quality=86,
            optimize=True,
            progressive=True,
        )
        tiles.append(canvas)

    sheet = Image.new("RGB", (1800, 1872), "#dedbd4")
    for index, tile in enumerate(tiles):
        x = (index % 3) * 600
        y = (index // 3) * 468
        sheet.paste(tile, (x, y))

    sheet.save(
        OUTPUT_DIR / "annual-contact-sheet.jpg",
        "JPEG",
        quality=88,
        optimize=True,
        progressive=True,
    )


def create_portrait() -> None:
    source = Image.open(OUTPUT_DIR / "resume-01.jpg").convert("RGB")
    portrait = source.crop((54, 54, 500, 448))
    portrait = ImageOps.fit(
        portrait,
        (760, 920),
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.45),
    )
    portrait.save(
        OUTPUT_DIR / "portrait.jpg",
        "JPEG",
        quality=90,
        optimize=True,
        progressive=True,
    )


def split_long_image(source_name: str, output_prefix: str, segment_height: int) -> None:
    source = Image.open(OUTPUT_DIR / source_name).convert("RGB")
    index = 1
    top = 0

    while top < source.height:
        bottom = min(source.height, top + segment_height)
        segment = source.crop((0, top, source.width, bottom))
        segment.save(
            OUTPUT_DIR / f"{output_prefix}-{index:02d}.jpg",
            "JPEG",
            quality=86,
            optimize=True,
            progressive=True,
        )
        top = bottom
        index += 1


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for item in EXPORTS:
        export_image(*item)

    create_thumbnail("annual-01.jpg", "thumb-annual.jpg", "middle")
    create_thumbnail("portfolio-overview.jpg", "thumb-portfolio.jpg", "middle")
    create_thumbnail("resume-01.jpg", "thumb-resume.jpg", "top")
    create_annual_contact_sheet()
    create_portrait()
    split_long_image("portfolio-overview.jpg", "portfolio-overview", 7600)


if __name__ == "__main__":
    main()
