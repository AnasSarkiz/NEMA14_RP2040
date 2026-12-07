"""Draw component-side assembly maps from the native fabrication-layer locators."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET


folder = Path(__file__).resolve().parent
board = json.loads((folder.parent / "board.circuit.json").read_text())
parts = {r["pcb_component_id"]: r for r in board if r["type"] == "pcb_component"}
sources = {r["source_component_id"]: r["name"] for r in board if r["type"] == "source_component"}
notes = {r["pcb_fabrication_note_text_id"]: r for r in board if r["type"] == "pcb_fabrication_note_text"}
svg = ET.Element("svg", {"xmlns": "http://www.w3.org/2000/svg", "viewBox": "0 0 1280 890", "font-family": "sans-serif"})


def element(tag, **attrs):
    return ET.SubElement(svg, tag, {key.replace("_", "-"): str(value) for key, value in attrs.items()})


def label(x, y, value, size, **attrs):
    element("text", x=x, y=y, font_size=size, **attrs).text = value


element("rect", x=0, y=0, width=1280, height=890, fill="white")
label(30, 46, "NEMA14 JST assembly references", 32)
label(30, 77, "Each number marks the footprint center. Both USB-C receptacles are on the upper edge.", 17)
for side, left in (("top", 30), ("bottom", 665)):
    sign = 1 if side == "top" else -1

    def pixel(x, y):
        return left + 286 + sign * 17 * x, 411 - 17 * y

    label(left, 116, "Top • component side" if side == "top" else "Bottom • viewed from underneath", 23)
    bounds = next(r for r in board if r["type"] == "pcb_board")
    front = pixel(-sign * bounds["width"] / 2, bounds["height"] / 2)
    element("rect", x=front[0], y=front[1], width=17*bounds["width"], height=17*bounds["height"], fill="#ecf4f1", stroke="#52776d", stroke_width=2)
    for r in board:
        if r["type"] == "pcb_hole" and r.get("hole_shape") == "circle":
            x, y = pixel(r["x"], r["y"])
            element("circle", cx=x, cy=y, r=r["hole_diameter"]*8.5, fill="white", stroke="#82988c")
        if r["type"] != "pcb_smtpad" or r.get("layer") != side:
            continue
        if r["shape"] == "polygon":
            points = [pixel(**point) for point in r["points"]]
            element("polygon", points=" ".join(f"{x:.2f},{y:.2f}" for x, y in points), fill="#a5b9b0")
            continue
        x, y = pixel(r["x"], r["y"])
        w, h = r.get("width", 0)*17, r.get("height", 0)*17
        element("rect", x=x-w/2, y=y-h/2, width=w, height=h, fill="#a5b9b0", transform=f"rotate({-sign*r.get('ccw_rotation', 0)} {x} {y})")
    key = []
    for name, note in notes.items():
        if not name.startswith("compact_locator_") or note["layer"] != side:
            continue
        part = parts[note["pcb_component_id"]]
        ref = sources[part["source_component_id"]]
        n = int(note["text"])
        index = notes["compact_index_" + ref]
        assert part["center"] == note["anchor_position"] and index["text"] == f"{n} {ref}"
        assert index["pcb_component_id"] == note["pcb_component_id"] and index["layer"] == side
        x, y = pixel(**part["center"])
        element("circle", cx=x, cy=y, r=6.4, fill="#113f53", stroke="white", stroke_width=.7)
        label(x, y+3, str(n), 8.4, text_anchor="middle", fill="white")
        key.append((n, ref + (" (DNP)" if part.get("do_not_place") else "")))
    rows_per_column = max(10, (len(key) + 2) // 3)
    for i, (n, ref) in enumerate(sorted(key)):
        x, y = left + 198*(i//rows_per_column), 707 + 17*(i%rows_per_column)
        label(x, y, f"{n:02}   {ref}", 12.6)
ET.indent(svg)
ET.ElementTree(svg).write(folder / "reference-locators.svg", encoding="utf-8", xml_declaration=True)
