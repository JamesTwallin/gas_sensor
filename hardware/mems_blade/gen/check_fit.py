"""Check the MEMS blade against the MEMS rig board: does each blade pad land on its J5 pad?

Independent of design.py's own numbers: it reads the two finished boards and maps the
blade's pads into board coordinates with the one fact that fixes the orientation. The
blade's parts face the case's sensor-end wall (+x on the board), so someone looking at
the parts side looks along -x with +z up, and has board +y on their LEFT: a blade pad at
blade x lands at board y = BLADE_Y0 - blade x. (The first drawing of this blade used the
view from behind, board y = const + blade x, and was a mirror image: soldered in it would
have put the 5 V heater feed on the sensor B tap.) The pads must be on the blade's back
(B.Cu), the face that stands against the notch edge, and the blade must hold the same net
as J5 at each position.

  "C:\\Program Files\\KiCad\\9.0\\bin\\python.exe" check_fit.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pcbnew  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BLADE = os.path.join(HERE, "..", "mems_blade.kicad_pcb")
BOARD = os.path.join(HERE, "..", "..", "board_mems", "board_mems.kicad_pcb")
BLADE_Y0 = 36.2   # board y of the blade's x = 0 edge (its edge on the H1 side)
TOL = 0.05


def pads(board, ref):
    for fp in board.GetFootprints():
        if fp.GetReference() == ref:
            out = {}
            for p in fp.Pads():
                out.setdefault(p.GetNumber(), []).append(p)
            return fp, out
    raise SystemExit(f"{ref} not found")


def main():
    blade = pcbnew.LoadBoard(BLADE)
    board = pcbnew.LoadBoard(BOARD)
    j1, bp = pads(blade, "J1")
    j5, sp = pads(board, "J5")
    problems = []
    if j1.GetLayer() != pcbnew.B_Cu:
        problems.append("the blade's J1 is not on the back (B.Cu)")
    notch_x = None
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            a, b = d.GetStart(), d.GetEnd()
            ys = sorted(pcbnew.ToMM(v) for v in (a.y, b.y))
            if a.x == b.x and ys[0] < 28.7 < ys[1] and 60 < pcbnew.ToMM(a.x) < 65.9:  # the notch's inner edge
                notch_x = pcbnew.ToMM(a.x)
    print(f"J5 notch edge at board x {notch_x}")
    for n in sorted(bp):
        blade_x = pcbnew.ToMM(bp[n][0].GetPosition().x)  # all parts of a split pad share x
        board_y = round(BLADE_Y0 - blade_x, 4)
        top = [p for p in sp[n] if p.IsOnLayer(pcbnew.F_Cu)]
        bottom = [p for p in sp[n] if p.IsOnLayer(pcbnew.B_Cu)]
        if not top or not bottom:
            problems.append(f"J5 pad {n} is not on both faces of the board")
            continue
        j5y = pcbnew.ToMM(top[0].GetPosition().y)
        j5_end = pcbnew.ToMM(top[0].GetBoundingBox().GetRight())
        bnet, snet = bp[n][0].GetNetname(), top[0].GetNetname()
        ok = abs(board_y - j5y) <= TOL and bnet == snet
        print(f"blade pad {n} ({bnet:<12}) at blade x {blade_x:5.2f} -> board y {board_y:5.2f};"
              f" J5 pad {n} ({snet:<12}) at board y {j5y:5.2f}, ends at x {j5_end:.2f}  {'OK' if ok else 'MISMATCH'}")
        if not ok:
            problems.append(f"pad {n}: blade {bnet} at board y {board_y} vs J5 {snet} at {j5y}")
        for p in bp[n]:
            if not p.IsOnLayer(pcbnew.B_Cu):
                problems.append(f"blade pad {n} is not on B.Cu")
        if notch_x is not None and abs(j5_end + 0.01 - notch_x) > 0.02:
            problems.append(f"J5 pad {n} ends at x {j5_end}, not at the notch edge {notch_x}")
    xs = [pcbnew.ToMM(bp[n][0].GetPosition().x) for n in ("1", "2", "3", "4", "5")]
    if xs != sorted(xs, reverse=True):
        problems.append("blade pads 1..5 do not run right to left seen from the parts side")
    if problems:
        raise SystemExit("FIT CHECK FAILED: " + "; ".join(problems))
    print("fit OK: every blade pad meets its J5 pad with the same net, on both faces of the board")


if __name__ == "__main__":
    main()
