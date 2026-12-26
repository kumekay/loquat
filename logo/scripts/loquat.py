# /// script
# requires-python = ">=3.12"
# dependencies = ["shapely==2.2.0"]
# ///
"""Draw the loquat logo and one tile of the loquat pattern.

Usage: uv run loquat.py OUTPUT_FOLDER

The shapes use drawing units. S converts drawing units to mm.
"""
import math
import random
import sys

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

OUTLINE = 2.5 * 1.15   # outline of the fruit, drawing units
SPLIT = 2.4            # gap between the seeds, drawing units
S = 0.125              # mm per drawing unit in the pattern
GAP = 0.40             # gap around a shape that lies in front, mm
TILE = 42.0            # size of the pattern tile, mm
SCALE = 0.80           # size of the fruits and leaves in the tile
SEED = 2               # another number gives another arrangement

# The fruit: center, half width, half height and tilt.
F = dict(cx=44, cy=63, a=28, b=34, angle=12)

# The seeds as fractions of the fruit: x, y, half width, half height, tilt.
# The first seed is in front.
SEED_SHAPES = ((-0.23, -0.15, 0.32, 0.39, 14), (0.28, -0.05, 0.31, 0.40, -12),
               (-0.02, 0.36, 0.36, 0.26, 4))


# Basic shapes ----------------------------------------------------------------
def join(*shapes):
    return unary_union([g for g in shapes if g is not None and not g.is_empty])


def polygons(g):
    return [p for p in getattr(g, "geoms", [g])
            if p.geom_type == "Polygon" and not p.is_empty]


def quad(p0, p1, p2, s):
    u = 1 - s
    return (u * u * p0[0] + 2 * u * s * p1[0] + s * s * p2[0],
            u * u * p0[1] + 2 * u * s * p1[1] + s * s * p2[1])


def quad_tangent(p0, p1, p2, s):
    dx = 2 * (1 - s) * (p1[0] - p0[0]) + 2 * s * (p2[0] - p1[0])
    dy = 2 * (1 - s) * (p1[1] - p0[1]) + 2 * s * (p2[1] - p1[1])
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def curve(p0, p1, p2, s0=0.0, s1=1.0, n=60):
    return [quad(p0, p1, p2, s0 + (s1 - s0) * i / n) for i in range(n + 1)]


def stroke(points, width):
    return LineString(points).buffer(width / 2, 24, cap_style=1, join_style=1)


def ring(shape, width):
    """Outline that grows inward, so the outer shape stays the same."""
    return shape.difference(shape.buffer(-width))


def egg(cx, cy, a, b, k, angle=0.0):
    """Egg with the wide end down."""
    n = 160
    points = []
    for i in range(n):
        t = 2 * math.pi * i / n
        points.append((cx + a * math.cos(t) * (1 + k * math.sin(t)),
                       cy + b * math.sin(t)))
    return affinity.rotate(Polygon(points), angle, origin=(cx, cy))


def star(cx, cy, r_out, r_in, squash, angle):
    points = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        t = math.pi * i / 5 - math.pi / 2
        points.append((cx + r * math.cos(t), cy + r * math.sin(t) * squash))
    return affinity.rotate(Polygon(points), angle, origin=(cx, cy))


def local(e, x, y):
    """Point in an egg. x and y go from -1 to 1."""
    p = affinity.rotate(Point(e["cx"] + x * e["a"], e["cy"] + y * e["b"]),
                        e["angle"], origin=(e["cx"], e["cy"]))
    return p.x, p.y


def arc(e, r, start, stop):
    return [local(e, r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
            for t in range(start, stop, 3)]


def finish(art):
    """Fill gaps below 1.4 and remove lines below 1.7 drawing units."""
    return art.buffer(0.7, 24).buffer(-1.55, 24).buffer(0.85, 24).buffer(0)


# The fruit -------------------------------------------------------------------
def turn(g):
    return affinity.rotate(g, F["angle"], origin=(F["cx"], F["cy"]))


def make_body():
    """Cut fruit with a small dent at the flower end."""
    cx, cy, a, b = F["cx"], F["cy"], F["a"], F["b"]
    g = egg(cx, cy, a, b, 0.10)
    dent = affinity.scale(Point(cx, cy + b + 0.6).buffer(1, 32), 5.0, 3.6)
    return turn(g.difference(dent).buffer(-3.2, 32).buffer(5.2, 32)
                .buffer(-2, 32))


def make_seeds():
    out, eggs, front = [], [], None
    for x, y, w, h, angle in SEED_SHAPES:
        e = dict(cx=F["cx"] + x * F["a"], cy=F["cy"] + y * F["b"],
                 a=w * F["a"], b=h * F["b"], angle=angle)
        seed = egg(e["cx"], e["cy"], e["a"], e["b"], 0.08, angle)
        visible = seed if front is None else seed.difference(
            front.buffer(SPLIT)).buffer(-1.7, 24).buffer(1.7, 24)
        front = seed if front is None else front.union(seed)
        out.append(turn(visible))
        eggs.append(e)
    return out, eggs


BODY = make_body()
SEEDS, SEED_EGGS = make_seeds()
TOP = local(F, 0, -0.98)
STEM = (TOP, (TOP[0] + 1, TOP[1] - 8), (TOP[0] + 6, TOP[1] - 16))


def logo():
    highlight = turn(LineString(arc(SEED_EGGS[0], 0.6, 196, 246)))
    highlight = stroke(list(highlight.coords), 2.0)
    return finish(join(ring(BODY, OUTLINE), SEEDS[0].difference(highlight),
                       *SEEDS[1:], stroke(curve(*STEM), OUTLINE + 0.4)))


# Parts of the pattern: each one is a pair of silhouette and art, in mm ---------
def to_mm(g, origin=(F["cx"], F["cy"])):
    g = affinity.translate(g, -origin[0], -origin[1])
    return affinity.scale(g, S, S, origin=(0, 0)).simplify(0.006)


def place(g, x, y, rotation, flip):
    if flip:
        g = affinity.scale(g, -1, 1, origin=(0, 0))
    return affinity.translate(affinity.rotate(g, rotation, origin=(0, 0)), x, y)


def make_fruits():
    body = turn(egg(F["cx"], F["cy"], F["a"], F["b"], 0.10))
    x, y = local(F, 0.02, 0.58)
    flower_end = star(x, y, 8.2, 3.9, 0.8, F["angle"]).buffer(0.4)
    highlight = stroke(arc(F, 0.64, 196, 246), 3.0)
    stem = stroke(curve(STEM[0], STEM[1], (STEM[2][0] - 1.5, STEM[2][1] + 4)),
                  OUTLINE + 0.6)
    art = dict(
        solid=join(body.difference(join(flower_end, highlight)), stem),
        line=join(ring(body, OUTLINE + 0.2), flower_end, highlight, stem))
    return {k: (to_mm(join(body, stem)), to_mm(finish(g)))
            for k, g in art.items()}


class Leaf:
    def __init__(self, length, width, bend):
        self.q = ((0, 0), (length * 0.5, -bend), (length, 0))
        self.width, self.a, self.b = width, 0.95, 0.9
        a, b = self.a, self.b
        self.norm = (a / (a + b)) ** a * (b / (a + b)) ** b
        n = 300
        middle = [quad(*self.q, i / n) for i in range(n + 1)]
        halves = [Polygon(middle + [self.edge(i / n, side)
                                    for i in range(n, -1, -1)]).buffer(0)
                  for side in (1, -1)]
        self.body = join(*[h.buffer(0.01) for h in halves])

    def edge(self, s, side, k=1.0):
        x, y = quad(*self.q, s)
        tx, ty = quad_tangent(*self.q, s)
        t = min(max(s, 0), 1)
        w = self.width / 2 * t ** self.a * (1 - t) ** self.b / self.norm * k
        return x - ty * w * side, y + tx * w * side

    def rib(self, s0, s1, width):
        return stroke(curve(*self.q, s0, s1), width)

    def veins(self, starts, width, k):
        out = []
        for s in starts:
            for side in (1, -1):
                out.append(stroke(curve(
                    quad(*self.q, s), self.edge(s + 0.12 * 0.4, side, 0.5 * k),
                    self.edge(s + 0.12, side, k), n=20), width))
        return join(*out)


def make_leaf(length, width, bend):
    leaf = Leaf(length, width, bend)
    n = max(3, round(length / 21))
    starts = [0.16 + 0.54 * i / (n - 1) for i in range(n)]
    art = dict(
        solid=leaf.body.difference(join(leaf.rib(0.07, 0.90, 2.7),
                                        leaf.veins(starts, 2.4, 0.70))),
        line=join(ring(leaf.body, OUTLINE), join(
            leaf.rib(0, 0.90, 2.6), leaf.veins(starts[:-1], 2.2, 0.62))
            .intersection(leaf.body)))
    origin = (length / 2, -bend / 2)
    return {k: (to_mm(leaf.body, origin), to_mm(finish(g), origin))
            for k, g in art.items()}


FRUITS = make_fruits()
LEAVES = [make_leaf(96, 36, 16), make_leaf(78, 33, 10), make_leaf(62, 29, 12)]
OTHER = {"solid": "line", "line": "solid"}


# The pattern -----------------------------------------------------------------
class Tile:
    """A square that repeats. Shapes go in from front to back."""

    def __init__(self, size, rnd):
        self.size, self.rnd = size, rnd
        self.area = box(-15.0, -15.0, size + 15.0, size + 15.0)
        self.front = {"solid": None, "line": None}
        self.out = []      # the art
        self.leaves = []   # the leaf areas, for openings in the copper

    def covered(self):
        return join(*self.front.values())

    def free(self):
        return box(0, 0, self.size, self.size).difference(self.covered())

    def copies(self, g):
        t = self.size
        c = [affinity.translate(g, dx, dy) for dx in (-t, 0, t)
             for dy in (-t, 0, t)]
        return unary_union([q.intersection(self.area) for q in c
                            if q.intersects(self.area)])

    def tone(self, silhouette):
        """The tone that differs from the shapes that touch this one."""
        touch = {k: 0 if g is None
                 else silhouette.buffer(0.5).intersection(g).area
                 for k, g in self.front.items()}
        d = touch["solid"] - touch["line"]
        if abs(d) < 1:
            return self.rnd.choice(("solid", "line"))
        return "line" if d > 0 else "solid"

    def add(self, tone, silhouette, art, is_leaf):
        covered = self.covered()
        if not covered.is_empty:
            # Keep only the parts that a person can recognize.
            seen = silhouette.difference(covered.buffer(GAP))
            art = art.intersection(join(*[
                q for q in polygons(seen)
                if q.area > 3.2 and not q.buffer(-0.7).is_empty]))
        art = art.buffer(-0.12).buffer(0.12)
        self.out += [p for p in polygons(art) if p.area > 0.32]
        if is_leaf:
            g = silhouette.buffer(-0.2)
            g = g if covered.is_empty else g.difference(covered.buffer(GAP))
            self.leaves += [q for q in polygons(g.buffer(-0.2).buffer(0.2))
                            if q.area > 1.5]
        c = self.copies(silhouette)
        c = c if covered.is_empty else c.difference(covered)
        g = self.front[tone]
        self.front[tone] = c if g is None else g.union(c)


def add_fruits(tile, count):
    """Add pairs of fruits. The second fruit is behind the first one."""
    rnd, size = tile.rnd, tile.size
    centers, made = [], 0
    while made < count:
        best = None
        for _ in range(30):
            x, y = rnd.uniform(0, size), rnd.uniform(0, size)
            d = min((math.hypot((x - a + size / 2) % size - size / 2,
                                (y - b + size / 2) % size - size / 2)
                     for a, b in centers), default=99)
            if best is None or d > best[0]:
                best = (d, x, y)
        _, x, y = best
        side = rnd.choice((-1, 1))
        pair = [(x - side * 2.7, y, side * 8),
                (x + side * 2.9, y + 1.5, -side * 18)]
        # Tilt the pair, so that the fruits do not make rows.
        tilt = rnd.uniform(-55, 55)
        first = rnd.choice(("solid", "line"))
        for tone, (px, py, rotation) in zip((first, OTHER[first]), pair):
            if made >= count:
                break
            px, py = affinity.rotate(Point(px, py), tilt,
                                     origin=(x, y)).coords[0]
            silhouette, art = FRUITS[tone]
            rotation = rotation + tilt * 0.45 + rnd.uniform(-10, 10)
            s = place(silhouette, px, py, rotation, False)
            covered = tile.covered()
            if (not covered.is_empty
                    and s.intersection(covered).area > 0.42 * s.area):
                continue
            tile.add(tone, s, place(art, px, py, rotation, False), False)
            made += 1
        centers.append((x, y))


def add_leaves(tile):
    """Add leaves behind the other shapes until no large hole is left."""
    rnd = tile.rnd
    for _ in range(160):
        spots = polygons(tile.free().buffer(-1.15))
        if not spots:
            break
        covered = tile.covered()
        best = None
        for _ in range(70):
            spot = max(rnd.sample(spots, min(3, len(spots))),
                       key=lambda q: q.area)
            c = spot.representative_point()
            x = c.x + rnd.uniform(-3.2, 3.2)
            y = c.y + rnd.uniform(-3.2, 3.2)
            leaf = rnd.choices(LEAVES, (4, 4, 2))[0]
            where = (x, y, rnd.uniform(0, 360), rnd.random() < 0.5)
            s = place(leaf["solid"][0], *where)
            if not s.intersects(spot):
                continue
            visible = s.difference(covered)
            largest = max((q.area for q in polygons(visible)), default=0)
            score = largest * (1 - 0.8 * abs(visible.area / s.area - 0.70))
            if best is None or score > best[0]:
                best = (score, leaf, where, s)
        if best is None:
            continue
        _, leaf, where, s = best
        tone = tile.tone(s)
        tile.add(tone, s, place(leaf[tone][1], *where), True)


def pattern():
    """Return the art and the leaf areas of one tile, in mm."""
    size = TILE / SCALE
    tile = Tile(size, random.Random(SEED))
    add_fruits(tile, round(14 * (size / 42) ** 2))
    add_leaves(tile)
    return [[affinity.scale(g, SCALE, SCALE, origin=(0, 0)) for g in shapes]
            for shapes in (tile.out, tile.leaves)]


def repeat(shapes, x0, y0, x1, y1):
    """Copies of the tile that cover an area."""
    for a in range(math.floor(x0 / TILE) - 1, math.ceil(x1 / TILE) + 1):
        for b in range(math.floor(y0 / TILE) - 1, math.ceil(y1 / TILE) + 1):
            for g in shapes:
                yield affinity.translate(g, a * TILE, b * TILE)


# SVG -------------------------------------------------------------------------
def svg_path(g, digits=3):
    out = []
    for p in polygons(g):
        for r in (p.exterior, *p.interiors):
            out.append("M" + "L".join(f"{x:.{digits}f} {y:.{digits}f}"
                                      for x, y in list(r.coords)[:-1]) + "Z")
    return "".join(out)


def svg(title, path, size_mm, view):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{size_mm[0]}mm" height="{size_mm[1]}mm" '
            f'viewBox="0 0 {view[0]} {view[1]}">\n  <title>{title}</title>\n'
            f'  <path fill="#000" fill-rule="evenodd" d="{path}"/>\n</svg>\n')


def logo_svg(height_mm=15):
    g = logo()
    x0, y0, x1, y1 = g.bounds
    width_mm = height_mm * (x1 - x0) / (y1 - y0)
    g = g.simplify(0.02)
    x0, y0, x1, y1 = g.bounds
    w, h = x1 - x0, y1 - y0
    k = width_mm / w
    return svg("Loquat", svg_path(affinity.translate(g, -x0, -y0), 2),
               (f"{w * k:.2f}", f"{h * k:.2f}"), (f"{w:.2f}", f"{h:.2f}"))


def pattern_svg():
    frame = box(0, 0, TILE, TILE)
    shapes, _ = pattern()
    g = unary_union([q.intersection(frame)
                     for q in repeat(shapes, 0, 0, TILE, TILE)
                     if q.intersects(frame)])
    size = (f"{TILE:.3f}", f"{TILE:.3f}")
    return svg("Loquat pattern", svg_path(g), size, size)


if __name__ == "__main__":
    folder = sys.argv[1]
    for name, text in (("logo", logo_svg()), ("pattern-dense", pattern_svg())):
        with open(f"{folder}/{name}.svg", "w") as f:
            f.write(text)
