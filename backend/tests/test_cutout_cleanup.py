from pathlib import Path

from PIL import Image

from app.services.cutout_cleanup import clean_cutout


def test_clean_cutout_changes_only_alpha(tmp_path: Path):
    source = tmp_path / "source.png"
    destination = tmp_path / "clean.png"
    image = Image.new("RGBA", (20, 20), (120, 80, 40, 0))
    for x in range(3, 17):
        for y in range(3, 17):
            image.putpixel((x, y), (x, y, 77, 255))
    image.save(source)

    clean_cutout(source, destination, edge_px=2)

    original = Image.open(source).convert("RGBA")
    cleaned = Image.open(destination).convert("RGBA")
    assert cleaned.getpixel((10, 10)) == original.getpixel((10, 10))
    assert cleaned.getpixel((3, 10))[3] == 0
    assert cleaned.getpixel((5, 10))[:3] == original.getpixel((5, 10))[:3]
    assert set(cleaned.getchannel("A").getdata()) <= {0, 255}
