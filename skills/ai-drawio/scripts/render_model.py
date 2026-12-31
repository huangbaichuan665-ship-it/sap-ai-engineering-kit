"""Export an offline, editable draw.io page, SVG preview and source index."""
import argparse
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

# Also work with Python's isolated mode. Import only the two bundled modules.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from layout import AMBER, BLUE, HEADER, INK, LANE, PAD, STRIP, TEAL, Box, place, route, units
from validate_model import load_checked

PAPER = "#FFFFFF"
BORDER = "#CBD9E3"
FILL = "#F3F7FA"


def child(parent, tag, /, **attrs):
    return ET.SubElement(parent, tag, {k: str(v) for k, v in attrs.items()})


def encode(root):
    ET.indent(root)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


def export(model):
    width, bottom, nodes = place(model)
    routes = route(model, nodes, width, bottom)
    height = bottom + PAD + len(model["questions"]) * 48
    mx = ET.Element("mxfile")
    diagram = child(mx, "diagram", id="workshop", name=model["title"])
    graph = child(diagram, "mxGraphModel", page=1, pageWidth=width, pageHeight=height,
                  grid=1, gridSize=10, pageScale=1, background=PAPER)
    root = child(graph, "root")
    child(root, "mxCell", id=0)
    child(root, "mxCell", id=1, parent=0)
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                     width=str(width), height=str(height), viewBox=f"0 0 {width} {height}")
    child(svg, "title").text = model["title"]
    defs = child(svg, "defs")
    for color in (INK, AMBER):
        marker = child(defs, "marker", id="head" + color[1:], markerWidth=10, markerHeight=10,
                       refX=10, refY=5, markerUnits="userSpaceOnUse", orient="auto")
        child(marker, "path", d="M 0 0 L 10 5 L 0 10 Z", fill=color)
    origins = {"1": (0, 0)}

    def cell(key, value, box, style, parent="1"):
        item = child(root, "mxCell", id=key, parent=parent, vertex=1, value=value,
                     style=style + "html=0;whiteSpace=wrap;fontFamily=Arial;")
        x, y = origins[parent]
        child(item, "mxGeometry", x=box.x - x, y=box.y - y,
              width=box.w, height=box.h, **{"as": "geometry"})

    def rect(box, fill, stroke="none", radius=0, weight=1):
        child(svg, "rect", x=box.x, y=box.y, width=box.w, height=box.h, rx=radius,
              fill=fill, stroke=stroke, **{"stroke-width": weight})

    def text(value, x, y, size, color=INK, align="middle", weight=600):
        child(svg, "text", x=x, y=y + round(size * 0.35), fill=color,
              **{"text-anchor": align, "font-size": size, "font-weight": weight,
                 "font-family": "Arial, Microsoft YaHei, PingFang SC, sans-serif"}).text = value

    def heading(key, label, box, size, color, align):
        cell(key, label, box, f"text;strokeColor=none;fillColor=none;align={align};"
             f"verticalAlign=middle;fontSize={size};fontStyle=1;fontColor={color};spacing=0;")
        text(label, box.x if align == "left" else box.x + box.w, box.cy, size,
             color, "start" if align == "left" else "end")

    rect(Box(0, 0, width, height), PAPER)
    mode = {"as_is": "现状", "to_be": "目标", "unspecified": ""}[model["mode"]]
    state = "草稿" if model["questions"] else "自检完成"
    heading("title", model["title"], Box(PAD, 10, width - 240, 60), 26, INK, "left")
    status = " · ".join(filter(None, (state, mode, f'v{model["revision"]}')))
    heading("status", status,
            Box(width - 210, 10, 190, 60), 15, TEAL, "right")
    for i, lane in enumerate(model["lanes"]):
        x, key = PAD + i * LANE, "lane-" + lane["id"]
        origins[key] = (x, HEADER)
        box = Box(x, HEADER, LANE, bottom - HEADER)
        fill, color = (FILL, INK) if i % 2 == 0 else ("#F0F8F7", TEAL)
        rect(box, fill, BORDER)
        rect(Box(x, HEADER, LANE, STRIP), color)
        text(lane["label"], box.cx, HEADER + STRIP // 2, 20, PAPER)
        cell(key, lane["label"], box,
             f"swimlane;horizontal=1;startSize={STRIP};collapsible=0;recursiveResize=0;"
             f"fillColor={color};swimlaneFillColor={fill};strokeColor={BORDER};"
             "fontColor=#FFFFFF;fontStyle=1;fontSize=20;")

    for key, (step, lines, box) in nodes.items():
        if step["kind"] == "decision":
            stroke, fill, shape = AMBER, "#FFF5DF", "rhombus;"
            points = " ".join(f"{x},{y}" for x, y in map(box.port, "NESW"))
            child(svg, "polygon", points=points, stroke=stroke, fill=fill, **{"stroke-width": 2})
        else:
            if step["kind"] == "activity":
                stroke, fill, radius = (BLUE if step["system"] == "SAP" else TEAL), PAPER, 10
            else:
                stroke, fill, radius = INK, INK, 20
            shape = f"rounded=1;absoluteArcSize=1;arcSize={radius * 2};"
            rect(box, fill, stroke, radius, 2)
        font = PAPER if fill == INK else INK
        if len(lines) == 2:
            text(lines[0], box.cx, box.cy - 13, 14, stroke)
        text(lines[-1], box.cx, box.cy + (11 if len(lines) == 2 else 0), 18, font)
        cell("step-" + key, "\n".join(lines), box, shape + f"strokeColor={stroke};"
             f"strokeWidth=2;fillColor={fill};fontColor={font};fontSize=17;fontStyle=1;",
             "lane-" + step["lane"])

    for edge in model["flows"]:
        data = routes[edge["id"]]
        pts, color = data["points"], data["color"]
        a, b = edge["from"], edge["to"]
        sa, _, ba = nodes[a]
        sb, _, bb = nodes[b]
        parent = "lane-" + sa["lane"] if sa["lane"] == sb["lane"] else "1"
        lx, ly, fraction = data["position"]
        style = (f"html=0;edgeStyle=none;noEdgeStyle=1;strokeWidth=2;strokeColor={color};"
                 f"endArrow=block;endFill=1;labelBackgroundColor={PAPER};fontColor={color};"
                 "fontSize=15;fontStyle=1;rounded=0;")
        for name, box, (x, y) in (("exit", ba, pts[0]), ("entry", bb, pts[-1])):
            style += (f"{name}X={(x-box.x)/box.w};{name}Y={(y-box.y)/box.h};"
                      f"{name}Perimeter=0;")
        item = child(root, "mxCell", id="flow-" + edge["id"], edge=1, parent=parent,
                     source="step-" + a, target="step-" + b, style=style, value=data["label"])
        geo = child(item, "mxGeometry", relative=1, x=round(fraction, 6), **{"as": "geometry"})
        if len(pts) > 2:
            arr = child(geo, "Array", **{"as": "points"})
            ox, oy = origins[parent]
            for x, y in pts[1:-1]:
                child(arr, "mxPoint", x=x - ox, y=y - oy)
        child(svg, "polyline", points=" ".join(f"{x},{y}" for x, y in pts),
              stroke=color, fill="none", **{"stroke-width": 2, "marker-end": f"url(#head{color[1:]})"})
        half = units(data["label"]) * 4 + 10
        rect(Box(lx - half, ly - 13, half * 2, 26), PAPER, radius=6)
        text(data["label"], lx, ly, 15, color)

    for i, question in enumerate(model["questions"]):
        heading("question-" + question["id"], question["id"] + "   " + question["text"],
                Box(PAD, bottom + 8 + 48 * i, width - 2 * PAD, 44), 17, AMBER, "left")

    locations = {s["id"]: s["line"] for s in model["sources"]}
    trace = {"revision": model["revision"], "status": model["status"], "cells": {}}
    for prefix, group in (("lane", "lanes"), ("step", "steps"), ("flow", "flows")):
        for item in model[group]:
            trace["cells"][prefix + "-" + item["id"]] = {k: locations[k] for k in item["refs"]}
    return {"review.drawio": encode(mx), "preview.svg": encode(svg),
            "trace.json": (json.dumps(trace, indent=2) + "\n").encode("utf-8")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("notes")
    parser.add_argument("output", type=Path, help="A new directory under an existing parent")
    args = parser.parse_args()
    try:
        model = load_checked(args.model, args.notes)
        files = export(model)
        args.output.mkdir()
        for name, content in files.items():
            with (args.output / name).open("xb") as handle:
                handle.write(content)
    except (OSError, ValueError, RecursionError) as error:
        print(f"STOP: {error}", file=sys.stderr)
        return 1
    print(model["status"], *files)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
