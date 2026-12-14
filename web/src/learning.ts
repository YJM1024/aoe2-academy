export type Example = {
  match_id: string;
  observation: string;
  explanation: string;
};
export type Entry = {
  id: string;
  title: string;
  revision: number;
  level: string;
  type_id: string;
  address: string;
  claim: string;
  scope: string;
  signal: string;
  prerequisites: string[];
  related: string[];
  positive: Example;
  negative: Example;
  practice_count: number;
};
export type Catalog = {
  version: string;
  types: { id: string; name: string }[];
  nodes: Entry[];
  gaps: { type_id: string; reason: string }[];
};
export type Question = {
  id: string;
  node_id: string;
  match_id: string;
  perspective: string;
  cutoff_ms: number;
  prompt: string;
  choices: { id: string; text: string }[];
};
export type Feedback = {
  question_id: string;
  answer_id: string;
  correct: boolean;
  explanation: string;
  afterward: string;
};
export type Attempt = {
  edition: string;
  node: string;
  revision: number;
  match: string;
  choice: string;
  correct: boolean;
};
export const progressKey = "academy/learning/history/1";
export function restore(raw: string | null): Attempt[] {
  try {
    const a: unknown = JSON.parse(raw ?? "[]");
    return Array.isArray(a)
      ? a.filter(
          (v) =>
            v &&
            [v.node, v.match, v.choice, v.edition].every(
              (x) => typeof x === "string" && x.length < 128,
            ) &&
            Number.isInteger(v.revision) &&
            typeof v.correct === "boolean",
        )
      : [];
  } catch {
    return [];
  }
}
export function practiceURL(n: Entry, version: string, history: Attempt[]) {
  const params = new URLSearchParams({ node: n.id });
  const seen = new Set([n.positive.match_id, n.negative.match_id]);
  for (const a of history)
    if (a.edition === version && a.node === n.id && a.revision === n.revision)
      seen.add(a.match);
  for (const id of seen) params.append("exclude", id);
  return "/api/practice?" + params;
}
