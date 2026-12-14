"""Draw the outline (Edge.Cuts) of the main board.

usage: /usr/bin/python3 build_outline.py BOARD.kicad_pcb [OUT.kicad_pcb]

The script reads the footprint positions from the board, makes a smooth outline
around them, cuts the break slots and replaces all Edge.Cuts shapes of the board.
It does not move footprints. Without OUT, it writes to BOARD.
"""
import math
import os
import sys

import numpy as np
from matplotlib.path import Path
import pcbnew
from pcbnew import VECTOR2I, FromMM, ToMM

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import *                      # noqa: E402,F403
from keepin import keepin               # noqa: E402

# ---------------- settings (mm)
R_IN = 30.0          # radius of inside corners
R_IN_TP = 8.0        # radius of inside corners near the touchpad
TP_ZONE = 10.0       # the zone around the touchpad that uses R_IN_TP
TP_GAP = 1.0         # gap between the board and the touchpad
KEY_MARGIN = 1.2     # board around each keycap (16 x 16 mm)
KEY_R = 1.5          # corner radius of that area
BASE_R = 10.0        # first rounding of the base shape, before keycaps and parts are added back
EAR_ZONE = 12.0      # zone around H5 / H10 where the notch next to the thumbs is filled
DENT_ZONE = 9.0      # zone around H3 / H8 where small dents are filled
LIMIT_W = 206.8      # Legion Go limit is 207 x 130; 0.2 mm for the outline tolerance
SMOOTH_STEPS = 300   # plain smoothing steps of the edge line (removes kinks, rounds a little)
FAIR_STEPS = 600     # Taubin smoothing steps (removes kinks, keeps the size)
SLOT = 1.0           # width of the break slots

RS = pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS
ERR = FromMM(0.005)


# ---------------- polygon helpers (points in Ergogen coordinates)
def P(x, y):
    return VECTOR2I(FromMM(x + OX), FromMM(OY - y))


def chain(pts):
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for p in pts:
        ch.Append(P(*p))
    ch.SetClosed(True)
    ps = pcbnew.SHAPE_POLY_SET()
    ps.AddOutline(ch)
    return ps


def rect(x0, x1, y0, y1):
    return chain([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def disk(c, r, n=180):
    return chain([(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)])


def union(*polys):
    out = pcbnew.SHAPE_POLY_SET(polys[0])
    for p in polys[1:]:
        out.BooleanAdd(p)
    out.Simplify()
    return out


def minus(a, b):
    o = pcbnew.SHAPE_POLY_SET(a)
    o.BooleanSubtract(b)
    o.Simplify()
    return o


def inter(a, b):
    o = pcbnew.SHAPE_POLY_SET(a)
    o.BooleanIntersection(b)
    o.Simplify()
    return o


def inflate(ps, mm):
    o = pcbnew.SHAPE_POLY_SET(ps)
    o.Inflate(FromMM(mm), RS, ERR)
    o.Simplify()
    return o


def opening(ps, r):
    """rounds outside corners with radius r"""
    return inflate(inflate(ps, -r), r)


def closing(ps, r):
    """fills inside corners with radius r"""
    return inflate(inflate(ps, r), -r)


def near(ps, pt, tol=0.6):
    """the outlines of ps that come within tol mm of pt"""
    o = pcbnew.SHAPE_POLY_SET()
    for i in range(ps.OutlineCount()):
        one = pcbnew.SHAPE_POLY_SET()
        one.AddOutline(ps.Outline(i))
        if not inter(one, disk(pt, tol, 24)).IsEmpty():
            o.AddOutline(ps.Outline(i))
    return o


def pieces(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = pcbnew.SHAPE_POLY_SET()
        o.AddOutline(ps.COutline(i))
        for j in range(ps.HoleCount(i)):
            o.AddHole(ps.CHole(i, j))
        out.append(o)
    return out


def mirror_ps(ps):
    """mirror image about the board axis x = CX"""
    o = pcbnew.SHAPE_POLY_SET()
    mx = FromMM(CX + OX)

    def flip(ch):
        c2 = pcbnew.SHAPE_LINE_CHAIN()
        for k in range(ch.PointCount() - 1, -1, -1):
            c2.Append(VECTOR2I(2 * mx - ch.CPoint(k).x, ch.CPoint(k).y))
        c2.SetClosed(True)
        return c2
    for i in range(ps.OutlineCount()):
        one = pcbnew.SHAPE_POLY_SET()
        one.AddOutline(flip(ps.COutline(i)))
        for j in range(ps.HoleCount(i)):
            one.AddHole(flip(ps.CHole(i, j)))
        o.BooleanAdd(one)
    o.Simplify()
    return o


def poly_pts(ps):
    return [(ps.COutline(i).CPoint(k).x, ps.COutline(i).CPoint(k).y)
            for i in range(ps.OutlineCount()) for k in range(ps.COutline(i).PointCount())]


def hull_poly(pts):
    """convex hull of points in KiCad units"""
    pts = sorted(set(pts))

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in half(pts) + half(pts[::-1]):
        ch.Append(VECTOR2I(x, y))
    ch.SetClosed(True)
    ps = pcbnew.SHAPE_POLY_SET()
    ps.AddOutline(ch)
    return ps


def mpl_path(ps):
    verts, codes = [], []
    for i in range(ps.OutlineCount()):
        for ch in [ps.COutline(i)] + [ps.CHole(i, j) for j in range(ps.HoleCount(i))]:
            p = [(ch.CPoint(k).x / 1e6, ch.CPoint(k).y / 1e6) for k in range(ch.PointCount())]
            verts += p + [p[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(p) - 1) + [Path.CLOSEPOLY]
    return Path(np.array(verts), codes)


src = sys.argv[1]
dst = sys.argv[2] if len(sys.argv) > 2 else src
board = pcbnew.LoadBoard(src)
fp = {f.GetReference(): f for f in board.GetFootprints()}


def fp_pos(ref):
    p = fp[ref].GetPosition()
    return ergo((p.x / 1e6, p.y / 1e6))


# ---------------- base shape: hub and wings of the first board draft
# The wing edge next to the hub is 0.5 mm lower, so that it runs straight into the lower side of the hub slot.
d1 = (vl_top[0] - hub_corner[0], vl_top[1] - hub_corner[1])
d1 = (d1[0] / math.hypot(*d1), d1[1] / math.hypot(*d1))
n1 = (-d1[1], d1[0])                                        # points up, into the hub
hc_low = [(hub_corner[0] - 0.5 * n1[0], hub_corner[1] - 0.5 * n1[1])]
hc_low.append(mir(hc_low[0]))
BIG = 400
LEFT_HALF = rect(-BIG, CX, -BIG, BIG)
RIGHT_HALF = rect(CX, BIG, -BIG, BIG)


def wing_poly(m, half):
    pts = []
    for p in wing_local:
        q = w(*p)
        if p in (TOP_B, (25.2, 57.0)):
            q = (q[0] - 0.5 * n1[0], q[1] - 0.5 * n1[1])
        pts.append(m(q))
    return inter(chain(pts), half)


M = union(wing_poly(lambda p: p, LEFT_HALF), wing_poly(mir, RIGHT_HALF),
          rect(CX - HW, CX + HW, 60, HTOP))
assert M.OutlineCount() == 1 and M.HoleCount(0) == 0

# ---------------- areas that must stay on the board (both sides, so that the halves get the same shape)
KQ = keepin(board)
Q = pcbnew.SHAPE_POLY_SET()
for q in KQ.values():
    Q.BooleanAdd(q)
Q = inter(Q, M)
Q = union(Q, mirror_ps(Q))

# touchpad, Legion Go limit
tp_rect = rect(TP[0] - TP_W / 2, TP[0] + TP_W / 2, TP[1] - TP_H / 2, TP[1] + TP_H / 2)
TPR = 4.0
tp_keep = inflate(rect(TP[0] - TP_W / 2 + TPR - TP_GAP, TP[0] + TP_W / 2 - TPR + TP_GAP,
                       TP[1] - TP_H / 2 + TPR - TP_GAP, TP[1] + TP_H / 2 - TPR + TP_GAP), TPR)
tp_keep = union(tp_keep, inflate(tp_rect, 0.3))             # the exact touchpad corners too
tp_zone = rect(TP[0] - TP_W / 2 - TP_ZONE, TP[0] + TP_W / 2 + TP_ZONE, TP[1] - TP_H / 2 - TP_ZONE, APEX[1] + 2)
cut_key = [(-30, -30), (8.4, -30), (8.4, 8.4), (-30, 8.4)]  # the removable outer pinky key (SW1, SW42)
limit = rect(CX - LIMIT_W / 2, CX + LIMIT_W / 2, TOP_Y - 130.0, TOP_Y)
for m in (lambda p: p, mir):
    limit = union(limit, chain([m(w(*p)) for p in cut_key]))   # the removable keys may go past the limit


def keycap_area(i, margin):
    f = fp['SW%d' % i]
    c = f.GetPosition()
    a = -f.GetOrientation().AsRadians()
    r = min(KEY_R, 8.0 + margin)
    h = 8.0 + margin - r
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in ((-h, -h), (h, -h), (h, h), (-h, h)):
        ch.Append(VECTOR2I(int(c.x + FromMM(x * math.cos(a) - y * math.sin(a))),
                           int(c.y + FromMM(x * math.sin(a) + y * math.cos(a)))))
    ch.SetClosed(True)
    k = pcbnew.SHAPE_POLY_SET()
    k.AddOutline(ch)
    return inflate(k, r)


def keycap_areas():
    """keycap + KEY_MARGIN; a key whose area would pass the limit gets a smaller margin"""
    out, small = pcbnew.SHAPE_POLY_SET(), []
    for i in range(1, 43):
        m = KEY_MARGIN
        while True:
            k = keycap_area(i, m)
            if i in (1, 42) or m <= 0 or minus(k, limit).Area() < 1e6 * 1e-3:
                break
            m = round(m - 0.05, 3)
        if m < KEY_MARGIN:
            small.append('SW%d %.2f' % (i, m))
        out.BooleanAdd(k)
    out.Simplify()
    print('smaller keycap margin:', ', '.join(small) or 'none')
    return out


# ---------------- smooth shape
S0 = union(opening(M, BASE_R), Q)

# fill the notch next to H5 / H10 (between the wing and the thumb cluster):
# convex hull of the hole and the two nearest switches
for href in ('H5', 'H10'):
    hp = fp[href].GetPosition()
    sws = sorted((r for r in KQ if r.startswith('SW') and int(r[2:]) <= 42),
                 key=lambda r: (fp[r].GetPosition() - hp).EuclideanNorm())[:2]
    pts = poly_pts(inter(KQ[sws[0]], M)) + poly_pts(inter(KQ[sws[1]], M))
    pts += [(int(hp.x + FromMM(3.5) * math.cos(a / 36 * math.pi)), int(hp.y + FromMM(3.5) * math.sin(a / 36 * math.pi)))
            for a in range(72)]
    D = disk(fp_pos(href), EAR_ZONE)
    S0 = union(minus(S0, D), inter(union(opening(M, 5.0), inter(Q, M), hull_poly(pts)), D))

KC = inter(minus(keycap_areas(), tp_keep), limit)
S0 = union(S0, KC)
Q = union(Q, KC)


def close_keep(S, r):
    """closing, but without the fill in the inside corners where the hub meets a wing (the hub slot runs there)"""
    s1 = closing(S, r)
    fill = minus(s1, S)
    for p in hc_low:
        s1 = minus(s1, near(fill, p))
    return s1


# inside corners: R_IN, but only R_IN_TP near the touchpad, and nothing in the touchpad gap
S1 = minus(close_keep(S0, R_IN), union(minus(tp_zone, close_keep(S0, R_IN_TP)), minus(tp_keep, S0)))

# outside corners: each with the largest radius whose rounded-off piece does not touch Q
RADII = (30.0, 20.0, 12.0, 8.0, 5.0, 3.0, 2.0, 1.5, 1.0)
REM = {r: minus(S1, opening(S1, r)) for r in RADII}
WIN = 1.5                       # a corner is a bend of more than 10 degrees within +-1.5 mm of edge
corners = []
for i in range(S1.OutlineCount()):
    ch = S1.COutline(i)
    n = ch.PointCount()
    pts = [(ch.CPoint(k).x / 1e6, ch.CPoint(k).y / 1e6) for k in range(n)]
    area2 = sum(pts[k][0] * pts[(k + 1) % n][1] - pts[(k + 1) % n][0] * pts[k][1] for k in range(n))

    def ang_of(k):
        a_, b_ = pts[k % n], pts[(k + 1) % n]
        return math.atan2(b_[1] - a_[1], b_[0] - a_[0])

    def seglen(k):
        return math.dist(pts[k % n], pts[(k + 1) % n])
    turns = []
    for k in range(n):
        j, d = k - 1, 0.0
        while d < WIN and k - j < n:
            d += seglen(j)
            j -= 1
        l, d = k, 0.0
        while d < WIN and l - k < n:
            d += seglen(l)
            l += 1
        t = (ang_of(l - 1) - ang_of(j + 1) + math.pi) % (2 * math.pi) - math.pi
        turns.append(t if area2 > 0 else -t)
    for k in range(n):
        t = turns[k]
        if t > math.radians(10) and t >= turns[k - 1] and t > turns[(k + 1) % n]:
            corners.append((pts[k], t))
S2 = pcbnew.SHAPE_POLY_SET(S1)
for (x, y), phi in corners:
    if phi > math.radians(170):
        continue
    v = ergo((x, y))
    for r in RADII:
        c = near(inter(REM[r], disk(v, r * math.tan(phi / 2) + WIN + 0.1, 72)), v, WIN)
        if not c.IsEmpty() and inter(c, Q).IsEmpty():
            S2 = minus(S2, c)
            break
S = minus(close_keep(S2, R_IN_TP), minus(tp_keep, S0))

# fill small dents near the holes at the bottom of the wings
for href in ('H3', 'H8'):
    S = union(S, minus(hull_poly(poly_pts(inter(S, disk(fp_pos(href), DENT_ZONE)))), minus(tp_keep, S0)))


def smooth(S):
    """Smooth the edge line (point spacing 0.2 mm). A point does not move into Q, into the touchpad gap,
    past the limit, or within 8 mm of the hub corners."""
    blocked = mpl_path(Q)
    keep_out = mpl_path(minus(tp_keep, S0))
    inside = mpl_path(limit)
    pins = [kicad(p) for p in hc_low]
    out = pcbnew.SHAPE_POLY_SET()
    for i in range(S.OutlineCount()):
        ch = S.COutline(i)
        p = np.array([(ch.CPoint(k).x / 1e6, ch.CPoint(k).y / 1e6) for k in range(ch.PointCount())])
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(p, -1, 0) - p, axis=1))])
        n = int(t[-1] / 0.2)
        if n < 20:
            out.AddOutline(ch)
            continue
        u = np.linspace(0, t[-1], n, endpoint=False)
        pc = np.vstack([p, p[:1]])
        q = np.column_stack([np.interp(u, t, pc[:, 0]), np.interp(u, t, pc[:, 1])])
        pinned = np.zeros(n, bool)
        for c in pins:
            pinned |= np.linalg.norm(q - np.array(c), axis=1) < 8.0
        for it in range(SMOOTH_STEPS + FAIR_STEPS):
            f = 0.5 if (it < SMOOTH_STEPS or it % 2 == 0) else -0.53
            nq = q + f * ((np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2 - q)
            bad = pinned | blocked.contains_points(nq) | keep_out.contains_points(nq) | ~inside.contains_points(nq)
            q = np.where(bad[:, None], q, nq)
        c2 = pcbnew.SHAPE_LINE_CHAIN()
        for x, y in q:
            c2.Append(VECTOR2I(int(x * 1e6), int(y * 1e6)))
        c2.SetClosed(True)
        o = pcbnew.SHAPE_POLY_SET()
        o.AddOutline(c2)
        out.BooleanAdd(o)
    out.Simplify()
    return out


S = smooth(S)

# flat outer edge of the outer column, KEY_MARGIN from the keycaps, cut by the limit where it passes it
OUT_EDGE = -8.0 - KEY_MARGIN
strip = chain([w(*p) for p in ((OUT_EDGE, OUT_EDGE), (-5.0, OUT_EDGE), (-5.0, v_at_y(-5.0, TOP_Y) + 5),
                               (OUT_EDGE, v_at_y(OUT_EDGE, TOP_Y) + 5))])
S = union(S, inter(strip, limit))
D = disk(w(OUT_EDGE, v_at_y(OUT_EDGE, TOP_Y)), 10.0)     # its top end: round it where the parts allow
for r in (8.0, 6.0, 4.0, 3.0, 2.0):
    cut = inter(minus(S, opening(S, r)), D)
    if inter(cut, Q).IsEmpty():
        S = minus(S, cut)
        print('top corner of the outer edge: radius', r)
        break

S_left = inter(S, LEFT_HALF)
S = union(S_left, mirror_ps(S_left))                     # exact mirror image


# ---------------- break slots with bridges, and the cut-out at the V tip for the touchpad cable
def along(pts, s):
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        if s <= L:
            return (a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L)
        s -= L
    return pts[-1]


def plen(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def sub_path(pts, s0, s1):
    out, acc = [along(pts, s0)], 0
    for a, b in zip(pts, pts[1:]):
        acc += math.dist(a, b)
        if s0 < acc < s1:
            out.append(b)
    out.append(along(pts, s1))
    return out


def slot_poly(path):
    ps = pcbnew.SHAPE_POLY_SET()
    for a, b in zip(path, path[1:]):
        sh = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        sh.SetStart(P(*a))
        sh.SetEnd(P(*b))
        sh.SetWidth(FromMM(SLOT))
        sh.TransformShapeToPolygon(ps, pcbnew.Edge_Cuts, 0, ERR, pcbnew.ERROR_INSIDE)
    ps.Simplify()
    return ps


def ext(a, b, L):
    """the point L mm beyond a, away from b"""
    d = math.dist(a, b)
    return (a[0] + (a[0] - b[0]) * L / d, a[1] + (a[1] - b[1]) * L / d)


def spans(L, bridges):
    """slot pieces between the bridges (centre, width); the slot ends are round"""
    out, s0 = [], 0.0
    for c, wd in bridges:
        out.append((s0, c - wd / 2 - SLOT / 2))
        s0 = c + wd / 2 + SLOT / 2
    out.append((s0, L))
    return out


breaks = []
for m in (lambda p: p, mir):
    v = [m(hub_corner), m(vl_top), TIP]                  # hub / wing
    path = [ext(v[0], v[1], 1.5)] + v
    s1 = 1.5 + math.dist(v[0], v[1])
    breaks.append((path, spans(plen(path), [(s1 + 7.5, 12.6)])))
    k = [m(w(OUT_U, 8.4)), m(w(8.4, 8.4)), m(w(8.4, -9.0))]   # around the removable key
    path = [ext(k[0], k[1], 3.0)] + k + [ext(k[2], k[1], 3.0)]
    l1 = 8.4 - OUT_U
    breaks.append((path, spans(plen(path), [(3.0 + l1 / 2, 4.0), (3.0 + l1 + 17.4 / 2, 4.0)])))
path = [TIP, APEX, ext(APEX, TIP, 2 * R_IN_TP)]           # between the wings
breaks.append((path, spans(plen(path), [((3.0 + math.dist(TIP, APEX)) / 2, 5.0)])))
TRI_D, TRI_E = 9.4, 5.0
slots = chain([(TIP[0] - TRI_D * vd[0], TIP[1] - TRI_D * vd[1]), (TIP[0] + TRI_D * vd[0], TIP[1] - TRI_D * vd[1]),
               (CX, TIP[1] - TRI_E)])
for path, sp in breaks:
    for s0, s1 in sp:
        slots.BooleanAdd(slot_poly(sub_path(path, s0, s1)))
slots.Simplify()
total = minus(S, slots)
total = closing(opening(total, 1.0), 0.48)       # outside corners 1 mm, inside corners below half the slot width
for c in (hub_corner, mir(hub_corner)):          # 3 mm on the hub corners next to the hub slots
    D = disk(c, 6.0)
    total = union(minus(total, D), inter(opening(total, 3.0), D))
total = inter(total, limit)

# ---------------- report
legion = minus(minus(total, chain([w(*p) for p in cut_key])), chain([mir(w(*p)) for p in cut_key]))
lb = legion.BBox()
print('outlines %d, holes %d' % (total.OutlineCount(), total.HoleCount(0)))
print('Legion Go board: %.2f x %.2f mm (limit 207 x 130)' % (ToMM(lb.GetWidth()), ToMM(lb.GetHeight())))
print('full board: %.2f x %.2f mm' % (ToMM(total.BBox().GetWidth()), ToMM(total.BBox().GetHeight())))
print('board over the touchpad: %.2f mm2' % (inter(tp_rect, total).Area() / 1e12))
solid = pcbnew.SHAPE_POLY_SET()
for i in range(total.OutlineCount()):
    solid.AddOutline(total.COutline(i))
off = ['%s %.3f' % (r, minus(q, solid).Area() / 1e12) for r, q in sorted(KQ.items()) if minus(q, solid).Area() > 1e9]
print('parts partly off the board (mm2):', ', '.join(off) or 'none')

# ---------------- write: replace the board-level Edge.Cuts shapes with one polygon per outline
chains_out = []
for i in range(total.OutlineCount()):
    if abs(total.COutline(i).Area()) < 1e6 * 0.01:
        continue
    for ch in [total.COutline(i)] + [total.CHole(i, j) for j in range(total.HoleCount(i))]:
        chains_out.append([(ch.CPoint(k).x, ch.CPoint(k).y) for k in range(ch.PointCount())])
for d in list(board.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        board.Remove(d)
for pts_nm in chains_out:
    pts, last = [], None
    for x, y in pts_nm:                          # drop points closer than 0.02 mm
        if last is None or math.hypot(x - last[0], y - last[1]) > 20000:
            pts.append(VECTOR2I(x, y))
            last = (x, y)
    while len(pts) > 3 and math.hypot(pts[0].x - pts[-1].x, pts[0].y - pts[-1].y) <= 20000:
        pts.pop()
    s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(FromMM(0.1))
    s.SetFilled(False)
    c = pcbnew.SHAPE_LINE_CHAIN()
    for p in pts:
        c.Append(p)
    c.SetClosed(True)
    sp = pcbnew.SHAPE_POLY_SET()
    sp.AddOutline(c)
    s.SetPolyShape(sp)
    board.Add(s)

# pcbnew.SaveBoard rewrites the .kicad_pro file and drops its ERC section, so keep the old file
pro = os.path.splitext(dst)[0] + '.kicad_pro'
pro_old = open(pro, 'rb').read() if os.path.exists(pro) else None
pcbnew.SaveBoard(dst, board)
if pro_old is not None:
    open(pro, 'wb').write(pro_old)
print('saved', dst)
sys.stdout.flush()
os._exit(0)                                      # the pcbnew module can crash at normal exit
