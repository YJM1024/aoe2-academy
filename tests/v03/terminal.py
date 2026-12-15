"""Exercise the actual terminal, including denied reads and application rollback."""
from collections import Counter
from copy import deepcopy
import json
import os
from pathlib import Path
import select
import shutil
import sqlite3
import struct
import subprocess
import sys
import unittest
import zlib

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts/v03"))
import quality as q
from gate import canonical, digest, file_digest, fingerprint, require
from reference import table, word
from runner import Results
import test_cli as old


def packet_reference(path):
    """Read packet boundaries from inner lengths, not the application's framing."""
    data = path.read_bytes()
    end = word(data, 0)
    header = zlib.decompress(data[8:end], -15)
    save, build = struct.unpack_from("<II", header, 12)
    version, period = struct.unpack_from("<II", data, end)
    require(version == 5 and period == 500, "unexpected log format")
    offset, syncs, ms = end + 32, 0, 0
    rows = []
    while offset < len(data):
        op = word(data, offset)
        if op == 1:
            size, code, slot, payload = struct.unpack_from("<IBBH", data, offset+4)
            length = payload + 16
            require(length == size + 12 and word(data, offset+length-4) == ms, "action boundary")
            rows.append((ms, offset, length, code, slot))
            offset += length
        elif op == 2:
            syncs += 1
            ms += word(data, offset+4)
            offset += 8
            if syncs % period == 0:
                require(word(data, offset+356) == ms, "checkpoint")
                offset += 360
        elif op in (3, 4):
            offset += 16 if op == 3 else 12 + word(data, offset+8)
        elif op == 6:
            require(struct.unpack_from("<III", data, offset+4) == (ms, 4, 1), "world time")
            return build, save, ms, syncs, rows
        else:
            raise ValueError("unexpected opcode")
    raise ValueError("missing postgame")


class Evidence(unittest.TestCase):
    def test_scope03(self):
        source = [q.gate.rows(q.DOC / "trace.csv"), *q.gate.scope_inputs()[1:]]
        self.assertEqual(len(q.matrix()), 26)
        for i, key, value in ((0, "需求", "tech.V3"), (1, "需求", "tech.D2"),
                              (2, "产品ID", "product.F08"), (3, "ID", "tech.I5")):
            changed = deepcopy(source)
            changed[i].remove(next(r for r in changed[i] if r[key] == value))
            with self.assertRaises(ValueError):
                q.scope(*changed)
        for key in ("通过判据", "依赖", "判定范围", "必拒反例"):
            changed = deepcopy(source)
            changed[0][0][key] = "真实引擎" if key == "判定范围" else ""
            with self.assertRaises(ValueError):
                q.scope(*changed)

    def test_evidence03(self):
        cases = q.inventory()["terminal"]
        log = [{"Test": name, "Action": action} for name in cases for action in ("run", "pass")]
        for bad in ([], log[2:], log[:-1], log + log[:2], [*log, dict(log[-1], Action="skip")]):
            with self.assertRaises(ValueError):
                q.gate.demand_complete({"terminal": q.gate.tally(bad, cases)})
        before = json.loads((Path(sys.argv[1]) / "freeze.json").read_bytes())
        for key in ("base", "source", "modes", "samples", "permission", "matrix", "candidate",
                    "cases", "oracle", "sandbox", "performance_seed"):
            with self.assertRaises(ValueError):
                q.gate.match_identity(before, dict(before, **{key: None}))


class Entry(old.Intake):
    # Use the V0.2 real account and terminal drivers. Legacy cases run separately.
    def log(self, start, cmd, code, data):
        entry = dict(test=self._testMethodName, started=start, ended=old.instant(),
                     command=cmd, exit=code, result=data)
        with (self.dir / "terminal.jsonl").open("ab") as stream:
            stream.write(canonical(entry)+b"\n")

    def test_history(self):
        matches = []
        for path, expected in ((self.raw, (188329, 0x44e666, 2812250, 8056, 575)),
                               (self.other, (158041, 0x429999, 2220129, 3333, 297)),
                               (self.other.with_name("de-61.5.aoe2record"),
                                (107882, 0x3d8000, 1674855, 6508, 309))):
            build, save, clock, syncs, packets = packet_reference(path)
            mid = self.imported(path)
            matches.append(mid)
            result = self.call("history", "-build", build, "-save", hex(save), mid, mid)
            hist = result["history"]
            self.assertEqual(hist["status"], "equal")
            self.assertEqual(result["support"], self.call("support", mid)["support"])
            self.assertEqual(result["replay"]["status"], "unsupported")
            self.assertEqual(self.call("replay", mid)["replay"]["status"], "unsupported")
            ref = hist["reference"]
            self.assertEqual((build, save, clock, len(packets), ref["unknown"]), expected)
            self.assertEqual((ref["packets"], ref["syncs"], ref["checks"], ref["clock_ms"],
                              ref["postgame"]), (len(packets), syncs, syncs//500, clock, True))
            slots = Counter()
            report = self.inspect(mid)["recording"]
            for packet, row in zip(packets, report["timeline"], strict=True):
                self.assertEqual(packet[:4], tuple(row[k] for k in ("time_ms", "offset", "length", "code")))
                if row["kind"] == "unknown":
                    slots[str(packet[4])] += 1
                else:
                    self.assertEqual(row["slot"], packet[4])
            self.assertEqual(dict(slots), ref["unknown_slots"])
            self.assertEqual(sum(slots.values()), expected[-1])
            self.assertEqual(ref["unattributed"], 0)
            for k, v in (("build", build+1), ("save", hex(save-1)), ("save", hex(save+1)),
                         ("source", "fake"), ("platform", "other"), ("view", "player"),
                         ("mode", "other"), ("mod", "other"), ("rules", "other"),
                         ("format", "other"), ("protocol", "other")):
                self.call("history", "-"+k, v, mid, ok=False)
        self.call("history", *matches[:2], ok=False)
        header = self.call("import", Path(os.environ["AOE2_HOLDOUT"]) / "MP11.aoe2record")["job"]
        self.assertFalse(header["playable"])
        other = header["material_id"]
        ref = self.call("history", other)["history"]["reference"]
        self.assertEqual((ref["method"], ref["packets"]), ("de-header/1", 0))
        self.call("history", "-build", 158041, other, ok=False)
        # Emulate a divergent prior transcription in the disposable test library.
        # The authorized original is immutable. No product mutation endpoint is used.
        with sqlite3.connect(self.home / "intake.sqlite") as db:
            checksum, = db.execute("SELECT checksum FROM intake_materials WHERE id=?",
                                   (matches[0],)).fetchone()
            report = next(p for p in self.home.rglob("report.json") if file_digest(p) == checksum)
            body = json.loads(report.read_bytes())
            timeline = body["report"]["recording"]["timeline"]
            for i in (150, 201):
                timeline[i]["time_ms"] += 7
            report.chmod(0o600)
            report.write_bytes(canonical(body))
            report.chmod(0o400)
            self.call("history", matches[0], ok=False)
            db.execute("UPDATE intake_materials SET checksum=? WHERE id=?",
                       (file_digest(report), matches[0]))
        changed = self.call("history", matches[0])["history"]
        first = changed["first"]
        self.assertEqual((changed["status"], first["field"], first["index"], first["byte_start"],
                          first["actual"]-first["expected"]),
                         ("different", "time_ms", 150, timeline[150]["offset"], 7))
        self.assertTrue(changed["invalidated"])
        self.assertIn("首差", self.keyboard("history", matches[0]))

    def test_sync(self):
        refs = []
        for src, expected in zip(self.exports, ((208,221,203,170,107270,1908970,5,18),
                                                 (178,199,176,163,1768,1798875,2,23)), strict=True):
            ref = self.imported(src)
            refs.append(ref)
            value = self.call("sync", ref, ref)["sync"]
            self.assertEqual(tuple(value[k] for k in ("event_count", "birth_count", "matched",
                "distinct_ms", "first_ms", "last_ms", "initial_count", "unpaired_birth_count")), expected)
            self.assertEqual((value["status"], value["independent_capture"], value["independent_engine"],
                              value["max_error_ms"], value["unit"]), ("matched", False, False, 0, "game_ms"))
            for key, name in (("event_sha256", "events"), ("birth_sha256", "entities")):
                self.assertEqual(value[key], file_digest(src / (name+".parquet")))
            rows = duckdb.sql(f'''WITH a AS (SELECT subjectEntity id,subjectPlayerId p,worldTime t,
                  file_row_number+1 r FROM {table(src, "events")}
                  WHERE tag='underConstruction' AND "sage:modelType"='lifeCycle'),
                b AS (SELECT id,ownerId p,"sage:creationTime" t,file_row_number+1 r
                  FROM {table(src, "entities")} WHERE "sage:ductType" IN ('Created','Transient')
                  AND NOT doppleFlag AND "sage:modelType"='BuildingEntity')
                SELECT id,a.p,1,a.r,b.r,a.t,b.t,b.t-a.t FROM a JOIN b USING(id,p) ORDER BY a.r''').fetchall()
            self.assertEqual(rows, [tuple(a[k] for k in ("entity", "owner", "generation", "event_row",
                "birth_row", "event_ms", "birth_ms", "residual_ms")) for a in value["anchors"]])
        self.call("sync", *refs, ok=False)
        self.call("history", *refs, ok=False)

    def play(self, prefix, script, token=None):
        start = old.instant()
        with self.spawn(*prefix, json.dumps(script), token=token) as proc:
            raw, err = proc.communicate(timeout=180)
        self.assertEqual((proc.returncode, err), (0, b""), raw[-350:])
        lines = list(map(json.loads, raw.splitlines()))
        self.assertEqual(len(lines), len(script))
        self.assertTrue(all(line["ok"] for line in lines))
        self.log(start, prefix[0], 0, dict(script=script, sha256=digest(raw)))
        return [line["play"] for line in lines]

    def test_events(self):
        mid = self.imported(self.exports[1])
        self.assertEqual(self.call("history", mid)["history"]["status"], "unverified")
        manifest = self.call("pack", mid)["pack"]
        self.assertEqual(self.call("verify", mid)["verify"], manifest)
        self.assertEqual(self.call("history", mid)["history"]["status"], "equal")
        package = self.work / "match.pack"
        self.call("export", mid, package)
        self.call("export", mid, package, ok=False)
        self.call("export", mid, self.home / "denied.pack", ok=False)
        self.call("offline", next(self.home.rglob("archive.pack")), ok=False)
        alias = self.work / "alias.pack"
        alias.symlink_to(package)
        self.call("offline", alias, ok=False)
        self.assertEqual(self.call("offline", package)["offline"]["manifest"], manifest)
        self.assertEqual(self.call("seek", mid, 1008202)["seek"]["at_ms"], 1008085)
        self.assertEqual(self.call("seek", mid, 0)["seek"]["window"], -1)
        lo, hi = 1008202, 1009021
        expected = [(lo,"commands",4195), (lo,"commands",4196), (lo,"entities",3187281),
                    (lo,"events",2604), (1008397,"commands",4197), (1009008,"commands",4198),
                    (1009008,"events",2605), (hi,"entities",3187281)]
        events = self.call("events", mid, lo, hi+1)["events"]
        self.assertEqual([(v["at_ms"], v["source"], v["row"]) for v in events], expected)
        self.assertEqual(events[-1]["at_ms"] - events[2]["at_ms"], 819)
        self.assertIn("4198", self.keyboard("events", mid, lo, hi+1))
        for prefix in (("events", mid), ("offline", package, "events")):
            for start, end in ((lo, lo), (lo-1, lo), (lo,lo+1), (1009008,hi), (hi,hi+1),
                               (lo,hi), (lo,hi+1)):
                result = self.call(*prefix, start, end)
                self.assertEqual(result.get("offline", result)["events"],
                                 [v for v in events if start <= v["at_ms"] < end])
            for start, end in ((hi, lo),(-1,1),(1,2**63)):
                self.call(*prefix, start, end, ok=False)
        script = [dict(op="seek", ms=lo-1), dict(op="next"), dict(op="next"), dict(op="prev"),
                  dict(op="play"), dict(op="tick", ms=819), dict(op="seek",ms=lo-1),
                  dict(op="speed",rate="0.25"), *[dict(op="tick",ms=1)]*4,
                  dict(op="pause"), dict(op="tick",ms=2000)]
        for prefix in (("play", mid), ("offline", package, "play")):
            steps = self.play(prefix, script)
            self.assertEqual([s["ordinal"] for s in steps[1:4]], [1,2,1])
            self.assertEqual([s["events"] for s in steps[1:4]], [[events[0]],[events[1]],[events[0]]])
            self.assertEqual(steps[5]["events"], events[1:])
            self.assertEqual([s["ms"] for s in steps[8:]], [lo-1]*3+[lo]*3)
            self.assertEqual(steps[11]["events"], events[:4])
            self.assertTrue(all(s["frame"]["at_ms"] == 1008085 for s in steps))
            self.assertFalse(steps[-1]["playing"])
            self.call(*prefix, '[{"op":"speed","rate":3}]', ok=False)
            self.call(*prefix, json.dumps([dict(op="pause")]*257), ok=False)
        self.assertIn("播放步骤", self.keyboard("play", mid, json.dumps(script[:1])))
        self.call("delete", mid)
        self.assertEqual(self.call("offline", package, hi)["offline"]["frame"]["at_ms"], 1008085)

    def test_views(self):
        viewer, token = self.account()
        outsider, other = self.account()
        fields = set("seen_window id generation owner_id master_id model x y last_seen_ms remembered".split())
        for i, (seat, obj, shown, hidden, seen, conflict) in enumerate((
                (1,1863,79564,80570,196542,1909997), (2,4944,258336,259337,260338,1011088))):
            mid = self.imported(self.exports[i])
            self.call("pack", mid)
            def grant(name, ok=True):
                return self.call("share-view", "-player", seat, "-until", conflict, mid, name, ok=ok)

            full = self.call("share", mid, viewer)["link"]
            grant(viewer, False)
            self.call("revoke", mid, viewer)
            link = grant(viewer)["link"]
            self.call("share", mid, viewer, ok=False)
            self.call("open", full, token=token, ok=False)
            self.call("view", link, shown, token=other, ok=False)
            self.call("view", link, conflict+1, token=token, ok=False)
            for command, tail in (("open",()),("row",("commands",1)),("support",()),("align",()),
                    ("history",()),("replay",()),("pack",()),("verify",()),("sync",()),
                    ("events",(0,100)),("seek",(shown,)),("export",(self.work / "leak",)),("inspect",())):
                denial = self.call(command, link, *tail, token=token, ok=False)
                self.assertEqual(set(denial), {"ok", "error"})
            self.assertFalse((self.work / "leak").exists())
            frames = []
            for t in (shown, hidden, seen, conflict):
                result = self.call("view", link, t, token=token)
                self.assertEqual(set(result), {"ok", "view"})
                f = result["view"]
                self.assertEqual(set(f), {"window", "at_ms", "entities"})
                self.assertEqual(f["at_ms"], t)
                self.assertTrue(all(set(e) == fields and e["last_seen_ms"] <= t for e in f["entities"]))
                frames.append(f)
            visible = [next(e for e in f["entities"] if e["id"] == obj) for f in frames[:3]]
            self.assertEqual([e["last_seen_ms"] for e in visible], [shown, shown, seen])
            self.assertEqual(visible[1], dict(visible[0], remembered=True))
            self.assertFalse(visible[0]["remembered"] or visible[2]["remembered"])
            from visibility import check_views
            conflicts = {3805,4167,2996,2400,2463,5089} if i == 0 else {5136,5199}
            check_views(self.exports[i], seat, frames, conflicts, 1909529 if i == 0 else 1010087)
            steps = self.play(("play", link), [dict(op="seek",ms=t) for t in (seen,hidden)], token)
            self.assertEqual([s["frame"] for s in steps], [frames[2],frames[1]])
            self.assertTrue(all(s["events"] == [] and s["ordinal"] == 0 for s in steps))
            stream = self.spawn("play", link, "-", token=token)
            self.addCleanup(old.stop, stream)
            line = canonical(dict(op="seek", ms=hidden))+b"\n"
            stream.stdin.write(line)
            stream.stdin.flush()
            self.assertTrue(select.select([stream.stdout], [], [], 60)[0])
            self.assertEqual(json.loads(stream.stdout.readline())["play"]["frame"], frames[1])
            self.call("revoke-view", mid, viewer)
            data, _ = stream.communicate(line, timeout=60)
            self.assertEqual(stream.returncode, 1)
            self.assertNotIn(b'"entities"', data)
            self.call("view", link, shown, token=token, ok=False)
            current = grant(viewer)["link"]
            self.assertNotEqual(current, link)
            self.call("view", link, shown, token=token, ok=False)
            self.assertEqual(self.call("view", current, shown, token=token)["view"], frames[0])
            self.call("delete", mid)
            self.call("view", current, shown, token=token, ok=False)
            self.assertFalse(list(self.home.rglob("archive.pack")))
            self.assertNotEqual(self.imported(self.exports[i]), mid)
            self.call("view", current, shown, token=token, ok=False)

    def test_migration(self):
        from hashlib import sha256
        src, expected = Path(os.environ["ACADEMY_OBS"]), os.environ["ACADEMY_OBS_SHA256"]
        self.assertEqual(file_digest(src), expected)
        raw = src.read_bytes()
        self.assertEqual((len(raw),raw[:8],struct.unpack_from("<HHI",raw,40)),
                         (1416460,b"SAGEOBS1",(120,120,1893)))
        index, pos, windows, observations = len(raw)-32-60*48, 48+120*120*2, 0, 0
        self.assertEqual(sha256(raw[:pos]+raw[index:-32]).digest(),raw[-32:])
        h = sha256(raw[48:pos])
        for block in range(60):
            first,last,length,size,checksum = struct.unpack_from("<IIII32s",raw,index+block*48)
            compressed = raw[pos:pos+length]
            self.assertEqual(sha256(compressed).digest(),checksum)
            pos += length
            data = zlib.decompress(compressed)
            self.assertEqual(len(data), size)
            row, prev = 0, []
            while row < size:
                t, n = struct.unpack_from("<II", data, row)
                if row == 0:
                    self.assertEqual(t, first)
                h.update(data[row:row+8])
                row += 8
                current = []
                while len(current) < n:
                    number = word(data,row)
                    if number >> 31:
                        start = word(data,row+4)
                        copies = number & 0x7fffffff
                        self.assertTrue(copies and start+copies <= len(prev))
                        current.extend(prev[start:start+copies])
                        row += 8
                    else:
                        current.append(data[row:row+23])
                        row += 23
                self.assertEqual(len(current),n)
                h.update(b"".join(current))
                prev = current
                windows += 1
                observations += n
            self.assertEqual((row,t), (size,last))
        self.assertEqual((pos,windows,observations),(index,1893,3388046))
        dest = self.work / "migrated.pack"
        self.call("migrate", "-sha256", "0"*64, src, dest, ok=False)
        self.assertFalse(dest.exists())
        manifest = self.call("migrate", "-sha256", expected, src, dest)["migrate"]
        self.assertEqual(manifest["origin"],"SAGEOBS1")
        self.assertEqual(manifest["source_sha256"], raw[8:40].hex())
        output = self.call("offline",dest)
        self.assertEqual(output["offline"]["manifest"], manifest)
        self.assertTrue({"generation","events","players","action","fow"} <= set(output["missing_tracks"]))
        self.call("offline",dest,"events",0,10,ok=False)
        self.call("migrate", "-sha256", expected, src, dest, ok=False)
        self.assertEqual(file_digest(src),expected)
        check = subprocess.check_output(["go","run","./tests/v03/legacy",str(dest)], text=True)
        self.assertEqual(check.strip(), h.hexdigest())

    def test_upgrade(self):
        current = self.binary
        self.binary = Path(os.environ["ACADEMY_V02_INTAKE"])
        freeze = json.loads((self.dir / "freeze.json").read_bytes())
        previous_hash = freeze["samples"]["ACADEMY_V02_INTAKE"][1]
        self.assertEqual(file_digest(self.binary), previous_hash)
        if freeze.get("purpose") != "independent retest":
            self.assertEqual(previous_hash, q.LEGACY)
        self.home = self.work / "previous"
        self.user, self.token = self.account()
        viewer, token = self.account()
        second, other = self.account()
        mid = self.imported(self.exports[0])
        full = self.call("share", mid, viewer)["link"]
        unaffected = self.imported(self.raw)
        saved = self.call("share", unaffected, second)["link"]
        task = self.call("import", "-queue", self.other)["job"]
        previous = self.home
        self.home = shutil.copytree(previous, self.work / "staging")
        self.binary = current
        self.assertEqual(self.call("whoami")["name"], self.user)
        self.assertEqual(self.call("status", task["id"])["job"]["state"], task["state"])
        self.assertEqual(self.call("open", full, token=token)["material"]["id"], mid)
        # Aborted first switch has made no changes to the old library.
        self.binary = Path(os.environ["ACADEMY_V02_INTAKE"])
        self.home = previous
        self.assertEqual(self.call("open",full,token=token)["material"]["id"],mid)
        self.home = shutil.copytree(previous, self.work / "retry")
        self.binary = current
        self.call("pack", mid)
        self.call("revoke",mid,viewer)
        link = self.call("share-view","-player",1,"-until",80570,mid,viewer)["link"]
        self.call("view",link,79564,token=token)
        # Downgrade against the latest ACL. The pre-revocation copy stays offline.
        self.binary = Path(os.environ["ACADEMY_V02_INTAKE"])
        self.call("open",full,token=token,ok=False)
        self.call("open",link,token=token,ok=False)
        self.call("share",mid,viewer,ok=False)
        self.assertEqual(self.call("open",saved,token=other)["material"]["id"],unaffected)
        self.call("logout",token=token)
        self.binary = current
        self.call("view",link,79564,token=token,ok=False)
        self.call("delete",mid)
        self.binary = Path(os.environ["ACADEMY_V02_INTAKE"])
        self.call("inspect",mid,ok=False)
        self.assertNotEqual(self.imported(self.exports[0]),mid)
        self.assertEqual(self.call("open",saved,token=other)["material"]["id"],unaffected)
        self.binary = current
        self.call("inspect",mid,ok=False)
        self.call("cancel", task["id"])

    def measured(self):
        samples = json.loads((self.dir / "perf.json").read_bytes())["Samples"]
        self.assertEqual({sample["Name"] for sample in samples}, q.GAMES)
        for sample in samples:
            path = self.dir / "packs" / (sample["Name"]+".pack")
            self.assertEqual(file_digest(path), sample["PackSHA256"])
            yield path, sample

    def test_damaged(self):
        for path, sample in self.measured():
            start = old.instant()
            count = int(subprocess.check_output(["go", "run", "./tests/v03/boundary", str(path)],
                                                text=True, timeout=900))
            self.assertGreater(count, 1000)
            self.log(start, "boundary", 0, {"sample":sample["Name"], "targets":count})
            package = self.work / path.name
            shutil.copyfile(path, package)
            with package.open("rb") as f:
                f.seek(-40, 2)
                size = struct.unpack("<Q", f.read(8))[0]
                f.seek(-40-size, 2)
                blocks = json.loads(f.read(size))["blocks"]
            i = len(blocks)//2
            b = blocks[i]
            def flip(offset):
                with package.open("r+b") as stream:
                    stream.seek(offset)
                    value = stream.read(1)[0]
                    stream.seek(offset)
                    stream.write(bytes([value ^ 1]))

            for offset in (0, sample["Size"]-41, sample["Size"]-1):
                flip(offset)
                self.call("offline", package, sample["FirstMS"], ok=False)
                flip(offset)
            flip(b["offset"])
            failed = self.call("offline", package, b["first_ms"], ok=False)
            self.assertTrue(failed["block"].pop("reason"))
            self.assertEqual(failed["block"], dict(id=i, first_ms=blocks[i-1]["last_ms"]+1,
                                                    last_ms=b["last_ms"]))
            point = blocks[i+1]["first_ms"]
            recovered = self.call("offline", package, point)["offline"]["frame"]
            self.assertEqual(recovered["at_ms"], point)
            self.assertEqual(recovered["window"], blocks[i+1]["window"])
            # Replace the entire damaged replica from the verified independent package.
            shutil.copyfile(path, package)
            self.assertEqual(self.call("offline", package)["offline"]["manifest"]["root_sha256"],
                             sample["RootSHA256"])

    def test_isolated(self):
        # No ambient env, credentials, library or runtime is inherited. Even
        # known absolute paths must fail, including the candidate's source copy.
        work = (self.work / "standalone").resolve()
        work.mkdir(mode=0o700)
        cli = Path(shutil.copy2(self.binary, work / "intake"))
        probe = Path(shutil.copy2(self.dir / "probe", work / "probe"))
        pkg = work / "offline.pack"
        forbidden = [self.raw, self.exports[0] / "world.parquet", self.exports[1] / "fow.parquet",
                     self.home / "intake.sqlite", self.binary, Path(os.environ["ACADEMY_OBS"]),
                     Path("/Applications"), Path(os.environ["ACADEMY_OBSERVATION_STORE"])/"academy.sqlite"]
        self.assertTrue(all(p.exists() for p in forbidden))
        def run(binary, *args):
            cmd = ["/usr/bin/sandbox-exec", "-D", "PROGRAM="+str(binary),
                   "-D", "PACKAGE="+str(pkg), "-D", "WORK="+str(work),
                   "-f", str(HERE / "offline.sb"), str(binary), *map(str,args)]
            child = subprocess.run(cmd, cwd=work, env={"HOME":str(work),"TERM":"dumb"},
                                   stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
            self.assertEqual((child.returncode,child.stderr),(0,b""),child.stdout[-250:])
            return child.stdout

        for path, sample in self.measured():
            start = old.instant()
            shutil.copyfile(path, pkg)
            self.assertEqual(file_digest(pkg),sample["PackSHA256"])
            block = run(probe, *forbidden, path).decode().splitlines()
            self.assertEqual(block, ["file denied"]*(len(forbidden)+1)+["network denied"])
            self.log(start, "sandbox-exec probe",0,dict(denied=block, sample=sample["Name"]))
            for reference in sample["Reference"]:
                start = old.instant()
                ms = reference["TargetMS"]
                raw = run(cli, "-json", "offline", pkg, ms)
                self.assertTrue(raw.startswith(b'{"ok":true,'))
                # Compare Go's original JSON bytes to preserve source float32
                # rendering and field order. Normalize an empty event slice.
                prefix, sep, body = raw.strip().partition(b',"frame":')
                self.assertTrue(sep and body.endswith(b"}}}"))
                meta = json.loads(prefix + b"}}")
                self.assertEqual(meta["offline"]["manifest"]["root_sha256"], sample["RootSHA256"])
                self.assertEqual(meta["requested_ms"], ms)
                self.assertEqual(meta["offline"]["protocol"],"SAGEOBS2")
                frame = body[:-2].replace(b',"events":[],"fog":', b',"events":null,"fog":')
                self.assertEqual(digest(frame), reference["SHA256"])
                self.log(start,"sandbox-exec offline",0,dict(sample=sample["Name"],ms=ms,
                                                            sha256=digest(frame)))
            if sample["Name"] == "00123":
                result = json.loads(run(cli, "-json", "offline", pkg, "events",1008202,1009022))
                self.assertEqual(len(result["offline"]["events"]),8)
                result = json.loads(run(cli,"-json","offline",pkg,"play",'[{"op":"seek","ms":1008202}]'))
                self.assertEqual(result["play"]["ordinal"], 4)
                self.log(start,"sandbox-exec offline events/play",0,dict(events=8,ordinal=4))


if __name__ == "__main__":
    cases = [Entry(k) for k in vars(Entry) if k.startswith("test_")]
    suite = unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(Evidence), *cases])
    result = unittest.TextTestRunner(resultclass=Results, verbosity=2).run(suite)
    sys.exit(not result.wasSuccessful() or bool(result.skipped))
