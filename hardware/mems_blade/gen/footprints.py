"""Write the MEMS blade's own footprint into lib/mems_blade.pretty.

BladePads_1x05: five pads on the blade's BACK face (B.Cu), at the rig's J5 pitch, running
from PAD_ABOVE above the board's top surface down the tab to 0.01 mm short of its bottom
(1.5 mm below the board), so each passes the ends of both its J5 pads, on the board's top
and bottom, and solders across both corners. Pin n is J5's pad n: 1 sensor A tap, 2 GND,
3 3V3, 4 switched 5 V for the heaters, 5 sensor B tap. The footprint is drawn on B.Cu
(its positions are the blade's own, seen from the parts side), so build_pcb.py places it
without flipping it.

    python footprints.py
"""

import os

import design

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib", "mems_blade.pretty")
OLD = ("BladeFoot_1x05_Legs_P0.95mm", "BladeFoot_1x05_P0.95mm")


def rect(n, xa, xb, ya, yb):
    return (f'\t(pad "{n}" smd rect (at {round((xa + xb) / 2, 4):g} {round((ya + yb) / 2, 4):g})'
            f' (size {round(xb - xa, 4):g} {round(yb - ya, 4):g}) (layers "B.Cu" "B.Paste" "B.Mask"))\n')


def blade_pads():
    """Origin: the centre of the pads' upper part (above the shoulder line), at pad 3."""
    w, h, below = design.PAD_W, design.PAD_H, design.PAD_BELOW
    tab0, tab1 = (round(t - design.PAD_X[3], 4) for t in design.TAB)
    top, line = -h / 2, h / 2                     # line: 0.01 mm above the shoulder line
    bottom = round(line + 0.01 + below, 4)        # PAD_BELOW under the board's top: the tab's bottom
    body = ""
    for n in design.NETS:
        x = round(design.PAD_X[n] - design.PAD_X[3], 4)
        xa, xb = round(x - w / 2, 4), round(x + w / 2, 4)
        if tab0 < xa and xb < tab1:               # wholly over the tab: one pad, on down the tab
            body += rect(n, xa, xb, top, bottom)
        else:                                     # on a side of the tab: full width above the
            body += rect(n, xa, xb, top, line)    # shoulder line, inner part only below it
            ia, ib = (round(tab0 + 0.01, 4), xb) if x < 0 else (xa, round(tab1 - 0.01, 4))
            body += rect(n, ia, ib, line - 0.05, bottom)
    x1 = 2 * design.PITCH + w / 2 + 0.05
    body += (f'\t(fp_rect (start {-x1:g} {top - 0.05:g}) (end {x1:g} {bottom + 0.05:g})'
             f' (stroke (width 0.05) (type default)) (fill no) (layer "B.CrtYd"))\n')
    os.makedirs(LIB, exist_ok=True)
    with open(os.path.join(LIB, "BladePads_1x05.kicad_mod"), "w", newline="\n") as f:
        f.write(f"""(footprint "BladePads_1x05"
\t(version 20241229)
\t(generator "pcbnew")
\t(generator_version "9.0")
\t(layer "B.Cu")
\t(descr "The MEMS blade's pads: five SMD pads on its back face at {design.PITCH} mm pitch, {w} mm wide, from {design.PAD_ABOVE} mm above the board's top down the tab to {design.TAB_BELOW} mm below the board's bottom. Each passes the ends of both its J5 pads (BladeSocket_1x05_P1.4mm, top and bottom of the board) and is soldered across both corners. Pad 1 is at the right seen from the parts side")
\t(tags "MEMS blade edge solder")
\t(property "Reference" "REF**" (at 0 -1.2 0) (layer "B.Fab") (effects (font (size 0.4 0.4) (thickness 0.06)) (justify mirror)))
\t(property "Value" "PADS" (at 0 1.6 0) (layer "B.Fab") (effects (font (size 0.4 0.4) (thickness 0.06)) (justify mirror)))
\t(attr smd)
{body})
""")
    print("wrote BladePads_1x05 (on B.Cu)")


if __name__ == "__main__":
    for old in OLD:
        p = os.path.join(LIB, old + ".kicad_mod")
        if os.path.exists(p):
            os.remove(p)
    blade_pads()
