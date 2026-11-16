"""Draw the database map from the table pages, and write each page's relationships.

Each `<table>-table.md` page next to this file holds a `## columns` table. That
table is the one definition of the table's columns. This script reads them all,
then:

1. rewrites the block between `<!-- relationships -->` and `<!-- /relationships -->`
   on every page, listing the links to and from that table;
2. draws `images/database-map.svg` and `images/database-map.png`.

Run it from anywhere: `python3 design/database/build_map.py`. It needs Graphviz
(`neato`) and librsvg (`rsvg-convert`).
"""

import heapq
import html
import json
import math
import pathlib
import re
import subprocess
import sys
from collections import defaultdict

HERE = pathlib.Path(__file__).parent
IMAGES = HERE.parent.parent / "images"

# --- Palette (dark) ----------------------------------------------------------

BG, PANEL, INK, MUTED, LINE = "#0b1020", "#111827", "#e2e8f0", "#94a3b8", "#334155"
AMBER, AMBER_INK, AMBER_BG = "#b45309", "#fbbf24", "#3a2606"
LATER_INK = "#a78bfa"
HEAD = {"hub": "#0f766e", "core": "#1d4ed8", "foundation": "#374151", "later": "#6d28d9"}

# --- Layout: which group each table is drawn in, its colour, and where it sits ---
#   status: hub (the two centers) | core | foundation | later (designed next)
#   position: inches, accounts at the origin

LAYOUT = {
    "accounts": ("core", "hub", (0, 0)),
    "budgets": ("core", "hub", (8, 0)),
    "documents": ("core", "core", (-5.5, 0)),
    "assignments": ("core", "core", (12.2, 0)),
    "expected_transactions": ("core", "core", (4, 4.8)),
    "rules": ("core", "later", (10.2, 4.8)),
    "transactions": ("core", "core", (0, -4.8)),
    "transaction_lines": ("core", "core", (5.8, -4.8)),
    "users": ("foundation", "foundation", (-5.5, -9.2)),
    "sessions": ("foundation", "foundation", (-2, -9.2)),
    "applied_migrations": ("foundation", "foundation", (1.5, -9.2)),
}
TINT = {"foundation": "#141922", "core": "#0e1f2a"}
GROUP_LABELS = {"foundation": (-5.5, -7.6)}
# On every core table, and left off the map so the lines that matter stay readable.
NOT_DRAWN = {"user_id", "created_at"}

# Filled from the pages: links that must always be set.
REQUIRED = set()


# --- Reading the pages -------------------------------------------------------

_NAME = re.compile(r"`([a-z_]+)`")
_TARGET = re.compile(r"\[`?([a-z_]+)\.([a-z_]+)`?\]")
_BLOCK = re.compile(r"(<!-- relationships -->\n).*?(<!-- /relationships -->)", re.S)


def page_path(table):
    return HERE / f"{table}-table.md"


def read_columns(table):
    """[(column, type, key, (target table, target column) or None, required)] from a page."""
    text = page_path(table).read_text()
    section = text.split("\n## columns\n", 1)
    if len(section) != 2:
        sys.exit(f"{page_path(table).name}: no '## columns' section")
    rows = [line for line in section[1].split("\n\n", 1)[0].strip().splitlines() if line.startswith("|")]
    columns = []
    for line in rows[2:]:  # skip the header and the |---| row
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 5:
            sys.exit(f"{page_path(table).name}: a columns row needs 6 cells: {line}")
        name = _NAME.search(cells[0])
        if not name:
            sys.exit(f"{page_path(table).name}: no `column` name in: {line}")
        target = _TARGET.search(cells[3])
        columns.append((name.group(1), cells[1], cells[2], target.groups() if target else None, cells[4] == "yes"))
    return columns


def load():
    pages = {p.name[:-len("-table.md")] for p in HERE.glob("*-table.md")}
    if pages != set(LAYOUT):
        sys.exit(f"pages without a place in LAYOUT: {sorted(pages - set(LAYOUT))}; "
                 f"LAYOUT entries without a page: {sorted(set(LAYOUT) - pages)}")
    return {table: read_columns(table) for table in LAYOUT}


# --- Writing the relationships blocks ----------------------------------------

def one(table):
    return table.replace("_", " ")[:-1] if table.endswith("s") else table.replace("_", " ")


def a(noun):
    return ("an " if noun[0] in "aeiou" and not noun.startswith("us") else "a ") + noun


def many(table):
    return table.replace("_", " ")


def col_link(table, col, here):
    return f"[`{col}`](#{col})" if table == here else f"[`{table}.{col}`]({table}-table#{col})"


def relationships(tables):
    links = [(s, c, t, tc, req) for s, cols in tables.items() for c, _ty, _k, tgt, req in cols if tgt
             for t, tc in [tgt]]
    blocks = {}
    for here in tables:
        lines = []
        out = [l for l in links if l[0] == here]
        into = [l for l in links if l[2] == here and l[0] != here]
        if out:
            lines.append("**links to**\n")
            for s, c, t, tc, req in out:
                count = "exactly one" if req else "zero or one"
                if s == t:
                    lines.append(f"- {col_link(s, c, here)} → {col_link(t, tc, here)}: each {one(s)} sits under "
                                 f"{count} other {one(s)}, which can hold zero or many.")
                else:
                    lines.append(f"- {col_link(s, c, here)} → {col_link(t, tc, here)}: each {one(s)} has {count} "
                                 f"{one(t)}; {a(one(t))} has zero or many {many(s)}.")
            lines.append("")
        if into:
            lines.append("**linked from**\n")
            for s, c, t, tc, req in into:
                count = "exactly one" if req else "zero or one"
                lines.append(f"- {col_link(s, c, here)} → {col_link(t, tc, here)}: each {one(s)} has {count} "
                             f"{one(t)}; {a(one(t))} has zero or many {many(s)}.")
            lines.append("")
        blocks[here] = "\n".join(lines) or "None.\n"
    return blocks


def write_relationships(tables):
    for table, block in relationships(tables).items():
        path = page_path(table)
        text = path.read_text()
        if not _BLOCK.search(text):
            sys.exit(f"{path.name}: no <!-- relationships --> block")
        note = "<!-- Written by build_map.py from the columns tables. Edit the columns, then run it. -->\n"
        path.write_text(_BLOCK.sub(lambda m: m.group(1) + note + block + m.group(2), text))


# --- The model the renderer draws --------------------------------------------

def model(tables):
    """{group: [(table, status, [(column, type, flags, 0)])]}, for the renderer."""
    out = defaultdict(list)
    for table, (group, status, _pos) in LAYOUT.items():
        cols = []
        for col, typ, key, target, required in tables[table]:
            if group != "foundation" and col in NOT_DRAWN:
                continue
            flags = ""
            if key == "PK":
                flags = "pk"
            elif key == "UQ":
                flags = "unique"
            if target:
                flags = f"{'later' if status == 'later' else 'fk'}:{target[0]}.{target[1]}"
                if required:
                    REQUIRED.add((table, col))
            cols.append((col, typ, flags, 0))
        out[group].append((table, status, cols))
    return dict(out)


# --- Rendering ---------------------------------------------------------------
# Graphviz only places the tables. The tables, the lines and the cardinality
# marks are drawn here, so each line starts and ends on the exact column it
# links, turns at right angles, and steers around tables.

FONT = "Menlo, 'SF Mono', Consolas, monospace"
CHAR_PX = 6.7                  # one character at 11px in the font above
ROW, HEADER, PAD, GAP = 16, 24, 8, 14
GRID, CLEAR, STUB, MARGIN = 8, 10, 24, 32
TURN, OVERLAP = 6, 4           # routing costs: a bend, and running along another line
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))  # east, south, west, north



def snap(value):
    return GRID * math.ceil(value / GRID)


def measure(name, cols):
    """Width, height and the x of each text column, all on the routing grid."""
    name_w = max(len(c[0]) + (3 if c[3] else 0) for c in cols) * CHAR_PX
    type_w = max(len(c[1]) for c in cols) * CHAR_PX
    width = max(PAD + name_w + GAP + type_w + GAP + 3 * CHAR_PX + PAD, 2 * PAD + (len(name) + 1) * CHAR_PX)
    return snap(width), HEADER + ROW * len(cols), (PAD, PAD + name_w + GAP, PAD + name_w + GAP + type_w + GAP)


def links(model):
    """(table, column, target table, target column, kind) for every line."""
    for tables in model.values():
        for name, _status, cols in tables:
            for col, _typ, flags, _mark in cols:
                for prefix, kind in (("fk:", "fk"), ("later:", "later")):
                    if flags.startswith(prefix):
                        target, target_col = flags[len(prefix):].split(".")
                        yield name, col, target, target_col, kind
                if flags.startswith("poly:"):
                    for target in flags[5:].split("|"):
                        yield name, col, target, "id", "poly"


def place(model, engine, pos, labels, sizes):
    """Table centers, bucket boxes and canvas size, in pixels, y down."""
    g = ["digraph g {",
         "  graph [rankdir=LR, nodesep=0.9, ranksep=1.7, pad=0.2, overlap=false, splines=false];",
         '  node [shape=box, fixedsize=true, label=""];']
    for bucket, tables in model.items():
        if pos:
            if labels and bucket in labels:
                x, y = labels[bucket]
                g.append(f'  "label:{bucket}" [width=1.5, height=0.3, pos="{x},{y}!"];')
        else:
            g.append(f'  subgraph "cluster_{bucket}" {{ label="{bucket}"; fontsize=14; margin=20;')
        for name, _status, _cols in tables:
            w, h, _ = sizes[name]
            at = f', pos="{pos[name][0]},{pos[name][1]}!"' if pos else ""
            g.append(f'    "{name}" [width={w / 72:.3f}, height={h / 72:.3f}{at}];')
        if not pos:
            g.append("  }")
    g.extend(f'  "{s}" -> "{t}";' for s, _c, t, _tc, _k in links(model))
    g.append("}")
    out = json.loads(subprocess.run([engine, "-Tjson"], input="\n".join(g), check=True,
                                    capture_output=True, text=True).stdout)
    x1, y1, x2, y2 = map(float, out["bb"].split(","))

    def to_px(x, y):
        return x - x1 + MARGIN, y2 - y + MARGIN

    centers, boxes = {}, {}
    for obj in out.get("objects", []):
        if obj["name"].startswith("cluster_"):
            bx1, by1, bx2, by2 = map(float, obj["bb"].split(","))
            (left, top), (right, bottom) = to_px(bx1, by2), to_px(bx2, by1)
            boxes[obj["name"][len("cluster_"):]] = (left, top, right, bottom)
        elif "pos" in obj:
            centers[obj["name"]] = to_px(*map(float, obj["pos"].split(",")))
    return centers, boxes, (x2 - x1 + 2 * MARGIN, y2 - y1 + 2 * MARGIN)


class Router:
    """Right-angled paths on a grid, around tables, preferring few bends and
    lanes no other line uses."""

    def __init__(self, width, height, rects):
        self.nx, self.ny = int(width // GRID) + 1, int(height // GRID) + 1
        self.blocked = bytearray(self.nx * self.ny)
        for left, top, right, bottom in rects:
            for gy in range(max(0, int((top - CLEAR) // GRID)), min(self.ny, int((bottom + CLEAR) // GRID) + 1)):
                for gx in range(max(0, int((left - CLEAR) // GRID)), min(self.nx, int((right + CLEAR) // GRID) + 1)):
                    self.blocked[gy * self.nx + gx] = 1
        self.used = defaultdict(int)

    def route(self, start, leave, end, arrive):
        nx, ny = self.nx, self.ny
        (sx, sy), (ex, ey) = start, end
        end_cell = ey * nx + ex
        first, goal = (sy * nx + sx) * 4 + leave, end_cell * 4 + arrive
        best, came = {first: 0}, {}
        heap = [(abs(ex - sx) + abs(ey - sy), 0, first)]
        while heap:
            _f, g, state = heapq.heappop(heap)
            if state == goal:
                break
            if g > best[state]:
                continue
            cell, d = divmod(state, 4)
            cy, cx = divmod(cell, nx)
            moves = [(cell * 4 + (d + 1) % 4, TURN), (cell * 4 + (d + 3) % 4, TURN)]
            mx, my = cx + DIRS[d][0], cy + DIRS[d][1]
            if 0 <= mx < nx and 0 <= my < ny:
                nxt = my * nx + mx
                if not self.blocked[nxt] or nxt == end_cell:
                    moves.append((nxt * 4 + d, 1 + OVERLAP * self.used[(nxt, d % 2)]))
            for state2, cost in moves:
                g2 = g + cost
                if g2 < best.get(state2, math.inf):
                    best[state2], came[state2] = g2, state
                    cy2, cx2 = divmod(state2 // 4, nx)
                    heapq.heappush(heap, (g2 + abs(ex - cx2) + abs(ey - cy2), g2, state2))
        else:
            return None
        states = [goal]
        while states[-1] != first:
            states.append(came[states[-1]])
        cells = []
        for state in reversed(states):
            cell, d = divmod(state, 4)
            self.used[(cell, d % 2)] += 1
            cy, cx = divmod(cell, nx)
            if not cells or cells[-1] != (cx, cy):
                cells.append((cx, cy))
        return cells


def sides(src, dst, same_table):
    """Which side each end leaves from: +1 right, -1 left."""
    if same_table:
        return 1, 1
    if dst[0] >= src[2]:
        return 1, -1
    if dst[2] <= src[0]:
        return -1, 1
    return (1, 1) if abs(src[2] - dst[2]) <= abs(src[0] - dst[0]) else (-1, -1)


def simplify(points):
    out = []
    for p in points:
        if out and p == out[-1]:
            continue
        if len(out) >= 2 and (out[-2][0] == out[-1][0] == p[0] or out[-2][1] == out[-1][1] == p[1]):
            out[-1] = p
        else:
            out.append(p)
    return out


def mark(x, y, side, kind, colour):
    """A cardinality mark where a line meets a table at (x, y)."""
    def bar(o):
        return f'<line x1="{x + side * o}" y1="{y - 5}" x2="{x + side * o}" y2="{y + 5}"/>'

    def ring(o):
        return f'<circle cx="{x + side * o}" cy="{y}" r="3.5" fill="{BG}"/>'

    if kind == "one":
        parts = [bar(6), bar(10)]
    elif kind == "zero_or_one":
        parts = [bar(6), ring(14)]
    else:  # zero or many
        j = x + side * 12
        parts = [f'<path d="M{j},{y} L{x},{y - 6} M{j},{y} L{x},{y} M{j},{y} L{x},{y + 6}" fill="none"/>', ring(17)]
    return f'<g stroke="{colour}" stroke-width="1.2">{"".join(parts)}</g>'


def draw_table(name, status, cols, left, top, width, xs):
    height = HEADER + ROW * len(cols)
    r = 4
    out = [f'<rect x="{left}" y="{top}" width="{width}" height="{height}" rx="{r}" fill="{PANEL}"/>',
           f'<path d="M{left},{top + HEADER} V{top + r} Q{left},{top} {left + r},{top} H{left + width - r} '
           f'Q{left + width},{top} {left + width},{top + r} V{top + HEADER} Z" fill="{HEAD[status]}"/>',
           f'<text x="{left + PAD}" y="{top + 16}" fill="white" font-weight="700">{html.escape(name)}</text>']
    for i, (col, typ, flags, rough) in enumerate(cols):
        y = top + HEADER + ROW * i
        key = ("PK" if flags == "pk" else "UQ" if flags == "unique" else
               "FK" if flags.startswith(("fk:", "later:")) else "FK?" if flags.startswith("poly:") else "")
        if rough:
            out.append(f'<rect x="{left + 1}" y="{y}" width="{width - 2}" height="{ROW}" fill="{AMBER_BG}"/>')
        badge = f' <tspan fill="{AMBER_INK}" font-weight="700">{rough}</tspan>' if rough else ""
        out.append(f'<text x="{left + xs[0]}" y="{y + 12}" fill="{AMBER_INK if rough else INK}">'
                   f'{html.escape(col)}{badge}</text>')
        out.append(f'<text x="{left + xs[1]}" y="{y + 12}" fill="{MUTED}">{html.escape(typ)}</text>')
        if key:
            out.append(f'<text x="{left + xs[2]}" y="{y + 12}" fill="{MUTED}" font-size="9">{key}</text>')
    edge = (f'stroke="{LATER_INK}" stroke-dasharray="5 3"' if status == "later" else f'stroke="{LINE}"')
    out.append(f'<rect x="{left}" y="{top}" width="{width}" height="{height}" rx="{r}" fill="none" {edge}/>')
    return "<g>" + "".join(out) + "</g>"


def render(stem, model, tint, engine="dot", pos=None, labels=None):
    tables = {name: (status, cols) for ts in model.values() for name, status, cols in ts}
    sizes = {name: measure(name, cols) for name, (_status, cols) in tables.items()}
    centers, boxes, (width, height) = place(model, engine, pos, labels, sizes)
    rects = {}
    for name, (w, h, _xs) in sizes.items():
        cx, cy = centers[name]
        left, top = GRID * math.floor((cx - w / 2) / GRID), GRID * math.floor((cy - h / 2) / GRID)
        rects[name] = (left, top, left + w, top + h)
    width, height = snap(width) + 4 * GRID, snap(height) + 4 * GRID

    def row_y(name, col):
        index = [c[0] for c in tables[name][1]].index(col)
        return rects[name][1] + HEADER + ROW * index + ROW // 2

    router = Router(width, height, list(rects.values()))
    links_svg = []
    for s, col, t, t_col, kind in links(model):
        s_side, t_side = sides(rects[s], rects[t], s == t)
        sx, sy = rects[s][2] if s_side > 0 else rects[s][0], row_y(s, col)
        tx, ty = rects[t][2] if t_side > 0 else rects[t][0], row_y(t, t_col)
        a, b = (sx + s_side * STUB, sy), (tx + t_side * STUB, ty)
        cells = router.route((int(a[0] // GRID), int(a[1] // GRID)), 0 if s_side > 0 else 2,
                             (int(b[0] // GRID), int(b[1] // GRID)), 2 if t_side > 0 else 0)
        middle = [(gx * GRID, gy * GRID) for gx, gy in cells] if cells else [a, b]
        points = simplify([(sx, sy)] + middle + [(tx, ty)])
        colour, dash = {"fk": (MUTED, ""), "poly": (AMBER_INK, ' stroke-dasharray="6 4"'),
                        "later": (LATER_INK, ' stroke-dasharray="6 4"')}[kind]
        path = "M" + " L".join(f"{x:g},{y:g}" for x, y in points)
        parent = "one" if kind == "fk" and (s, col) in REQUIRED else "zero_or_one"
        # One group per line, with both of its marks, so hovering it lights up the whole link.
        links_svg.append(f'<g class="link"><title>{s}.{col} → {t}.{t_col}</title>'
                         f'<path class="hit" d="{path}" fill="none" stroke="#000" stroke-opacity="0" stroke-width="10" pointer-events="stroke"/>'
                         f'<path class="line" d="{path}" fill="none" stroke="{colour}" stroke-width="1.2"{dash}/>'
                         f'{mark(sx, sy, s_side, "many", colour)}{mark(tx, ty, t_side, parent, colour)}</g>')

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
             f'viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="11">',
             f'<rect width="100%" height="100%" fill="{BG}"/>']
    for bucket, (left, top, right, bottom) in boxes.items():
        parts.append(f'<rect x="{left}" y="{top}" width="{right - left}" height="{bottom - top}" rx="10" '
                     f'fill="{tint[bucket]}" stroke="{LINE}"/>'
                     f'<text x="{left + 12}" y="{top + 20}" fill="{INK}" font-family="Helvetica, sans-serif" '
                     f'font-size="13" font-weight="700">{bucket}</text>')
    for name, (cx, cy) in centers.items():
        if name.startswith("label:"):
            parts.append(f'<text x="{cx - 54}" y="{cy + 5}" fill="{MUTED}" font-family="Helvetica, sans-serif" '
                         f'font-size="13" font-weight="700">{name[len("label:"):]}</text>')
    # Lines never cross a table, so drawing them on top only puts them above the edges they touch.
    for name, (status, cols) in tables.items():
        left, top, right, _bottom = rects[name]
        parts.append(draw_table(name, status, cols, left, top, right - left, sizes[name][2]))
    parts += links_svg
    parts.append("</svg>")
    svg = "\n".join(parts)
    (IMAGES / f"{stem}.svg").write_text(svg)
    subprocess.run(["rsvg-convert", "-z", "1", "-o", str(IMAGES / f"{stem}.png"), str(IMAGES / f"{stem}.svg")],
                   check=True)
    return svg


if __name__ == "__main__":
    tables = load()
    write_relationships(tables)
    render("database-map", model(tables), TINT, engine="neato",
           pos={t: p for t, (_g, _s, p) in LAYOUT.items()}, labels=GROUP_LABELS)
    print(f"ok: {len(tables)} tables, relationships written, map drawn to {IMAGES.name}/")
