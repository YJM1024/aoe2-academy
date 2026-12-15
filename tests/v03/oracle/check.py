"""Independent DuckDB oracle for the seven registered V0.3 regression exports.

Run from the repo root under the private QA environment. The Go reader only
supplies observations under test. Expected values, including references and
stable event order, are computed here from physical Parquet rows.
"""
import argparse
import bisect
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import duckdb

KEYS = ("00049", "00123", "03048", "01846", "01927", "02368", "KotD4")
TABLES = "world players events commands entities map fow research-states masters settings strings".split()
FILES = [x + ".parquet" for x in TABLES] + ["descriptor.json"]
FIELDS = {
    "players": "sage:windowId id currentAge population maxPop civilianPop militaryPop food wood gold stone",
    "events": "worldTime sage:modelType tag subjectPlayerId subjectEntity objectEntity techId worldX worldY",
    "commands": "worldTime sage:modelType issuer location1X location1Y location2X location2Y extend reset action orderType sequence controlHeld humanOrder instant unitIds targetIds waypoints",
}
ENTITIES = """
"sage:windowId",id,"sage:ductType","sage:creationTime","sage:deletionTime",doppleFlag,
ownerId,"sage:modelType",masterId,refMasterId,worldX,worldY,worldZ,state,insideObjId,built,
currentProductionQueueAction.objId,currentProductionQueueAction.workDone,
heldAttributeType,heldAttributeAmount,currentAction."sage:modelType",currentAction.type,
currentAction.state,currentAction.startTime,currentAction.targetId,currentAction.targetX,
currentAction.targetY,currentAction.targetZ,currentAction.timer,
len(lastSeen),lastSeen[1],lastSeen[2],lastSeen[3]
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(path):
    members = {}
    if path.is_dir():
        for name in FILES:
            f = path / name
            if f.exists():
                require(f.is_file() and not f.is_symlink(), "invalid table")
                members[name] = digest(f)
    else:
        with zipfile.ZipFile(path) as z:
            for entry in z.infolist():
                name = Path(entry.filename).name
                if name in FILES:
                    require(name not in members, "duplicate table")
                    with z.open(entry) as f:
                        members[name] = hashlib.file_digest(f, "sha256").hexdigest()
    require(set(FILES[:7]) <= members.keys(), "missing source track")
    data = "".join(f"{k}:{members[k]}\n" for k in FILES if k in members)
    return hashlib.sha256(data.encode()).hexdigest()


def references(db, clock):
    # Prove the simplifying invariant on these inputs, independently of any
    # generation assignments in the package. Unequal births, a new creation
    # after the first row, or a close before the last would invalidate it.
    rows = db.execute("""
        SELECT id, min("sage:creationTime"), max("sage:creationTime"),
               count(*) - count("sage:creationTime"), max("sage:windowId"),
               min("sage:deletionTime"), min(file_row_number), max(file_row_number),
               max(file_row_number) FILTER ("sage:ductType" IN ('Created','Transient')),
               min(file_row_number) FILTER ("sage:ductType" IN ('Deleted','Transient')
                                           OR "sage:deletionTime" IS NOT NULL)
        FROM entities WHERE NOT doppleFlag GROUP BY id
    """).fetchall()
    lives = {}
    for obj, start, latest, missing, win, end, first, last, birth, death in rows:
        require(not missing and start == latest and birth in (None, first)
                and death in (None, last), f"ambiguous generation at entity row {first+1}")
        lives[obj] = (start, clock[win] if end is None else end)
    return lives


def finite(value):
    if isinstance(value, list):
        return [finite(x) for x in value]
    return None if isinstance(value, float) and not math.isfinite(value) else value


def records(db, clock, lives, source):
    names = FIELDS[source].split()
    columns = ",".join(f'"{n}"' for n in names)
    previous, order = None, 0
    for row, *values in db.execute(
            f"SELECT file_row_number+1,{columns} FROM {source} ORDER BY file_row_number").fetchall():
        if source == "players":
            win, at = values[0], clock[values[0]]
        else:
            at = values[0]
            win = bisect.bisect_left(clock, at)
            if win == len(clock):
                win = -1
        order = order + 1 if previous == at else 1
        previous = at
        refs, fields = [], {}
        for name, value in zip(names, values):
            key = name + ".list.element" if name in ("unitIds", "targetIds", "waypoints") else name
            fields[key] = finite(value)
            if value is None or name not in ("unitIds", "targetIds", "subjectEntity", "objectEntity"):
                continue
            for obj in value if isinstance(value, list) else [value]:
                if obj is not None:
                    live = lives.get(obj)
                    generation = int(obj != -1 and live is not None and live[0] <= at <= live[1])
                    refs.append(dict(field=key, id=obj, generation=generation))
        yield dict(source=source, row=row, window=win, atMs=at, order=order,
                   objects=refs or None, values=fields)


def lifecycle(db):
    rows = db.execute("""
        SELECT file_row_number+1,"sage:windowId",id,"sage:ductType",
               "sage:creationTime","sage:deletionTime"
        FROM entities WHERE NOT doppleFlag AND "sage:ductType" <> 'Updated'
        ORDER BY file_row_number
    """).fetchall()
    for row, win, obj, duct, birth, death in rows:
        for change, column, at in (("Created", "sage:creationTime", birth),
                                   ("Deleted", "sage:deletionTime", death)):
            if duct in (change, "Transient") and at is not None:
                yield dict(source="entities", row=row, window=win, atMs=at,
                           objects=[dict(field="id", id=obj, generation=1)],
                           values={"id": obj, column: at})


def track_counts(db):
    counts = {name: db.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
              for name in TABLES[:7]}
    tracks = dict(counts)
    tracks["terrain"] = tracks.pop("map")
    tracks["fow_mask"] = tracks.pop("fow")
    tracks["command_target"] = db.execute("""
        SELECT count(*) FROM commands WHERE isfinite(location1X) AND isfinite(location1Y)
        AND location1X >= 0 AND location1Y >= 0
    """).fetchone()[0]
    tracks["position"], tracks["action"], tracks["action_start"] = db.execute("""
        SELECT count(*) FILTER (coalesce(insideObjId,0)=0 AND isfinite(worldX)
               AND isfinite(worldY) AND worldX >= 0 AND worldY >= 0),
               count(currentAction.type), count(*) FILTER (isfinite(currentAction.startTime))
        FROM entities WHERE NOT doppleFlag AND "sage:ductType" IN ('Updated','Created')
    """).fetchone()
    tracks.update(visibility=0, facing=0, action_stop=0, interruption=0)
    return counts, tracks


def reference(db, src, tmp):
    for name in TABLES[:7]:
        db.read_parquet(str(src / (name + ".parquet")), file_row_number=True).create_view(name)
    clock = []
    for win, at in db.execute('SELECT "sage:windowId",time FROM world ORDER BY file_row_number').fetchall():
        require(win == len(clock) and (not clock or at > clock[-1]), "invalid world clock")
        clock.append(at)
    tiles = db.execute('SELECT x,y,terrainType,elevationLevel FROM map ORDER BY file_row_number').fetchall()
    require(len(tiles) == len({(x,y) for x,y,*_ in tiles}) == 120*120, "invalid map")
    lives = references(db, clock)
    events = list(lifecycle(db))
    events.extend(records(db, clock, lives, "commands"))
    events.extend(records(db, clock, lives, "events"))

    def kind(e):
        if e["source"] == "entities":
            return "created" if "sage:creationTime" in e["values"] else "deleted"
        return e["values"]["sage:modelType"]

    events.sort(key=lambda e: (e["atMs"], e["source"], e["row"], kind(e)))
    counts = {}
    for e in events:
        if e["source"] == "entities":
            t = e["atMs"]
            counts[t] = counts.get(t, 0) + 1
            e["order"] = counts[t]
    counts, tracks = track_counts(db)
    small = dict(clock=clock, tiles=tiles, players=list(records(db, clock, lives, "players")),
                 events=events, generations=len(lives), tracks=tracks)
    with (tmp / "small").open("w") as out:
        json.dump(small, out, sort_keys=True, separators=(",", ":"), allow_nan=False)

    # These three columns are absent from all seven registered inputs.
    schema = {r[0]: r[1] for r in db.execute("DESCRIBE entities").fetchall()}
    require("facing" not in schema and "stopTime" not in schema["currentAction"]
            and "interrupted" not in schema["currentAction"], "changed action schema")
    for name, cols in (("entities", ENTITIES), ("fow", "time,x,y,visibilityMask")):
        dest = str(tmp / name).replace("'", "''")
        # One scan thread with insertion order preserved. Keep the physical
        # ordinal in the output as an independent check on the TSV reader.
        db.execute(f"""COPY (SELECT file_row_number+1,{cols} FROM {name})
            TO '{dest}' (FORMAT CSV, HEADER false, DELIMITER '\t', NULL 'NULL')""")
    return counts


def visibility(db, key):
    # Both attribution checks are independent of the product projection.
    # references() has proved that each non-mirror ID has one incarnation.
    seats = db.execute("""
        SELECT count(*) FROM (
          SELECT "sage:windowId" FROM players GROUP BY "sage:windowId"
          HAVING list(id ORDER BY id) = [0,1,2]
        )
    """).fetchone()[0]
    require(seats == db.execute("SELECT count(*) FROM world").fetchone()[0], "seat mismatch")
    db.execute("""
        CREATE TEMP TABLE eligible AS
        SELECT e.file_row_number AS ordinal, e.id, e.ownerId, w.time AS t,
               floor(e.worldX)::INTEGER AS x, floor(e.worldY)::INTEGER AS y,
               e.lastSeen[e.ownerId+1] AS seen
        FROM entities e JOIN world w USING ("sage:windowId")
        WHERE e."sage:modelType"='CombatEntity' AND NOT e.doppleFlag
          AND e.ownerId IN (1,2) AND e.insideObjId=0
          AND e."sage:ductType" IN ('Updated','Created')
          AND e.worldX>=0 AND e.worldX<120 AND e.worldY>=0 AND e.worldY<120
    """)
    # Group by entity row to collapse the identical first-snapshot masks
    # in KotD4. A missing cell or mask disagreement is never a visible hit.
    db.execute("""
        CREATE TEMP TABLE sight AS
        WITH masks AS (
          SELECT e.ordinal, min(f.visibilityMask) AS lo, max(f.visibilityMask) AS hi
          FROM fow f JOIN eligible e ON f.time=e.t AND f.x=e.x AND f.y=e.y
          GROUP BY e.ordinal
        )
        SELECT e.*, CASE WHEN lo=hi THEN lo END AS mask
        FROM eligible e LEFT JOIN masks USING (ordinal)
    """)
    rows = db.execute("""
        SELECT ownerId, count(*), countif(mask & (1<<ownerId) <> 0),
               countif(mask & (1<<ownerId) <> 0 AND seen=t)
        FROM sight GROUP BY ownerId ORDER BY ownerId
    """).fetchall()
    require([r[0] for r in rows] == [1,2] and all(n == hit for _,n,hit,_ in rows),
            "own-unit visibility mismatch")
    result = {"own": {str(owner): dict(eligible=n, mask_hits=hit, dual_hits=dual)
                      for owner,n,hit,dual in rows}}
    if key == "00123":
        matched = db.execute("""
            WITH orders AS (
              SELECT issuer, worldTime, unnest(unitIds) AS unit
              FROM commands WHERE humanOrder AND issuer IN (1,2)
            )
            SELECT issuer, count(*), countif(ownerId=issuer AND mask & (1<<issuer) <> 0),
                   countif(mask & (1<<(3-issuer)) <> 0)
            FROM orders ASOF JOIN sight ON unit=id AND worldTime>=t
            WHERE worldTime-t <= 1040 GROUP BY issuer ORDER BY issuer
        """).fetchall()
        require(matched == [(1,5541,5541,3351),(2,4539,4539,2447)], "order attribution mismatch")
        result["orders"] = {str(i): dict(matched=n, own_hits=hit, swapped_hits=swapped)
                            for i,n,hit,swapped in matched}
    if key == "KotD4":
        n, unknown = db.execute("""
            SELECT count(*), countif(issuer=0) FROM commands WHERE humanOrder
        """).fetchone()
        require(n == unknown == 4283, "unexpected issuer assignment")
        result["unknown_issuer"] = unknown
    return result


def challenge(cmd):
    # Modify a private reference copy only. Both discrepancies are in the
    # same window. The first must be located precisely, in source order.
    tmp = Path(cmd[2])
    with tempfile.TemporaryDirectory(dir=tmp) as bad:
        for name in ("entities", "fow"):
            os.link(tmp / name, Path(bad) / name)
        reference = json.loads((tmp / "small").read_bytes())
        for i in (0, 1):
            reference["players"][i]["order"] += 1
        (Path(bad) / "small").write_text(json.dumps(reference, allow_nan=False))
        rejected = subprocess.run([*cmd[:2], bad, cmd[3]], capture_output=True)
        require(rejected.returncode == 1 and not rejected.stdout, "failed negative control")
        evidence = json.loads(rejected.stderr)
        require(evidence == {
            "firstDifference": {"Track": "players", "Row": 1, "Window": 0,
                                "TimeMS": reference["clock"][0]},
            "field": "order", "expected": 2, "actual": 1, "tolerance": 0,
        }, "wrong first difference")
        return evidence


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("--packs", required=True, type=Path)
    args = parser.parse_args()
    inputs = json.loads(Path(os.environ["ACADEMY_CORPUS"]).read_text())
    store = Path(os.environ["ACADEMY_OBSERVATION_STORE"]) / "sources"
    require(set(inputs) == set(KEYS), "unexpected corpus")
    os.umask(0o077)
    results = {}
    with tempfile.TemporaryDirectory(dir="outputs") as root:
        binary = Path(root) / "compare"
        subprocess.run(["go", "build", "-buildvcs=false", "-o", str(binary),
                        "./tests/v03/oracle"], check=True)
        for key in KEYS:
            original = Path(inputs[key])
            source_id = manifest(original)
            src, pack = store / source_id, args.packs / (key + ".pack")
            require(not src.is_symlink() and manifest(src) == source_id, f"{key} wrong snapshot")
            require(pack.is_file() and not pack.is_symlink(), f"{key} missing package")
            with tempfile.TemporaryDirectory(dir=root) as tmp:
                with duckdb.connect(config={"threads": 1, "memory_limit": "384MB",
                                            "preserve_insertion_order": True,
                                            "temp_directory": tmp}) as db:
                    counts = reference(db, src, Path(tmp))
                    sight = visibility(db, key)
                cmd = [str(binary), str(pack), tmp, source_id]
                verified = subprocess.run(cmd, stdout=subprocess.PIPE)
                if verified.returncode:
                    raise ValueError(f"{key} package mismatch")
                result = json.loads(verified.stdout)
                result["visibility"] = sight
                if key == "KotD4":
                    result["self_test"] = challenge(cmd)
                require(counts == result["rows"], f"{key} track count mismatch")
                require(manifest(src) == source_id == manifest(original), f"{key} changed source")
                results[key] = result
    require(sum(r["rows"]["world"] for r in results.values()) == 18034, "world total")
    print(json.dumps(results, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print("v03 oracle:", str(exc) if type(exc) is ValueError else type(exc).__name__, file=sys.stderr)
        sys.exit(1)
