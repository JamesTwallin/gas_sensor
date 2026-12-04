# Air blade, 1.0 mm-pitch version (2026-10-22 to 2026-11-04)

The air blade as it was between the first batch ([air_blade_first_batch](../air_blade_first_batch/))
and the current design in [hardware/air_blade](../../hardware/air_blade/). Kept because
boards exist with its socket: **boards made from files dated before 2026-11-04** have
J3 as five 0.6 mm pads at 1.0 mm pitch on the top face only, and a 5.0 mm notch. Only
this blade fits them. The current blade needs the current board (0.9 mm pads at 1.4 mm
pitch, on both faces of the board, 6.7 mm notch) and does not fit older boards.

Blades of this design were soldered to two boards on 2026-11-04 and both work: the
board finds the blade's SHT40 at 0x46 and reads the heated thermistor. What was wrong
with it, and why it was replaced:

- **Soldering was a fiddle.** The pads are 0.6 mm wide and 0.4 mm apart, and the 3.3 V
  pad sits next to GND: a bridge there makes the whole board look dead.
- **It wobbled.** Its 4.0 mm tab sat in a 5.0 mm notch with a millimetre of play, and all
  five joints were on one line along the board's top surface, so the blade could hinge
  about that line.

The current design has 0.9 mm pads 0.5 mm apart, a tab that fills the notch, and pads
that run down the tab past the board's bottom to a second row of J3 pads on the
underside, so it is soldered top and bottom and cannot hinge.

## What is here

The files were regenerated from `design.py` and `footprints.py` with the current
`hardware/air_blade/gen/` scripts (the design itself was never committed: this is a
reconstruction of the 2026-10-22 files, which produce the same board).

| File | What it is |
|---|---|
| `design.py`, `footprints.py` | the generator inputs: drop them into `hardware/air_blade/gen/` to rebuild |
| `air_blade.kicad_pcb`, `air_blade.kicad_sch` | the KiCad project |
| `BladePads_1x05.kicad_mod` | the blade's pad footprint |
| `BladeSocket_1x05_P1.0mm.kicad_mod` | the board's J3 footprint for this blade (was `hardware/board/lib/phone_board.pretty/`) |
| `production/` | gerbers, BOM and placement for one blade and for the 6-up panel (JLC order files) |

## Fitting one to an older board

As in the current [hardware/air_blade/README.md](../../hardware/air_blade/README.md), but
with one row of joints: stand the tab in the notch with the parts facing the middle of
the board and the thermistor prong on the CH4 can's side, shoulders flat on the board,
solder the five pads to the ends of J3's pads with a fillet across the corner, and check
with a meter that no two neighbours are joined (TP4 to TP3 must not beep). A bead of
epoxy along the shoulders helps with the wobble. Boards made before 2026-10-22 need the
notch's inner edge filed back until J3's pad ends show.
