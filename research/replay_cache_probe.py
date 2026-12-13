"""Bounded cache experiment on SAGE numeric projections. No game runtime required.

Run with Python 3.12, duckdb 2.0.1 and zstandard 0.26.0.
Input is one unzipped sample directory and/or local SAGE 1000 ms zip archives.
Checks the same eight projected fields as replay_probe, never .aoe2record semantics.
"""
import argparse
from bisect import bisect_right
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import re
from shutil import copyfileobj
from statistics import median
from struct import Struct
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import duckdb
import zstandard as zstd

ROW = Struct("<iBhffffB")
ID = Struct("<i")
FRAME = Struct("<qII")
HEADER = Struct("<4sIBB")
INDEX = Struct("<qQII")
SPECS = (("one", 1, False, False),) + tuple(
    (f"{kind}{width}", width, delta, planes)
    for width in (15, 30, 60)
    for kind, delta, planes in (("full", False, False), ("delta", True, False),
                                ("planes", True, True)))
COMPRESS = zstd.ZstdCompressor(level=5, write_checksum=True)
DECOMPRESS = zstd.ZstdDecompressor()


def require(cond, why):
    if not cond:
        raise ValueError(why)


def load_input(folder):
    with duckdb.connect(":memory:") as db:
        db.execute("SET threads=2")
        for name in ("world", "entities"):
            db.read_parquet(str(folder / (name + ".parquet"))).create_view(name)
        clock = db.execute('SELECT "sage:windowId", time FROM world ORDER BY 1').fetchall()
        times = [x[1] for x in clock]
        require(clock and [i for i, _ in clock] == list(range(len(clock))), "clock gap")
        require(times == sorted(set(times)), "clock disorder")
        frames = [{} for _ in times]
        rows = db.execute('''SELECT "sage:windowId", id, ownerId, masterId,
            worldX, worldY, worldZ, hp, state FROM entities WHERE ownerId IN (1,2)
            AND NOT doppleFlag AND "sage:ductType" IN ('Created','Updated') ORDER BY 1,2''')
        while buf := rows.fetchmany(8192):
            for t, *row in buf:
                require(row[0] not in frames[t] and None not in row, "ambiguous or null row")
                frames[t][row[0]] = ROW.pack(*row)
    return times, frames


def encode(times, frames, period, delta, planes):
    payload = bytearray()
    entries = []
    for base in range(0, len(times), period):
        buf = bytearray()
        previous = {}
        stop = min(base + period, len(times))
        for t in range(base, stop):
            current = frames[t]
            rows = [r for k, r in current.items() if previous.get(k) != r]
            removed = sorted(previous.keys() - current.keys())
            buf.extend(FRAME.pack(times[t], len(rows), len(removed)))
            body = b"".join(rows)
            if planes and rows:
                body = b"".join(body[i::ROW.size] for i in range(ROW.size))
            buf.extend(body)
            for k in removed:
                buf.extend(ID.pack(k))
            if delta:
                previous = current
        block = COMPRESS.compress(buf)
        entries.append(INDEX.pack(times[base], len(payload), len(block), stop - base))
        payload.extend(block)
    return (HEADER.pack(b"ALP0", len(entries), delta, planes)
            + b"".join(entries) + bytes(payload))


def unpack_block(block, delta, planes, count, limit):
    raw = DECOMPRESS.decompress(block)
    state = {}
    pos = 0
    for i in range(count):
        stamp, n, nremoved = FRAME.unpack_from(raw, pos)
        pos += FRAME.size
        data = raw[pos:pos + n * ROW.size]
        pos += n * ROW.size
        if not delta:
            state.clear()
        if planes and n:
            out = bytearray(len(data))
            for k in range(ROW.size):
                out[k::ROW.size] = data[k*n:(k+1)*n]
            data = bytes(out)
        for offset in range(0, len(data), ROW.size):
            key, = ID.unpack_from(data, offset)
            state[key] = data[offset:offset + ROW.size]
        for _ in range(nremoved):
            uid, = ID.unpack_from(raw, pos)
            del state[uid]
            pos += ID.size
        yield stamp, state
        if i + 1 == limit and limit < count:
            return
    require(pos == len(raw), "unparsed bytes")


def verify(data, times, frames):
    magic, size, delta, planes = HEADER.unpack_from(data)
    require(magic == b"ALP0", "wrong experiment version")
    index = [INDEX.unpack_from(data, HEADER.size + i*INDEX.size) for i in range(size)]
    start = HEADER.size + size*INDEX.size
    keys = [x[0] for x in index]

    def decode(b, limit):
        _, offset, length, count = index[b]
        block = data[start + offset:start + offset + length]
        return unpack_block(block, delta, planes, count, limit)

    current = 0
    for i in range(size):
        require(keys[i] == times[current], "index mismatch")
        for when, state in decode(i, index[i][3]):
            require(times[current] == when and state == frames[current], "stream mismatch")
            current += 1
    require(current == len(times), "truncated")
    rng = Random(42)
    draws = [times[0], times[-1]] + [rng.randint(times[0], times[-1]) for _ in range(98)]
    applied, reads = [], []
    for target in draws:
        b = bisect_right(keys, target) - 1
        expected = bisect_right(times, target) - 1
        first = bisect_right(times, keys[b]) - 1
        steps = expected - first + 1
        last = None
        for last in decode(b, steps):
            pass
        require(last == (times[expected], frames[expected]), "seek mismatch")
        applied.append(steps)
        reads.append(index[b][2])
    return dict(bytes=len(data), index_bytes=start, windows=current, seeks=len(draws),
                mean_block_bytes=sum(reads)/len(reads), max_block_bytes=max(r[2] for r in index),
                mean_steps=sum(applied)/len(applied), worst_steps=max(applied))


def probe(path):
    with TemporaryDirectory() as tmp:
        if path.is_dir():
            base = path
            label = "sample-unzipped"
        else:
            base = Path(tmp)
            match = re.search(r"\d{5}", path.stem)
            label = match[0] if match else path.stem
            with ZipFile(path) as archive:
                for name in ("world.parquet", "entities.parquet"):
                    require(archive.getinfo(name).file_size <= 1024**3, "unexpected fixture size")
                    with archive.open(name) as src, (base/name).open("wb") as dst:
                        copyfileobj(src, dst)
        digests = {name: sha256((base/name).read_bytes()).hexdigest()
                   for name in ("world.parquet", "entities.parquet")}
        times, frames = load_input(base)
    runs = {}
    for key, *config in SPECS:
        runs[key] = verify(encode(times, frames, *config), times, frames)
    return dict(sample=label, sha256=digests, windows=len(times),
                clock_ms=[times[0], times[-1]], rows=sum(map(len, frames)), runs=runs)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("inputs", type=Path, nargs="+")
    samples = [probe(p) for p in ap.parse_args().inputs]
    require(len(set(s["sha256"]["entities.parquet"] for s in samples)) == len(samples),
            "duplicated game fixture")
    summary = {}
    for k, *_ in SPECS:
        items = [s["runs"][k] for s in samples]
        total = sum(r["bytes"] for r in items)
        summary[k] = dict(total_bytes=total, median_bytes=median(r["bytes"] for r in items),
                          mean_block_bytes=sum(r["mean_block_bytes"] for r in items)/len(items),
                          mean_steps=sum(r["mean_steps"] for r in items)/len(items),
                          max_steps=max(r["worst_steps"] for r in items))
    print(json.dumps(dict(row_bytes=ROW.size, windows=sum(s["windows"] for s in samples),
                          rows=sum(s["rows"] for s in samples), summary=summary,
                          samples=samples), indent=2))


if __name__ == "__main__":
    main()
