#!/usr/bin/env python3
"""Import transparent speaker cutouts and connect them to speakers.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.services.cutout_cleanup import clean_cutout  # noqa: E402

SPEAKERS_JSON = ROOT / "backend" / "app" / "assets" / "speakers.json"
SPEAKERS_DIR = ROOT / "backend" / "app" / "assets" / "speakers"


def normalized_name(value: str) -> str:
    value = value.casefold().replace("ё", "е")
    value = re.sub(r"__(?:jpe?g|png|webp)$", "", value)
    value = re.sub(r"\s*\d+$", "", value)
    return " ".join(re.sub(r"[^a-zа-я0-9]+", " ", value).split())


def import_photos(source_dir: Path, edge_px: int | None = None) -> tuple[int, list[str]]:
    speakers = json.loads(SPEAKERS_JSON.read_text(encoding="utf-8"))
    by_name = {normalized_name(item["name"]): item for item in speakers}
    imported: set[str] = set()
    unmatched: list[str] = []
    for source in sorted(source_dir.glob("*.png"), key=lambda p: (len(p.stem), p.name.casefold())):
        speaker = by_name.get(normalized_name(source.stem))
        if not speaker:
            unmatched.append(source.name)
            continue
        if speaker["id"] in imported:
            continue
        destination = SPEAKERS_DIR / f'{speaker["id"]}.png'
        clean_cutout(source, destination, edge_px=edge_px)
        speaker["photo"] = f'/static/speakers/{destination.name}'
        imported.add(speaker["id"])
    SPEAKERS_JSON.write_text(
        json.dumps(speakers, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return len(imported), unmatched


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Folder containing transparent PNG files")
    parser.add_argument("--edge-px", type=int, default=None, help="Fixed inward alpha correction in pixels")
    args = parser.parse_args()
    if not args.source.is_dir():
        parser.error(f"Folder not found: {args.source}")
    count, unmatched = import_photos(args.source, args.edge_px)
    print(f"Imported {count} speaker photos")
    if unmatched:
        print("Unmatched files:")
        for name in unmatched:
            print(f"  {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
