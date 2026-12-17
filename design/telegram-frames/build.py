"""Build booth-sized transparent overlays from the two supplied CorelDRAW SVGs.

Pass the directory containing Рамка_1.svg and Рамка_2.svg as the first argument.
Requires librsvg, cairo and Pillow for PNG export.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
OUT = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1])


def source_svg(name, x, y, width, height):
    root = ET.parse(SOURCE / name).getroot()
    root.set("x", str(x))
    root.set("y", str(y))
    root.set("width", str(width))
    root.set("height", str(height))
    root.set("preserveAspectRatio", "none")
    return ET.tostring(root, encoding="unicode")


def document(width, height, body):
    return f'<svg xmlns="{NS}" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>\n'


portrait = source_svg("Рамка_1.svg", 0, 0, 1200, 1800)
square = source_svg("Рамка_2.svg", 0, 0, 1200, 1200)
# Each strip has a 35 px margin on both sides, including the artwork.
columns = (35, 635)
holes = "".join(f"M{x} {y} h530 v530 h-530 Z" for x in columns for y in (40, 590, 1140))
strips = [f'<path d="M0 0 h1200 v1800 H0 Z {holes}" fill="#0F1D30" fill-rule="evenodd"/>']
# Use a single scale for both axes. Clip the 530 x 800 artwork at
# the photo edge, leaving the remaining print margin navy.
_, _, vw, vh = map(float, ET.parse(SOURCE / "Рамка_1.svg").getroot().get("viewBox").split())
art_height = 530 * vh / vw
for x in columns:
    for y, height, offset in ((0, 40, 0), (1670, 130, 130 - art_height)):
        strips.append(f'<svg x="{x}" y="{y}" width="530" height="{height}" overflow="hidden">' +
                      source_svg("Рамка_1.svg", 0, offset, 530, art_height) + '</svg>')
    # Continue the green diamond to the photo edge under the cyan corner.
    strips.append(f'<path d="M{x+488} 1670 H{x+506} V1688 Z" fill="#57C1D6"/>')
    strips.append(f'<path d="M{x+483} 1670 H{x+489} L{x+505} 1686 V1691 H{x+462} Z" fill="#279361"/>')
for name, width, height, body in (
    ("portrait", 1200, 1800, portrait),
    ("square", 1200, 1200, square),
    ("double_strip", 1200, 1800, "".join(strips)),
):
    if name == "double_strip" and (OUT / "supplied-double-strip.svg").exists():
        continue
    (OUT / f"{name}.svg").write_text(document(width, height, body), encoding="utf-8")
