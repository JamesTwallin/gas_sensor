// Approximate methane in ppm from the field calibration of unit cc69 against a
// LI-COR analyser on 23 November 2026 (tools/licor_cal.py,
// tools/licor_curve_cc69.json, and the write-up linked from docs). Pure, no DOM.
//
// Each Figaro sensor's resistance is modelled as
//
//   ln Rs = level + b1*T + b2*T_short + b3*ln(e) + b4*T_long  -  alpha * ln((C + C0) / (2.2 + C0))
//
// where T is air temperature (degC), T_short and T_long are T smoothed over
// about a minute and over 15 minutes (the slow warming of the unit's body), e
// is water vapour pressure (hPa), and C is methane in ppm. The coefficients
// come from the calibration; the clean-air `level` differs from session to
// session, so it is learned here from the readings themselves.
//
// The level tracker leans on one fact: gas only ever lowers the resistance.
// It follows a rise in the conditions-corrected resistance within a minute and
// a fall only over half an hour, so it sits near clean air and is barely
// pulled down by a passing plume. A plume lasting many minutes still drags it
// down somewhat and reads low; "Set clean air" snaps it back.
//
// Checked by replaying the 23 November logs through this logic (a Python copy):
// the best figure was within a factor of about 1.35 of the LI-COR on the drive,
// clean air read 2.4 to 3.9 ppm, and four drives with no known gas never went
// above 6 ppm. The eight-minute walk plume read 16 ppm against 25, because the
// level sank under it. For cc69 only, and an extrapolation above ~200 ppm.

export interface FieldChannel {
  /** Power in the response curve. */
  alpha: number;
  /** Offset in the response curve, ppm. */
  c0: number;
  /** Time constant of the short temperature smoothing, s. */
  tShortS: number;
  /** Slopes on T, T_short, ln(e), T_long. */
  b: [number, number, number, number];
}

/** Clean outdoor air on the calibration day, ppm: a resistance ratio of 1 means this. */
export const C_BG_PPM = 2.2;
/** Time constant of the long temperature smoothing, s. */
export const T_LONG_S = 900;
/** Below this the CH4 sensor's estimate is lost in its clean-air error. */
export const CH4_FLOOR_PPM = 10;
/**
 * The best single figure is the LPG sensor's up to here, and the CH4 sensor's
 * (at least this) above it: the LPG sensor is quicker and steadier at low
 * levels (it read 46 and 204 for LI-COR peaks of 49 and 179), the CH4 sensor's
 * slope at high levels is known from the datasheet.
 */
export const LPG_UP_TO_PPM = 200;
/** Above this the curves are extrapolated (the calibration reached 179 ppm). */
export const CALIBRATED_TO_PPM = 200;
/** The unit the curves were fitted on. */
export const CAL_UNIT = 'cc69';

/** tools/licor_curve_cc69.json, rounded. CH4 alpha is Figaro's datasheet slope. */
export const FIELD_CAL: { ch4: FieldChannel; lpg: FieldChannel } = {
  lpg: { alpha: 0.2658, c0: 0, tShortS: 59.4, b: [-0.007043, -0.039381, -0.075952, 0.022797] },
  ch4: { alpha: 0.47, c0: 44.087, tShortS: 26.2, b: [-0.006079, -0.032758, -0.195896, 0.014364] },
};

/** Level tracker: how fast the clean-air level follows a rise and a fall, s. */
export const LEVEL_UP_S = 60;
export const LEVEL_DOWN_S = 1800;
/** Noise smoothing of the conditions-corrected resistance before the tracker, s. */
export const Y_SMOOTH_S = 10;
/** Readings are shown as settling for this long after a (re)start, s. */
export const SETTLE_S = 120;
/** A gap longer than this restarts the estimator. */
const GAP_RESTART_S = 30;

export function vapourPressureHpa(tempC: number, rhPct: number): number {
  return ((6.112 * Math.exp((17.62 * tempC) / (243.12 + tempC))) * rhPct) / 100;
}

/** ppm from the ratio Rs / Rs_clean. Not clamped: may be below 0 when r > 1. */
export function ppmFromRatio(r: number, ch: FieldChannel): number {
  return (C_BG_PPM + ch.c0) * Math.pow(r, -1 / ch.alpha) - ch.c0;
}

/** Rs / Rs_clean at c ppm (the forward curve). */
export function ratioAtPpm(c: number, ch: FieldChannel): number {
  return Math.pow((c + ch.c0) / (C_BG_PPM + ch.c0), -ch.alpha);
}

export interface FieldEstimate {
  /** ppm from the LPG sensor (TGS2610): the one to read below 10 ppm. */
  lpg: number | null;
  /** ppm from the CH4 sensor (TGS2611): only meaningful from 10 ppm. */
  ch4: number | null;
  /** Best single figure: the LPG sensor up to 200 ppm, the CH4 sensor above. */
  best: number | null;
  /** Which sensor `best` came from. */
  bestFrom: 'lpg' | 'ch4' | null;
  /** Still learning the clean-air level (just started, restarted or reset). */
  settling: boolean;
}

export const NO_ESTIMATE: FieldEstimate = { lpg: null, ch4: null, best: null, bestFrom: null, settling: true };

interface ChannelState {
  tShort: number;
  /** ln Rs less the temperature and humidity terms, this sample. */
  yNow: number;
  /** The same smoothed over Y_SMOOTH_S: what the level tracker follows. */
  y: number;
  level: number;
}

export class FieldEstimator {
  private tLong = 0;
  private ch: { ch4: ChannelState; lpg: ChannelState } | null = null;
  private lastS: number | null = null;
  private startS = 0;

  /** Forget everything: the next sample starts a new run. */
  reset(): void {
    this.ch = null;
    this.lastS = null;
  }

  /** Put the clean-air level at the current reading: "the air here is clean now". */
  setCleanAirNow(): boolean {
    if (!this.ch) return false;
    for (const k of ['ch4', 'lpg'] as const) this.ch[k].level = this.ch[k].y = this.ch[k].yNow;
    return true;
  }

  /**
   * One sample. tS is a monotonic time in seconds (the board's ms since boot / 1000).
   * Rs in ohms; null or non-positive inputs give no estimate and change nothing.
   */
  push(tS: number, rsCh4: number | null, rsLpg: number | null, tempC: number | null, rhPct: number | null): FieldEstimate {
    if (rsCh4 === null || rsLpg === null || !(rsCh4 > 0) || !(rsLpg > 0) || tempC === null || rhPct === null || !(rhPct > 0)) {
      return NO_ESTIMATE;
    }
    const lnE = Math.log(vapourPressureHpa(tempC, rhPct));
    const lnRs = { ch4: Math.log(rsCh4), lpg: Math.log(rsLpg) };
    const dt = this.lastS === null ? null : tS - this.lastS;
    if (dt === null || dt < 0 || dt > GAP_RESTART_S || !this.ch) {
      this.tLong = tempC;
      const init = (k: 'ch4' | 'lpg'): ChannelState => {
        const y = lnRs[k] - slopes(FIELD_CAL[k], tempC, tempC, lnE, tempC);
        return { tShort: tempC, yNow: y, y, level: y };
      };
      this.ch = { ch4: init('ch4'), lpg: init('lpg') };
      this.startS = tS;
      this.lastS = tS;
      return this.estimate(tS);
    }
    this.lastS = tS;
    this.tLong += alpha(dt, T_LONG_S) * (tempC - this.tLong);
    for (const k of ['ch4', 'lpg'] as const) {
      const c = this.ch[k];
      const cal = FIELD_CAL[k];
      c.tShort += alpha(dt, cal.tShortS) * (tempC - c.tShort);
      c.yNow = lnRs[k] - slopes(cal, tempC, c.tShort, lnE, this.tLong);
      c.y += alpha(dt, Y_SMOOTH_S) * (c.yNow - c.y);
      c.level += alpha(dt, c.y > c.level ? LEVEL_UP_S : LEVEL_DOWN_S) * (c.y - c.level);
    }
    return this.estimate(tS);
  }

  private estimate(tS: number): FieldEstimate {
    const ch = this.ch!;
    const lpg = ppmFromRatio(Math.exp(ch.lpg.yNow - ch.lpg.level), FIELD_CAL.lpg);
    const ch4 = ppmFromRatio(Math.exp(ch.ch4.yNow - ch.ch4.level), FIELD_CAL.ch4);
    const useCh4 = lpg > LPG_UP_TO_PPM;
    return {
      lpg,
      ch4,
      best: useCh4 ? Math.max(ch4, LPG_UP_TO_PPM) : lpg,
      bestFrom: useCh4 ? 'ch4' : 'lpg',
      settling: tS - this.startS < SETTLE_S,
    };
  }
}

function slopes(cal: FieldChannel, t: number, tShort: number, lnE: number, tLong: number): number {
  return cal.b[0] * t + cal.b[1] * tShort + cal.b[2] * lnE + cal.b[3] * tLong;
}

function alpha(dtS: number, tauS: number): number {
  return 1 - Math.exp(-dtS / tauS);
}

/** "~2.3", "~27", "~150", "~1,100"; "<10" for the CH4 sensor below its floor; "—" for none. */
export function fmtFieldPpm(ppm: number | null, floor = 0): string {
  if (ppm === null || !Number.isFinite(ppm)) return '—';
  if (floor > 0 && ppm < floor) return `<${floor}`;
  if (ppm < 0.1) return '~0';
  if (ppm < 10) return `~${ppm.toFixed(1)}`;
  if (ppm < 100) return `~${Math.round(ppm)}`;
  const mag = Math.pow(10, Math.floor(Math.log10(ppm)) - 1);
  return `~${String(Math.round(ppm / mag) * mag).replace(/\B(?=(\d{3})+(?!\d))/g, ',')}`;
}

/** True when the connected board is the unit the curves were fitted on (name ends in its id). */
export function isCalibratedUnit(boardName: string | null): boolean {
  return !!boardName && boardName.toLowerCase().endsWith(CAL_UNIT);
}
