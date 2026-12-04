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
Five pads on its front face, at J3's 1.0 mm pitch, run right down to the board's top
surface, so each meets the end of its J3 pad at a right angle and solders across the
corner. The board's notch edge is flush with J3's pad ends (boards made before
2026-10-22: file the notch edge back to the pads).

What the first blades taught (archive/air_blade_first_batch): their pads stopped 0.3 mm
above the shoulders, their shoulders landed on J3's outer pads, and they were drawn
mirror-image. Here the pads reach the shoulder line, the shoulders rest on the board
beyond the notch (board y 12.0-13.0 and 18.0-19.0, clear of J3's pads at 13.2-17.8), and
the blade is drawn from its parts side.

Coordinates (mm, KiCad: x right, y down) are the blade's own, seen from its parts side:
blade x = board y - 12.65, and blade y = 13.3 - height above the board's top (tip at
y 0, board top at y 13.3, bottom of the tab at y 14.9). The parts (F.Cu) face the middle
of the board (-x); the blade's front face stands at board x BLADE_X, against the notch
edge. J3 pad n (board y 12.5 + n) meets blade pad n at blade x n - 0.15.
"""

from parts import C, Part

PROJECT = "air_blade"
TITLE = "Air blade - airflow thermistor + outside-air SHT40 for the phone-companion board"
REV = ""
BLOCKS = ["blade"]

# ---- Where it sits on the board (hardware/board) ----------------------------------
BLADE_X = 64.51          # board x of the front face: the notch edge, flush with J3's pad ends
BOARD_TOP_Y = 13.3       # blade y of the board's top surface


def bx(board_y):
    return round(board_y - 12.65, 4)


def by(z):
    """Blade y for a height above the board's top."""
    return round(BOARD_TOP_Y - z, 4)


NETS = {1: "TH_HOT", 2: "GND", 3: "+3V3", 4: "SCL", 5: "SDA"}
J3_Y = {n: 12.5 + n for n in NETS}          # board y of J3's pad centres
PAD_X = {n: bx(J3_Y[n]) for n in NETS}      # 0.85 ... 4.85

# ---- Pads (footprint BladePads_1x05) -------------------------------------------------
# 0.6 wide like J3's pads, from 1.2 mm above the board's top down to PAD_BELOW below it, on
# the tab, so each pad passes the end of its J3 pad whatever the blade's height. Pads 1 and
# 5 straddle the tab's sides: above the shoulder line they are full width (stopping 0.01 mm
# short of it: KiCad flags copper that touches an edge; see DRU), below it only their inner
# halves go on, down the tab's sides. Tinned by JLC (paste).
PAD_W, PAD_H = 0.6, 1.2
PAD_BELOW = 0.5
PAD_BOTTOM = BOARD_TOP_Y - 0.01
PAD_CENTRE_Y = round(PAD_BOTTOM - PAD_H / 2, 4)    # 12.69: the part above the shoulder line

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
         description="Solders to the board's J3: 1 heated thermistor, 2 GND, 3 3V3, 4 SCL, 5 SDA"),
]
for _p in PARTS:
    if _p.ref == "J1":
        _p.no_assembly = _p.not_in_bom = True

# ---- Board ------------------------------------------------------------------------
COPPER_LAYERS = 2
BOARD_THICKNESS = 1.6  # the case expects 1.6 (the first batch was drawn at 1.0 and made at 1.6)
RULES = dict(clearance=0.15, track=0.15, via_d=0.45, via_drill=0.2, min_clearance=0.127, min_track=0.127,
             min_via_d=0.45, min_drill=0.2, min_annular=0.125, copper_edge=0.0)
# Copper keeps 0.2 mm from the edge (JLC's minimum), except J1's pads, which run down to
# the shoulder line so they meet J3 with no gap.
DRU = """(version 1)
(rule "copper to the edge"
  (condition "!A.memberOfFootprint('J1') && !B.memberOfFootprint('J1')")
  (constraint edge_clearance (min 0.2)))
"""
NETCLASSES = {}

# Prong A (heated thermistor, board y 13.15-14.75) and prong B (SHT40, 15.75-17.85), a
# 1.0 mm gap between them down to y 5.8 (below the case face, so the prongs are separate
# where the air is). The body (board y 13.15-17.85, 4.7 wide: through the case slot) widens
# 1.5 mm above the board to the shoulders, board y 12.0-19.0, which rest on the board's top
# either side of the notch: on this board (notch y 13.0-18.0) and on older ones (13.4-17.6).
# Clear of the sensor cans' flanges (y 11.45 and 19.55 at the notch edge). The tab (board y
# 13.5-17.5, 4.0 wide) goes down into the notch: it fits both notches.
WIDE_Y = by(1.5)
SHOULDERS = (bx(12.0), bx(19.0))
TAB = (bx(13.5), bx(17.5))
OUTLINE_POLY = [(0.5, 0.0), (2.1, 0.0), (2.1, 5.8), (3.1, 5.8), (3.1, 0.0), (5.2, 0.0), (5.2, WIDE_Y),
                (SHOULDERS[1], WIDE_Y), (SHOULDERS[1], BOARD_TOP_Y), (TAB[1], BOARD_TOP_Y),
                (TAB[1], 14.9), (TAB[0], 14.9), (TAB[0], BOARD_TOP_Y), (SHOULDERS[0], BOARD_TOP_Y),
                (SHOULDERS[0], WIDE_Y), (0.5, WIDE_Y)]
OUTLINE = (SHOULDERS[0], 0.0, SHOULDERS[1], 14.9)  # bounding box
CORNER_R = 0.0
HIDE_REFS = True  # no room for reference designators

PLACEMENT = {
    "U1": (4.15, 1.75, 90, "F"),
    "C1": (4.15, 3.9, 90, "F"),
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
]
# Hand-routed, no pours. Thin (0.15 mm) tracks on the prongs, where copper would carry
# the thermistor's heat away; 0.25 mm below y 6.6, inside the case. The SHT40's
# footprint keeps tracks and vias off its body (Sensirion), so its supply pads link up
# to vias just above it and SDA / SCL leave from the pads' outer ends; C1's pads drop
# to B.Cu through vias in the pads (filled, as on the board). The pads are on F.Cu: GND,
# 3V3 and SCL come down B.Cu and up through a via each at y 11.4. The pad order (TH_HOT,
# GND, 3V3, SCL, SDA from x 0.85) puts SCL left of SDA, the reverse of the SHT40's pads,
# so SCL crosses under SDA through the via at (4.6, 7.5).
W = 0.15
T = 0.25
VIA_Y = 11.4
PAD_TOP = round(PAD_CENTRE_Y - PAD_H / 2 + 0.1, 4)   # where tracks end, just inside each pad
PREROUTE = [
    # prong B (SHT40): supply up to vias, signals down the prong's edges
    dict(net="GND", layer="F.Cu", width=W, pts=[(3.75, 1.05), (3.75, 0.55)]),
    dict(net="+3V3", layer="F.Cu", width=W, pts=[(4.55, 1.05), (4.55, 0.55)]),
    dict(net="SDA", layer="F.Cu", width=W, pts=[(3.75, 2.6), (3.5, 2.85), (3.5, 6.6)]),
    dict(net="SDA", layer="F.Cu", width=T, pts=[(3.5, 6.6), (3.5, 8.0), (4.7, 9.2), (4.7, 11.75),
                                                (PAD_X[5], PAD_TOP)]),
    dict(net="SCL", layer="F.Cu", width=W, pts=[(4.55, 2.6), (4.8, 2.85), (4.8, 6.6), (4.6, 6.8), (4.6, 7.5)]),
    dict(net="SCL", layer="B.Cu", width=T, pts=[(4.6, 7.5), (3.85, 8.25), (3.85, VIA_Y)]),
    dict(net="GND", layer="B.Cu", width=W, pts=[(3.75, 0.55), (3.55, 0.75), (3.55, 6.6)]),
    dict(net="GND", layer="B.Cu", width=T, pts=[(3.55, 6.6), (1.85, 8.3), (1.85, VIA_Y)]),
    dict(net="GND", layer="B.Cu", width=W, pts=[(4.15, 3.42), (3.55, 3.42)]),
    dict(net="+3V3", layer="B.Cu", width=W, pts=[(4.55, 0.55), (4.75, 0.75), (4.75, 6.15)]),
    dict(net="+3V3", layer="B.Cu", width=T, pts=[(4.75, 6.15), (2.85, 8.05), (2.85, VIA_Y)]),
    dict(net="+3V3", layer="B.Cu", width=W, pts=[(4.15, 4.38), (4.75, 4.38)]),
    # prong A (heated thermistor)
    dict(net="TH_HOT", layer="F.Cu", width=W, pts=[(1.3, 2.425), (1.3, 6.6)]),
    dict(net="TH_HOT", layer="F.Cu", width=T, pts=[(1.3, 6.6), (1.3, 10.3), (0.95, 10.65), (0.95, 11.8),
                                                   (PAD_X[1], PAD_TOP)]),
    dict(net="GND", layer="B.Cu", width=W, pts=[(1.3, 0.775), (1.3, 6.6)]),
    dict(net="GND", layer="B.Cu", width=T, pts=[(1.3, 6.6), (1.3, 10.0), (1.85, 10.55)]),
]
for _n in (2, 3, 4):  # up through a via and down F.Cu into the pad
    PREROUTE.append(dict(net=NETS[_n], layer="F.Cu", width=T, pts=[(PAD_X[_n], VIA_Y), (PAD_X[_n], PAD_TOP)]))
PREROUTE_VIAS = [dict(net="GND", at=(3.75, 0.55)), dict(net="+3V3", at=(4.55, 0.55)),
                 dict(net="GND", at=(4.15, 3.42)), dict(net="+3V3", at=(4.15, 4.38)),
                 dict(net="SCL", at=(4.6, 7.5)), dict(net="GND", at=(1.3, 0.775))]
PREROUTE_VIAS += [dict(net=NETS[n], at=(PAD_X[n], VIA_Y)) for n in (2, 3, 4)]
