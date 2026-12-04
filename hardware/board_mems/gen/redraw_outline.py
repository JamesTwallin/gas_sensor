"""Redraw the routed board's outline (Edge.Cuts) from design.py, then refill zones,
anchor orphan GND fill and save. For outline changes that move no part and cut no
copper (the notch-corner reliefs), so a full re-route is not needed. Run the DRC after.

  "C:\Program Files\KiCad\9.0\bin\python.exe" gen/redraw_outline.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew  # noqa: E402

import build_pcb  # noqa: E402
import design  # noqa: E402
import route  # noqa: E402
from kicad_lib import PROJECT_DIR  # noqa: E402

pcb = os.path.join(PROJECT_DIR, design.PROJECT + ".kicad_pcb")
b = pcbnew.LoadBoard(pcb)
old = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
for d in old:
    b.Remove(d)
build_pcb.draw_outline(b)
new = [d for d in b.GetDrawings() if d.GetLayer() == pcbnew.Edge_Cuts]
for _ in range(3):
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    if not route.anchor_orphan_fills(b):
        break
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(pcb)
print(f"outline redrawn: {len(old)} edge shapes replaced by {len(new)}; open connections: {route.open_connections(b)}")
