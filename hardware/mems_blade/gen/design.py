"""MEMS blade: a plug-in board for the MEMS rig (hardware/board_mems).

A test rig for choosing a cheaper gas sensor than the Figaro pair (docs/mems_rig.md). It
stands upright in a second notch in the rig's sensor-end edge, between the LPG can and
the H1 hole, and pokes out through a slot in the case face, so both sensors sit in the
outside air level with the Figaro caps and the air blade. It carries:
  - U1, a Saiya SY-CH4-37BPM MEMS methane sensor (heater ~3.6 V / 60 mW through R1 =
    82 ohm from 5 V, as its datasheet's circuit; RL = R3 + R4 = 20k, read at the tap);
  - U2, an SGX MiCS-5524 MEMS sensor for CO, H2 and other reducing gases, weak on
    methane (heater ~2.4 V / 76 mW through R2 = 82 ohm; RL = R5 + R6 = 200k, because its
    clean-air resistance is 100k-1.5M);
  - C1 and C2, decoupling for the switched 5 V heater feed and the 3V3 electrode supply.
The heaters are fed from the rig's switched +5V_MEMS; both electrode loops run from +3V3.

Five pads on its BACK face (B.Cu), at J5's 1.4 mm pitch, run from 1.6 mm above the
board's top surface down the tab to 1.5 mm below the board's bottom. So each pad passes
the ends of BOTH of its J5 pads, the one on the board's top and its twin on the bottom,
at a right angle, and solders across both corners: two rows of joints 1.6 mm apart, which
is what stops the blade rocking, and the tab fills the notch to 0.1 mm a side. This is
the joint the air blade (hardware/air_blade) moved to on 2026-11-04 after its single row
of joints let it hinge and work loose. (Earlier drawings of this blade had wire legs in
plated holes, and before that flat pads meeting a 0.95 mm-pitch J5 at a right angle;
neither was made.)

ORIENTATION. The blade is drawn as seen from its parts side (F.Cu), which faces the
case's sensor-end wall, AWAY from the middle of the board (facing the middle, the sensors
would sweep through the case's H1 screw boss on the way into the shell). Seen from
there, board +y is to the viewer's LEFT, so blade x = 36.2 - board y, and pad 1 (sensor
A's tap, J5 pad 1, nearest the LPG can) is on the RIGHT, under the MiCS-5524; the
methane sensor U1 is on the left. The pads are on the back (B.Cu), which stands against
the notch edge and faces J5; a silk "1" marks pad 1 on both faces. build_pcb.py checks
all this (check_orientation): the first drawing assumed board y = 24.8 + blade x, the
view from behind, which mirrored the whole blade, the same mistake that made the first
air blades unusable.

Coordinates (mm, KiCad: x right, y down) are the blade's own, seen from its parts side:
blade x = 36.2 - board y, and blade y = 16.8 - height above the board's top (tip at
y 0, board top at y 16.8, board bottom at 18.4, bottom of the tab at 19.9). The back
face (B.Cu) stands at board x BLADE_X, against the notch edge. J5 pad n (board y 28.7 +
1.4 (n - 3)) meets blade pad n at blade x 7.5 - 1.4 (n - 3).
"""

from parts import C, Part, R

PROJECT = "mems_blade"
TITLE = "MEMS blade - SY-CH4-37BPM + MiCS-5524 test rig for the MEMS rig board"
REV = ""
BLOCKS = ["blade"]

LIB = "mems_blade"
R0402 = "Resistor_SMD:R_0402_1005Metric"

# ---- Where it sits on the board (hardware/board_mems) -----------------------------
BLADE_X = 65.21          # board x of the back face: the notch edge, flush with J5's pad ends
BOARD_TOP_Y = 16.8       # blade y of the board's top surface
BOARD_T = 1.6            # the board's thickness
TAB_BELOW = 1.5          # the tab reaches this far below the board's bottom, past J5's bottom pads
                         # (0.5 until 2026-12-02: too little pad under the board for the bottom fillets)
BLADE_H = round(BOARD_TOP_Y + BOARD_T + TAB_BELOW, 4)   # 19.9: the bottom of the tab
BLADE_W = 11.4           # board y 24.8-36.2: clear of the LPG can's cap hole and the case's corner post


def bx(board_y):
    return round(36.2 - board_y, 4)


def by(z):
    """Blade y for a height above the board's top."""
    return round(BOARD_TOP_Y - z, 4)


NETS = {1: "MEMS_A_TAP", 2: "GND", 3: "+3V3", 4: "+5V_MEMS", 5: "MEMS_B_TAP"}
PITCH = 1.4                                                   # J5's pad pitch
J5_Y = {n: round(28.7 + PITCH * (n - 3), 4) for n in NETS}    # board y of J5's pad centres: 25.9 ... 31.5
PAD_X = {n: bx(J5_Y[n]) for n in NETS}                        # 10.3, 8.9, 7.5, 6.1, 4.7

# ---- Pads (footprint BladePads_1x05, on B.Cu) ----------------------------------------
# 0.9 wide like J5's pads (0.5 mm gaps), from PAD_ABOVE above the board's top down the tab
# to 0.01 mm short of its bottom, so each passes the ends of both its J5 pads (top and
# bottom of the board) whatever the blade's height. Pads 1 and 5 have their outer edges
# on the tab's sides: above the shoulder line they are full width (stopping 0.01 mm short
# of it: KiCad flags copper that touches an edge; see DRU), below it they continue 0.01 mm
# inside the tab's sides. Tinned by JLC (paste).
PAD_W = 0.9
PAD_ABOVE = 1.6
PAD_H = round(PAD_ABOVE - 0.01, 4)                 # the part above the shoulder line
PAD_BELOW = round(BOARD_T + TAB_BELOW - 0.01, 4)   # the part on the tab, below the shoulder line
PAD_BOTTOM = BOARD_TOP_Y - 0.01
PAD_CENTRE_Y = round(PAD_BOTTOM - PAD_H / 2, 4)    # 15.995: centre of the part above the shoulder line

PARTS = [
    # ---- U1: Saiya SY-CH4-37BPM (methane), LCSC C22363924 -----------------------------
    # Pads 1/5 heater, 3/7 sensing electrodes, the rest not connected; non-polar.
    Part("U1", f"{LIB}:SY-CH4-37BPM", f"{LIB}:SY-CH4-37BPM", "SY-CH4-37BPM",
         {"1": "U1_HTR", "5": "GND", "7": "+3V3", "3": "A_RL"}, "blade",
         lcsc="C22363924", mpn="SY-CH4-37BPM",
         description="Saiya MEMS CH4 sensor, 3.8 x 3.8 mm; heater 200-240 ohm, ~3.6 V / 60 mW"),
    R("R1", "82", "+5V_MEMS", "U1_HTR", "blade", lcsc="C23255", fp="Resistor_SMD:R_0603_1608Metric"),
    R("R3", "10k", "A_RL", "MEMS_A_TAP", "blade", lcsc="C25744"),
    R("R4", "10k", "MEMS_A_TAP", "GND", "blade", lcsc="C25744"),

    # ---- U2: SGX MiCS-5524 (CO / H2 / reducing gases), LCSC C3659348 -------------------
    # C/F heater, D/G sensing electrodes (datasheet pin table); the 82 ohm sits in the
    # heater's low side, as in SGX's recommended circuit. R2 drops ~84 mW: 0805 (125 mW).
    Part("U2", f"{LIB}:MICS-5524", f"{LIB}:MICS-5524", "MiCS-5524",
         {"F": "+5V_MEMS", "C": "U2_HTR", "G": "+3V3", "D": "B_RL"}, "blade",
         lcsc="C3659348", mpn="MICS-5524",
         description="SGX MEMS reducing-gas sensor, 5 x 7 mm; heater 74 ohm, ~2.4 V / 76 mW"),
    R("R2", "82", "U2_HTR", "GND", "blade", lcsc="C17841", fp="Resistor_SMD:R_0805_2012Metric"),
    R("R5", "100k", "B_RL", "MEMS_B_TAP", "blade", lcsc="C25741"),
    R("R6", "100k", "MEMS_B_TAP", "GND", "blade", lcsc="C25741"),

    C("C1", "1uF", "+5V_MEMS", "GND", "blade", lcsc="C52923"),
    C("C2", "100nF", "+3V3", "GND", "blade", lcsc="C1525"),
    Part("J1", "Connector_Generic:Conn_01x05", f"{LIB}:BladePads_1x05", "PADS",
         {str(n): NETS[n] for n in NETS}, "blade",
         description="Solders to the rig's J5, top and bottom: 1 sensor A tap, 2 GND, 3 3V3, 4 5V heaters, 5 sensor B tap"),
]
for _p in PARTS:
    if _p.ref == "J1":
        _p.no_assembly = _p.not_in_bom = True

# ---- Board ------------------------------------------------------------------
COPPER_LAYERS = 2
BOARD_THICKNESS = 1.6  # the case's slot and J5's two rows of pads expect 1.6
RULES = dict(clearance=0.15, track=0.15, via_d=0.45, via_drill=0.2, min_clearance=0.127, min_track=0.127,
             min_via_d=0.45, min_drill=0.2, min_annular=0.125, copper_edge=0.0)
# Copper keeps 0.2 mm from the edge (JLC's minimum), except J1's pads, which run down the
# tab's face to its bottom (and pads 1 and 5 along its sides) so they meet J5 with no gap.
DRU = """(version 1)
(rule "copper to the edge"
  (condition "!A.memberOfFootprint('J1') && !B.memberOfFootprint('J1')")
  (constraint edge_clearance (min 0.2)))
"""
NETCLASSES = {
    "Heater": dict(track=0.3, clearance=0.15, nets=["+5V_MEMS", "U1_HTR", "U2_HTR"]),
}

# The blade is 11.4 mm wide (board y 24.8-36.2) all the way from the tip to the board:
# the slot in the case face passes the whole body. Its tip stands 8.0 mm proud of the case
# face; the face's outer surface is at y 8.0, its inner surface at 9.8, and the board's
# top at 16.8, where the body's bottom edge rests on the board either side of the notch
# (the shoulders: board y 24.8-25.45 on the LPG can's side, 31.95-36.2 on the H1 side).
# The tab (board y 25.45-31.95, 6.5 wide: 0.1 mm a side in the notch, which is board y
# 25.35-32.05) goes down through the notch and TAB_BELOW past the board's bottom.
NOTCH = (25.35, 32.05)                           # board y of the notch's sides (hardware/board_mems NOTCHES)
TAB = (bx(NOTCH[1] - 0.1), bx(NOTCH[0] + 0.1))   # 4.25, 10.75 (blade x runs the other way to board y)
OUTLINE_POLY = [(0.0, 0.0), (BLADE_W, 0.0), (BLADE_W, BOARD_TOP_Y), (TAB[1], BOARD_TOP_Y),
                (TAB[1], BLADE_H), (TAB[0], BLADE_H), (TAB[0], BOARD_TOP_Y), (0.0, BOARD_TOP_Y)]
OUTLINE = (0.0, 0.0, BLADE_W, BLADE_H)  # bounding box
CORNER_R = 0.0
HIDE_REFS = True  # no room for reference designators

PLACEMENT = {
    # sensors at the tip, the methane sensor at the end farther from the LPG can
    # (board y 33.6; the MiCS-5524 at board y 27.8)
    "U2": (8.4, 4.0, 90, "F"),
    "U1": (2.6, 2.85, 0, "F"),
    # everything else below the face, inside the case
    "R2": (8.4, 11.3, 0, "F"), "C1": (5.4, 11.3, 0, "F"), "R1": (2.6, 11.3, 0, "F"),
    "R5": (9.5, 13.5, 0, "F"), "R6": (7.3, 13.5, 0, "F"), "C2": (5.4, 13.5, 0, "F"),
    "R3": (3.5, 13.5, 0, "F"), "R4": (1.4, 13.5, 0, "F"),
    # the pads, on the back: the footprint is drawn on B.Cu, so it is placed unflipped
    "J1": (PAD_X[3], PAD_CENTRE_Y, 0, "F"),
}
ZONES = []
PLANE_LAYERS = []
POST_ROUTE_ZONES = []
SLOTS = []
SILK_HIDE_REFS = set()
SILK_TEXT = [
    dict(text="MEMS BLADE", at=(4.0, 12.0), size=0.6, side="B"),
    dict(text="37BPM", at=(2.6, 6.0), size=0.6), dict(text="5524", at=(8.4, 8.5), size=0.5),
    dict(text="1", at=(10.95, 14.6), size=0.45),            # by pad 1, parts side
    dict(text="1", at=(10.3, 14.5), size=0.45, side="B"),  # above pad 1, pads side
]
# Freerouting does the rest (gen/route.py). Stubs lead out of the top of each pad on
# B.Cu so the autorouter only has to reach their ends: it does not route into the pads
# themselves (seen on the board's J3, 2026-11-04).
PAD_TOP = round(PAD_CENTRE_Y - PAD_H / 2 + 0.1, 4)   # 15.3: just inside each pad's top
STUB_Y = 14.6
PREROUTE = [dict(net=NETS[n], layer="B.Cu", width=0.3, pts=[(PAD_X[n], PAD_TOP), (PAD_X[n], STUB_Y)])
            for n in NETS]
PREROUTE_VIAS = []
STITCH_PITCH = 0  # no GND stitching on the blade
