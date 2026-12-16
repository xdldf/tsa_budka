import asyncio
from pathlib import Path
from uuid import uuid4

import httpx
from PIL import Image

import app.main as main
from app.main import app
from app.models import Job, JobState, PhotoFormat
from app.services.graphics import STICKERPACK_PORTRAIT_BOX, STICKERPACK_TEMPLATE, compose_double_strip, compose_stickerpack, normalize_to_format
from app.services.image_provider import IDENTITY_LOCK, STICKERPACK_PROMPT, STICKERPACK_STYLE_REFERENCE


def request(method: str, path: str, **kwargs) -> httpx.Response:
    async def run() -> httpx.Response:
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)
    return asyncio.run(run())


def test_health_and_theme_catalog() -> None:
    assert request("GET", "/health").json() == {"status": "ok"}
    styles = request("GET", "/styles").json()
    assert len({style["id"] for style in styles}) == len(styles)
    assert "retro" in {style["id"] for style in styles}
    assert {style["id"] for style in styles} >= {"costume-male-botur", "lena-pillars-winter", "anime", "postcard-soviet"}
    assert not next(style for style in styles if style["id"] == "postcard-soviet")["supports_double_strip"]


def test_every_generation_uses_strict_identity_lock() -> None:
    assert "Keep every foreground person's face unchanged" in IDENTITY_LOCK
    assert "Do not beautify, idealize, age, de-age" in IDENTITY_LOCK
    assert "same unchanged identity must be consistent in every frame" in IDENTITY_LOCK


def test_stickerpack_prompt_forbids_editing_existing_stickers() -> None:
    assert "DO NOT EDIT, REDRAW, RECREATE, MOVE, REMOVE, RECOLOR, COVER, CROP" in STICKERPACK_PROMPT
    assert "ALL OTHER STICKERS MUST REMAIN EXACTLY" in STICKERPACK_PROMPT
    assert "NOT like a photograph with a color filter" in STICKERPACK_PROMPT
    assert "3-5 step cel shading" in STICKERPACK_PROMPT
    assert "Preserve the PERSON reference's pose and composition exactly" in STICKERPACK_PROMPT
    assert "Do not force the person to look at the camera" in STICKERPACK_PROMPT
    assert "never change the person or their pose to fill the frame" in STICKERPACK_PROMPT
    assert "SOURCE POSE AND COMPOSITION LOCK is absolute" in STICKERPACK_PROMPT
    assert "The application adds the one and only frame later" in STICKERPACK_PROMPT
    assert "die-cut outline, white contour or stroke" in STICKERPACK_PROMPT


def test_stickerpack_uses_lightweight_style_reference() -> None:
    with Image.open(STICKERPACK_STYLE_REFERENCE) as reference:
        assert max(reference.size) <= 1024
        assert reference.width == reference.height
    assert STICKERPACK_STYLE_REFERENCE.stat().st_size < STICKERPACK_TEMPLATE.stat().st_size / 10


def test_stickerpack_composition_changes_only_empty_portrait_area(tmp_path: Path) -> None:
    portrait = tmp_path / "portrait.png"
    output = tmp_path / "stickerpack.png"
    Image.new("RGB", (900, 1200), (12, 160, 220)).save(portrait)
    compose_stickerpack(portrait, output)
    with Image.open(STICKERPACK_TEMPLATE) as before, Image.open(output) as after:
        assert after.size == (3496, 4961)
        left, top, right, bottom = STICKERPACK_PORTRAIT_BOX
        assert before.crop((0, 0, before.width, top)).tobytes() == after.crop((0, 0, after.width, top)).tobytes()
        assert before.crop((0, bottom, before.width, before.height)).tobytes() == after.crop((0, bottom, after.width, after.height)).tobytes()
        assert before.crop((0, top, left, bottom)).tobytes() == after.crop((0, top, left, bottom)).tobytes()
        assert before.crop((right, top, before.width, bottom)).tobytes() == after.crop((right, top, after.width, bottom)).tobytes()
        assert before.crop(STICKERPACK_PORTRAIT_BOX).tobytes() != after.crop(STICKERPACK_PORTRAIT_BOX).tobytes()


def test_rejects_non_image_capture() -> None:
    response = request("POST", "/capture", files={"photo": ("notes.txt", b"not a photo", "text/plain")})
    assert response.status_code == 415


def test_double_strip_accepts_one_source_photo() -> None:
    response = request("POST", "/generate", json={
        "image_ids": [str(uuid4())], "style_id": "digital-diamond", "photo_format": "double_strip",
    })
    assert response.status_code == 404
    assert response.json()["detail"] == "Image not found"


def test_postcard_rejects_double_strip_with_real_source() -> None:
    image_id = uuid4()
    source = main.storage.root / f"{image_id}.jpg"
    Image.new("RGB", (32, 32), "white").save(source)
    try:
        response = request("POST", "/generate", json={
            "image_ids": [str(image_id)], "style_id": "postcard-soviet", "photo_format": "double_strip",
        })
        assert response.status_code == 422
        assert response.json()["detail"] == "Double photo strip is not available for this style"
    finally:
        source.unlink(missing_ok=True)


def test_reference_assets_exist_for_reference_driven_styles() -> None:
    for style in main.STYLES:
        for filename in style.background_images:
            assert (main.BACKGROUNDS_DIR / filename).is_file()
        for filenames in style.outfit_images.values():
            for filename in filenames:
                assert (main.OUTFITS_DIR / filename).is_file()
        if style.style_reference_image:
            assert (main.STYLE_REFERENCES_DIR / style.style_reference_image).is_file()


def test_format_normalization_and_six_photo_composition(tmp_path: Path) -> None:
    sources = []
    colors = [(240, 10, 10), (10, 240, 10), (10, 10, 240), (240, 240, 10), (240, 10, 240), (10, 240, 240)]
    for index, color in enumerate(colors):
        path = tmp_path / f"{index}.png"
        Image.new("RGB", (900, 700), color).save(path)
        normalize_to_format(path, "double_strip")
        sources.append(path)
    output = tmp_path / "sheet.png"
    compose_double_strip(sources, output)
    with Image.open(output) as sheet:
        assert sheet.size == (1200, 1800)
        assert [sheet.getpixel(point) for point in ((300, 300), (300, 900), (300, 1500), (900, 300), (900, 900), (900, 1500))] == colors


def test_square_normalization_crops_without_white_matte(tmp_path: Path) -> None:
    path = tmp_path / "portrait.png"
    Image.new("RGB", (800, 1200), (25, 100, 175)).save(path)

    normalize_to_format(path, "square")

    with Image.open(path) as image:
        assert image.size == (1200, 1200)
        assert image.getpixel((0, 600)) == (25, 100, 175)
        assert image.getpixel((1199, 600)) == (25, 100, 175)


def test_print_targets_result_image(monkeypatch, tmp_path: Path) -> None:
    printed: list[tuple[str, int]] = []
    class FakePrinter:
        async def print_image(self, path, *, copies):
            printed.append((str(path), copies))
    result_id = uuid4()
    result_path = main.storage.root / f"{result_id}.png"
    result_path.write_bytes(b"RESULT")
    job = Job(source_image_ids=[uuid4()], style_id="digital-diamond", photo_format=PhotoFormat.SQUARE, state=JobState.COMPLETED, result_image_id=result_id)
    main.jobs.jobs[job.id] = job
    monkeypatch.setattr(main, "printer", FakePrinter())
    try:
        response = request("POST", "/print", json={"job_id": str(job.id)})
        assert response.status_code == 200
        assert printed == [(str(result_path), 1)]
        response = request("POST", "/print", json={"job_id": str(job.id), "copies": 3})
        assert response.status_code == 200
        assert printed[-1] == (str(result_path), 3)
    finally:
        result_path.unlink(missing_ok=True)
        main.jobs.jobs.pop(job.id)


def test_print_unknown_job_returns_404() -> None:
    assert request("POST", "/print", json={"job_id": str(uuid4())}).status_code == 404
