// The demo dataset the opt-in fixture handlers serve (W1-S0-05). Pure data and types: reading the files is in node.ts.
export type DatasetRecord = Record<string, unknown>;

export interface FixtureFile {
  society_id: string;
  items: DatasetRecord[];
}

export interface Dataset {
  societyId: string;
  /** One entry per fixture file, keyed by the file name without .json (for example "invoices", "journal-entries"). */
  files: Readonly<Record<string, readonly DatasetRecord[]>>;
}

/** Build a dataset from parsed fixture files. Every file must be an envelope of one and the same society. */
export function datasetFrom(files: Readonly<Record<string, FixtureFile>>): Dataset {
  const names = Object.keys(files);
  const first = files["society"];
  if (!first || !Array.isArray(first.items) || first.items.length !== 1) throw new Error("dataset: society.json must hold exactly one society");
  const societyId = first.society_id;
  const out: Record<string, readonly DatasetRecord[]> = {};
  for (const name of names) {
    const file = files[name] as FixtureFile;
    if (file.society_id !== societyId || !Array.isArray(file.items)) throw new Error(`dataset: ${name} is not an envelope of society ${societyId}`);
    out[name] = file.items;
  }
  return { societyId, files: out };
}
