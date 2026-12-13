-- SQLite reference model for single-workspace experiments. All times are game ms.
PRAGMA foreign_keys=ON;
CREATE TABLE dimension(
  code TEXT PRIMARY KEY, layer TEXT NOT NULL, name TEXT NOT NULL, contract TEXT NOT NULL,
  UNIQUE(layer, name, contract)
);
CREATE TABLE game(
  game_id TEXT PRIMARY KEY, scope TEXT NOT NULL, series TEXT, build TEXT NOT NULL,
  rules_hash TEXT NOT NULL, mode TEXT, map_name TEXT, end_ms INTEGER, end_kind TEXT
);
CREATE TABLE material(
  game_id TEXT REFERENCES game, source_id TEXT, file_sha TEXT NOT NULL, uri TEXT NOT NULL,
  clock_map TEXT NOT NULL, pov TEXT NOT NULL, adapter_version TEXT NOT NULL,
  PRIMARY KEY(game_id, source_id)
);
CREATE TABLE coverage(
  game_id TEXT, source_id TEXT, track TEXT, subject TEXT, start_ms INTEGER, end_ms INTEGER,
  resolution TEXT NOT NULL, quality TEXT NOT NULL, reason TEXT,
  PRIMARY KEY(game_id,source_id,track,subject,start_ms),
  FOREIGN KEY(game_id,source_id) REFERENCES material, CHECK(start_ms<end_ms)
);
-- The large fact table can instead live in Parquet. A locator must be immutable.
CREATE TABLE fact(
  fid TEXT PRIMARY KEY, game_id TEXT NOT NULL, source_id TEXT NOT NULL, track TEXT NOT NULL,
  actor TEXT NOT NULL, entity TEXT, t_ms INTEGER NOT NULL, ord INTEGER NOT NULL,
  predicate TEXT NOT NULL, value_json TEXT NOT NULL, locator TEXT NOT NULL,
  FOREIGN KEY(game_id,source_id) REFERENCES material
);
CREATE INDEX by_window ON fact(game_id,track,actor,t_ms);
CREATE TABLE visibility(
  fid TEXT REFERENCES fact, pov TEXT, known_ms INTEGER NOT NULL, until_ms INTEGER,
  PRIMARY KEY(fid,pov,known_ms), CHECK(until_ms IS NULL OR until_ms>known_ms)
);
-- Explicit allow list: an absent row never permits disclosure.
CREATE VIEW visible AS SELECT f.*,v.pov,v.known_ms,v.until_ms FROM fact f JOIN visibility v USING(fid);
CREATE TABLE node(
  rev TEXT PRIMARY KEY, stable_id TEXT NOT NULL, version INTEGER NOT NULL,
  layer TEXT NOT NULL CHECK(layer GLOB '[MTK][0-5]'), game_id TEXT REFERENCES game,
  scope TEXT NOT NULL, actor TEXT, pov TEXT, start_ms INTEGER, cutoff_ms INTEGER, end_ms INTEGER,
  body_json TEXT NOT NULL, maturity TEXT NOT NULL, depth INTEGER NOT NULL,
  UNIQUE(stable_id,version), CHECK(layer LIKE 'K%' OR game_id IS NOT NULL)
);
CREATE TABLE node_check(
  rev TEXT REFERENCES node, code TEXT REFERENCES dimension,
  state TEXT NOT NULL CHECK(state IN ('pending','failed','done')),
  verdict TEXT CHECK(verdict IN ('present','absent','unknown','na')),
  reason TEXT, value_ref TEXT,
  PRIMARY KEY(rev,code),
  CHECK((state='done')=(verdict IS NOT NULL)),
  CHECK(verdict NOT IN ('unknown','na') OR length(coalesce(reason,''))>0),
  CHECK(verdict NOT IN ('present','absent') OR value_ref IS NOT NULL)
);
CREATE VIEW missing_checks AS
 SELECT n.rev,d.code FROM node n JOIN dimension d USING(layer)
 LEFT JOIN node_check c ON c.rev=n.rev AND c.code=d.code WHERE c.rev IS NULL;
CREATE TABLE citation(
  rev TEXT REFERENCES node, fid TEXT REFERENCES fact, role TEXT NOT NULL,
  PRIMARY KEY(rev,fid,role)
);
-- Child -> parent and other read dependencies. Not all semantic edges imply a recompute.
CREATE TABLE depends(
  child TEXT REFERENCES node, parent TEXT REFERENCES node,
  PRIMARY KEY(child,parent), CHECK(child<>parent)
);
CREATE TABLE window_read(
  rev TEXT REFERENCES node, game_id TEXT REFERENCES game, track TEXT, actor TEXT,
  start_ms INTEGER, end_ms INTEGER, selector_version TEXT NOT NULL,
  PRIMARY KEY(rev,game_id,track,actor,start_ms,end_ms,selector_version),
  CHECK(start_ms<end_ms)
);
CREATE INDEX reads ON window_read(game_id,track,actor,start_ms,end_ms);
CREATE TABLE edge(
  id TEXT PRIMARY KEY, src TEXT REFERENCES node, dst TEXT REFERENCES node,
  kind TEXT NOT NULL, guard_json TEXT, effect_json TEXT, exit_condition TEXT, evidence_ref TEXT
);
CREATE TABLE opportunity(
  oid TEXT PRIMARY KEY, rev TEXT REFERENCES node, game_id TEXT NOT NULL REFERENCES game,
  actor TEXT NOT NULL, question TEXT NOT NULL, opens INTEGER, deadline INTEGER,
  feasible TEXT NOT NULL, knowable TEXT NOT NULL, chosen TEXT, followup TEXT,
  UNIQUE(game_id,actor,question,opens,rev), CHECK(deadline>=opens)
);
CREATE TABLE case_link(
  knowledge_rev TEXT REFERENCES node, case_rev TEXT REFERENCES node, oid TEXT REFERENCES opportunity,
  role TEXT NOT NULL, stratum TEXT NOT NULL, cohort_version TEXT NOT NULL, split TEXT NOT NULL,
  PRIMARY KEY(knowledge_rev,case_rev,oid,role)
);
CREATE TABLE run(
  task_key TEXT PRIMARY KEY, stage TEXT NOT NULL, scope TEXT NOT NULL, inputs_hash TEXT NOT NULL,
  params_json TEXT NOT NULL, status TEXT NOT NULL, output_rev TEXT REFERENCES node
);
CREATE TABLE attempt(
  task_key TEXT REFERENCES run, seq INTEGER, request_id TEXT,
  status TEXT NOT NULL, input_tokens INTEGER, cached_tokens INTEGER,
  output_tokens INTEGER, reasoning_in_output INTEGER, billed_microusd INTEGER, elapsed_ms INTEGER,
  PRIMARY KEY(task_key,seq)
);
