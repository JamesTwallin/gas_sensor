import { describe, expect, it } from 'vitest';
import type { ChartPoint } from '../src/core/chartData';
import {
  DEFAULT_LAYOUT,
  DEFAULT_RANGE_FLOOR_MV,
  RANGE_PAD,
  MIN_SPAN_MS,
  PPM_MIN_TOP,
  buildLiveChart,
  buildPpmChart,
  buildPpmOverview,
  ppmAxis,
  ppmTop,
  buildSlopeChart,
  buildSlopeOverview,
  dataRange,
  fitSpan,
  gridLabel,
  gridStep,
  runs,
  type ChartLayout,
} from '../src/ui/chartPaths';

const layout: ChartLayout = { width: 330, height: 150, ...DEFAULT_LAYOUT };

function series(n: number, stepMs: number, value: (i: number) => number): ChartPoint[] {
  return Array.from({ length: n }, (_, i) => ({
    t: i * stepMs,
    ch4: value(i),
    lpg: value(i) / 2,
  }));
}

describe('runs', () => {
  it('splits on gaps longer than 5 s', () => {
    const pts = [{ t: 0 }, { t: 250 }, { t: 500 }, { t: 9000 }, { t: 9250 }];
    expect(runs(pts).map((r) => r.length)).toEqual([3, 2]);
  });

  it('keeps a dense series in one run', () => {
    expect(runs(series(40, 250, () => 500))).toHaveLength(1);
  });
});

describe('dataRange', () => {
  it('centres a narrow range on the data and widens it to the floor plus padding', () => {
    const r = dataRange([3000, 3010, 3005], 150);
    const half = (150 / 2) * (1 + 2 * RANGE_PAD);
    expect(r.yMin).toBeCloseTo(3005 - half, 6);
    expect(r.yMax).toBeCloseTo(3005 + half, 6);
  });

  it('follows a wide range with headroom', () => {
    const r = dataRange([1000, 2000], 150);
    expect(r.yMin).toBeCloseTo(1500 - 500 * (1 + 2 * RANGE_PAD), 6);
    expect(r.yMax).toBeCloseTo(1500 + 500 * (1 + 2 * RANGE_PAD), 6);
  });

  it('never goes below 0 mV', () => {
    expect(dataRange([10, 20], 150).yMin).toBe(0);
  });

  it('has a sane default with no data', () => {
    expect(dataRange([], 150)).toEqual({ yMin: 0, yMax: 150 });
  });
});

describe('grid', () => {
  it('picks a step giving at most four lines', () => {
    expect(gridStep(195)).toBe(50);
    expect(gridStep(1725)).toBe(500);
    expect(gridStep(4000)).toBe(1000);
  });

  it('labels in mV below a volt and in V above', () => {
    expect(gridLabel(250)).toBe('250 mV');
    expect(gridLabel(3000)).toBe('3 V');
    expect(gridLabel(3250)).toBe('3.25 V');
    expect(gridLabel(3500)).toBe('3.5 V');
  });
});

describe('buildLiveChart', () => {
  it('scales each channel to its own data', () => {
    // ch4 3000; lpg 1500.
    const pts = series(10, 250, () => 3000);
    const ch4 = buildLiveChart(pts, 2250, 60_000, layout, 150, 'ch4');
    expect(ch4.yMin).toBeGreaterThan(2800);
    expect(ch4.yMax).toBeGreaterThan(3000);
    const lpg = buildLiveChart(pts, 2250, 60_000, layout, 150, 'lpg');
    expect(lpg.yMin).toBeGreaterThan(1300);
    expect(lpg.yMax).toBeGreaterThan(1500);
    expect(lpg.yMax).toBeLessThan(ch4.yMin);
  });

  it('draws a MEMS channel only where it has values, as gaps elsewhere', () => {
    // 40 points at 4 Hz; MEMS values on the first and last 10 only.
    const pts = series(40, 250, () => 3000).map((p, i) => ({ ...p, memsA: i < 10 || i >= 30 ? 1300 + i : null }));
    const c = buildLiveChart(pts, 10_000, 60_000, layout, 150, 'memsA');
    expect(c.lines).toHaveLength(2);
    expect(c.yMin).toBeGreaterThan(1100);
    expect(c.yMax).toBeLessThan(1500);
    // No MEMS data at all (board without a blade): an empty chart, not a crash.
    const none = buildLiveChart(series(10, 250, () => 3000), 2250, 60_000, layout, 150, 'memsB');
    expect(none.lines).toHaveLength(0);
    expect(none.end).toBeNull();
  });

  it('fits the time axis to the data, between 5 s and the full span', () => {
    expect(fitSpan([], 1000, 60_000)).toBe(60_000);
    expect(fitSpan([{ t: 0 }], 1000, 60_000)).toBe(MIN_SPAN_MS);
    expect(fitSpan([{ t: 0 }], 12_000, 60_000)).toBe(12_000);
    expect(fitSpan([{ t: 0 }], 90_000, 60_000)).toBe(60_000);
    // 10 s of data on a 60 s chart: the oldest point sits at the left edge, not 5/6 of the way across.
    const c = buildLiveChart(series(41, 250, () => 500), 10_000, 60_000, layout);
    expect(c.leftLabel).toBe('−10 s');
    const xs = [...c.lines[0].matchAll(/[ML](\S+) /g)].map((m) => parseFloat(m[1]));
    expect(Math.min(...xs)).toBeCloseTo(layout.padL, 0);
    expect(Math.max(...xs)).toBeCloseTo(layout.width, 0);
  });

  it('uses the range floor for a flat trace', () => {
    const flat = buildLiveChart(series(10, 250, () => 3000), 2250, 60_000, layout, 200, 'ch4');
    expect(flat.yMax - flat.yMin).toBeCloseTo(200 * (1 + 2 * RANGE_PAD), 6);
  });

  it('draws gridlines with clean labels inside the range', () => {
    const c = buildLiveChart(series(10, 250, () => 3000), 2250, 60_000, layout);
    expect(c.gridLines.length).toBeGreaterThan(0);
    expect(c.gridLines.length).toBeLessThanOrEqual(4);
    expect(c.gridLines.map((g) => g.label)).toEqual(['2.95 V', '3 V', '3.05 V']);
  });

  it('emits one area and one line per gap-free run, and an end marker', () => {
    const pts = [...series(10, 250, () => 500), ...series(10, 250, () => 500).map((p) => ({ ...p, t: p.t + 30_000 }))];
    const c = buildLiveChart(pts, 32_250, 60_000, layout);
    expect(c.areas).toHaveLength(2);
    expect(c.lines).toHaveLength(2);
    expect(c.end).not.toBeNull();
    expect(c.end!.x).toBeCloseTo(layout.width, 0);
  });

  it('produces no geometry for an empty series', () => {
    const c = buildLiveChart([], 0, 60_000, layout);
    expect(c.areas).toEqual([]);
    expect(c.end).toBeNull();
    expect(c.yMin).toBe(0);
    expect(c.yMax).toBe(DEFAULT_RANGE_FLOOR_MV);
  });

  it('keeps every path inside the plot area', () => {
    const c = buildLiveChart(series(200, 250, (i) => 400 + i * 20), 49_750, 60_000, layout);
    const ys = [...c.lines.join(' ').matchAll(/[ML]\S+ (\S+)/g)].map((m) => parseFloat(m[1]));
    expect(Math.min(...ys)).toBeGreaterThanOrEqual(layout.padT - 0.01);
    expect(Math.max(...ys)).toBeLessThanOrEqual(layout.height - layout.padB + 0.01);
  });
});

describe('buildSlopeOverview', () => {
  const sloped = (n: number, slope: (i: number) => number | null): ChartPoint[] =>
    series(n, 1000, () => 500).map((p, i) => ({ ...p, ch4Slope: slope(i) }));

  it('fits the window to the data: 49 s of samples fill the width and label as such', () => {
    const c = buildSlopeOverview(sloped(50, () => 2), 49_000, 600_000, layout);
    expect(c.leftLabel).toBe('−49 s');
    expect(c.rightLabel).toBe('now');
    const xs = [...c.lines[0].matchAll(/[ML](\S+) /g)].map((m) => parseFloat(m[1]));
    expect(Math.min(...xs)).toBeLessThan(layout.padL + 4);
    expect(Math.max(...xs)).toBeGreaterThan(layout.width - 4);
    expect(buildSlopeOverview(sloped(700, () => 2), 699_000, 600_000, layout).leftLabel).toBe('−10 min');
  });

  it('keeps a one-sample plume edge via peak-per-column decimation, and draws it hot', () => {
    const c = buildSlopeOverview(sloped(600, (i) => (i === 300 ? 800 : -3)), 599_000, 600_000, layout, 'ch4', 150);
    expect(c.yMax).toBeGreaterThan(800);
    const ys = [...c.lines.join(' ').matchAll(/[ML]\S+ (\S+)/g)].map((m) => parseFloat(m[1]));
    // The edge must reach near the top of the plot, not be averaged away.
    expect(Math.min(...ys)).toBeLessThan(layout.padT + 30);
    expect(c.hotLines).toHaveLength(1);
    expect(c.thresholdY!).toBeLessThan(c.zeroY);
  });

  it('breaks the line where there are no slopes, and draws nothing without any', () => {
    // 200 s of data, 100 s without a slope (heaters off), 200 s more.
    const c = buildSlopeOverview(sloped(500, (i) => (i >= 200 && i < 300 ? null : 2)), 499_000, 600_000, layout);
    expect(c.lines).toHaveLength(2);
    const none = buildSlopeOverview(series(50, 1000, () => 500), 49_000, 600_000, layout);
    expect(none.lines).toEqual([]);
    expect(none.hotLines).toEqual([]);
  });
});

describe('derivative panel', () => {
  const withSpikes = (): ChartPoint[] =>
    series(40, 250, (i) => 500 + (i > 20 ? 300 : 0)).map((p, i) => ({
      ...p,
      ch4Slope: i < 4 ? null : i === 21 || i === 22 ? 600 : 2,
    }));

  it('draws the over-threshold stretch as one hot run joined to the trace', () => {
    const c = buildSlopeChart(withSpikes(), 40 * 250, 60_000, layout, 'ch4', 150);
    expect(c.hotLines).toHaveLength(1);
    // Samples 20 (cool), 21, 22 (hot), 23 (cool): four points, so the red stroke meets the green one.
    const pts = [...c.hotLines[0].matchAll(/[ML](\S+) (\S+)/g)].map((m) => [parseFloat(m[1]), parseFloat(m[2])]);
    expect(pts).toHaveLength(4);
    expect(pts[0][1]).toBeGreaterThan(c.thresholdY!); // below the threshold line on screen
    expect(pts[1][1]).toBeLessThan(c.thresholdY!);
    expect(pts[3][1]).toBeGreaterThan(c.thresholdY!);
    // Without a threshold nothing is hot; a hot run at the very end still closes.
    expect(buildSlopeChart(withSpikes(), 40 * 250, 60_000, layout, 'ch4', null).hotLines).toEqual([]);
    const ending = withSpikes().map((p, i) => ({ ...p, ch4Slope: i >= 38 ? 600 : p.ch4Slope }));
    expect(buildSlopeChart(ending, 40 * 250, 60_000, layout, 'ch4', 150).hotLines).toHaveLength(2);
  });

  it('shares the time axis with the live chart and has its own limits including zero', () => {
    const live = buildLiveChart(withSpikes(), 40 * 250, 60_000, layout);
    const c = buildSlopeChart(withSpikes(), 40 * 250, 60_000, layout, 'ch4', 150);
    expect(c.lines.length).toBeGreaterThan(0);
    expect(c.yMin).toBeLessThan(0);
    expect(c.yMax).toBeGreaterThan(600);
    expect(c.zeroY).toBeGreaterThan(layout.padT);
    expect(c.zeroY).toBeLessThan(layout.height - layout.padB);
    expect(c.thresholdY).not.toBeNull();
    expect(c.thresholdY!).toBeLessThan(c.zeroY); // above zero on screen
    // Same x for the newest sample in both charts.
    const lastX = (d: string) => parseFloat([...d.matchAll(/[ML](\S+) /g)].pop()![1]);
    expect(lastX(c.lines[c.lines.length - 1])).toBeCloseTo(live.end!.x, 6);
    // A flat trace still gets a visible range and nothing hot.
    const flat = buildSlopeChart(series(40, 250, () => 500), 40 * 250, 60_000, layout);
    expect(flat.lines).toEqual([]);
    expect(flat.hotLines).toEqual([]);
    expect(flat.yMax - flat.yMin).toBeGreaterThan(20);
  });
});

describe('ppm panel', () => {
  const ppmSeries = (n: number, stepMs: number, value: (i: number) => number | null): ChartPoint[] =>
    series(n, stepMs, () => 500).map((p, i) => ({ ...p, ppm: value(i) }));

  it('is even up to 10 ppm and logarithmic above', () => {
    expect(ppmAxis(0)).toBe(0);
    expect(ppmAxis(5)).toBeCloseTo(0.5, 9);
    expect(ppmAxis(10)).toBeCloseTo(1, 9);
    expect(ppmAxis(100)).toBeCloseTo(2, 9);
    expect(ppmAxis(1000)).toBeCloseTo(3, 9);
    expect(ppmAxis(-4)).toBe(0);
  });

  it('keeps clean air low on the axis, and grows the top to fit a plume', () => {
    expect(ppmTop(2.3)).toBe(PPM_MIN_TOP);
    expect(ppmTop(150)).toBe(200);
    expect(ppmTop(1100)).toBe(2000);
  });

  it('labels its gridlines in ppm and keeps every path in the plot', () => {
    const c = buildPpmChart(ppmSeries(200, 250, (i) => (i > 100 && i < 140 ? 180 : 2.2)), 49_750, 60_000, layout);
    expect(c.gridLines.map((g) => g.label)).toEqual(expect.arrayContaining(['2', '10', '100']));
    const ys = [...c.lines.join(' ').matchAll(/[ML]\S+ (\S+)/g)].map((m) => parseFloat(m[1]));
    expect(Math.min(...ys)).toBeGreaterThanOrEqual(layout.padT - 0.01);
    expect(Math.max(...ys)).toBeLessThanOrEqual(layout.height - layout.padB + 0.01);
    expect(c.end).not.toBeNull();
  });

  it('breaks the trace where there is no estimate', () => {
    const c = buildPpmChart(ppmSeries(100, 250, (i) => (i >= 40 && i < 60 ? null : 3)), 24_750, 60_000, layout);
    expect(c.lines).toHaveLength(2);
  });

  it('draws nothing before there is any estimate', () => {
    const c = buildPpmChart(series(50, 250, () => 500), 12_250, 60_000, layout);
    expect(c.lines).toEqual([]);
    expect(c.end).toBeNull();
  });

  it('keeps a brief plume in the overview', () => {
    const c = buildPpmOverview(ppmSeries(600, 1000, (i) => (i === 300 ? 900 : 2.2)), 599_000, 600_000, layout);
    expect(c.yMax).toBe(1000);
    const ys = [...c.lines.join(' ').matchAll(/[ML]\S+ (\S+)/g)].map((m) => parseFloat(m[1]));
    expect(Math.min(...ys)).toBeLessThan(layout.padT + 20);
  });
});
