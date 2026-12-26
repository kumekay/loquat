#!/usr/bin/python3
"""Build the mouse key board: outline, holes, 3 Alps SKQG buttons, the 4-hole row, tracks and GND fill.

Run with /usr/bin/python3 (it has the pcbnew module). Close the board in KiCad first.
The script removes everything on the board and draws it again from the settings below.
"""
import math
import os

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(HERE)
BOARD = os.path.join(PROJECT, "mousekeys.kicad_pcb")
PRO = os.path.join(PROJECT, "mousekeys.kicad_pro")
KICAD_FP = "/usr/share/kicad/footprints"

# Settings, in mm. The board center is at (CX, CY).
CX, CY = 100.0, 100.0
PITCH = 21.0          # key center to key center
HOLE_X = 7.5          # outer key center to the holes
HOLE_DY = 6.0         # distance between the 2 holes at each end
EDGE_X = 3.0          # hole center to the end edge of the board
HEIGHT = 11.0
CORNER = 1.0
J1_X = 85.69          # pin 1 of the 4-hole row; the pins go to the right
TRACK = 0.25
VIA_D, VIA_DRILL = 0.6, 0.3

KEY_X = [CX - PITCH, CX, CX + PITCH]   # key 1 (left), key 2 (middle), key 3 (right)

# Tracks. Pad 1 of each button (top pads, y = CY - 1.85) is the key, pad 2 (bottom pads) is GND.
# Each route: net, layer, points (x, y). A via goes where a route changes layer.
ROUTES = [
    ("/MK1", "F", [(KEY_X[0] + 3.1, CY - 1.85), (83.84, CY - 1.85), (J1_X, CY)]),
    ("/MK2", "F", [(KEY_X[1] - 3.1, CY - 1.85), (95.9, CY - 2.85), (89.23, CY - 2.85),
                   (J1_X + 2.54, CY - 1.85), (J1_X + 2.54, CY)]),
    ("/MK3", "F", [(KEY_X[2] - 3.1, CY - 1.85), (KEY_X[2] - 3.1, CY - 3.6)]),
    ("/MK3", "B", [(KEY_X[2] - 3.1, CY - 3.6), (J1_X + 6.58, CY - 3.6),
                   (J1_X + 5.08, CY - 2.1), (J1_X + 5.08, CY)]),
] + [  # join the two pads 1 of each button under its body
    (f"/MK{i + 1}", "F", [(x - 3.1, CY - 1.85), (x + 3.1, CY - 1.85)]) for i, x in enumerate(KEY_X)
]
VIAS =[("/MK3", (KEY_X[2] - 3.1, CY - 3.6))]
PIN_LABELS = ["1", "2", "3", "G"]


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def main():
    pro_backup = open(PRO).read()  # SaveBoard drops the ERC part of the .kicad_pro
    board = pcbnew.LoadBoard(BOARD)
    io = pcbnew.PCB_IO_KICAD_SEXPR()

    # Keep the links to the schematic symbols.
    paths = {fp.GetReference(): fp.GetPath().AsString() for fp in board.GetFootprints()}
    for item in list(board.GetFootprints()) + list(board.GetTracks()) + list(board.Zones()) + list(board.GetDrawings()):
        board.Delete(item)

    net = {n: board.FindNet(n) for n in ["/MK1", "/MK2", "/MK3", "/MK_GND"]}
    gnd = net["/MK_GND"]
    hole_xs = (KEY_X[0] - HOLE_X, KEY_X[2] + HOLE_X)
    x0, x1 = hole_xs[0] - EDGE_X, hole_xs[1] + EDGE_X
    y0, y1 = CY - HEIGHT / 2, CY + HEIGHT / 2

    # Outline with round corners.
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
        board.Add(s)

    def arc(c, a0):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        pts = [(c[0] + CORNER * math.cos(math.radians(a)), c[1] + CORNER * math.sin(math.radians(a)))
               for a in (a0, a0 + 45, a0 + 90)]
        s.SetArcGeometry(P(*pts[0]), P(*pts[1]), P(*pts[2]))
        s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(pcbnew.FromMM(0.1))
        board.Add(s)

    r = CORNER
    seg((x0 + r, y0), (x1 - r, y0)); arc((x1 - r, y0 + r), 270)
    seg((x1, y0 + r), (x1, y1 - r)); arc((x1 - r, y1 - r), 0)
    seg((x1 - r, y1), (x0 + r, y1)); arc((x0 + r, y1 - r), 90)
    seg((x0, y1 - r), (x0, y0 + r)); arc((x0 + r, y0 + r), 180)

    def place(lib, name, ref, value, x, y, rot=0):
        fp = io.FootprintLoad(os.path.join(KICAD_FP, lib + ".pretty"), name)
        fp.SetFPIDAsString(lib + ":" + name)
        fp.SetReference(ref); fp.SetValue(value)
        fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
        if ref in paths and paths[ref] != "/":
            fp.SetPath(pcbnew.KIID_PATH(paths[ref]))
        board.Add(fp)
        return fp

    holes = [(x, CY + s * HOLE_DY / 2) for x in hole_xs for s in (-1, 1)]
    for i, (x, y) in enumerate(holes):
        fp = place("MountingHole", "MountingHole_2.2mm_M2", f"H{i + 1}", "MountingHole_2.2mm_M2", x, y)
        fp.SetBoardOnly(True)  # the holes are not in the schematic
        fp.Reference().SetVisible(False)

    for i, x in enumerate(KEY_X):
        fp = place("Button_Switch_SMD", "SW_SPST_SKQG_WithStem", f"SW{i + 1}", "SKQG", x, CY)
        fp.SetField("Description", "")  # same as the symbol
        for pad in fp.Pads():
            pad.SetNet(net[f"/MK{i + 1}"] if pad.GetNumber() == "1" else gnd)

    j1 = place("Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical",
               "J1", "HOLES_mousekeys_4p", J1_X, CY, 90)
    for pad in j1.Pads():
        pad.SetNet([net["/MK1"], net["/MK2"], net["/MK3"], gnd][int(pad.GetNumber()) - 1])
    j1.Reference().SetVisible(False)
    j1.SetField("Description", "Hole row to hub AUX header: 3 keys and ground")
    for i, label in enumerate(PIN_LABELS):
        txt = pcbnew.PCB_TEXT(board)
        txt.SetText(label); txt.SetLayer(pcbnew.F_SilkS)
        txt.SetPosition(P(J1_X + 2.54 * i, CY + 2.4))
        txt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
        txt.SetTextThickness(pcbnew.FromMM(0.15))
        board.Add(txt)

    for name, layer, pts in ROUTES:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(P(*a)); t.SetEnd(P(*b)); t.SetWidth(pcbnew.FromMM(TRACK))
            t.SetLayer(pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu); t.SetNet(net[name]); board.Add(t)
    for name, pos in VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(P(*pos)); v.SetWidth(pcbnew.FromMM(VIA_D)); v.SetDrill(pcbnew.FromMM(VIA_DRILL))
        v.SetNet(net[name]); board.Add(v)

    # GND fill on both sides.
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer); z.SetNet(gnd)
        z.SetLocalClearance(pcbnew.FromMM(0.3))
        z.SetMinThickness(pcbnew.FromMM(0.25))
        o = z.Outline(); o.NewOutline()
        for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            o.Append(P(x, y))
        board.Add(z)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(BOARD, board)
    open(PRO, "w").write(pro_backup)
    print(f"saved {BOARD}: {x1 - x0:.1f} x {y1 - y0:.1f} mm")


if __name__ == "__main__":
    main()
