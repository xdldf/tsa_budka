from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageFilter


def clean_cutout(source: Path, destination: Path, edge_px: int | None = None) -> Path:
    """Remove a baked-in fringe from an RGBA cutout without redrawing it."""
    image = Image.open(source).convert("RGBA")
    alpha = image.getchannel("A")
    radius = edge_px if edge_px is not None else max(3, min(15, round(min(image.size) * 0.01)))
    if radius < 0:
        raise ValueError("edge_px must be zero or greater")
    if radius:
        alpha = alpha.filter(ImageFilter.MinFilter(radius * 2 + 1))
    clean_alpha = alpha.point(lambda value: 255 if value >= 128 else 0)
    image.putalpha(clean_alpha)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image.save(destination, "PNG", compress_level=6)
    return destination
