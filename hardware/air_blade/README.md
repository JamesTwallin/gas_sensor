# Air blade

A tiny plug-in board for the [phone-companion board](../board/). It stands upright in
the notch in the board's sensor end, between the two gas sensor cans, and pokes 4.5 mm
out through a slot in the case face, so its tip sits in the outside air level with the
gas sensors' caps. It carries:

- **an outside-air temperature/humidity sensor** (SHT40-CD1B, I²C address 0x46;
  an SHT40-BD1B at 0x45 works too, but never an -AD1B, which clashes with the
  board's own). The board's own SHT40 (0x44) sits inside the case and reads the
  case air, warmed by the gas sensors' heaters; this one reads the street;
- **the heated airflow thermistor** (a 1 kΩ NTC). Moving air cools it; the
  firmware turns that into an airflow index for the gas detector
  ([docs/HARDWARE.md](../../docs/HARDWARE.md) section 1). The SHT40 beside it gives
  it the air temperature it needs.

![parts side](preview/render_top.png)

## Status: made and fitted; tab lengthened since

Made by JLCPCB in November 2026 and fitted to the first MEMS rig, where it works. The joints
under the board were hard to solder because the tab only reached 0.5 mm below it, so on
2026-12-02 the tab was lengthened to 1.5 mm below the board. Order new blades from the
current files.

The design passes KiCad's checks (and the build script's orientation check, below), and
a 3D check shows it clears the case, both sensor cans and the back tray. It replaces the
1.0 mm-pitch blade ([archive/air_blade_1mm_pitch](../../archive/air_blade_1mm_pitch/)),
which was soldered to two boards on 2026-11-04 and works, but was a fiddle to solder
(0.6 mm pads 0.4 mm apart) and wobbled (a 4 mm tab in a 5 mm notch, one row of joints).
This design has bigger pads further apart, a tab that fills the notch, and a second row
of joints on the underside of the board.

**It needs a board made from the current files** (J3 pads on both faces at 1.4 mm pitch,
a 6.7 mm notch). Boards made from files dated before 2026-11-04 have the 1.0 mm socket
and take only the archived blade.

## How it joins the board

The board's socket, J3, is five 0.9 mm wide, 0.7 mm long pads at 1.4 mm pitch (0.5 mm
gaps) ending at the notch's inner edge, on the **top and the bottom** of the board (a via in each pad joins
the two). The blade's five pads are on its parts face, at the same pitch, and run from
1.6 mm above the board's top, down the tab, to 1.5 mm below the board's bottom. With the
blade standing in the notch, each blade pad passes the ends of both its J3 pads at a right
angle, and a fillet of solder across each corner joins them: ten joints in two rows,
1.6 mm apart. The two rows are what hold the blade rigid; one row let it hinge.

- **The tab fills the notch.** 6.5 mm in a 6.7 mm notch, 0.1 mm a side, so the blade
  cannot rock sideways before it is soldered.
- **The shoulders rest on the board** either side of the notch, at board y 11.4–12.15
  and 18.85–19.6, 1 mm clear of the sensor cans' flanges, and set the blade's height.
- **Pads 1 and 5 sit out on the shoulders**, with their outer edges on the tab's sides.

| Blade pad (from the left, seen from the parts side) | Signal | J3 pad |
|---|---|---|
| 1 | heated thermistor | 1 (nearest the CH4 can) |
| 2 | GND | 2 |
| 3 | 3.3 V | 3 |
| 4 | SCL | 4 |
| 5 | SDA | 5 |

**Which way round.** Hold the blade with its parts facing you and the tip up: pad 1,
the **chamfered shoulder corner**, the silkscreen **1** and the thermistor prong are all
on your **left**. On the board, the parts face the board's middle and the thermistor
prong is on the CH4 can's side. The first-batch blades were drawn as if seen from
behind, so their pad order was reversed (GND on SCL, SDA on the thermistor feed), which
stops the board's I²C bus working; `gen/build_pcb.py` now refuses to write a board with
pad 1 on the right, the thermistor right of the SHT40, or any part on the back.

## Shape

2 layers, **1.6 mm thick**, 8.2 × 16.4 mm.

- **Tip: two prongs, 1 mm apart.** The SHT40 and its capacitor are on one, the heated
  thermistor on the other, so the thermistor's warmth (2.7 mW) does not reach the SHT40.
  The gap runs down to just below the case face.
- **Body** 4.7 mm wide where it passes through the case, widening 2.3 mm above the board
  to the **shoulders** (8.2 mm, the left one chamfered), with a **tab** (6.5 mm wide,
  2.1 mm deep) below that drops through the notch and stands 0.5 mm proud of the board's
  underside.
- **No copper pours,** and thin (0.15 mm) tracks on the prongs: copper would carry the
  thermistor's heat away and blunt the airflow signal. Lower down, inside the case, the
  tracks are 0.25 mm.

## Parts

All three are assembled by JLC (LCSC numbers in `production/bom.csv`):

| Ref | Part | LCSC | What it does |
|---|---|---|---|
| U1 | Sensirion SHT40-CD1B-R3 | C7461852 | outside-air temperature and humidity, I²C 0x46 |
| C1 | 100 nF 0402 | C1525 | U1's supply decoupling |
| RT1 | Murata NCP18XQ102J03RB, 1 kΩ NTC, 0603, B 3650 K | C152577 | heated airflow thermistor, fed 2.7 mW through the board's R28 (1 kΩ) |

## Ordering from JLCPCB

The blade is too small for JLC to assemble on its own, and JLC's own panel option
("Panel by JLCPCB") only does V-cut, which can't follow the forked tip or the shoulders.
So order the ready-made panel in **`production/panel/`**: 6 blades in a 43 × 47 mm frame,
with tooling holes and alignment marks for the assembly machine.

![panel](production/panel/render_top.png)

1. **PCB:** upload `production/panel/gerbers.zip`. 2 layers, **1.6 mm** thick.
   Leave **Delivery Format at "Single PCB"**: the file already is the panel, so the
   quantity counts panels (minimum 5 = 30 blades of bare board). 0.15 mm track and
   clearance, 0.45 mm vias with a 0.2 mm drill. No via sits in a pad (the first
   order had vias in C1's and RT1's pads, which JLC flagged for starved joints; moved
   2026-11-21), so no via filling is needed. JLC's check may
   flag the five pads for running up to the blade's edge: that is intended.
2. **Assembly:** top side only, `production/panel/bom.csv` and
   `production/panel/cpl.csv`. Assemble **2 panels** (JLC's minimum) = 12 blades.
   Look over JLC's placement preview, especially each U1's pin-1 corner
   (positions matched to LCSC's footprints by `gen/jlc_align.py`).
3. **Breaking out:** each blade hangs on two small tabs of drilled holes on its body's
   sides, below the fork. Bend each blade out with pliers, then file the two nubs flush
   so the blade slides through the case slot. The tips, the shoulders and the tab have
   no tabs, so they need no filing.

`production/gerbers.zip`, `bom.csv` and `cpl.csv` (one blade) are kept for reference.

## Fitting it to the board

You need flux, a fine soldering tip, thin solder (0.5 mm) and a multimeter. The board
must be one made from the current files (J3 pads on both faces; see Status above).

1. Put the blade's tab into the notch, **parts facing the middle of the board**, the
   chamfered shoulder, the **1** and the thermistor prong on the CH4 can's side, shoulders
   flat on the board and the pads against J3's pad ends. It should sit without play. Don't
   tin J3 first: a blob on a pad end holds the blade off.
2. Solder the **five top joints**, each a fillet across the corner between the blade pad
   and the end of its J3 pad.
3. Turn the board over. The tab shows in the notch with the pads running down it, and
   J3's bottom pads end at the notch edge. Solder the **five bottom joints** the same way.
4. Check with the meter that no two neighbouring pads are joined, and, unpowered, that
   the board's 3V3 and GND test pads (TP4 and TP3, in the row above the USB socket) don't
   beep: J3's 3.3 V pad sits 0.5 mm from its GND pad, and a bridge there makes the whole
   board look dead (no USB at all). The same goes for a board that has had a blade
   removed: wick J3 clean first, top and bottom.
5. **Check it works.** Power the board on USB: the serial log should say "Air blade
   SHT40 found at 0x46", and the `airflow_raw` column should read about 1700 mV.
6. **Fit the board into the front shell** straight down, not tilted: the blade slides
   into a guide on the inside of the face and out through the slot between the sensor
   collars. Use a shell printed from the current `hardware/enclosure/case.scad`: the
   slot is 0.7 mm further from the board's middle than in shells for the 1.0 mm-pitch
   blade.

No epoxy is needed: the two rows of joints hold it. **Soldering with the board on**
(SW1 up) does no harm to J3's nets, but switch off anyway.

**Earlier blades:** the 1.0 mm-pitch blade
([archive/air_blade_1mm_pitch](../../archive/air_blade_1mm_pitch/)) fits boards made
before 2026-11-04; the first batch
([archive/air_blade_first_batch](../../archive/air_blade_first_batch/)) is drawn
mirror-image and stops the I²C bus working if soldered the normal way.

## Firmware

Nothing to set: the board's firmware (`pio run -d firmware/phone_board -e
board`) looks for an SHT40 at 0x45, then 0x46, at start-up. When it finds one, that
supplies the temperature and humidity (to the phone and to the gas detector), the
on-board SHT40 is logged as `case_temp_c` / `case_rh_pct` on USB serial, and the
Info JSON says `"t_src":2`. The airflow index needs no calibration: the firmware
(1.2.0+) learns the bead's still-air value as the board runs, starting from a default
for this blade's bead ([docs/HARDWARE.md](../../docs/HARDWARE.md) section 1.6).

## The design is generated

Edit `gen/design.py`, then:

| Step | Command |
|---|---|
| footprint | `python gen/footprints.py` |
| schematic | `python gen/build_sch.py` |
| board (placed and routed: every track is in `design.py`; refuses a mirrored drawing) | `"C:\Program Files\KiCad\9.0\bin\python.exe" gen/build_pcb.py` |
| JLC placement | `...\python.exe gen/jlc_align.py` |
| fab files + renders | `python gen/export.py` |
| 6-up panel for ordering (needs `pip install kikit` in KiCad's python) | `...\python.exe gen/build_panel.py` |

The copper-to-edge rule (0.2 mm, except the five pads) is in `air_blade.kicad_dru`,
written by `build_pcb.py`.

Checks: `kicad-cli pcb drc --schematic-parity air_blade.kicad_pcb`, `kicad-cli sch
erc air_blade.kicad_sch`, and the same DRC on `build/panel/air_blade_panel.kicad_pcb`.
Last run (2026-10-22): 0 violations, 0 unconnected, 0 parity issues on both; ERC 0
errors.

## Not known yet

- How much the thermistor self-heats on the blade (an estimate is about 1 °C:
  some of its heat goes into the blade, not the air), and how strongly its
  reading follows airflow. The still-air calibration and the airflow survey in
  [docs/PROTOCOL.md](../../docs/PROTOCOL.md) measure both.
