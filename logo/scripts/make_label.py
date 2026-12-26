#!/usr/bin/python3
"""Make the footprint with the name and the link for the front.

Usage: /usr/bin/python3 make_label.py LIBRARY.pretty

This script needs the Python of KiCad. The footprint goes in the free area of
the left wing, between the holes H2 and H3. Its X axis is parallel to the keys.
"""
import sys

import pcbnew
from pcbnew import FromMM, VECTOR2I

NAME = "loquat-label-front"
X, Y, ANGLE = 77.11, 112.08, -42.0  # position of the footprint on the board

# The lines of text, centered on the footprint origin. Values in mm.
TEXTS = (  # text, center line, letter height, line width
    ("LOQUAT", -1.5, 3.2, 0.45),
    ("kumekay.com/loquat", 2.4, 1.2, 0.18),
)

footprint = pcbnew.FOOTPRINT(None)
footprint.SetFPID(pcbnew.LIB_ID("loquat", NAME))
footprint.SetReference("LABEL")
footprint.SetValue(NAME)
footprint.SetLibDescription(
    "Name and link for the front silkscreen. Place it at "
    f"X {X:g} mm, Y {Y:g} mm, angle {ANGLE:g}.")
footprint.SetBoardOnly(True)
footprint.SetExcludedFromPosFiles(True)
footprint.SetExcludedFromBOM(True)
footprint.SetAllowMissingCourtyard(True)
for field in (footprint.Reference(), footprint.Value()):
    field.SetLayer(pcbnew.F_Fab)
    field.SetVisible(False)

for text, y, height, width in TEXTS:
    item = pcbnew.PCB_TEXT(footprint)
    item.SetText(text)
    item.SetLayer(pcbnew.F_SilkS)
    item.SetTextSize(VECTOR2I(FromMM(height), FromMM(height)))
    item.SetTextThickness(FromMM(width))
    item.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_CENTER)
    item.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    item.SetKeepUpright(False)
    item.SetPosition(VECTOR2I(0, FromMM(y)))
    footprint.Add(item)

pcbnew.FootprintSave(sys.argv[1], footprint)
print(f"Footprint: {NAME}")
