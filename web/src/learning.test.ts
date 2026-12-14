import { it, expect } from "vitest";
import { restore, practiceURL, type Entry } from "./learning";
it("preserves only well-formed records and keeps case exclusions revision-specific", () => {
  const n = {
    id: "test",
    revision: 2,
    positive: { match_id: "positive" },
    negative: { match_id: "negative" },
  } as Entry;
  const a = {
    node: "test",
    edition: "one",
    revision: 2,
    match: "seen",
    correct: false,
    choice: "A",
  };
  const records = restore(
    JSON.stringify([
      a,
      { ...a, revision: 1, match: "older" },
      { foo: 1 },
      null,
    ]),
  );
  expect(records.length).toBe(2);
  const query = new URL(practiceURL(n, "one", records), "http://localhost");
  expect(query.searchParams.getAll("exclude")).toEqual([
    "positive",
    "negative",
    "seen",
  ]);
  expect(restore("not-json")).toEqual([]);
  expect(restore(null)).toEqual([]);
});
