"""Air blade: a small plug-in board for the phone-companion board (hardware/board).

It stands upright in the notch in the board's sensor-end edge, between the two gas
sensor cans, and pokes out through a slot in the case face, so its tip sits in the
outside air level with the sensor caps. It carries:
  - RT1, the heated airflow thermistor (1k NTC, fed 2.7 mW through the board's R28),
    on its own prong so its warmth does not reach the SHT40;
  - U1, an SHT40 at I2C 0x46 (the -CD1B variant; a -BD1B at 0x45 also works, an -AD1B
    at 0x44 does not): the outside air's temperature and humidity (the board's own
    SHT40 at 0x44 reads the case air), and the ambient the airflow reading needs;
  - C1, U1's decoupling capacitor.
Five pads on its front face, at J3's 1.4 mm pitch, run from 1.6 mm above the board's
top surface down the tab to 1.5 mm below the board's bottom. So each pad passes the
ends of BOTH of its J3 pads, the one on the board's top and its twin on the bottom, at
a right angle, and solders across both corners: two rows of joints 1.6 mm apart, which
is what stops the blade rocking. The board's notch edge is flush with J3's pad ends.

What the first blades taught (archive/air_blade_first_batch, then the 1.0 mm-pitch
design soldered 2026-11-04): 0.6 mm pads 0.4 mm apart are a fiddle to solder, a 4.0 mm
tab in a 5.0 mm notch rocks, and one row of joints lets the blade hinge. Here the pads
are 0.9 mm wide and 0.5 mm apart, the tab fills the notch to 0.1 mm a side, and the
blade is soldered top and bottom. The shoulders rest on the board beyond the notch
(board y 11.4-12.15 and 18.85-19.6) and clear the sensor cans' flanges by 1 mm.

ORIENTATION. The blade is drawn as seen from its parts side (F.Cu), which faces the
middle of the board. Stood on the board, seen from the board's middle, board +y is to
the viewer's RIGHT, so blade x = board y - 12.65 and pad 1 (the heated thermistor,
J3 pad 1, nearest the CH4 can) is on the LEFT, under the chamfered shoulder and the
thermistor prong. build_pcb.py checks this (check_orientation): a drawing with pad 1
on the right or parts on B.Cu is the first batch's mistake again, mirror-image, and
would put GND on SCL.

Coordinates (mm, KiCad: x right, y down) are the blade's own, seen from its parts side:
blade x = board y - 12.65, and blade y = 13.3 - height above the board's top (tip at
y 0, board top at y 13.3, board bottom at 14.9, bottom of the tab at 16.4). The parts
(F.Cu) face the middle of the board (-x); the blade's front face stands at board x
BLADE_X, against the notch edge. J3 pad n (board y 15.5 + 1.4 (n - 3)) meets blade
pad n at blade x 2.85 + 1.4 (n - 3).
"""

from parts import C, Part

PROJECT = "air_blade"
TITLE = "Air blade - airflow thermistor + outside-air SHT40 for the phone-companion board"
REV = ""
BLOCKS = ["blade"]

# ---- Where it sits on the board (hardware/board) ----------------------------------
BLADE_X = 65.21          # board x of the front face: the notch edge, flush with J3's pad ends
BOARD_TOP_Y = 13.3       # blade y of the board's top surface
BOARD_T = 1.6            # the board's thickness
TAB_BELOW = 1.5          # the tab reaches this far below the board's bottom, past J3's bottom pads
                         # (0.5 until 2026-12-02: too little pad under the board for the bottom fillets;
                         # the case has ~3 mm there, the battery-lead gap past the divider's end)
BLADE_H = round(BOARD_TOP_Y + BOARD_T + TAB_BELOW, 4)   # 16.4: the bottom of the tab


def bx(board_y):
    return round(board_y - 12.65, 4)


def by(z):
    """Blade y for a height above the board's top."""
    return round(BOARD_TOP_Y - z, 4)


NETS = {1: "TH_HOT", 2: "GND", 3: "+3V3", 4: "SCL", 5: "SDA"}
PITCH = 1.4                                                   # J3's pad pitch
J3_Y = {n: round(15.5 + PITCH * (n - 3), 4) for n in NETS}    # board y of J3's pad centres: 12.7 ... 18.3
PAD_X = {n: bx(J3_Y[n]) for n in NETS}                        # 0.05 ... 5.65

# ---- Pads (footprint BladePads_1x05) -------------------------------------------------
# 0.9 wide like J3's pads (0.5 mm gaps), from PAD_ABOVE above the board's top down the tab
# to 0.01 mm short of its bottom, so each passes the ends of both its J3 pads (top and
# bottom of the board) whatever the blade's height. Pads 1 and 5 sit on the shoulders
# with their outer edges on the tab's sides: above the shoulder line they are full width
# (stopping 0.01 mm short of it: KiCad flags copper that touches an edge; see DRU), below
# it they continue 0.01 mm inside the tab's sides. Tinned by JLC (paste).
PAD_W = 0.9
PAD_ABOVE = 1.6
PAD_H = round(PAD_ABOVE - 0.01, 4)                 # the part above the shoulder line
PAD_BELOW = round(BOARD_T + TAB_BELOW - 0.01, 4)   # the part on the tab, below the shoulder line
PAD_BOTTOM = BOARD_TOP_Y - 0.01
PAD_CENTRE_Y = round(PAD_BOTTOM - PAD_H / 2, 4)    # 12.495: centre of the part above the shoulder line

PARTS = [
    Part("U1", "Sensor_Humidity:SHT4x", "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
         "SHT40-CD1B", {"1": "SDA", "2": "SCL", "3": "+3V3", "4": "GND"}, "blade",
         lcsc="C7461852", mpn="SHT40-CD1B-R3", description="I2C 0x46 (the board's own SHT40 is 0x44)"),
    C("C1", "100nF", "+3V3", "GND", "blade", lcsc="C1525"),
    Part("RT1", "Device:Thermistor_NTC", "Resistor_SMD:R_0603_1608Metric", "1k NTC",
         {"1": "TH_HOT", "2": "GND"}, "blade", lcsc="C152577", mpn="NCP18XQ102J03RB",
         description="Murata 1k at 25 degC, B25/50 3650 K, 1 mW/K; self-heated through the board's R28"),
    Part("J1", "Connector_Generic:Conn_01x05", "air_blade:BladePads_1x05", "PADS",
         {str(n): NETS[n] for n in NETS}, "blade",
         description="Solders to the board's J3, top and bottom: 1 heated thermistor, 2 GND, 3 3V3, 4 SCL, 5 SDA"),
]
for _p in PARTS:
    if _p.ref == "J1":
        _p.no_assembly = _p.not_in_bom = True

# ---- Board ------------------------------------------------------------------------
COPPER_LAYERS = 2
BOARD_THICKNESS = 1.6  # the case expects 1.6 (the first batch was drawn at 1.0 and made at 1.6)
RULES = dict(clearance=0.15, track=0.15, via_d=0.45, via_drill=0.2, min_clearance=0.127, min_track=0.127,
             min_via_d=0.45, min_drill=0.2, min_annular=0.125, copper_edge=0.0)
# Copper keeps 0.2 mm from the edge (JLC's minimum), except J1's pads, which run down the
# tab's face to its bottom (and pads 1 and 5 along its sides) so they meet J3 with no gap.
DRU = """(version 1)
(rule "copper to the edge"
  (condition "!A.memberOfFootprint('J1') && !B.memberOfFootprint('J1')")
  (constraint edge_clearance (min 0.2)))
"""
NETCLASSES = {}

# Prong A (heated thermistor, board y 13.15-14.75) and prong B (SHT40, 15.75-17.85), a
# 1.0 mm gap between them down to y 5.8 (below the case face, so the prongs are separate
# where the air is). The body (board y 13.15-17.85, 4.7 wide: through the case slot) widens
# SHOULDER_H above the board to the shoulders, board y 11.4-19.6, which rest on the board's
# top either side of the notch (board y 12.15-18.85) and clear the sensor cans' flanges
# (board y 10.36 and 20.64 at the notch edge) by 1 mm. The tab (board y 12.25-18.75, 6.5
# wide: 0.1 mm a side in the notch) goes down through the notch and TAB_BELOW past the
# board's bottom. The left shoulder's top corner is chamfered: with the parts facing you
# and the tip up, the chamfer and the thermistor prong are on your left (see ORIENTATION).
SHOULDER_H = 2.3
WIDE_Y = by(SHOULDER_H)                          # 11.0
SHOULDERS = (bx(11.4), bx(19.6))                 # -1.25, 6.95
NOTCH = (12.15, 18.85)                           # board y of the notch's sides (hardware/board NOTCHES)
TAB = (bx(NOTCH[0] + 0.1), bx(NOTCH[1] - 0.1))   # -0.4, 6.1
CHAMFER = 0.5
OUTLINE_POLY = [(0.5, 0.0), (2.1, 0.0), (2.1, 5.8), (3.1, 5.8), (3.1, 0.0), (5.2, 0.0), (5.2, WIDE_Y),
                (SHOULDERS[1], WIDE_Y), (SHOULDERS[1], BOARD_TOP_Y), (TAB[1], BOARD_TOP_Y),
                (TAB[1], BLADE_H), (TAB[0], BLADE_H), (TAB[0], BOARD_TOP_Y), (SHOULDERS[0], BOARD_TOP_Y),
                (SHOULDERS[0], round(WIDE_Y + CHAMFER, 4)), (round(SHOULDERS[0] + CHAMFER, 4), WIDE_Y),
                (0.5, WIDE_Y)]
OUTLINE = (SHOULDERS[0], 0.0, SHOULDERS[1], BLADE_H)  # bounding box
CORNER_R = 0.0
HIDE_REFS = True  # no room for reference designators

PLACEMENT = {
    "U1": (4.15, 1.75, 90, "F"),
    "C1": (4.15, 4.6, 90, "F"),  # far enough below U1 for C1's GND via above it
    "RT1": (1.3, 1.6, 90, "F"),  # board y 13.95, over the case's thermistor pocket
    "J1": (PAD_X[3], PAD_CENTRE_Y, 0, "F"),
}
ZONES = []  # no copper pours: copper would carry the thermistor's heat away
PLANE_LAYERS = []
POST_ROUTE_ZONES = []
SLOTS = []
SILK_HIDE_REFS = set()
SILK_TEXT = [
    dict(text="AIR", at=(2.85, 8.0), size=0.7, side="B"),
    dict(text="BLADE", at=(2.85, 9.3), size=0.5, side="B"),
    dict(text="1", at=(-0.85, 12.4), size=0.45, side="F"),  # by pad 1, on the chamfered shoulder
]
# Hand-routed, no pours. Thin (0.15 mm) tracks on the prongs, where copper would carry
# the thermistor's heat away; 0.25 mm below y 6.6, inside the case. The SHT40's
# footprint keeps tracks and vias off its body (Sensirion), so its supply pads link up
# to vias just above it and SDA / SCL leave from the pads' outer ends. No via sits in a
# pad: open vias in pads drain the paste and starve the joint (JLC flagged C1 and RT1 on
# the first order, 2026-11-21). C1's pads link on F.Cu to a via just above it (GND) and
# just below it (3V3); RT1's GND pad links to a via under the part's body, between its
# two pads, tented on both faces. The pads are on F.Cu: GND,
# 3V3 and SCL come down B.Cu and up through a via each at y VIA_Y, just above their
# pads. The pad order (TH_HOT, GND, 3V3, SCL, SDA from x 0.05) puts SCL left of SDA, the
# reverse of the SHT40's pads, so SCL crosses under SDA through the via at (4.6, 7.5).
# Pads 1 and 5 are out on the shoulders, beyond the body's sides, so their tracks come
# down inside the body and step out sideways along y STEP_Y, in the 0.7 mm band between
# the shoulders' top edge (11.0) and the pads' tops (11.7).
W = 0.15
T = 0.25
VIA_Y = 11.3
PAD_TOP = round(PAD_CENTRE_Y - PAD_H / 2 + 0.1, 4)   # 11.8: where tracks end, just inside each pad
STEP_Y = 11.35                                        # the sideways step to pads 1 and 5
PREROUTE = [
    # prong B (SHT40): supply up to vias, signals down the prong's edges
    dict(net="GND", layer="F.Cu", width=W, pts=[(3.75, 1.05), (3.75, 0.55)]),
    dict(net="+3V3", layer="F.Cu", width=W, pts=[(4.55, 1.05), (4.55, 0.55)]),
    dict(net="SDA", layer="F.Cu", width=W, pts=[(3.75, 2.6), (3.5, 2.85), (3.5, 6.6)]),
    dict(net="SDA", layer="F.Cu", width=T, pts=[(3.5, 6.6), (3.5, 8.0), (4.85, 9.35), (4.85, STEP_Y),
                                                (PAD_X[5], STEP_Y), (PAD_X[5], PAD_TOP)]),
    dict(net="SCL", layer="F.Cu", width=W, pts=[(4.55, 2.6), (4.8, 2.85), (4.8, 6.6), (4.6, 6.8), (4.6, 7.5)]),
    dict(net="SCL", layer="B.Cu", width=T, pts=[(4.6, 7.5), (PAD_X[4], 7.85), (PAD_X[4], VIA_Y)]),
    dict(net="GND", layer="B.Cu", width=W, pts=[(3.75, 0.55), (3.55, 0.75), (3.55, 6.6)]),
    dict(net="GND", layer="B.Cu", width=T, pts=[(3.55, 6.6), (PAD_X[2], 8.7), (PAD_X[2], VIA_Y)]),
    dict(net="GND", layer="B.Cu", width=W, pts=[(4.15, 3.42), (3.55, 3.42)]),
    dict(net="+3V3", layer="B.Cu", width=W, pts=[(4.55, 0.55), (4.75, 0.75), (4.75, 6.15)]),
    dict(net="+3V3", layer="B.Cu", width=T, pts=[(4.75, 6.15), (PAD_X[3], 8.05), (PAD_X[3], VIA_Y)]),
    dict(net="+3V3", layer="B.Cu", width=W, pts=[(4.15, 5.75), (4.75, 5.75)]),
    dict(net="GND", layer="F.Cu", width=W, pts=[(4.15, 3.42), (4.15, 4.12)]),    # C1 pad 2 up to its via
    dict(net="+3V3", layer="F.Cu", width=W, pts=[(4.15, 5.08), (4.15, 5.75)]),   # C1 pad 1 down to its via
    # prong A (heated thermistor)
    dict(net="TH_HOT", layer="F.Cu", width=W, pts=[(1.3, 2.425), (1.3, 6.6)]),
    dict(net="TH_HOT", layer="F.Cu", width=T, pts=[(1.3, 6.6), (1.3, 10.1), (0.85, 10.55), (0.85, STEP_Y),
                                                   (PAD_X[1], STEP_Y), (PAD_X[1], PAD_TOP)]),
    dict(net="GND", layer="F.Cu", width=W, pts=[(1.3, 0.775), (1.3, 1.6)]),     # RT1 pad 2 to the via under it
    dict(net="GND", layer="B.Cu", width=W, pts=[(1.3, 1.6), (1.3, 6.6)]),
    dict(net="GND", layer="B.Cu", width=T, pts=[(1.3, 6.6), (1.3, 10.0), (PAD_X[2], 10.15)]),
]
for _n in (2, 3, 4):  # up through a via and down F.Cu into the pad
    PREROUTE.append(dict(net=NETS[_n], layer="F.Cu", width=T, pts=[(PAD_X[_n], VIA_Y), (PAD_X[_n], PAD_TOP)]))
PREROUTE_VIAS = [dict(net="GND", at=(3.75, 0.55)), dict(net="+3V3", at=(4.55, 0.55)),
                 dict(net="GND", at=(4.15, 3.42)), dict(net="+3V3", at=(4.15, 5.75)),
                 dict(net="SCL", at=(4.6, 7.5)), dict(net="GND", at=(1.3, 1.6))]
PREROUTE_VIAS += [dict(net=NETS[n], at=(PAD_X[n], VIA_Y)) for n in (2, 3, 4)]
