# MEMS blade (for the MEMS rig)

A small plug-in board, 11.4 x 19.9 mm and 1.6 mm thick, that carries two MEMS gas
sensors for the [MEMS rig](../board_mems/)'s sensor comparison
([docs/mems_rig.md](../../docs/mems_rig.md)). It stands upright in a notch in the rig's
sensor end, beside the LPG sensor, and its tip stands 8 mm out of a slot in the case
face, so both sensors breathe the same air as the Figaro sensors and the air blade.

![top](preview/render_top.png)

**Status: built and working.** Made by JLCPCB in November 2026 and tested on the first MEMS
rig on 2026-12-02. It soldered on well. Its tab was lengthened from 0.5 to 1.5 mm below
the board the same day, to match the air blade.

**Redrawn on 2026-11-04 with the joint the
[air blade](../air_blade/README.md) now uses:** five 0.9 mm pads at 1.4 mm pitch on its
back face, running down the tab past the board's underside, soldered to J5's pads on
**both** faces of the board. There is nothing older to retrofit (the earlier drawings, with wire legs for a 0.95 mm-pitch J5,
were never ordered). Two checks guard against the mirror-image mistake of the first
drawing: `gen/build_pcb.py` refuses to write a blade with the pads the wrong way round,
and `gen/check_fit.py` reads the finished blade and board and confirms each pad lands on
its J5 pad with the same net.

## What is on it

| Ref | Part | LCSC | What it does |
|---|---|---|---|
| U1 | Saiya **SY-CH4-37BPM**, 3.8 x 3.8 mm | C22363924 | methane sensor (sensor A, `mems_a`) |
| R1 | 82 ohm, 0603 | C23255 | U1's heater resistor: 5 V in, about 3.6 V and 60 mW at the heater |
| R3, R4 | 10 k + 10 k, 0402 | C25744 | U1's load (20 k), read at the middle |
| U2 | SGX **MiCS-5524**, 5 x 7 mm | C3659348 | CO, hydrogen and other reducing gases, weak on methane (sensor B, `mems_b`) |
| R2 | 82 ohm, 0805 | C17841 | U2's heater resistor: about 2.4 V and 76 mW at the heater; it drops 84 mW itself, hence 0805 |
| R5, R6 | 100 k + 100 k, 0402 | C25741 | U2's load (200 k), read at the middle |
| C1 | 1 uF | C52923 | heater feed decoupling |
| C2 | 100 nF | C1525 | 3.3 V decoupling |
| J1 | 5 pads on the back face | (not assembled) | solder to the rig's J5, top and bottom of the board |

Pads, from the one nearest the LPG can: 1 sensor A output, 2 GND, 3 3.3 V, 4 switched
5 V for the heaters, 5 sensor B output. Held with the parts towards you and the tip up,
pad 1 is on the **right**, under the MiCS-5524, and a small **1** on the silkscreen marks
it on both faces.

The parts face the case's end wall, not the middle of the board: facing the middle, the
sensors would hit the case's H1 screw boss on the way into the shell. The pads are on the
back, the face that stands against the notch edge. The heater resistors and the load
resistors sit low on the blade, inside the case, so their warmth stays away from the
sensors.

## How it joins the board

The rig's J5 is five 0.9 mm wide pads at 1.4 mm pitch, 0.7 mm long, that run right to the
edge of a 6.7 mm notch, on the **top and the bottom** of the board, each pair joined by a
via in the pad. The blade's five pads run from 1.6 mm above the board's top down the tab
to 1.5 mm below its bottom. Stood in the notch, each blade pad passes the ends of both of
its J5 pads at a right angle and is soldered across both corners: two rows of joints,
1.6 mm apart, which is what stops the blade hinging. The tab is 6.5 mm wide in the
6.7 mm notch (0.1 mm of play a side), and the body's bottom edge rests on the board
either side of the notch (0.65 mm of it on the LPG can's side, 4.25 mm on the H1 side).

Why this and not a single row of joints: the first air blades were held by five joints
along one line on the board's top, and one of them worked loose and fell off twice in a
day (2026-11-04). The pads are also 0.9 mm wide with 0.5 mm gaps, instead of the 0.55 mm
pads at 0.95 mm pitch of the earlier drawing, so they can be soldered with an ordinary
iron. J5's pads are 0.7 mm long (the same socket footprint as the air blade's J3): the
row sits between the LPG can's courtyard and the H1 hole's, with no room for more.

## Ordering from JLCPCB

The blade is below JLC's minimum size for assembly, so order the ready-made panel in
**`production/panel/`**: 6 blades in a frame, with tooling holes and fiducials.

1. **PCB:** upload `production/panel/gerbers.zip`. 2 layers, **1.6 mm** (the case slot and
   J5's two rows of pads are made for 1.6). Leave Delivery Format at "Single PCB" (the
   file already is the panel), so the quantity counts panels.
2. **Assembly:** top side only, `production/panel/bom.csv` and
   `production/panel/cpl.csv`. Assemble **2 panels** (JLC's minimum) = 12 blades.
   Positions are already matched to LCSC's footprints (`gen/jlc_align.py`). Check the
   preview, especially both sensors' orientation.
3. **One blade in each panel has no methane sensor.** JLC had 11 SY-CH4-37BPM in stock
   on 14 November 2026 and two panels need 12, so the files leave it off the last blade
   (`U1_5`, bottom right of the panel seen from the parts side). Two panels give 10
   complete blades and 2 with only the MiCS-5524. To fit all six again when there is
   stock, empty `NOT_PLACED` in `gen/build_panel.py` and rebuild the panel.
4. **Breaking out:** each blade hangs on one small tab of drilled holes on each long
   side, about level with the case face. Bend the blade out, then **file both nubs
   flush**, or they catch in the case slot.

`production/gerbers.zip`, `bom.csv` and `cpl.csv` (one blade) are kept for reference.
Order the [MEMS rig board](../board_mems/) at the same time: the blade only fits a board
made from files dated 2026-11-04 or later.

## Fitting it to the MEMS rig

You need flux, a fine soldering tip, thin solder (0.5 mm) and a multimeter, as for the
air blade. No wire, no epoxy.

1. Put the blade's tab into the notch beside the LPG can (the one labelled MEMS), with
   the **parts facing away from the middle of the board**, towards the end of the board,
   and the **1** and the MiCS-5524 on the LPG can's side. Seen from the end of the board
   the methane sensor (37BPM) is on the left and the MiCS-5524 on the right, over the LPG
   can's side. The body's bottom edge sits flat on the board and the pads stand against
   J5's pad ends. It should sit without play. Don't tin J5 first: a blob on a pad end
   holds the blade off.
2. Solder the **five top joints**, each a fillet across the corner between the blade pad
   and the end of its J5 pad.
3. Turn the board over. The tab shows in the notch with the pads running down it, and
   J5's bottom pads end at the notch edge. Solder the **five bottom joints** the same way.
4. Check with the meter that no two neighbouring pads are joined. Pad 3 (3.3 V) sits
   0.5 mm from pad 2 (GND) on one side and pad 4 (5 V) on the other: a bridge to GND makes
   the whole board look dead, a bridge to 5 V would put 5 V on the 3.3 V rail. Unpowered,
   the 3V3 and GND test pads (TP4 and TP3, in the row above the USB socket) must not beep,
   and TP4 to J5 pad 4 must not beep either.
5. **Check it works.** Power the board on USB: the serial log should say "MEMS blade
   fitted" with the two tap voltages, and the `mems_a` / `mems_b` columns fill in once the
   MEMS heaters come on.
6. Fit the board into the MEMS rig's front shell
   (`hardware/enclosure/stl/front_mems.stl`, printed from the current `case.scad`: the
   slot moved 0.4 mm towards the end wall with this blade) straight down: the blade goes
   out through the slot beside the LPG cap.
7. Bring the battery lead up past the **other** end corner (the power-switch side) and
   over the board to the battery plug: the blade now stands where the lead goes on the
   plain board.

**Soldering with the board on** does no harm to J5's nets, but switch off anyway.

### Why it was redrawn

Three drawings, none made. The first (2026-10-19) was a mirror image, the same mistake as
the first batch of air blades (soldered in, one of those stopped the board's I2C bus),
and its flat foot pads would also have missed J5 by about 0.3 mm each way. The second
(2026-10-22) had the parts the right way round and wire legs in plated holes instead of
flat pads, to make up the gap. The third, this one (2026-11-04), takes the joint the air
blade had to move to after a soldered blade worked loose and fell off: wider pads at a
wider pitch, a tab that fills the notch, and joints on both faces of the board.

## Before you survey

- **Burn in 48 hours** with the board running (the firmware counts the hours). The
  Saiya datasheet asks for at least 4 hours powered after soldering.
- **Warm up 60 minutes** after every power-up. The firmware ignores the MEMS readings
  until then.

## The design is generated: edit `gen/design.py`, not the KiCad files

As for the air blade. `gen/design.py` holds the parts, nets, LCSC numbers, outline
and placement; the scripts build the KiCad project from it. The top of `design.py`
spells out the orientation (which way the blade is drawn, and why) and the coordinate
mapping to the rig board: read it before moving anything.

| Step | Command (from this folder) |
|---|---|
| pad footprint | `python gen/footprints.py` (after changing the pads or the tab) |
| schematic | `python gen/build_sch.py` |
| board (placed) | `"C:\Program Files\KiCad\9.0\bin\python.exe" gen/build_pcb.py` (refuses a mirrored drawing) |
| autoroute | `...\python.exe gen/route.py` (needs `JAVA` and `FREEROUTING`, as for the MEMS rig board) |
| fit against the rig board | `...\python.exe gen/check_fit.py` (reads both finished boards) |
| JLC placement | `...\python.exe gen/jlc_align.py` (needs `EASYEDA2KICAD`) |
| fab files + renders | `python gen/export.py` |
| 6-up panel | `...\python.exe gen/build_panel.py` (needs `kikit` in KiCad's python) |

The two sensor footprints, symbols and 3D models came from LCSC through
easyeda2kicad (`lib/`). Their pins were checked against the datasheets: on the
37BPM, pads 1 and 5 are the heater and 3 and 7 the sensing electrodes; on the
MiCS-5524, C and F are the heater and D and G the sensing electrodes. The blade's own
pad footprint, `lib/mems_blade.pretty/BladePads_1x05`, is written by `gen/footprints.py`
on the back copper layer.

Checks: `kicad-cli pcb drc --schematic-parity mems_blade.kicad_pcb` and
`kicad-cli sch erc mems_blade.kicad_sch`. Last run (2026-11-04): **0 violations,
0 unconnected pads, 0 parity errors; ERC 0 errors, 0 warnings**; the panel 0 violations;
`gen/check_fit.py` OK. Freerouting necked four tracks down to 0.112 mm on this blade;
`gen/route.py` now widens such tracks to their net class's width instead of dropping them.

## Not known yet

- Whether a real blade sits and solders as drawn. The fit check reads the drawings, not
  a board.
- Whether the load resistors (20 k, 200 k) put each sensor's clean-air output in a
  good range. Check once a blade runs: aim for roughly 100 to 800 mV at the tap.
- The MiCS-5524's response time, temperature and humidity behaviour, and burn-in.
