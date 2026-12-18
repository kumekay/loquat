"""Areas of each footprint that must stay on the board."""
import math
import pcbnew
from pcbnew import FromMM


def keepin(board, pad_margin=0.5):
    """Per footprint: pads + pad_margin, courtyards, and for the switches the body + 0.5 mm."""
    parts = {}
    for f in board.GetFootprints():
        ps = pcbnew.SHAPE_POLY_SET()
        f.BuildCourtyardCaches()
        for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            ps.BooleanAdd(f.GetCourtyard(layer))
        for p in f.Pads():
            for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
                if p.IsOnLayer(layer):
                    p.TransformShapeToPolygon(ps, layer, FromMM(pad_margin), FromMM(0.005), pcbnew.ERROR_OUTSIDE)
                    break
        ref = f.GetReference()
        if ref.startswith('SW') and int(ref[2:]) <= 42:     # switch body 13.5 x 13 mm, + 0.5 mm
            a = -f.GetOrientation().AsRadians()
            c = f.GetPosition()
            ch = pcbnew.SHAPE_LINE_CHAIN()
            for x, y in ((-7.25, -7.0), (7.25, -7.0), (7.25, 7.0), (-7.25, 7.0)):
                ch.Append(pcbnew.VECTOR2I(int(c.x + FromMM(x * math.cos(a) - y * math.sin(a))),
                                          int(c.y + FromMM(x * math.sin(a) + y * math.cos(a)))))
            ch.SetClosed(True)
            ps.AddOutline(ch)
        ps.Simplify()
        parts[ref] = ps
    return parts
