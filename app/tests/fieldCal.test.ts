import { describe, expect, it } from 'vitest';
import {
  C_BG_PPM,
  FIELD_CAL,
  FieldEstimator,
  SETTLE_S,
  fmtFieldPpm,
  isCalibratedUnit,
  ppmFromRatio,
  ratioAtPpm,
} from '../src/core/fieldCal';

describe('the calibration curves', () => {
  it('match the write-up table', () => {
    expect(ratioAtPpm(10, FIELD_CAL.lpg)).toBeCloseTo(0.67, 2);
    expect(ratioAtPpm(100, FIELD_CAL.lpg)).toBeCloseTo(0.36, 2);
    expect(ratioAtPpm(10, FIELD_CAL.ch4)).toBeCloseTo(0.93, 2);
    expect(ratioAtPpm(100, FIELD_CAL.ch4)).toBeCloseTo(0.585, 2);
  });

  it('invert to the concentration they came from', () => {
    for (const c of [2.2, 5, 27, 179, 1000]) {
      expect(ppmFromRatio(ratioAtPpm(c, FIELD_CAL.lpg), FIELD_CAL.lpg)).toBeCloseTo(c, 6);
      expect(ppmFromRatio(ratioAtPpm(c, FIELD_CAL.ch4), FIELD_CAL.ch4)).toBeCloseTo(c, 6);
    }
    expect(ppmFromRatio(1, FIELD_CAL.lpg)).toBeCloseTo(C_BG_PPM, 6);
  });
});

/** Feed a steady clean-air reading for n seconds at 4 Hz. */
function clean(est: FieldEstimator, from: number, seconds: number, rsCh4 = 20000, rsLpg = 40000) {
  let out = est.push(from, rsCh4, rsLpg, 12, 60);
  for (let t = from + 0.25; t < from + seconds; t += 0.25) out = est.push(t, rsCh4, rsLpg, 12, 60);
  return out;
}

describe('FieldEstimator', () => {
  it('reads background in steady clean air, and settles', () => {
    const est = new FieldEstimator();
    const first = est.push(0, 20000, 40000, 12, 60);
    expect(first.settling).toBe(true);
    const out = clean(est, 0.25, SETTLE_S + 10);
    expect(out.settling).toBe(false);
    expect(out.lpg).toBeCloseTo(C_BG_PPM, 3);
    expect(out.ch4).toBeCloseTo(C_BG_PPM, 3);
    expect(out.bestFrom).toBe('lpg');
  });

  it('reads a one-minute plume close to its true size', () => {
    const est = new FieldEstimator();
    clean(est, 0, 300);
    const c = 50;
    const rsCh4 = 20000 * ratioAtPpm(c, FIELD_CAL.ch4);
    const rsLpg = 40000 * ratioAtPpm(c, FIELD_CAL.lpg);
    let out = est.push(300, rsCh4, rsLpg, 12, 60);
    for (let t = 300.25; t < 360; t += 0.25) out = est.push(t, rsCh4, rsLpg, 12, 60);
    expect(out.lpg!).toBeGreaterThan(40);
    expect(out.lpg!).toBeLessThan(55);
    expect(out.ch4!).toBeGreaterThan(40);
    expect(out.bestFrom).toBe('lpg');
  });

  it('switches to the CH4 sensor above 200 ppm', () => {
    const est = new FieldEstimator();
    clean(est, 0, 300);
    const c = 800;
    const out = est.push(300, 20000 * ratioAtPpm(c, FIELD_CAL.ch4), 40000 * ratioAtPpm(c, FIELD_CAL.lpg), 12, 60);
    expect(out.bestFrom).toBe('ch4');
    expect(out.best!).toBeCloseTo(c, 0);
  });

  it('follows a rise in clean-air resistance quickly, so it does not read below background for long', () => {
    const est = new FieldEstimator();
    clean(est, 0, 300);
    const out = clean(est, 300.25, 300, 22000, 44000);
    expect(out.lpg!).toBeGreaterThan(2.0);
  });

  it('snaps to clean air on request', () => {
    const est = new FieldEstimator();
    clean(est, 0, 300);
    const rsLpg = 40000 * ratioAtPpm(20, FIELD_CAL.lpg);
    for (let t = 300; t < 330; t += 0.25) est.push(t, 20000, rsLpg, 12, 60);
    expect(est.setCleanAirNow()).toBe(true);
    const out = est.push(330, 20000, rsLpg, 12, 60);
    expect(out.lpg!).toBeCloseTo(C_BG_PPM, 1);
  });

  it('gives nothing without temperature, humidity or a resistance, and restarts after a gap', () => {
    const est = new FieldEstimator();
    expect(est.push(0, null, 40000, 12, 60).best).toBeNull();
    expect(est.push(0, 20000, 40000, null, 60).best).toBeNull();
    clean(est, 0, 200);
    expect(est.push(300, 20000, 40000, 12, 60).settling).toBe(true);
  });
});

describe('fmtFieldPpm', () => {
  it('formats to sensible precision', () => {
    expect(fmtFieldPpm(null)).toBe('—');
    expect(fmtFieldPpm(2.234)).toBe('~2.2');
    expect(fmtFieldPpm(27.4)).toBe('~27');
    expect(fmtFieldPpm(146)).toBe('~150');
    expect(fmtFieldPpm(1120)).toBe('~1,100');
    expect(fmtFieldPpm(-3)).toBe('~0');
    expect(fmtFieldPpm(6, 10)).toBe('<10');
    expect(fmtFieldPpm(36, 10)).toBe('~36');
  });
});

describe('isCalibratedUnit', () => {
  it('matches the board name suffix', () => {
    expect(isCalibratedUnit('CH4-CC69')).toBe(true);
    expect(isCalibratedUnit('CH4-D3B1')).toBe(false);
    expect(isCalibratedUnit(null)).toBe(false);
  });
});
