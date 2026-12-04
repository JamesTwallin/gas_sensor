# Atmospheric methane detector

A pocket-sized gas detector you carry on a walk, or mount on a car, to find
methane leaks.

- A small circuit board holds two gas sensors, one for methane and one for LP
  gas (propane and butane).
- The board sends its readings to an app on your phone over Bluetooth.
- The app shows you when the gas level suddenly rises, and saves the readings
  together with your GPS position.
- Afterwards, scripts in this repository turn a recording into a map.

This is a home-built, citizen-science project. It is not a certified safety
device. It is best at showing *where* gas rises. The app also shows a rough
methane level in parts per million, worked out by testing one unit next to a
laboratory methane analyser (see [How it finds gas](#how-it-finds-gas)).

**Do not take it inside a gas or oil site.** The sensors have heaters that run
hot and the board has a lithium battery. It is not certified for places where
flammable gas can build up, such as well pads, tank batteries or compressor
stations. Use it from public roads, footpaths or the fence line.

<p align="center">
  <img src="hardware/board_mems/preview/render_iso.png" alt="Picture of the circuit board. The two round Figaro sensor positions and the two notches for the plug-in blades are on the right-hand end." height="260">
  <img src="hardware/mems_blade/preview/render_iso.png" alt="Picture of the MEMS blade: a small plug-in board carrying the two cheap gas sensors." height="260">
  <img src="hardware/enclosure/build/assembly.png" alt="Picture of the 3D-printed case, opened up, with the board and battery inside." height="260">
</p>
<p align="center"><em>The board, the MEMS blade with its two cheap sensors, and the printed case.</em></p>

## Headlines (December 2026)

- **It finds real leaks.** On drives and walks it has picked out leaks from the
  road, including one that nobody had reported.
- **Its readings have been checked against a laboratory instrument.** On
  23 November 2026 one unit was tested next to a LI-COR methane analyser. Its
  rough ppm figure was usually within about 40% of the LI-COR's (more below).
- **A £2 sensor looks as good as a £23 one, so far.** The new MEMS rig carries
  cheap chip sensors alongside the Figaro sensors. In a kitchen test on
  2 December 2026 the £2 methane sensor caught every whiff of gas, and reacted
  three to four times faster than the Figaro. It still needs testing outdoors.
- **It could cost under £20 a unit at volume.** With only the cheap sensors, a
  complete unit costs about £80 to make two of, and an estimated £18 each for 500
  (see [What it costs](#what-it-costs)).
- **The new plug-in boards are made and working.** Both have since been given a
  longer tab so they are easier to solder, and the case has bigger openings so
  they slide in easily.

## The board

The main board is [hardware/board](hardware/board/), 66 × 36 mm. It has been
made by JLCPCB and works (October 2026). Order it with the files in
[hardware/board/production](hardware/board/production/).

The **air blade** ([hardware/air_blade](hardware/air_blade/)) is a tiny plug-in
board that measures airflow and the outside air's temperature and humidity. It
stands in a notch at the end of the board and is soldered to a row of pads
there, on the top and the bottom. The board works without it.
- An earlier, smaller version is fitted to two boards and works.
- The current version (wider pads, soldered on both sides of the board) was made
  in November 2026. Its tab was too short to solder well underneath, so on
  2 December the tab was made 1 mm longer. Order new blades from the current files.

[hardware/board_mems](hardware/board_mems/) is the **MEMS rig**: the same board
with a second plug-in, the **MEMS blade**
([hardware/mems_blade](hardware/mems_blade/)). It carries two cheap gas sensors
made as tiny chips (MEMS sensors), costing a few pounds instead of about £23
each. The cheap sensors and the Figaro sensors breathe the same air, so you can
see whether the cheap ones are good enough.
- The first rig was built and tested on 2 December 2026. In a kitchen test the
  £2 methane sensor (Saiya SY-CH4-37BPM) caught every whiff of gas from a cooker
  hob, including one the Figaro methane sensor missed. It reacted in 0.5 to 3
  seconds; the Figaro took 8 to 12 seconds.
- It has not been tested outdoors or against the laboratory analyser yet. The
  full story is in [docs/mems_rig.md](docs/mems_rig.md).

<p align="center">
  <img src="docs/images/mems_kitchen_test.png" alt="Chart of the kitchen test. Top: the Figaro methane sensor and the cheap 37BPM methane sensor. The cheap sensor jumps sharply at every whiff of gas, a few seconds before the Figaro's slower rise. Bottom: the Figaro LP-gas sensor and the cheap MiCS-5524, which barely moves for the hob gas but jumps hugely for the other gas." width="800">
</p>

In the chart, each dashed line is a whiff of gas. The cheap methane sensor
(purple, top) jumps the moment gas arrives and drops back within seconds. The
Figaro (blue) rises more slowly and takes minutes to settle. The cheap MiCS-5524
(pink, bottom) barely moves for gas from the hob, but jumps for the other gas,
which contains hydrogen. That difference could help tell a gas leak apart from
sewer smells or exhaust.

Older designs (the first prototype, earlier boards and cases) are in
[archive/](archive/), for reference only.

## What you need

| Item | Where to get it | Notes |
|---|---|---|
| The circuit board | Order from [JLCPCB](https://jlcpcb.com/) using the files in [hardware/board/production](hardware/board/production/). | It arrives with almost every part already soldered on. The [board guide](hardware/board/README.md) lists which options to pick when ordering. |
| Methane sensor: Figaro **TGS2611-E00** | [RS Components, stock no. 134-6647](https://uk.rs-online.com/web/p/environmental-sensor-ics/1346647) | You solder this on yourself. It has four legs. |
| LP-gas sensor: Figaro **TGS2610-D00** | RS Components, stock no. 134-6641 (search for it on your country's RS site) | You solder this on yourself too. |
| Battery | EEMB 103454RP, 2000 mAh 3.7 V LiPo with a JST-PH plug (Amazon, eBay or EEMB's own shop) | **Check the red and black wires before plugging it in**, see below. It is the size the case is made for; any single-cell 3.7 V LiPo with a JST-PH plug and built-in protection works outside the case. |
| USB-C cable | Any | For charging the battery and loading the software. |
| Android phone | | For the app. An iPhone works only if you build the app yourself. |
| Case (optional) | 3D-print it from [hardware/enclosure](hardware/enclosure/) | Also needs four M2 × 8 mm and two M2 × 5 mm self-tapping screws. |

The two sensors cost about £23 each. Not every electronics shop stocks
them, so use the part names above when searching.

**Battery wires.** Batteries with the same plug are not all wired the same way
round. Some come with red and black swapped compared to what this board
expects, and the two metal pins have to be swapped over in the plug. A battery plugged in the wrong way round does no damage, but the board
will not switch on. The [board guide](hardware/board/README.md#before-you-power-it)
shows which side is positive.

## Putting it together

1. **Order the board** from JLCPCB.
2. **Solder on the two sensors.** Line up the small tab on each sensor with the
   notch printed on the board.
3. **Load the software onto the board.** Install
   [PlatformIO](https://platformio.org/), plug the board into your computer with
   the USB-C cable, **switch the board on** (with the switch off, the computer
   cannot see the board at all, even on USB), and run these from this folder:

   ```
   pio run -d firmware/phone_board                    # build
   pio run -d firmware/phone_board --target upload    # load it onto the board
   ```

   A new board arrives empty and will not show up properly until it has been
   loaded once: hold the **BOOT** button, tap **RESET**, let go of **BOOT**, and
   run the upload again. Press **RESET** afterwards to start it. Use a USB cable
   that carries data; some only charge.
4. **Install the app.** On an Android phone, scan this code, or open the
   [direct link](https://expo.dev/artifacts/eas/GfUwoBCFfugQeaA97EXnztzByZKVXR2_-AvwwxxLo4k.apk)
   on the phone. Your phone will ask for permission to install it.

   <img src="docs/images/android-app-qr.png" alt="QR code that downloads the Android app" width="220">

   This is the version built on 2 October 2026. The download is stored by Expo
   and will be removed after a while. If the code has stopped working, or you
   have an iPhone, build the app yourself: see the [app guide](app/README.md).
   The app has a pretend sensor built in, so you can try it before you have a
   board.
5. **Plug in the battery**, after checking the wires (above). Plugging in the
   USB-C cable charges it.
6. **Go for a walk.** Switch the board on, open the app, tap **Connect**, pick
   your board from the list, and tap **Record**.

A quick way to check it works: let a little gas out of an unlit cigarette
lighter near the sensors, for a second or two only. The LP-gas reading should
jump. The methane reading will not, because that sensor has a filter that blocks
lighter gas.

## How it finds gas

The sensors do not give a steady number. Their readings drift up and down with
the temperature, the humidity and the wind, even in clean air. So the app does
not look at how high the reading is. It looks at how fast the reading is
*changing*. Walking into a patch of gas makes the reading shoot up within a
second or two, and the app flags that moment.

The app also shows a rough methane level in parts per million (ppm). To get
that, on 23 November 2026 one unit was tested next to a LI-COR, a laboratory
instrument that measures methane accurately. It sniffed bags of gas of known
strength, then went on a walk and a drive through real clouds of gas. The app
uses the results to turn the sensor readings into ppm.
- On the drive, its figure was usually within about 40% of the LI-COR's.
- It can't see methane below about 3 ppm with the LP-gas sensor, or about 10 ppm
  with the methane sensor. Normal outdoor air has about 2 ppm.
- Only one unit was tested, so treat the numbers as a guide.

<p align="center">
  <img src="docs/images/licor_check.png" alt="Chart comparing the detector with the LI-COR on a walk and a drive. The detector's LP-gas sensor line follows the LI-COR's line closely through the clouds of gas, and both sit near 2 ppm in clean air. The methane sensor's line is faded below 10 ppm, where it is not reliable." width="800">
</p>

In the chart, the black line is the LI-COR and the orange line is the detector's
LP-gas sensor. On the walk (top) and the drive (bottom) they rise and fall
together. The blue line is the detector's methane sensor. It is faded below
10 ppm, where it can't be trusted.

The script that worked this out is [tools/licor_cal.py](tools/licor_cal.py).

More detail, for those who want it:

- [docs/phone_board.md](docs/phone_board.md): how the board is designed and
  how it talks to the phone.
- [docs/sensors.md](docs/sensors.md): how the sensors behave, and what can
  fool them.
- [docs/plume_signatures.md](docs/plume_signatures.md): what tells a real leak
  from exhaust or a hot stop, with examples from real drives.
- [docs/mems_rig.md](docs/mems_rig.md): the cheap MEMS sensors, how they are
  being tested, and what they cost.
- [docs/PROTOCOL.md](docs/PROTOCOL.md): how to run a survey so the results can
  be compared.
- [docs/REPORT.md](docs/REPORT.md): what the drives so far have shown.
- [app/README.md](app/README.md): the app.

## What it costs

Rough cost of one complete unit (board, plug-ins, battery and printed case),
in pounds before VAT. It doesn't include the phone or your time.

| | 2 units | 5 units | 50 units | 500 units |
|---|---|---|---|---|
| With the cheap MEMS sensors | £80 | £55 | £27 | £18 |
| With the two Figaro sensors | about £125 | about £100 | | |

- The 2-unit figures come from the November 2026 JLCPCB order. The 50- and
  500-unit figures are estimates.
- Small orders cost much more per unit because JLCPCB's set-up fees are shared
  over fewer boards.
- The Figaro sensors cost about £23 each, which is why the MEMS sensors matter.

The cost breakdown is in [docs/mems_rig.md](docs/mems_rig.md).

## Making a map from a recording

The app saves each walk as a spreadsheet-style file (a CSV). Share it from the
app's **Surveys** tab to your computer and put it in the `tools/data/` folder.
Then, with [Python](https://www.python.org/) installed:

```
pip install -r tools/requirements.txt   # once
python tools/plot_map.py                # makes a map for every recording
python tools/plot_survey.py             # makes a video for every recording
```

- [plot_map.py](tools/plot_map.py) draws your route on a satellite photo,
  coloured by the sensor reading. The maps appear in `tools/maps/`.
- [plot_survey.py](tools/plot_survey.py) makes a video of the readings over
  time. The videos appear in `tools/videos/`.

Recordings contain your GPS positions, so `tools/data/` is never uploaded to
GitHub.

## What is in this repository

```
app/              the phone app
firmware/         the software that runs on the board
hardware/
  board/          the board: design files and the files to order it
  board_mems/     the MEMS rig: the board with a socket for the MEMS blade (built, works)
  air_blade/      the airflow plug-in (made; tab lengthened since)
  mems_blade/     the cheap-sensor plug-in for board_mems (built, works; tab lengthened since)
  enclosure/      the 3D-printed case
docs/             how the board and the sensors work, and what the drives found
tools/            scripts that turn recordings into maps and videos, and the
                  calibration against the laboratory analyser
archive/          old versions, kept for reference
```

## Licence

Firmware is MIT (see [LICENSE](LICENSE)). The hardware design will be released
under CERN-OHL-S once it is ready.
