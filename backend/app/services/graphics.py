from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageOps

from app.core.booth_config import load_booth_config

# Footer graphic composited at the bottom of every photo.
# Rendered full-width as-is so it always spans the whole photo.
FOOTER_GRAPHIC = Path(__file__).resolve().parent.parent / "assets" / "graphics" / "footer.png"
STICKERPACK_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "stickerpack" / "a5-template.png"
# Full white interior of the only intentionally empty sticker on the
# 3496x4961 master.  The bounds stop on the antialiased inner edge of the
# blue frame, so the generated artwork reaches the frame without covering it.
# No pixels outside this rectangle are ever modified.
STICKERPACK_PORTRAIT_BOX = (1925, 1818, 2887, 2778)


def _parse_aspect(value: str) -> float:
    """Parse 'W:H' (e.g. '2:3') into width/height ratio, defaulting to 2:3."""
    try:
        w, h = value.split(":")
        return float(w) / float(h)
    except (ValueError, AttributeError, ZeroDivisionError):
        return 2.0 / 3.0


def normalize_to_paper(image_path: Path) -> None:
    """Center-crop the image to the configured paper aspect AND resize to the
    exact print pixel size so the on-screen, saved and printed photo are
    pixel-identical (no surprise cropping / zoom at print).

    The image is cropped to ``image.aspect_ratio`` and then resized to
    ``print.width_px × print.height_px`` using LANCZOS.  DPI metadata is
    embedded so CUPS maps pixels 1:1 to paper dots at ``print.dpi``.
    """
    if not image_path.is_file():
        return
    cfg = load_booth_config()
    ratio = _parse_aspect(cfg.image.aspect_ratio)
    target_w, target_h, dpi = cfg.print.width_px, cfg.print.height_px, cfg.print.dpi
    with Image.open(image_path) as im:
        im = im.convert("RGB")
        w, h = im.size
        if w / h - ratio > 1e-3:  # too wide -> crop width
            new_w = round(h * ratio)
            left = (w - new_w) // 2
            im = im.crop((left, 0, left + new_w, h))
        elif ratio - w / h > 1e-3:  # too tall -> crop height
            new_h = round(w / ratio)
            top = (h - new_h) // 2
            im = im.crop((0, top, w, top + new_h))
        # Resize to the exact paper pixel size for 1:1 pixel-to-paper mapping.
        # This guarantees the saved PNG, the on-screen preview and the raster
        # sent to CUPS are the same size – the printer receives 1200×1800 at
        # 300 dpi and prints it at natural size without any zoom/crop.
        if im.size != (target_w, target_h):
            im = im.resize((target_w, target_h), Image.LANCZOS)
        im.save(image_path, "PNG", dpi=(dpi, dpi))


def normalize_to_format(image_path: Path, photo_format: str) -> None:
    """Normalize one generated image for the selected event print format.

    Images fill the selected format edge to edge. If a provider returns a
    different aspect ratio, crop it around the center instead of adding a
    white matte.
    """
    target = (1200, 1200) if photo_format in {"square", "double_strip"} else (1200, 1800)
    with Image.open(image_path) as source:
        image = source.convert("RGB")
        target_ratio = target[0] / target[1]
        if image.width / image.height > target_ratio:
            width = round(image.height * target_ratio)
            left = (image.width - width) // 2
            image = image.crop((left, 0, left + width, image.height))
        else:
            height = round(image.width / target_ratio)
            top = (image.height - height) // 2
            image = image.crop((0, top, image.width, top + height))
        image.resize(target, Image.LANCZOS).save(image_path, "PNG", dpi=(300, 300))


def compose_double_strip(images: list[Path], output: Path) -> None:
    """Compose six unique square photos as two 2x6 strips on a 4x6 sheet."""
    if len(images) != 6:
        raise ValueError("Double-strip format requires exactly six photos")
    sheet = Image.new("RGB", (1200, 1800), "white")
    for index, path in enumerate(images):
        with Image.open(path) as source:
            cell = source.convert("RGB").resize((600, 600), Image.LANCZOS)
        column, row = divmod(index, 3)
        sheet.paste(cell, (column * 600, row * 600))
    sheet.save(output, "PNG", dpi=(300, 300))


def compose_stickerpack(portrait: Path, output: Path) -> None:
    """Insert a generated portrait only inside the template's empty sticker.

    The A5 template is copied first and the paste is constrained to one fixed
    interior rectangle, making every existing sticker and background pixel
    immutable by construction.
    """
    if not STICKERPACK_TEMPLATE.is_file():
        raise FileNotFoundError(STICKERPACK_TEMPLATE)
    with Image.open(STICKERPACK_TEMPLATE) as template, Image.open(portrait) as source:
        sheet = template.convert("RGB")
        left, top, right, bottom = STICKERPACK_PORTRAIT_BOX
        target_size = (right - left, bottom - top)
        art = source.convert("RGB")
        scale = max(target_size[0] / art.width, target_size[1] / art.height)
        art = art.resize((round(art.width * scale), round(art.height * scale)), Image.LANCZOS)
        crop_left = (art.width - target_size[0]) // 2
        crop_top = (art.height - target_size[1]) // 2
        sheet.paste(art.crop((crop_left, crop_top, crop_left + target_size[0], crop_top + target_size[1])), (left, top))
        sheet.save(output, "PNG", dpi=(600, 600))


def apply_footer(image_path: Path) -> None:
    """Paste the footer graphic at the bottom of the image, stretched to the
    photo's full width. The image file is modified in place. Runs once on the
    generated result so the on-screen photo, the saved copy and the print all
    share the footer.

    The footer is composited after ``normalize_to_paper`` has already resized
    the photo to the exact print pixel size, so it is rendered at final
    resolution (no double scaling) and the DPI tag is preserved.
    """
    if not image_path.is_file() or not FOOTER_GRAPHIC.is_file():
        return

    cfg = load_booth_config()
    with Image.open(image_path) as base:
        base = base.convert("RGBA")
        page_w, page_h = base.size

        with Image.open(FOOTER_GRAPHIC) as footer:
            footer = footer.convert("RGBA").resize(
                (page_w, round(footer.height * (page_w / footer.width))),
                Image.LANCZOS,
            )

        composite = Image.new("RGBA", (page_w, page_h), (0, 0, 0, 0))
        composite.paste(base, (0, 0))
        composite.alpha_composite(footer, (0, page_h - footer.height))
        composite.convert("RGB").save(image_path, "PNG", dpi=(cfg.print.dpi, cfg.print.dpi))


def _apply_telegram_frame(image_path: Path, photo_format: str, frame_path: Path) -> None:
    """Place photos beneath the transparent openings of the supplied artwork."""
    with Image.open(image_path) as source, Image.open(frame_path) as frame:
        photo = source.convert("RGB")
        overlay = frame.convert("RGBA")
        canvas = Image.new("RGB", overlay.size, "#0F1D30")
        if photo_format == "double_strip":
            for column in range(2):
                left = 22 + column * 600
                for row in range(3):
                    top = 64 + round(row * 1495 / 3)
                    bottom = 64 + round((row + 1) * 1495 / 3)
                    cell = photo.crop((column * photo.width // 2, row * photo.height // 3,
                                       (column + 1) * photo.width // 2, (row + 1) * photo.height // 3))
                    bleed = round(min(cell.size) * 0.01)
                    cell = cell.crop((bleed, bleed, cell.width - bleed, cell.height - bleed))
                    canvas.paste(ImageOps.fit(cell, (556, bottom - top), Image.Resampling.LANCZOS),
                                 (left, top))

        else:
            box = (56, 90, 1144, 1553) if photo_format == "portrait" else (152, 90, 1048, 1019)
            canvas.paste(ImageOps.fit(photo, (box[2] - box[0], box[3] - box[1]),
                                      Image.Resampling.LANCZOS), box[:2])
        canvas.paste(overlay, (0, 0), overlay)
        canvas.save(image_path, "PNG", dpi=(300, 300))


def apply_frame(image_path: Path, photo_format: str) -> None:
    """Place the generated image inside the selected event frame."""
    frames = Path(__file__).resolve().parent.parent / "assets" / "frames"
    if os.environ.get("BOOTH_FRAME_SET", "telegram") == "telegram":
        _apply_telegram_frame(image_path, photo_format, frames / "telegram" / f"{photo_format}.png")
        return
    frame_path = frames / f"{photo_format}.png"
    with Image.open(image_path) as source, Image.open(frame_path) as frame:
        photo = source.convert("RGB")
        overlay = frame.convert("RGBA")
        canvas = Image.new("RGB", overlay.size, "white")
        if photo_format == "double_strip":
            windows = [(23, 76, 578, 1572), (623, 76, 1178, 1572)]
            for column, box in enumerate(windows):
                strip = photo.crop((column * photo.width // 2, 0, (column + 1) * photo.width // 2, photo.height))
                canvas.paste(ImageOps.fit(strip, (box[2] - box[0], box[3] - box[1]), Image.Resampling.LANCZOS), box[:2])
        else:
            box = (46, 76, 1155, 1770) if photo_format == "portrait" else (138, 68, 1062, 991)
            canvas.paste(ImageOps.fit(photo, (box[2] - box[0], box[3] - box[1]), Image.Resampling.LANCZOS), box[:2])
        canvas.paste(overlay, (0, 0), overlay)
        canvas.save(image_path, "PNG", dpi=(300, 300))
