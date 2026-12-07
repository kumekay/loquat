#!/usr/bin/python3
"""Make the footprint of the pattern.

Usage: /usr/bin/python3 make_footprint.py PATTERN.json LIBRARY.pretty

This script needs the Python of KiCad.
"""
import json
import sys

import pcbnew

NAME = "loquat-pattern-back"
X, Y = 150.0, 100.0   # position of the footprint on the board, mm


def chain(points):
    c = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in points:
        c.Append(pcbnew.VECTOR2I(pcbnew.FromMM(x - X), pcbnew.FromMM(y - Y)))
    c.SetClosed(True)
    return c


footprint = pcbnew.FOOTPRINT(None)
footprint.SetFPID(pcbnew.LIB_ID("loquat", NAME))
footprint.SetReference("PATTERN")
footprint.SetValue(NAME)
footprint.SetLibDescription("Loquat pattern for the back silkscreen. Place it "
                            f"at X {X:g} mm, Y {Y:g} mm, angle 0.")
footprint.SetBoardOnly(True)
footprint.SetExcludedFromPosFiles(True)
footprint.SetExcludedFromBOM(True)
footprint.SetAllowMissingCourtyard(True)
for field in (footprint.Reference(), footprint.Value()):
    field.SetLayer(pcbnew.B_Fab)
    field.SetVisible(False)

count = 0
for polygon in json.load(open(sys.argv[1])):
    shape = pcbnew.SHAPE_POLY_SET()
    shape.AddOutline(chain(polygon["outer"]))
    for hole in polygon["holes"]:
        shape.AddHole(chain(hole))
    # KiCad files cannot store holes. Fracture() connects them to the outline.
    shape.Fracture()
    for i in range(shape.OutlineCount()):
        outline = pcbnew.SHAPE_POLY_SET()
        outline.AddOutline(shape.Outline(i))
        item = pcbnew.PCB_SHAPE(footprint, pcbnew.SHAPE_T_POLY)
        item.SetPolyShape(outline)
        item.SetLayer(pcbnew.B_SilkS)
        item.SetFilled(True)
        item.SetWidth(0)
        footprint.Add(item)
        count += 1
pcbnew.FootprintSave(sys.argv[2], footprint)
print(f"Footprint: {NAME}, {count} shapes")
