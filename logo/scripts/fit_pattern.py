# /// script
# requires-python = ">=3.12"
# dependencies = ["shapely==2.2.0"]
# ///
"""Fit the pattern to the back of the board, and draw two previews.

Usage: uv run fit_pattern.py BUILD_FOLDER

The script reads board.json from the folder. It writes pattern.json for the
footprint, and preview.svg and preview-green-leaves.svg.
"""
import json
import sys

from shapely import affinity
from shapely.geometry import MultiPoint, Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

import loquat
from loquat import polygons, svg_path

# Clear distance from the pattern to the board edge, pads and labels, in mm.
EDGE, PAD, LABEL = 0.5, 0.25, 0.5

# The colors come from a photo of a yellow board. Yellow looks olive where no
# copper is below it.
OLIVE, YELLOW, WHITE, METAL = "#8f7d10", "#eca60c", "#f6f4ea", "#d9d6cc"

folder = sys.argv[1]
data = json.load(open(f"{folder}/board.json"))
board = Polygon(data["outer"], data["holes"]).buffer(0)
drills = unary_union([Point(p["x"], p["y"]).buffer(p["drill"] / 2)
                      for p in data["pads"]])
pads = unary_union([drills] + [Polygon(q) for p in data["pads"]
                               for q in p["shape"] if len(q) > 2])
boxes = unary_union([MultiPoint([q for o in label["box"] for q in o])
                     .minimum_rotated_rectangle for label in data["labels"]
                     if sum(map(len, label["box"])) > 2])
# The larger distance and the step back also clear the space between labels.
boxes = boxes.buffer(LABEL + 1.3).buffer(-1.3)
region = board.buffer(-EDGE).difference(
    unary_union([pads.buffer(PAD), boxes]))
x0, y0, x1, y1 = board.bounds


def mirror(g):
    """Change between the view from the back and the page of KiCad."""
    return affinity.translate(affinity.scale(g, -1, 1, origin=(0, 0)), x1, y0)


art, leaves = loquat.pattern()
inside, out = prep(region), []
for g in loquat.repeat(art, 0, 0, x1 - x0, y1 - y0):
    g = mirror(g)
    if not inside.intersects(g):
        continue
    if not inside.contains(g):
        g = g.intersection(region).buffer(-0.085).buffer(0.085)
    out += [q for q in polygons(g.simplify(0.012).buffer(0)) if q.area > 0.3]

with open(f"{folder}/pattern.json", "w") as f:
    json.dump([dict(outer=list(q.exterior.coords)[:-1],
                    holes=[list(r.coords)[:-1] for r in q.interiors])
               for q in out], f)
print(f"Pattern: {len(out)} shapes, {sum(q.area for q in out) / board.area:.0%}"
      " of the back is white")

# Previews --------------------------------------------------------------------
openings = unary_union([g for g in map(mirror, loquat.repeat(
    leaves, 0, 0, x1 - x0, y1 - y0)) if g.intersects(board)])
openings = openings.intersection(board.buffer(-0.6)).difference(
    pads.buffer(0.3))
copper = board.buffer(-EDGE).difference(drills.buffer(0.4))
text = unary_union([Polygon(q).buffer(0) for label in data["labels"]
                    for q in label["ink"] if len(q) > 2])


def preview(name, copper):
    def layer(color, shapes):
        d = "".join(svg_path(affinity.translate(affinity.scale(
            g, -1, 1, origin=(0, 0)), x1, -y0)) for g in shapes)
        return f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>'
    with open(f"{folder}/{name}.svg", "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 '
                f'{x1 - x0 + 6:.2f} {y1 - y0 + 6:.2f}">'
                + layer(OLIVE, [board]) + layer(YELLOW, [copper])
                + layer(METAL, [pads]) + layer(WHITE, out + [text])
                + layer("#fff", [drills]) + "</svg>")


preview("preview", copper)
preview("preview-green-leaves", copper.difference(openings))
