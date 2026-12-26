#!/usr/bin/python3
"""Read the outline, the holes and the back labels of a board.

Usage: /usr/bin/python3 read_board.py BOARD.kicad_pcb OUTPUT.json

This script needs the Python of KiCad. It does not change the board.
"""
import json
import sys

import pcbnew

PATTERN = "loquat-pattern-back"
mm = pcbnew.ToMM


def points(chain):
    return [(mm(chain.CPoint(i).x), mm(chain.CPoint(i).y))
            for i in range(chain.PointCount())]


def outlines(item, layer):
    """Outlines of an item. For a text, this is the box around the text."""
    s = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(s, layer, 0, pcbnew.FromMM(0.01),
                                 pcbnew.ERROR_OUTSIDE)
    return [points(s.Outline(i)) for i in range(s.OutlineCount())]


def letters(item):
    """Outlines of the letters of a text."""
    s = pcbnew.SHAPE_POLY_SET()
    item.TransformTextToPolySet(s, 0, pcbnew.FromMM(0.01),
                                pcbnew.ERROR_OUTSIDE)
    return [points(s.Outline(i)) for i in range(s.OutlineCount())]


board = pcbnew.LoadBoard(sys.argv[1])
shape = pcbnew.SHAPE_POLY_SET()
if not board.GetBoardPolygonOutlines(shape, False):
    sys.exit("The board outline is not closed.")
if shape.OutlineCount() != 1:
    sys.exit(f"The board has {shape.OutlineCount()} outlines. It must have 1.")

pads, items = [], list(board.GetDrawings())
for footprint in board.GetFootprints():
    # The pattern must not make room for itself.
    if str(footprint.GetFPID().GetLibItemName()) == PATTERN:
        continue
    items += list(footprint.GraphicalItems()) + list(footprint.GetFields())
    for pad in footprint.Pads():
        if not pad.IsOnLayer(pcbnew.B_Mask):
            continue
        layer = pcbnew.B_Cu if pad.IsOnLayer(pcbnew.B_Cu) else pcbnew.B_Mask
        drill, position = pad.GetDrillSize(), pad.GetPosition()
        pads.append(dict(shape=outlines(pad, layer), x=mm(position.x),
                         y=mm(position.y), drill=mm(max(drill.x, drill.y))))

labels = []
for item in items:
    if item.GetLayer() != pcbnew.B_SilkS:
        continue
    if hasattr(item, "IsVisible") and not item.IsVisible():
        continue
    box = outlines(item, pcbnew.B_SilkS)
    is_text = hasattr(item, "TransformTextToPolySet")
    labels.append(dict(box=box, ink=letters(item) if is_text else box))

with open(sys.argv[2], "w") as f:
    json.dump(dict(outer=points(shape.Outline(0)),
                   holes=[points(shape.Hole(0, i))
                          for i in range(shape.HoleCount(0))],
                   pads=pads, labels=labels), f)
print(f"Board: {shape.HoleCount(0)} cut-outs, {len(pads)} pads, "
      f"{len(labels)} labels on the back")
