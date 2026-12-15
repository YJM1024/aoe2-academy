// Lines are broken on an absent reading or a source clock discontinuity.
// Each dot remains visible even if it is the only point in its segment.
export type SeriesRow = {
  atMs: number;
  gap?: boolean;
  values: (number | undefined)[];
};
export function plotSeries(rows: SeriesRow[], count: number) {
  const from = rows[0]?.atMs ?? 0,
    span = Math.max(1, (rows.at(-1)?.atMs ?? from) - from);
  let low = 0,
    high = 1;
  for (const row of rows)
    for (const v of row.values)
      if (v != null && Number.isFinite(v)) {
        low = Math.min(low, v);
        high = Math.max(high, v);
      }
  const unit = Math.pow(10, Math.floor(Math.log10(high - low)) - 1);
  high = Math.ceil(high / unit) * unit;
  low = Math.floor(low / unit) * unit;
  const x = (at: number) => +(((at - from) * 1000) / span).toFixed(3);
  const y = (v: number) => +(98 - (96 * (v - low)) / (high - low)).toFixed(3);
  const lines = Array.from({ length: count }, (_, i) => {
    let d = "",
      connected = false;
    for (const row of rows) {
      const value = row.values[i];
      if (value == null || !Number.isFinite(value)) {
        connected = false;
        continue;
      }
      d +=
        connected && !row.gap
          ? "H" + x(row.atMs) + "V" + y(value)
          : "M" + x(row.atMs) + " " + y(value) + "h0";
      connected = true;
    }
    return d;
  });
  return { lines, x, y, low, high };
}
