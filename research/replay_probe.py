"""A bounded experiment on one SAGE export. Not a decoder for game recordings.

Run with Python 3.12, duckdb 2.0.1 and mcap 1.7.0. The input directory must
contain the SAGE sample's 1000 ms Parquet tables plus descriptor.json.
The output files are temporary. Only numbers and validation results go to stdout.
"""

import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import duckdb
from mcap.reader import make_reader
from mcap.writer import CompressionType, Writer


FIELDS = ("id", "ownerId", "masterId", "worldX", "worldY", "worldZ", "hp", "state")
NS_PER_MS = 1_000_000
TOPIC = "aoe2/sample-entities"


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), allow_nan=False).encode()


def check(value, message):
    if not value:
        raise ValueError(message)


def project(folder):
    """Samples are observations, not the truth between two clock ticks."""
    db = duckdb.connect(":memory:")
    db.execute("SET threads=3")
    for table in ("world", "entities", "commands", "events", "fow", "players", "map"):
        db.read_parquet(str(folder / (table + ".parquet"))).create_view(table)

    def rows(statement):
        return db.execute(statement).fetchall()

    clock = rows('SELECT "sage:windowId", time FROM world ORDER BY 1')
    times = [t for _, t in clock]
    meta = json.loads((folder / "descriptor.json").read_text())
    check([i for i, _ in clock] == list(range(len(clock))), "window id gap")
    check(times == sorted(set(times)), "time not strictly increasing")
    check(times == [end for _, end in meta["metadata"]["binTimes"]], "clock mismatch")
    counts = {t: rows(f"SELECT count(*) FROM {t}")[0][0]
              for t in ("world", "entities", "events", "commands", "players", "map", "fow")}
    meta_out = {
        "name": meta["name"], "rows": counts, "clock_ms": [times[0], times[-1]],
        "issuer_counts": rows("SELECT issuer, count(*) FROM commands GROUP BY 1 ORDER BY 1"),
        "player_ids": rows("SELECT DISTINCT id FROM players ORDER BY 1"),
        "transient_types": rows('''SELECT "sage:modelType", count(*) FROM entities
                                  WHERE "sage:ductType"='Transient' GROUP BY 1 ORDER BY 1'''),
        "fow_anomalies_time_rows_unique_cells_unique_values": rows('''
            WITH bad AS (SELECT time FROM fow GROUP BY time HAVING count(*) <> (SELECT count(*) FROM map))
            SELECT time, count(*), count(DISTINCT (x,y)),
                   count(DISTINCT (x,y,visibilityMask,elevationLevel,terrainType))
            FROM fow JOIN bad USING(time) GROUP BY 1 ORDER BY 1'''),
    }
    frames = [{} for _ in clock]
    result = db.execute(f'''SELECT "sage:windowId", {",".join(FIELDS)} FROM entities
                            WHERE ownerId IN (1,2) AND NOT doppleFlag
                            AND "sage:ductType" IN ('Created','Updated')
                            ORDER BY 1,2''')
    while batch := result.fetchmany(4096):
        for window, *values in batch:
            check(values[0] not in frames[window], "ambiguous id within window")
            frames[window][values[0]] = values
    db.close()
    meta_out["projected_rows"] = sum(map(len, frames))
    meta_out["fields"] = FIELDS
    meta_out["source_sha256"] = {p.name: sha256(p.read_bytes()).hexdigest()
                                 for p in sorted(folder.iterdir())
                                 if p.name in {table + ".parquet" for table in counts} | {"descriptor.json"}}
    return meta_out, times, frames


def experiment(path, times, frames, period):
    writer = Writer(str(path), chunk_size=128 * 1024, compression=CompressionType.ZSTD)
    writer.start(profile="aoe2-projection-v0")
    channel = writer.register_channel(topic=TOPIC, message_encoding="json", schema_id=0,
                                      metadata={"fields": ",".join(FIELDS), "clock": "game_ns"})
    prev = {}
    for i, (millis, now) in enumerate(zip(times, frames, strict=True)):
        key = i % period == 0
        upsert = [row for uid, row in now.items() if key or prev.get(uid) != row]
        remove = [] if key else sorted(prev.keys() - now.keys())
        msg = encode({"frame": i, "key": key, "upsert": upsert, "remove": remove})
        writer.add_message(channel, millis * NS_PER_MS, msg, millis * NS_PER_MS, sequence=i)
        prev = now
    writer.finish()

    def decode(reader, first, last):
        state, count = {}, 0
        for _, _, m in reader.iter_messages(topics=[TOPIC], starting_at=times[first] * NS_PER_MS,
                                            ending_at=times[last] * NS_PER_MS):
            patch = json.loads(m.data)
            i = first + count
            check(patch["frame"] == i and m.log_time == times[i] * NS_PER_MS, "lost or misordered frame")
            check(patch["key"] == (i % period == 0), "missing keyframe")
            if patch["key"]:
                state.clear()
            for uid in patch["remove"]:
                del state[uid]
            for row in patch["upsert"]:
                state[row[0]] = row
            check(state == frames[i], f"mismatch in projected frame {i}")
            count += 1
        check(count == last - first + 1, "incomplete seek")
        return count

    with path.open("rb") as fh:
        reader = make_reader(fh, validate_crcs=True)
        check(reader.get_summary().chunk_indexes, "index missing")
        n = decode(reader, 0, len(times) - 1)
        rng = Random(42)
        targets = [times[0], times[-1]] + [rng.randint(times[0], times[-1]) for _ in range(98)]
        ends = [bisect_right(times, t) - 1 for t in targets]
        reads = [decode(reader, i - i % period, i) for i in ends]
    return {"key_every_windows": period, "bytes": path.stat().st_size, "verified_windows": n,
            "verified_seeks": len(reads), "max_messages_applied": max(reads),
            "average_messages_applied": sum(reads) / len(reads)}


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("folder", type=Path)
    folder = args.parse_args().folder
    out, times, frames = project(folder)
    with TemporaryDirectory() as tmp:
        out["mcap_runs"] = [experiment(Path(tmp) / f"{k}.mcap", times, frames, k)
                            for k in (1, 5, 15, 30, 60)]
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
