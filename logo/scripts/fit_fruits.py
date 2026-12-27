# /// script
# requires-python = ">=3.12"
# dependencies = ["shapely==2.2.0"]
# ///
"""Put small loquats in the free areas of the front, and draw a preview.

Usage: uv run fit_fruits.py BUILD_FOLDER

The script reads front.json from the folder. It writes fruits.json for the
footprint, and front-preview.svg.
"""
import json
import random
import sys

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep

import loquat
from loquat import polygons, svg_path

# Clear distance from the fruits to other things, in mm. The keycaps are
# 16 x 16 mm. The fruits go only where the keycaps do not cover the board.
EDGE, KEYCAP, PART, LABEL = 0.5, 0.3, 0.4, 1.0
GAP = 4.0                # smallest distance between two fruits, mm
SIZE = (0.52, 0.64)      # size of a fruit, relative to the back pattern
TILT = 35                # largest tilt of a fruit, degrees
COUNT = 40               # largest number of fruits
TRIES = 20000            # random positions tested for each fruit
SEED = 3                 # another number gives another arrangement

WHITE, YELLOW, GRAY, METAL = "#f6f4ea", "#eca60c", "#d8d8d8", "#c9c3b0"

folder = sys.argv[1]
data = json.load(open(f"{folder}/front.json"))


def shape(rings_list):
    return unary_union([Polygon(r[0], r[1:]).buffer(0) for r in rings_list])


board, parts, labels, ink = (shape(data[k])
                             for k in ("outline", "parts", "labels", "ink"))
keys = unary_union([affinity.translate(affinity.rotate(
    box(-8, -8, 8, 8), -k["angle"], origin=(0, 0)), k["x"], k["y"])
    for k in data["keys"]])
region = board.buffer(-EDGE).difference(unary_union(
    [keys.buffer(KEYCAP), parts.buffer(PART), labels.buffer(LABEL)]))


def put(g, x, y, angle, size, flip):
    g = affinity.scale(g, -size if flip else size, size, origin=(0, 0))
    return affinity.translate(affinity.rotate(g, angle, origin=(0, 0)), x, y)


# Each new fruit goes to the free place that is farthest from the others.
rnd, inside = random.Random(SEED), prep(region)
silhouette, art = loquat.FRUITS["line"]
x0, y0, x1, y1 = region.bounds
placed, out = [], []
for _ in range(COUNT):
    best = None
    for _ in range(TRIES):
        place = (rnd.uniform(x0, x1), rnd.uniform(y0, y1),
                 rnd.uniform(-TILT, TILT), rnd.uniform(*SIZE),
                 rnd.random() < 0.5)
        s = put(silhouette, *place)
        if not inside.contains(s):
            continue
        d = min((s.distance(q) for q in placed), default=99)
        if d >= GAP and (best is None or d > best[0]):
            best = (d, s, place)
    if best is None:
        break
    placed.append(best[1])
    out += polygons(put(art, *best[2]))

with open(f"{folder}/fruits.json", "w") as f:
    json.dump([dict(outer=list(q.exterior.coords)[:-1],
                    holes=[list(r.coords)[:-1] for r in q.interiors])
               for q in out], f)
print(f"Fruits: {len(placed)} on the front")

# Preview: the keycaps are gray, because they cover the board.
bx0, by0, bx1, by1 = board.bounds


def layer(color, shapes):
    d = "".join(svg_path(affinity.translate(g, -bx0, -by0)) for g in shapes)
    return f'<path fill="{color}" fill-rule="evenodd" d="{d}"/>'


with open(f"{folder}/front-preview.svg", "w") as f:
    f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 '
            f'{bx1 - bx0 + 6:.2f} {by1 - by0 + 6:.2f}">'
            + layer(YELLOW, [board]) + layer(METAL, [parts])
            + layer(WHITE, [ink] + out) + layer(GRAY, [keys]) + "</svg>")
