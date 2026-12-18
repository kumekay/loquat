"""Geometry of the main board, in Ergogen coordinates (mm, y up).

These are the numbers that placed the footprints. The left wing is drawn in its
own frame (u, v) and turned by 42 degrees. The right wing is a mirror image.
"""
import math

OX, OY = 45.0, 165.0                 # Ergogen coordinates -> KiCad page: x + OX, OY - y
CX = 103.27                          # mirror axis of the board
TH = math.radians(42)
C, Sn = math.cos(TH), math.sin(TH)
K = 16.8                             # key pitch
TOP_Y = 125.9                        # top edge of the board (Legion Go limit)


def w(u, v):
    """left wing frame -> board"""
    return (u * C + v * Sn, 84 - u * Sn + v * C)


def v_at_y(u, y):
    """v where the line u = const reaches the board height y"""
    return (y - 84 + u * Sn) / C


def mir(p):
    return (2 * CX - p[0], p[1])


def kicad(p):
    return (p[0] + OX, OY - p[1])


def ergo(p):
    return (p[0] - OX, OY - p[1])


cols = [0, 0, 0.8 * K, 0.92 * K, 0.64 * K, 0.52 * K]             # column stagger
keys = [(c * K, cols[c] + r * K) for c in range(6) for r in range(3)]
keys += [(4 * K, cols[3] - 1.5 * K), (5 * K, cols[3] - 1.5 * K), (6 * K, cols[3] - 1.5 * K)]   # thumbs

TOP_A, TOP_B = (93.4, 59.2), (58.8, 62.0)                       # wing edge that faces the hub
OUT_U = -7.87                                                    # outer edge of the first board draft
CORNER = (OUT_U, v_at_y(OUT_U, TOP_Y))
CORNER2 = (0.0, v_at_y(0.0, TOP_Y))
HW, HTOP = 20.0, 124.0                                           # hub half width, hub top

# outline of the left wing in the first board draft
wing_local = [(OUT_U, -9.0), (8.4, -9.0), (24.0, -9.6), (31.0, -2.5), (41.0, -2.5), (51.5, -17.0),
              (57.8, -19.14), (110.2, -19.14), (110.2, -0.34), (93.4, -0.34),
              TOP_A, TOP_B, (25.2, 57.0), CORNER2, CORNER]

# the V where the wings meet the hub, and the points of the break slots
vl_top = w(*TOP_B)
_t = (CX - vl_top[0]) / (w(*TOP_A)[0] - vl_top[0])
TIP = (CX, vl_top[1] + _t * (w(*TOP_A)[1] - vl_top[1]))
vd = (TIP[0] - vl_top[0], TIP[1] - vl_top[1])
_l = math.hypot(*vd)
vd = (vd[0] / _l, vd[1] / _l)
_a, _b = w(*TOP_B), w(25.2, 57.0)
_t = (CX - HW - _a[0]) / (_b[0] - _a[0])
hub_corner = (CX - HW, _a[1] + _t * (_b[1] - _a[1]))
_bot = w(93.4, -0.34)
_t = (CX - _bot[0]) / (w(*TOP_A)[0] - _bot[0])
APEX = (CX, _bot[1] + _t * (w(*TOP_A)[1] - _bot[1]))

# touchpad (TPS43, 43 x 40 mm): 44 mm below the middle of the key clusters
_kc = [w(0, 2 * K), mir(w(0, 2 * K)), w(*keys[-1]), mir(w(*keys[-1]))]
TP = (sum(p[0] for p in _kc) / 4, sum(p[1] for p in _kc) / 4 - 44)
TP_W, TP_H = 43.0, 40.0
