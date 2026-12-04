// Several survey CSVs bundled into one zip, for sharing in one go: the phone's
// share sheet (expo-sharing) takes a single file. Pure, no DOM.

import { zipSync } from 'fflate';
import { surveyFileName } from './csv';

export interface ZipEntry {
  name: string;
  bytes: Uint8Array;
}

/** One zip holding every file, deflated (CSVs shrink to roughly a fifth). */
export function buildSurveyZip(entries: ZipEntry[]): Uint8Array {
  const files: Record<string, Uint8Array> = {};
  for (const e of entries) {
    // Names are unique in the survey folder; guard anyway so nothing is overwritten.
    let name = e.name;
    for (let n = 2; name in files; n++) name = e.name.replace(/(\.\w+)?$/, `_${n}$1`);
    files[name] = e.bytes;
  }
  return zipSync(files, { level: 6 });
}

/** e.g. "ch4-surveys_3_2026-11-24_10-05-00.zip": how many, and when it was made (UTC). */
export function surveyZipName(count: number, epochMs: number): string {
  return `ch4-surveys_${count}_${surveyFileName(epochMs).replace(/\.csv$/, '')}.zip`;
}
