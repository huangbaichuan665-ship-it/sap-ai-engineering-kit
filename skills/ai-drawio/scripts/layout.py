"""Small, single-page swimlanes. Reject unsupported layouts instead of dropping a flow."""
from collections import deque
from dataclasses import dataclass
from itertools import pairwise
from unicodedata import east_asian_width

from validate_model import require

LANE = 400
HEADER = 80
STRIP = 50
PAD = 20
INK = "#132F49"
TEAL = "#006B64"
BLUE = "#174F9A"
AMBER = "#9A4908"


def units(label):
    return sum(2 if east_asian_width(c) in "WFA" else 1 for c in label)


@dataclass(frozen=True)
class Box:
    x: int
    y: int
    w: int
    h: int

    @property
    def cx(self):
        return self.x + self.w // 2

    @property
    def cy(self):
        return self.y + self.h // 2

    def grid(self, margin=0):
        for x in range(self.x - margin, self.x + self.w + margin + 1, 10):
            for y in range(self.y - margin, self.y + self.h + margin + 1, 10):
                yield x, y

    def port(self, side):
        return {"N": (self.cx, self.y), "S": (self.cx, self.y + self.h),
                "W": (self.x, self.cy), "E": (self.x + self.w, self.cy)}[side]


def ranks(model):
    # The shortest distance to the start gives every node a finite first row,
    # including nodes reached again after a return for correction.
    steps = model["steps"]
    start = next(s["id"] for s in steps if s["kind"] == "start")
    rows, occupied, queue = {start: 0}, set(), deque([start])
    lane = {s["id"]: s["lane"] for s in steps}
    while queue:
        cur = queue.popleft()
        for edge in model["flows"]:
            target = edge["to"]
            if edge["from"] != cur or target in rows:
                continue
            row = rows[cur] + 1
            while (row, lane[target]) in occupied:
                row += 1
            occupied.add((row, lane[target]))
            rows[target] = row
            queue.append(target)
    return rows


def place(model):
    require(len(model["lanes"]) <= 4 and len(model["steps"]) <= 16,
            "Single-page limit: 4 lanes, 16 steps")
    centers = {}
    for i, lane in enumerate(model["lanes"]):
        require(units(lane["label"]) <= 30, "Lane title too wide")
        centers[lane["id"]] = PAD + LANE * i + LANE // 2
    rows = ranks(model)
    items, heights = {}, {}
    for step in model["steps"]:
        key, kind = step["id"], step["kind"]
        label = step["label"]
        if kind in ("start", "end"):
            w, h, limit = 140, 40, 11
        elif kind == "decision":
            w, h, limit = 240, 120, 12
        else:
            w, h, limit = 260, 80, 22
        require(units(label) <= limit, f"{key}: label too wide for this layout")
        lines = [label]
        if kind in ("activity", "decision"):
            detail = key + (" · " + step["system"] if step["system"] else "")
            require(units(detail) <= limit, f"{key}: system tag too wide")
            lines.insert(0, detail)
        row = rows[key]
        heights[row] = max(heights.get(row, 0), h)
        items[key] = (step, lines, w, h)
    top = HEADER + STRIP + 30
    mid = {}
    for row in sorted(heights):
        mid[row] = top + heights[row] // 2
        top += heights[row] + 60
    nodes = {}
    for key, (step, lines, w, h) in items.items():
        x, y = centers[step["lane"]], mid[rows[key]]
        nodes[key] = (step, lines, Box(x - w // 2, y - h // 2, w, h))
    width = 2 * PAD + LANE * len(centers)
    require(units(model["title"]) * 16 <= width - 240, "Title too wide")
    require(model["revision"] <= 9999, "Revision too wide")
    for question in model["questions"]:
        require(units(question["id"] + "   " + question["text"]) * 10 <= width - 60,
                "Question too wide for the review strip")
    return width, top + 20, nodes


def segment(a, b):
    x, y = a
    dx, dy = b[0] - x, b[1] - y
    length = abs(dx) + abs(dy)
    require(not (dx and dy) and length % 10 == 0, "Invalid grid segment")
    for offset in range(0, length + 1, 10):
        yield x + dx * offset // (length or 1), y + dy * offset // (length or 1)


def candidates(a, b, width, bottom):
    """Try straight runs, elbows, lane gutters and a perimeter return."""
    lr, rl = ("E", "W") if b.cx > a.cx else ("W", "E")
    down, up = ("S", "N") if b.cy > a.cy else ("N", "S")
    if a.cx == b.cx:
        yield [a.port(down), b.port(up)]
    elif a.cy == b.cy:
        yield [a.port(lr), b.port(rl)]
    else:
        yield [a.port(lr), (b.cx, a.cy), b.port(up)]
        yield [a.port(down), (a.cx, b.cy), b.port(rl)]
    xs = [width - 50, 50] + list(range(PAD + LANE, width - PAD, LANE))
    ys = [bottom - 30, HEADER + STRIP + 20]
    for x in xs:
        p = a.port("E" if x > a.cx else "W")
        q = b.port("E" if x > b.cx else "W")
        yield [p, (x, a.cy), (x, b.cy), q]
    for y in ys:
        p = a.port("S" if y > a.cy else "N")
        q = b.port("S" if y > b.cy else "N")
        yield [p, (a.cx, y), (b.cx, y), q]
        for x in xs:
            side_a = a.port("E" if x > a.cx else "W")
            side_b = b.port("E" if x > b.cx else "W")
            yield [p, (a.cx, y), (x, y), (x, b.cy), side_b]
            yield [side_a, (x, a.cy), (x, y), (b.cx, y), q]


def route(model, nodes, width, bottom):
    blocked = set()
    for _, _, box in nodes.values():
        blocked.update(box.grid())
    routes, ports = {}, set()
    for edge in model["flows"]:
        a, b = nodes[edge["from"]][2], nodes[edge["to"]][2]
        label = " · ".join(filter(None, (edge["label"], ", ".join(edge["refs"]))))
        require(units(label) <= 18, f'{edge["id"]}: condition or citation too wide')
        for points in candidates(a, b, width, bottom):
            path = [points[0]]
            for p, q in pairwise(points):
                path.extend(list(segment(p, q))[1:])
            if len(set(path)) != len(path) or any(p in blocked for p in path[1:-1]):
                continue
            if any(p == q for p, q in pairwise(points)):
                continue
            if path[0] in ports or path[-1] in ports:
                continue
            position = None
            if label:
                # Reserve an unobstructed run for the native connector label.
                half = (units(label) + 3) // 2
                for i in sorted(range(3, len(path) - 3), key=lambda i: abs(i * 2 - len(path) + 1)):
                    x, y = path[i]
                    area = set(Box(x - half * 10, y - 20, 20 * half, 40).grid())
                    if area.isdisjoint(blocked) and x - half * 10 > PAD and x + half * 10 < width - PAD:
                        position = (x, y, 2 * i / (len(path) - 1) - 1)
                        blocked.update(area)
                        break
                if position is None:
                    continue
            ports.update((path[0], path[-1]))
            routes[edge["id"]] = dict(points=points, position=position, label=label,
                                      color=AMBER if b.cy < a.cy else INK)
            for x, y in path:
                blocked.update(Box(x, y, 0, 0).grid(10))
            break
        else:
            raise ValueError(f'{edge["id"]}: no clear route on this page')
    return routes
