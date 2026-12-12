#!/usr/bin/python3
"""Read the outline, the keys, the parts and the labels on the front.

Usage: /usr/bin/python3 read_front.py BOARD.kicad_pcb OUTPUT.json

This script needs the Python of KiCad. It does not change the board.
"""
import json
import sys

import pcbnew

FRUITS = "loquat-fruits-front"
SWITCH = "PG1316S"
mm = pcbnew.ToMM
ERROR = pcbnew.FromMM(0.01)


def polygons(shape):
    """Each polygon is a list of rings. The first ring is the outline."""
    shape.Simplify()
    out = []
    for i in range(shape.OutlineCount()):
        rings = [shape.Outline(i)] + [shape.Hole(i, j)
                                      for j in range(shape.HoleCount(i))]
        out.append([[(mm(r.CPoint(k).x), mm(r.CPoint(k).y))
                     for k in range(r.PointCount())] for r in rings])
    return out


board = pcbnew.LoadBoard(sys.argv[1])
outline = pcbnew.SHAPE_POLY_SET()
if not board.GetBoardPolygonOutlines(outline, False):
    sys.exit("The board outline is not closed.")

keys, parts = [], pcbnew.SHAPE_POLY_SET()
labels, ink = pcbnew.SHAPE_POLY_SET(), pcbnew.SHAPE_POLY_SET()
items = list(board.GetDrawings())
for footprint in board.GetFootprints():
    # The fruits must not make room for themselves.
    if str(footprint.GetFPID().GetLibItemName()) == FRUITS:
        continue
    items += list(footprint.GraphicalItems()) + list(footprint.GetFields())
    if str(footprint.GetFPID().GetLibItemName()) == SWITCH:
        p = footprint.GetPosition()
        keys.append(dict(x=mm(p.x), y=mm(p.y),
                         angle=footprint.GetOrientation().AsDegrees()))
    else:
        footprint.BuildCourtyardCaches()
        parts.BooleanAdd(footprint.GetCourtyard(pcbnew.F_CrtYd))
    for pad in footprint.Pads():
        if pad.IsOnLayer(pcbnew.F_Cu) or pad.IsOnLayer(pcbnew.F_Mask):
            pad.TransformShapeToPolygon(parts, pcbnew.F_Cu, 0, ERROR,
                                        pcbnew.ERROR_OUTSIDE)

for item in items:
    if item.GetLayer() != pcbnew.F_SilkS:
        continue
    if hasattr(item, "IsVisible") and not item.IsVisible():
        continue
    # For a text, this is the box around the text.
    item.TransformShapeToPolygon(labels, pcbnew.F_SilkS, 0, ERROR,
                                 pcbnew.ERROR_OUTSIDE)
    if hasattr(item, "TransformTextToPolySet"):     # the letters
        item.TransformTextToPolySet(ink, 0, ERROR, pcbnew.ERROR_OUTSIDE)
    else:
        item.TransformShapeToPolygon(ink, pcbnew.F_SilkS, 0, ERROR,
                                     pcbnew.ERROR_OUTSIDE)

with open(sys.argv[2], "w") as f:
    json.dump(dict(outline=polygons(outline), keys=keys,
                   parts=polygons(parts), labels=polygons(labels),
                   ink=polygons(ink)), f)
print(f"Front: {len(keys)} keys")
