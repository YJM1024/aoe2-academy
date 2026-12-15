"""Independent readers for the controlled V0.2 development inputs.

The packet oracle applies only to the complete 188329 fixture and the
documented layouts in internal/recording/SOURCES.md. It is not a decoder
for arbitrary inputs. Sampling never consults the application under test.
"""
from hashlib import sha256
import os
from pathlib import Path
from random import Random
from struct import unpack_from
from zipfile import ZipFile
import zlib

import duckdb

EXPORTS = ("AOE_PLAYBACK_KOTD4", "ACADEMY_DES05_CANCEL")
KINDS = {0: "order", 1: "stop", 3: "move", 11: "resign", 18: "stance",
         23: "formation", 101: "research", 102: "build", 106: "delete",
         120: "gather_point", 122: "sell", 123: "buy", 128: "back_to_work", 129: "queue"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def word(data, offset):
    return unpack_from("<I", data, offset)[0]


def recording(data):
    end = word(data, 0)
    header = zlib.decompress(data[8:end], -15)
    save, build = unpack_from("<II", header, 12)
    version, period = unpack_from("<II", data, end)
    require((save, build, version, period) == (0x44e666, 188329, 5, 500), "unexpected recording")
    settings = 40 + 4 * word(header, 36)
    players = word(header, settings + 60)
    packets, gaps, steps = [], [], []
    clock, offset = 0, end + 32
    while True:
        opcode = word(data, offset)
        if opcode == 1:
            size, code, slot, payload = unpack_from("<IBBH", data, offset + 4)
            # Advance by the inner length, independently of the outer framing.
            length = 16 + payload
            require(length == size + 12 and word(data, offset + length - 4) == clock,
                    f"packet framing or action clock at {offset}")
            kind = KINDS.get(code, "unknown") if 1 <= slot <= players else "unknown"
            row = dict(time_ms=clock, offset=offset, length=length, code=code, kind=kind)
            if kind == "unknown":
                gaps.append(dict(start=offset, end=offset + length, reason="unknown_action_or_layout"))
            else:
                row["slot"] = slot
                if code in {0, 3, 102, 120}:
                    row["position"] = list(unpack_from("<ff", data, offset + 16))
                if code == 102:
                    row["building_type_id"] = word(data, offset + 24)
                if code in {101, 129}:
                    key = "technology_id" if code == 101 else "unit_type_id"
                    row[key] = unpack_from("<H", data, offset + (18 if code == 101 else 20))[0]
            packets.append(row)
            offset += length
        elif opcode == 2:
            steps.append(word(data, offset + 4))
            clock += steps[-1]
            offset += 8
            if len(steps) % period == 0:
                require(word(data, offset + 356) == clock, f"sync clock at {offset}")
                offset += 360
        elif opcode in {3, 4}:
            offset += 16 if opcode == 3 else 12 + word(data, offset + 8)
        elif opcode == 6:
            # In this fixture world time is the first footer block.
            require(unpack_from("<III", data, offset + 4) == (clock, 4, 1),
                    f"postgame world time at {offset}")
            break
        else:
            raise ValueError(f"unexpected operation at {offset}")
    require(packets and gaps and len(gaps) < len(packets), "missing known or unknown packets")
    summary = dict(build=build, save_code=save, log_version=version, header_bytes=end,
                   player_count=players, rms_map_id=word(header, settings + 12),
                   syncs=len(steps), clock_checks=len(steps) // period, clock_ms=clock,
                   min_interval_ms=min(filter(bool, steps)), max_interval_ms=max(steps),
                   postgame_clock_verified=True, source_sha256=sha256(data).hexdigest())
    return dict(summary=summary, packets=packets, gaps=gaps)


def quoted(path):
    return "'" + str(path).replace("'", "''") + "'"


def table(path, name):
    return f"read_parquet({quoted(path / (name + '.parquet'))}, file_row_number=true)"


def observation(path, rng, event_row):
    world = duckdb.sql(f'''SELECT "sage:windowId", time FROM {table(path, 'world')}
                           ORDER BY file_row_number''').fetchall()
    require(len(world) > 24 and all(i == n for n, (i, _) in enumerate(world)), "invalid windows")
    times = [t for _, t in world]
    steps = [b - a for a, b in zip(times, times[1:])]
    require(0 < min(steps) < max(steps), "expected distinct positive intervals")
    counts = {name: duckdb.sql(f"SELECT count(*) FROM {table(path, name)}").fetchall()[0][0]
              for name in ("players", "commands", "events", "entities", "map", "fow")}
    counts["world"] = len(world)
    unknown = duckdb.sql(f'''SELECT count(*) FROM {table(path, "commands")}
                             WHERE "sage:modelType"='unknowncommand' ''').fetchall()[0][0]
    # Keep source row numbers and game times separate, and sample physical
    # rows before ingestion. Include the tightest interval and its neighbours.
    windows = sorted({0, len(world)-1, steps.index(min(steps)), steps.index(min(steps))+1,
                      rng.randrange(1, len(world)-1)})
    players = duckdb.sql(f'''SELECT file_row_number+1, "sage:windowId", id,
                           food, wood, stone, gold, population
                           FROM {table(path, 'players')} WHERE id=1 AND "sage:windowId" IN {tuple(windows)}
                           ORDER BY file_row_number''').fetchall()
    require(len(players) == len(windows), "player reference incomplete")
    entities = duckdb.sql(f'''SELECT file_row_number+1, "sage:windowId", id, ownerId, worldX, worldY
                            FROM {table(path, 'entities')} WHERE "sage:windowId"={windows[1]}
                            AND ownerId=1 ORDER BY file_row_number LIMIT 2''').fetchall()
    require(len(entities) == 2, "entity reference incomplete")
    subject, at = duckdb.sql(f'''SELECT subjectEntity, worldTime FROM {table(path, "events")}
                                 WHERE file_row_number={event_row - 1}''').fetchall()[0]
    require(subject < 0, "expected a signed subject")
    lives = duckdb.sql(f'''SELECT file_row_number+1, "sage:creationTime", "sage:deletionTime"
                           FROM {table(path, "entities")} WHERE id={subject} AND NOT doppleFlag''').fetchall()
    require(len(lives) == 1 and lives[0][1] <= at <= lives[0][2], "ambiguous lifetime")
    return dict(counts=counts, times=times, minimum=min(steps), maximum=max(steps),
                event=[event_row, subject, at, *lives[0]], unknown_commands=unknown,
                players=[list(row) for row in players], entities=[list(row) for row in entities])


def references(seed):
    raw = Path(os.environ["AOE2_NEW_RECORDING"]).read_bytes()
    with ZipFile(os.environ["ACADEMY_E2E_ZIP"]) as archive:
        require(len(archive.infolist()) == 1 and archive.read(archive.infolist()[0]) == raw,
                "ZIP must contain exactly the original recording")
    result = recording(raw)
    rng = Random(seed)
    packets = result["packets"]
    sampled = {0, len(packets)-1, rng.randrange(len(packets))}
    for label in ("build", "unknown"):
        sampled.add(rng.choice([i for i, pkt in enumerate(packets) if pkt["kind"] == label]))
    tie = next(i for i in range(1, len(packets))
               if packets[i]["time_ms"] == packets[i-1]["time_ms"])
    result["sample"] = sorted(sampled | {tie - 1, tie})
    result["exports"] = [observation(Path(os.environ[key]), rng, event)
                         for key, event in zip(EXPORTS, (36, 32), strict=True)]
    # Match the independent enrollment in samples.md before exercising the CLI.
    summary = result["summary"]
    require((summary["player_count"], len(packets), summary["syncs"], summary["clock_checks"],
             summary["clock_ms"]) == (2, 8056, 215878, 431, 2812250), "wrong original")
    for report, expected in zip(result["exports"], ((1893, 4946, 1909997, 468, 1018, 5679),
                                                    (1801, 1040, 1802424, 546, 1040, 5403)), strict=True):
        times = report["times"]
        require((len(times), times[0], times[-1], report["minimum"], report["maximum"],
                 report["counts"]["players"]) == expected, "wrong state export")
    rows = duckdb.sql(f'''SELECT file_row_number+1, unitIds
        FROM {table(Path(os.environ[EXPORTS[0]]), "commands")}
        WHERE file_row_number IN (1, 1526) ORDER BY file_row_number''').fetchall()
    require(rows == [(2, None), (1527, [])], "missing null/empty witnesses")
    result["unit_lists"] = [list(row) for row in rows]
    return result

