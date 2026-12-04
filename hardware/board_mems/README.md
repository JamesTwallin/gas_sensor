# Phone-companion board: MEMS rig

The [board](../board/) plus a socket for the [MEMS blade](../mems_blade/): a test rig
that runs two cheap MEMS gas sensors beside the two Figaro sensors on the same air, to
decide which sensor a cheaper production unit should carry. Why, what was chosen, the
power and heat budgets, the costs and the comparison plan:
[docs/mems_rig.md](../../docs/mems_rig.md). Everything else is the same as the board:
read [the board's README](../board/README.md) for the board itself.

![top](preview/render_top.png)

**Status: built and working.** Two were made by JLCPCB in November 2026 and the first was
bench-tested on 2026-12-02 with a MEMS blade and an air blade fitted (results in
[docs/mems_rig.md](../../docs/mems_rig.md)). With J5 empty it works exactly like the board. It
fits the board's case with its own front shell
(`hardware/enclosure/stl/front_mems.stl`, `mems = true` in
`hardware/enclosure/case.scad`), which adds a slot for the blade. Both blades' tabs were lengthened on 2026-12-02 (see their READMEs), so order blades from
the current files.

## What changed from the board

| | Parts | What it does |
|---|---|---|
| **J5** + a second edge notch | 5 pads at 1.4 mm pitch on both faces of the board, joined by a via in each pad, between the LPG can and H1: MEMS A, GND, 3V3, +5V_MEMS, MEMS B (the same footprint as J3) | socket for the MEMS blade (SY-CH4-37BPM and MiCS-5524): the blade solders to the pad ends top and bottom, as the air blade does to J3 |
| **Q2** AO3401A, **Q3** 2N7002, R37, R38 100k, C32 1uF | high-side switch from +5V_HTR (taken at the LPG can's heater pin) | the blade's heaters, on their own enable (GPIO12, off at boot), so the firmware can stagger them after the Figaros |
| **U6 AIN3, U8 AIN3** | the two ADCs' spare inputs | MEMS A (0x48) and MEMS B (0x49), 16-bit |
| R35, R36 1M; C30, C31 100nF | pull-ups and filters on the two inputs | an empty socket reads above full scale, so the firmware can tell the blade is missing |

Pin by pin, against the board:

| | Board | MEMS rig |
|---|---|---|
| ADS1115 #1 (0x48) AIN3 | spare | MEMS A (SY-CH4-37BPM) tap |
| ADS1115 #2 (0x49) AIN3 | spare | MEMS B (MiCS-5524) tap |
| ESP32 GPIO12 | unused | MEMS heater enable (100k pull-down) |

Silkscreen: "MEMS" beside J5, and a "CH4 detector" label on the back.

## Firmware

```
pio run -d firmware/phone_board -e board_mems --target upload
```

The board's firmware plus the blade (the `board_mems` target sets `HW_MEMS`): it
checks for the blade at start-up and every sample, turns the MEMS heaters on 5 seconds
after the Figaro heaters (and off with them), waits 60 minutes before using the MEMS
readings, and counts burn-in hours. The MEMS data goes out on the Gas2 Bluetooth
characteristic and in extra USB log columns
([docs/phone_board.md](../../docs/phone_board.md)).

## The design is generated: edit `gen/design.py`, not the KiCad files

Exactly as for the board: the same scripts, the same order (`build_lib.py`,
`build_sch.py`, `build_pcb.py`, `route.py`, `tidy_silk.py`, `jlc_align.py`,
`export.py`). `gen/design.py` is the board's with the MEMS rig's parts, nets, notch
and placements added, each marked with a comment. The socket footprint is
`lib/phone_board.pretty/BladeSocket_1x05_P1.4mm`, the same two-face socket as J3 (0.7 mm
long pads: the row sits between the LPG can's courtyard and the H1 hole's, and J3's are
kept the same length to stay clear of the sensor housings). Its notch is 6.7 mm wide
with its inner edge at x 65.21, like J3's.

Both notches have relieved corners (`NOTCH_RELIEF_R` in `gen/design.py`, added
2026-11-14). The factory's cutter leaves every inside corner rounded, about 0.5 mm. A
blade's tab has square corners and only 0.1 mm of room each side, so on a plain
rectangular notch it would sit on those rounded corners and stop about 0.2 mm short of
the socket pads (more if the tab came out wide). Each side wall is now scooped away by a
0.55 mm arc that runs into the inner edge without cutting behind it, so the inner edge
is straight right into both corners and the blade lies flat against the pad ends. An
outline-only change like this goes into the routed board with `gen/redraw_outline.py`,
without a re-route. Checked after the change: 0 violations, 0 unconnected items,
0 schematic/board mismatches, and `check_fit.py` still passes.

Checks: `kicad-cli pcb drc --schematic-parity board_mems.kicad_pcb` and
`kicad-cli sch erc board_mems.kicad_sch`. Last run (2026-11-04, after giving J3 and
J5 their two-face 1.4 mm sockets, with J3's 3V3, SCL and SDA hand-routed to the ADC and
J5's sensor A tap and 5 V feed hand-routed to C30 and C32, because Freerouting kept
leaving one or two of them open): **0 violations, 0 unconnected items, 0 schematic/board
mismatches; ERC 0 errors, 0 warnings**, `gen/jlc_align.py` matched every new part to
LCSC's footprints, and `hardware/mems_blade/gen/check_fit.py` confirms the MEMS blade's
pads meet J5's. Links added after an autoroute go in `gen/design.py`'s PREROUTE and
into the routed board with `gen/add_preroutes.py`, which saves a full re-route (about
13 minutes for this board). Two things were needed
on the way. The schematic moved from A2 to A1: with the extra parts it ran off the
page, and the power-flag row at the bottom landed on a +3V3 pin, merging VBUS into
+3V3 in the netlist. And C31's GND pad has a filled via in the pad, as the copper fill
cannot reach it; J5's five pads each have one too, joining the top pad to its twin on the
bottom (the GND one also reaches the plane).

## Ordering from JLCPCB

As for the board: `production/gerbers.zip`, `bom.csv`, `cpl.csv`, 4 layers, 1.6 mm,
the same minimums and via-in-pad options. New to the BOM: Q2 (AO3401A, C15127, already
on the board as Q1), Q3 (2N7002, C8545), and more of the existing resistors and
capacitors. Order the [MEMS blade](../mems_blade/) and the
[air blade](../air_blade/) (blade and foot, one panel) with it.

Solder yourself: the two Figaro sensors, the air blade into J3, the MEMS blade into J5
(sensors facing away from the middle of the board), and if used the CO module and fan
on J4.

**Battery lead:** bring it up past the board's end at the **power-switch corner**, not
the USB-C corner as on the board: the MEMS blade stands there now.

## Known limitations

- Everything in [the board's list](../board/README.md#known-limitations).
- The MEMS blade sits above the LPG can when the case stands on its switch edge on a
  car mirror, so at stops it is in the can's warm air ([docs/mems_rig.md](../../docs/mems_rig.md#heat)).
- A fan on J4 together with the blade and a CO module is over the USB 500 mA budget:
  run a fan only with the battery fitted.
