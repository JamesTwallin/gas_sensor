# Telling a leak from the rest: what is present, what is not

Written 5 November 2026 from the surveys so far. Every number below is measured
from a logged event; nothing is from a datasheet. The question it answers: when
both gas sensors rise, which features say "leak" and which say "something else"?
The short answer is that the **shape in time says nothing**, and the decision rests
on the two channels' ratio, the temperature and humidity record, whether the car
was moving, and whether it comes back.

## The events behind the table

| | When | What it was |
|---|---|---|
| **Confirmed gas leak** | 11 Oct, three passes: 65 km/h, 43 km/h, then stopped beside it 3 min | the one confirmed outdoor leak, checked by the user |
| **Exhaust plume** | 5 Nov 08:27 and 08:52, two stops of about 5 min in traffic | warm dry air on the sensor, from the vehicle ahead or own; the firmware classed the first THERMAL |
| **Departure from a hot stop** | 4 Nov 16:41, 5 Nov 08:57 and 16:48, the same road out of the same parking place | the sensor cools 10 to 15 K in half a minute as the car sets off; the detector's conditions model overshoots and the residual is +550 mV on both channels while the raw reading falls. The firmware suppresses the alarm; the stack did not, until 5 November |
| Lighter, for the ratio | 4 Nov 18:43, bench | a lighter's gas held near the sensors, no flame: CH4/LPG 0.50 |
| Not yet logged | an exhaust cloud driven through at speed | follow a diesel for ten minutes with the logger on; until then the "at speed" cells are expectation |

The unidentified events of 5 Nov while moving (08:21 at 35 km/h, 08:35 at
48 km/h, 09:02 LPG-only at 72 km/h) are left out of the table: they are what the
table is for, and they are not labelled. On it they read ratio 0.66 to 0.70,
temperature flat, crossed once. Lean, not verdict.

## The table

One row per logged event, one column per feature, yes or no, with the measured
value in brackets. "–" means it could not be measured: no GPS for "stopped", no
thermistor on that board for "still air", the event stood alone so nothing to
repeat against. "Flagged" is the detector's verdict, from the log where the
firmware had it and from `tools/replay.py` where it did not. "Holds" is whether
the CH4 sensor was still above half its peak 100 to 140 s after the peak.

| Event | What it was | Both channels rise | LPG rises more (CH4/LPG < 0.6) | Sensor warms > 3 K | RH drops > 10 points | Stopped | Still air (index < 0.5) | Flagged by the detector | Holds 2 min after the peak, stopped | Repeats on other drives |
|---|---|---|---|---|---|---|---|---|---|---|
| Confirmed leak, 65 km/h, 11 Oct | gas leak | **yes** (49 / 88 mV) | **yes** (0.56) | no (+0.2 K) | no (-0) | no | – | **yes** | – | **yes** |
| Confirmed leak, 43 km/h, 11 Oct | gas leak | **yes** (97 / 208 mV) | **yes** (0.47) | no (+0.2 K) | no (-3) | no | – | **yes** | – | **yes** |
| Confirmed leak, stopped 40 s, 11 Oct | gas leak | **yes** (268 / 469 mV) | **yes** (0.57) | no (+1.0 K) | no (-4) | **yes** | – | **yes** | no | **yes** |
| Lighter gas, bench, 4 Nov | lighter | **yes** (707 / 1395 mV) | **yes** (0.51) | no (+1.5 K) | no (-3) | **yes** | – | no | – | – |
| Hot stop, 5 Nov 08:27 | exhaust / heat | **yes** (178 / 124 mV) | no (1.44) | **yes** (+8.2 K) | **yes** (-25) | **yes** | no (1.46) | **yes** | no | no |
| Hot stop, 5 Nov 08:52 | exhaust / heat | **yes** (296 / 231 mV) | no (1.28) | **yes** (+11.3 K) | **yes** (-35) | **yes** | no (1.05) | no | no | no |
| Hot stop, 5 Nov 09:03 | exhaust / heat | **yes** (226 / 205 mV) | no (1.10) | **yes** (+6.2 K) | **yes** (-24) | no | no (0.86) | no | – | no |
| Moving, 5 Nov 08:21, 35 km/h | unknown | **yes** (43 / 65 mV) | no (0.66) | no (+0.2 K) | no (-0) | no | no (1.30) | no | – | no (re-passed twice that afternoon, nothing) |
| Moving, 5 Nov 08:35, 48 km/h | unknown | **yes** (90 / 129 mV) | no (0.70) | no (+0.4 K) | no (-1) | no | no (1.16) | no | – | partly (afternoon: one pass raised, one not) |
| Moving, 5 Nov 16:09, 29 km/h, same road as 08:35 | unknown | **yes** (179 / 144 mV) | no (1.24) | no (+1.2 K) | no (-0) | no | no (1.09) | no | – | partly (2 of 4 passes, both from 5 Nov) |
| Moving, 5 Nov 09:02, 72 km/h | unknown | no (1 / 42 mV) | – | no (+0.0 K) | no (-0) | no | no (1.11) | no | – | **yes**, LPG only, 7 of 7 clean passes on 5 Nov (08:47 to 22:54); nothing on 11 Oct or 4 Nov |
| Moving, 5 Nov 16:53, 75 km/h, same road as 09:02 | unknown | no (21 / 71 mV) | **yes** (0.30) | no (-0.2 K) | no (+1) | no | no (1.32) | no | – | **yes**, as above |
| Moving, 5 Nov 22:49, 80 km/h, same road, driven back and forth | unknown | no (8 / 35 mV) | **yes** (0.22) | no (+0.1 K) | no (-1) | no | no (0.96) | no | – | **yes**, as above |
| Departure from hot stop, 5 Nov 16:48 | cooling step | no: raw reading **falls** 300 mV, model residual +558 / +578 mV | – (1.0 on the residual) | no, **cools** 15 K | no, **rises** 39 points | no, pulling away at 30 km/h | no (2.75) | no (suppressed) | – | **yes**, 3 of 3 passes, 3 drives |
| Standing, Kingston walk, 2 Nov 11:58 | unknown | **yes** (898 / 1798 mV) | **yes** (0.50) | no (+1.1 K) | no (-2) | **yes** | – | **yes** | no | – |
| Standing, Kingston walk, 2 Nov 12:09 | unknown | **yes** (931 / 1761 mV) | **yes** (0.53) | no (+2.2 K) | no (-7) | **yes** | – | **yes** | no | – |
| Standing, Kingston walk, 2 Nov 12:41 | unknown | **yes** (534 / 1542 mV) | **yes** (0.35) | no (+1.9 K) | no (-5) | **yes** | – | **yes** | no | – |

Reading down the columns: **the ratio, the temperature rise and the humidity
drop** split the hot stops from everything that was gas. **Repeats** is the only
column where the confirmed leak stands alone, because it is the only place
driven more than once. The three unknown moving events of 5 November sit on the
leak's side of every column except the ratio, where they are just over the line
at 0.66 and 0.70, and they were crossed once. The three Kingston events while
standing are gas by every measure here (ratio 0.35 to 0.53, sensor cool, very
large), source not known: the dwell test failed only because they faded within
two minutes, which a leak at a fixed spot should not do if you stay beside it.

Two detector verdicts in the table are wrong and worth knowing: the leak's
43 km/h pass came back **THERMAL** on replay although the sensor warmed 0.2 K,
and the Kingston 11:58 event (LPG sensor only, ratio 0.08) did too. The THERMAL
class as built looks for a small rate of change (0.03 K/s in temperature or
absolute humidity) in the 20 s before an event's onset, which a 0.2 K wobble can
trip. The gate proposed below is keyed to the size of the rise instead, 3 K and 10
points, and would have classed neither of them thermal while catching all three
hot stops.

## What this says

- **Shape and decay are no use.** Time-stretched to the same width, the leak's
  trace at 65 km/h correlates 0.92 with a hot stop's. The tail is the Figaro
  sensor recovering (the LPG sensor more slowly than the CH4 one, on every event),
  and its length tracks how long the car sat in the cloud, not what the cloud was.
- **Temperature and humidity settle the stops.** Every hot stop warmed the sensor
  8 to 11 K and dropped the humidity 25 to 35 points. No gas event did more than
  1.5 K. That gate belongs in the detector and is the one change this points to:
  a sensor rise with a temperature jump at zero speed is THERMAL whatever its size.
- **The ratio separates the stops too**, at 1.3 to 1.4 against the leak's 0.5. It
  does not yet separate a leak from the unknown moving events (0.66 to 0.70),
  and it moves with concentration because the two sensors follow different power
  laws, so on its own it is a lean, not a verdict.
- **Dwell is the strongest single-visit test.** A leak is a continuous source
  anchored to a place; a puff from a vehicle is gone within a minute. Stop, wait
  two minutes, and a reading that holds with the sensor cool is a leak or a fixed
  source worth checking. A reading that holds with the sensor warming is the car
  in front.
- **Repetition is the strongest multi-visit test.** The stack in
  `tools/aggregate.py` (median residual over three or more passes) keeps what is
  common to every pass through a place and drops the one-offs. Over seven drives,
  every flagged pass is a one-off and the exhaust-sized peaks stack at or below
  0.5 sigma. Tools-side only; not in the app or the firmware.
- **The gap is exhaust at speed.** Nothing in the logs is a labelled exhaust cloud
  driven through at 40 km/h, which is what the unknown moving events probably
  are. Until a diesel has been followed with the logger running there is no
  labelled row for it, and the lean on the ratio is not tested.

- **The departure transient is the trap for stacking.** It repeats perfectly,
  because the car always leaves the same place in the same state, so
  repetition alone does not separate it from a leak. What does is the sign of
  the raw reading (falling, where gas raises it) and the 15 K drop at the same
  moment. The detector already suppresses alarms during such a step; since
  5 November the stack drops those passes too.
- **Candidate C is the one worth another look.** LPG up, CH4 flat, on every
  clean pass on 5 November: eight passes between 08:47 and 22:54, in both
  directions, at 72 to 80 km/h, one of them (22:54) unusable because the
  detector was suppressed after a stop; and nothing there on 11 October or
  4 November. CH4 flat rules out natural gas: it is a heavier hydrocarbon or
  solvent that the TGS2611's filter blocks, present that day, morning to near
  midnight. Lined up by distance along the road
  (tools/maps/2026-11-05_candidate_C.png, git-ignored), the northbound passes
  peak 60 to 165 m north of one spot and the southbound passes 240 to 430 m
  south of it: the sensor's lag at 75 km/h smears the peak in the direction of
  travel, so the source is fixed, at or just south of the crest of a hill. The
  user identifies the road as passing an above-ground installation of the gas
  transmission network where odorant (mercaptan) is added. Odorant fits the
  signature exactly: the TGS2610 sees it, the TGS2611's filter blocks it, so
  LPG up and CH4 flat. The coordinate given is 830 m south of the crest, at the
  bottom of the climb; the sensor is flat past it on every pass, and rises at
  the crest. Exhaust from traffic climbing the hill does not fit: northbound the
  trace is flat through the whole 750 m climb and only rises where the road
  levels out, the 4 November rush-hour pass saw nothing, and the 22:47 to 22:54
  passes had an empty road. A slow pass or a stop at the crest would settle it.
  (An earlier version of this note had the distances 1.6 times too large: the
  along-road figure was projected in Web Mercator metres, which at this latitude
  are 1/cos(51.6°) ground metres. Fixed 5 November, late.)
  **With the wind, the odorant site is ruled out as the source.** Hourly 10 m
  wind at the site from the UK Met Office model (Open-Meteo): on 5 November the
  wind was from the north-north-east, 30 to 40 degrees, 2 to 4 m/s, all day,
  which is almost exactly the bearing from the site to the crest (344 degrees,
  reversed). A ground-level Gaussian plume from the site blows south-south-west,
  away from the road, and reaches the crest with zero concentration on every
  pass (tools/maps/2026-11-05_candidate_C_wind.png). The crest was upwind of
  the site. Inverting instead, fitting a source position to all seven 5 November
  traces with the hour's wind and a 10 s sensor lag
  (tools/maps/2026-11-05_candidate_C_inversion.png), puts the source upwind of
  the crest at bearing 35 degrees, with the distance poorly constrained: R
  squared 0.58 to 0.64 anywhere from 600 to 1,800 m out along that line for a
  point source, 0.46 to 0.51 within 300 m, 0.00 for the odorant site. But a
  point source that far out is not physically credible: the raised stretch is
  500 m of road, and a point plume only gets that wide a kilometre or more
  downwind, where the dilution means the fitted gain implies a release of tens
  of grams a second of butane-equivalent (tonnes a day), or several hundred
  milligrams a second even for a compound the sensor is a hundred times more
  sensitive to. Letting the source have a width fixes this: a source 100 to
  200 m across placed 150 to 500 m from the crest along the same bearing fits
  as well as anything (R squared 0.64 to 0.66) at a release of about 0.5 g/s
  butane-equivalent, or 5 mg/s at the higher sensitivity, which is what a
  field or a farmyard emits. So the reading is: a wide, weak source in the
  first few hundred metres north-east of the crest, upwind on 5 November,
  probably agricultural (slurry, digestate or silage; the TGS2610 is far more
  sensitive to ammonia, sulphides and alcohols than to butane and the TGS2611's
  filter blocks all of them). The plume crosses the road obliquely just south of
  the crest, which is why the rise looked anchored to the hill. The same source
  would have given about 6 mV on 4 November (wind from 70 degrees) and nothing
  on 11 October (wind from the west), which is what was seen. The next survey
  should go past that field on a day with a different wind, or walk it.
  Caveats: model wind at one point, hourly, ten-degree errors are normal; the
  stability class is from a table; the sensor's own tracking error on this road
  is 10 to 20 mV, the same size as the southbound signal, so the southbound
  passes are weak evidence on their own and the three northbound passes (raw
  rise 40 to 60 mV against a prediction that moved 6 to 17 mV) carry the case.
- **The stack does not see candidate C, and will not as built.** Over 30 m
  cells the crest cells have nine passes from five drives and stack at a peak z
  of 0.5 to 0.8, rank 200 to 500 of 1,150. Two reasons. The detector's sigma at
  speed is about 25 to 30 mV on the LPG channel, so a 30 to 55 mV rise is a
  peak z of 1 to 2, and the two flat days pull the median down. And the peak
  moves with direction and speed over 400 m of road, so no one 30 m cell holds
  it on more than four of the nine passes. A road-segment stack (a few hundred
  metres, split by direction) would see it; a cell stack cannot. Plain mV
  residual, lined up along the road by hand, is what found it.

## Where the pieces live

- The detector and its classes (THERMAL keyed to a rate near onset, see above;
  NATURAL_GAS disabled for lack of separation): [REPORT.md](REPORT.md),
  `lib/anomaly/`, `tools/anomaly_core.py`, thresholds in
  `firmware/phone_board/lib/anomaly/anomaly_config.h`.
- The stack: `tools/aggregate.py`, section 8 of [REPORT.md](REPORT.md).
- The airflow index: [HARDWARE.md](HARDWARE.md) section 1.
- The survey habit (stop and dwell, drive candidates again in the other
  direction): [PROTOCOL.md](PROTOCOL.md).
