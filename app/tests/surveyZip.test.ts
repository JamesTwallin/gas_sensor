import { strFromU8, strToU8, unzipSync } from 'fflate';
import { describe, expect, it } from 'vitest';
import { buildSurveyZip, surveyZipName } from '../src/core/surveyZip';

describe('buildSurveyZip', () => {
  it('holds every file unchanged', () => {
    const a = 'millis_since_boot,state\n1,RUNNING\n'.repeat(500);
    const b = 'millis_since_boot,state\n2,WARMUP\n';
    const zip = buildSurveyZip([
      { name: '2026-11-23_15-23-09.csv', bytes: strToU8(a) },
      { name: '2026-11-23_15-52-48.csv', bytes: strToU8(b) },
    ]);
    const out = unzipSync(zip);
    expect(Object.keys(out).sort()).toEqual(['2026-11-23_15-23-09.csv', '2026-11-23_15-52-48.csv']);
    expect(strFromU8(out['2026-11-23_15-23-09.csv'])).toBe(a);
    expect(strFromU8(out['2026-11-23_15-52-48.csv'])).toBe(b);
    expect(zip.length).toBeLessThan(a.length / 5);
  });

  it('never drops a file with a repeated name', () => {
    const out = unzipSync(
      buildSurveyZip([
        { name: 'x.csv', bytes: strToU8('1') },
        { name: 'x.csv', bytes: strToU8('2') },
      ]),
    );
    expect(Object.keys(out).sort()).toEqual(['x.csv', 'x_2.csv']);
  });
});

describe('surveyZipName', () => {
  it('says how many and when', () => {
    expect(surveyZipName(3, Date.UTC(2026, 10, 24, 10, 5, 0))).toBe('ch4-surveys_3_2026-11-24_10-05-00.zip');
  });
});
