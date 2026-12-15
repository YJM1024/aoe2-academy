"""Real process, account, keyboard and source tests for the local intake CLI."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import errno
import json
import os
from pathlib import Path
import pty
import re
import secrets
import select
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import termios
import time
import unittest

import duckdb

from gate import canonical, digest, file_digest
from reference import EXPORTS, quoted, table


def instant():
    return datetime.now(timezone.utc).isoformat()


def stop(worker):
    if worker.poll() is None:
        worker.kill()
    worker.communicate()


class Intake(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = Path(sys.argv[1]).resolve()
        cls.oracle = json.loads((cls.dir / "reference.json").read_bytes())
        cls.binary = cls.dir / "intake"
        cls.raw = Path(os.environ["AOE2_NEW_RECORDING"])
        cls.archive = Path(os.environ["ACADEMY_E2E_ZIP"])
        cls.exports = [Path(os.environ[key]) for key in EXPORTS]
        cls.other = Path(os.environ["AOE2_RECORDINGS"]) / "de-66.6.aoe2record"

    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.home = self.work / "library"
        self.user, self.token = self.account()

    def account(self):
        name = "user-" + secrets.token_hex(6)
        password = secrets.token_urlsafe(24)
        self.call("register", name, password=password, token="")
        login = self.call("login", name, password=password, token="")
        self.assertEqual(login["name"], name)
        self.assertTrue(login["token"])
        return name, login["token"]

    def env(self, token=None):
        # The product has no access to the test harness's sample variables.
        return {"PATH": os.environ["PATH"], "HOME": str(self.work), "TERM": "dumb",
                "NO_COLOR": "1", "INTAKE_TOKEN": self.token if token is None else token}

    def log(self, start, cmd, code, data):
        entry = {"test": self._testMethodName, "started": start, "ended": instant(),
                 "command": cmd, "exit": code, "result": data}
        with (self.dir / "transcript.jsonl").open("ab") as f:
            f.write(canonical(entry) + b"\n")

    def spawn(self, *args, token=None):
        cmd = [str(self.binary), "-home", str(self.home), "-json", *map(str, args)]
        return subprocess.Popen(cmd, env=self.env(token), stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def call(self, *args, token=None, password=None, ok=True):
        start = instant()
        stdin = (password + "\n").encode() if password else b""
        with self.spawn(*args, token=token) as worker:
            try:
                out, err = worker.communicate(stdin, timeout=180)
            except subprocess.TimeoutExpired:
                worker.kill()
                raise
        if err or (password and password.encode() in out):
            self.fail(f"unexpected diagnostics or credential disclosure in {args[0]}")
        value = json.loads(out)
        redacted = {k: v for k, v in value.items() if k not in {"token", "link", "name"}}
        self.log(start, args[0], worker.returncode, redacted)
        self.assertEqual(worker.returncode, 0 if ok else 1, (args[0], value.get("error")))
        self.assertIs(value["ok"], ok)
        if not ok:
            self.assertTrue(value["error"]["code"] and value["error"]["message"])
            self.assertFalse(value.keys() & {"material", "materials", "record", "support",
                                              "link", "token", "alignment", "replay"})
        return value

    def imported(self, path, **kwargs):
        job = self.call("import", path, **kwargs)["job"]
        self.assertEqual(job["state"], "succeeded")
        self.assertTrue(job["playable"] and job["pending_analysis"])
        return job["material_id"]

    def inspect(self, mid, **kwargs):
        return self.call("inspect", mid, **kwargs)["material"]

    def check_packet(self, actual, expected):
        # The JSON writer renders the shortest decimal for each float32.
        # Compare IEEE-754 bits after conversion, without a loose tolerance.
        if "position" in expected:
            actual = dict(actual)
            actual["position"] = list(struct.unpack("<ff", struct.pack("<ff", *actual["position"])))
        self.assertEqual(actual, expected)

    def test_material(self):
        original = self.work / "match.aoe2record"
        shutil.copyfile(self.raw, original)
        mid = self.imported(original)
        for path in (self.raw, self.archive):
            self.assertEqual(self.imported(path), mid)
        material = self.inspect(mid)
        sha = file_digest(self.raw)
        self.assertEqual(material["files"], {"match.aoe2record": sha})
        self.assertEqual(material["recording_sha256"], sha)
        self.assertEqual(material["manifest_sha256"], digest(f"match.aoe2record:{sha}\n".encode()))
        self.assertEqual(set(material["transports"]), {sha, file_digest(self.archive)})
        self.assertTrue(material["parser"])
        report = material["recording"]
        for field, value in self.oracle["summary"].items():
            self.assertEqual(report[field], value, field)
        self.assertEqual(report["gaps"][1:], self.oracle["gaps"])
        self.assertEqual(len(report["timeline"]), len(self.oracle["packets"]))
        for actual, expected in zip(report["timeline"], self.oracle["packets"], strict=True):
            self.check_packet(actual, expected)
        for i in self.oracle["sample"]:
            result = self.call("row", mid, "commands", i+1)
            self.check_packet(result["record"], self.oracle["packets"][i])
        self.call("row", mid, "commands", len(report["timeline"])+1, ok=False)
        shutil.copyfile(self.other, original)
        other = self.imported(original)
        self.assertNotEqual(mid, other)
        self.assertEqual(self.inspect(other)["recording_sha256"], file_digest(self.other))
        self.assertEqual({item["id"] for item in self.call("list")["materials"]}, {mid, other})

    def tracks(self, report, provider):
        self.assertTrue(report["readable"] and report["reasons"])
        self.assertFalse(report["replayable"] or report["resumable"])
        self.assertEqual(report["clock"], "game_ms")
        self.assertEqual(report["key"]["view"], "spectator")
        tracks = {track["name"]: track for track in report["tracks"]}
        self.assertEqual(len(tracks), len(report["tracks"]))
        for track in tracks.values():
            self.assertEqual(track["provider"], provider)
            self.assertTrue(track["source"] and track["precision"])
            self.assertFalse(track["replayable"] or track["resumable"])
            self.assertEqual(track["readable"], track["samples"] > 0)
            if not track["readable"]:
                self.assertTrue(track["reasons"] and track["gaps"])
                self.assertEqual([track["first_ms"], track["last_ms"]], [-1, -1])
        return tracks

    def test_tracks(self):
        mid = self.imported(self.raw)
        report = self.call("support", "-build", "188329", "-save", "0x44e666", mid)["support"]
        self.assertEqual(report, self.inspect(mid)["support"])
        self.assertEqual(report["save_code_hex"], "0x44e666")
        tracks = self.tracks(report, "recording/1")
        packets = self.oracle["packets"]
        self.assertEqual(tracks["commands"]["samples"], len(packets)-len(self.oracle["gaps"]))
        self.assertEqual(tracks["command_packets"]["samples"], len(packets))
        self.assertEqual(tracks["command_target"]["samples"], sum("position" in p for p in packets))
        times = sorted({p["time_ms"] for p in packets})
        self.assertEqual(tracks["command_packets"]["min_interval_ms"],
                         min(b-a for a, b in zip(times, times[1:])))
        self.assertEqual([(g["byte_start"], g["byte_end"]) for g in tracks["commands"]["gaps"]],
                         [(g["start"], g["end"]) for g in self.oracle["gaps"]])
        for key in ("position", "action", "visibility", "players", "facing"):
            self.assertFalse(tracks[key]["readable"])
        for flag, value in (("-save", "0x44e665"), ("-save", "0x44e667"), ("-build", "188328"),
                            ("-view", "player"), ("-rules", "other"), ("-mod", "other"),
                            ("-mode", "other"), ("-source", "fake")):
            self.call("support", flag, value, mid, ok=False)
        decision = self.call("replay", mid)["replay"]
        self.assertEqual((decision["status"], decision["reason"]), ("unsupported", "no_approved_provider"))
        self.check_packet(self.call("row", mid, "commands", 1)["record"], packets[0])
        # Unknown-length operation within a complete original must cut off the
        # suffix. A corrupt packet length instead makes the input invalid.
        raw = bytearray(self.raw.read_bytes())
        stop_at = len(packets) // 2
        offset = packets[stop_at]["offset"]
        struct.pack_into("<I", raw, offset, 9876)
        path = self.work / "suffix.aoe2record"
        path.write_bytes(raw)
        prefix = self.inspect(self.imported(path))
        self.assertFalse(prefix["support"]["postgame_clock_verified"])
        self.assertEqual(len(prefix["recording"]["timeline"]), stop_at)
        self.assertEqual(prefix["recording"]["gaps"][-1],
                         dict(start=offset, end=len(raw), reason="unsupported_operation_9876"))
        struct.pack_into("<I", raw, offset, 1)
        raw[offset+4] ^= 1
        path.write_bytes(raw)
        self.call("import", path, ok=False)


    def test_reference(self):
        ids = []
        for source, expected in zip(self.exports, self.oracle["exports"], strict=True):
            mid = self.imported(source)
            ids.append(mid)
            self.assertEqual(mid, self.imported(source))
            material = self.inspect(mid)
            self.assertEqual(material["kind"], "sage")
            for name, value in material["files"].items():
                self.assertEqual(value, file_digest(source / name))
            tracks = self.tracks(material["support"], "sage/1")
            unknown = expected["unknown_commands"]
            notes = [g["reason"] for g in tracks["commands"]["gaps"]
                     if "unknowncommand" in g["reason"]]
            self.assertEqual(len(notes), int(unknown > 0))
            if unknown:
                self.assertIn(f"{unknown}/{expected['counts']['commands']}", notes[0])
            for table_name, count in expected["counts"].items():
                key = {"map": "terrain", "fow": "fow_mask"}.get(table_name, table_name)
                self.assertEqual(tracks[key]["samples"], count, key)
            for key in ("facing", "visibility", "action_stop", "action_start", "interruption"):
                self.assertFalse(tracks[key]["readable"])
            world, times = tracks["world"], expected["times"]
            self.assertEqual((world["first_ms"], world["last_ms"], world["min_interval_ms"],
                              world["max_interval_ms"]),
                             (times[0], times[-1], expected["minimum"], expected["maximum"]))
            for name, fields in (("players", ("id", "food", "wood", "stone", "gold", "population")),
                                 ("entities", ("id", "ownerId", "worldX", "worldY"))):
                for n, window, *values in expected[name]:
                    row = self.call("row", mid, name, n)["record"]
                    self.assertEqual((row["source"], row["row"], row["window"], row["atMs"]),
                                     (name, n, window, times[window]))
                    for field, value in zip(fields, values, strict=True):
                        actual = row["values"][field]
                        if isinstance(value, float):
                            self.assertEqual(struct.pack("<f", actual), struct.pack("<f", value))
                        else:
                            self.assertEqual(actual, value)
                    if name == "entities":
                        self.assertNotIn("location1X", row["values"])
                        self.assertEqual(row["objects"][0]["id"], values[0])
                        self.assertGreater(row["objects"][0]["generation"], 0)
                    else:
                        self.assertEqual(row["order"], 2)
            n, subject, at, entity_row, birth, death = expected["event"]
            event = self.call("row", mid, "events", n)["record"]
            entity = self.call("row", mid, "entities", entity_row)["record"]
            self.assertEqual((event["atMs"], event["values"]["subjectEntity"]), (at, subject))
            self.assertEqual([entity["values"][key] for key in
                              ("id", "sage:creationTime", "sage:deletionTime", "doppleFlag")],
                             [subject, birth, death, False])
            for record, field in ((event, "subjectEntity"), (entity, "id")):
                self.assertIn(dict(id=subject, generation=1, field=field), record["objects"])
            alignment = self.call("align", mid)["alignment"]
            self.assertEqual(alignment["status"], "matched")
            self.assertFalse(alignment["independentEngine"])
            self.assertEqual(alignment["clock"]["unit"], "game_ms")
            self.assertEqual(alignment["clock"]["toleranceMs"], 0)
            self.assertNotIn("first", alignment)
            self.assertEqual({track["name"] for track in alignment["tracks"]},
                             {"players", "commands", "world", "events", "entities"})
            for track in alignment["tracks"]:
                self.assertEqual(track["rawRows"], expected["counts"][track["name"]])
                self.assertEqual(track["matched"], track["expected"])
                self.assertGreater(track["matched"], 0)
                self.assertEqual((track["missing"], track["wrong"], track["extra"],
                                  track["maxClockErrorMs"]), (0, 0, 0, 0))
            self.assertEqual(self.call("replay", mid, ok=False)["error"]["code"], "identity")
        for n, values in self.oracle["unit_lists"]:
            row = self.call("row", ids[0], "commands", n)["record"]
            self.assertEqual((row["source"], row["row"]), ("commands", n))
            self.assertEqual(row["values"]["unitIds.list.element"], values)
        self.assertNotEqual(*ids)
        self.assertEqual(self.call("align", *ids, ok=False)["error"]["code"], "identity")

    def test_invalid_export(self):
        source = self.exports[0]
        for name in ("players", "world"):
            path = self.work / name
            path.mkdir()
            for item in source.iterdir():
                if item.name != name + ".parquet":
                    shutil.copyfile(item, path / item.name)
            target = path / (name + ".parquet")
            if name == "players":
                projection, order = "* EXCLUDE(file_row_number,food)", "file_row_number"
            else:
                projection = "* EXCLUDE(file_row_number)"
                order = "CASE file_row_number WHEN 20 THEN 21 WHEN 21 THEN 20 ELSE file_row_number END"
            duckdb.sql(f"copy (select {projection} from {table(source, name)} order by {order}) "
                       f"to {quoted(target)} (format parquet)")
            result = self.call("import", path, ok=False)
            self.assertEqual(result["job"]["state"], "failed")
            issue = result["error"]["issue"]
            self.assertEqual(issue["table"], name)
            if name == "players":
                self.assertEqual((issue["column"], issue["window"], issue["endWindow"]),
                                 ("food", 0, len(self.oracle["exports"][0]["times"]) - 1))
            else:
                self.assertEqual((issue["column"], issue["row"], issue["window"]),
                                 ("sage:windowId", 21, 21))
        self.assertEqual(self.call("list")["materials"], [])
        # A single missing player must not disappear behind an intact world clock.
        path = self.work / "gap"
        path.mkdir()
        for item in source.iterdir():
            if item.name != "players.parquet":
                shutil.copyfile(item, path / item.name)
        target = path / "players.parquet"
        duckdb.sql(f'''COPY (SELECT * EXCLUDE(file_row_number) FROM {table(source, "players")}
                       WHERE NOT (id=1 AND "sage:windowId"=10) ORDER BY file_row_number)
                       TO {quoted(target)} (FORMAT parquet)''')
        report = self.call("support", self.imported(path))["support"]
        tracks = self.tracks(report, "sage/1")
        counts = self.oracle["exports"][0]["counts"]
        self.assertEqual(tracks["world"]["samples"], counts["world"])
        self.assertEqual(tracks["players"]["samples"], counts["players"] - 1)
        self.assertTrue(any(g["window"] == 10 and "玩家 1 " in g["reason"]
                            for g in tracks["players"]["gaps"]))

    def start_parsing(self, job):
        proc = self.spawn("run", job)
        self.addCleanup(stop, proc)
        until = time.monotonic() + 60
        while time.monotonic() < until and proc.poll() is None:
            status = self.call("status", job)["job"]
            if status["state"] == "running" and status["stage"] == "parsing":
                self.assertLessEqual(status["done"], status["total"])
                return proc
            time.sleep(.02)
        self.fail("never observed the running parser")

    def test_recovery(self):
        expired = self.call("import", "-timeout", "1ns", self.raw, ok=False)
        self.assertEqual(expired["error"]["code"], "timed_out")
        timed = self.call("status", expired["job"]["id"])["job"]
        self.assertEqual((timed["state"], timed["error"]), ("timed_out", "timed_out"))
        self.assertFalse(timed.get("material_id") or timed["playable"])
        path = self.work / "pending.aoe2record"
        shutil.copyfile(self.raw, path)
        number = self.call("import", "-queue", path)["job"]["id"]
        shutil.copyfile(self.other, path)
        self.assertEqual(self.call("run", number, ok=False)["error"]["code"], "input_changed")
        self.call("retry", number, ok=False)
        queued = self.call("import", "-queue", self.exports[0])["job"]
        self.assertEqual(queued["state"], "queued")
        job = queued["id"]
        worker = self.start_parsing(job)
        worker.kill()
        worker.wait(timeout=10)
        self.assertEqual(self.call("status", job)["job"]["state"], "interrupted")
        self.assertEqual(self.call("retry", "-queue", job)["job"]["attempt"], 2)
        late = self.start_parsing(job)
        self.assertEqual(self.call("cancel", job)["job"]["state"], "canceled")
        out, err = late.communicate(timeout=60)
        self.assertEqual(late.returncode, 1)
        self.assertFalse(json.loads(out)["ok"])
        self.assertFalse(err)
        self.assertEqual(self.call("status", job)["job"]["state"], "canceled")
        self.assertEqual(self.call("list")["materials"], [])
        ready = self.call("retry", job)["job"]
        self.assertEqual((ready["attempt"], ready["state"], ready["playable"],
                          ready["pending_analysis"]), (3, "succeeded", True, True))
        history = {(e["attempt"], e["state"]) for e in ready["events"]}
        self.assertTrue({(1, "interrupted"), (2, "canceled"), (3, "succeeded")} <= history)
        self.assertEqual(len(self.call("list")["materials"]), 1)

    def test_isolation(self):
        bad = self.work / "partial.aoe2record"
        large = self.work / "large.aoe2record"
        bad.write_bytes(self.raw.read_bytes()[:128])
        with large.open("wb") as file:
            file.truncate(64 * 1024 * 1024 + 1)
        work = [("import", self.raw), ("import", self.archive), ("import", bad), ("import", large)]
        with ThreadPoolExecutor(max_workers=len(work)) as pool:
            tasks = [pool.submit(self.call, *args, ok=i < 2) for i, args in enumerate(work)]
            results = [t.result() for t in tasks]
        a, b, corrupt, limit = [r["job"] for r in results]
        self.assertEqual(a["material_id"], b["material_id"])
        self.assertNotEqual(a["reused"], b["reused"])
        self.assertEqual(results[-1]["error"]["code"], "limit")
        for job in (corrupt, limit):
            self.assertEqual(job["state"], "failed")
            self.assertFalse(job.get("material_id") or job["playable"])
        self.assertEqual(len(self.call("list")["materials"]), 1)
        self.assertEqual(self.imported(self.raw), a["material_id"])

    def test_access(self):
        viewer, token = self.account()
        self.assertTrue(token and token != self.token)
        self.assertEqual(self.call("whoami", token=token)["name"], viewer)
        self.call("login", viewer, token="", password=secrets.token_urlsafe(24), ok=False)
        job = self.call("import", self.raw)["job"]
        mid = job["material_id"]
        self.assertEqual(self.call("list", token=token)["materials"], [])
        for args in (("inspect", mid), ("status", job["id"]), ("support", mid),
                     ("row", mid, "commands", 1), ("delete", mid)):
            self.assertEqual(self.call(*args, token=token, ok=False)["error"]["code"], "denied")
        link = self.call("share", mid, viewer)["link"]
        self.assertEqual(self.call("open", link, token=token)["material"]["id"], mid)
        self.call("delete", link, token=token, ok=False)
        self.call("inspect", mid, token=token, ok=False)
        # Backpressure on a genuine multi-chunk response. An already delivered
        # prefix cannot be recalled. A cached grant must not deliver the rest.
        reader = self.spawn("open", link, token=token)
        self.addCleanup(stop, reader)
        self.assertTrue(select.select([reader.stdout], [], [], 15)[0])
        prefix = reader.stdout.read(4096)
        self.assertEqual(len(prefix), 4096)
        self.assertIsNone(reader.poll())
        self.call("revoke", mid, viewer)
        remaining, _ = reader.communicate(timeout=15)
        self.assertEqual(reader.returncode, 1)
        with self.assertRaises(json.JSONDecodeError):
            json.loads((prefix + remaining).decode(errors="replace"))
        for args in (("open", link), ("row", link, "commands", 1), ("support", link),
                     ("replay", link), ("inspect", mid)):
            self.assertEqual(self.call(*args, token=token, ok=False)["error"]["code"], "denied")
        self.assertEqual(self.inspect(mid)["id"], mid)
        new_link = self.call("share", mid, viewer)["link"]
        self.assertTrue(new_link != link)
        self.call("open", link, token=token, ok=False)
        self.assertEqual(self.call("open", new_link, token=token)["material"]["id"], mid)
        other = self.imported(self.raw, token=token)
        self.assertNotEqual(mid, other)
        pending = self.call("import", "-queue", self.raw)["job"]["id"]
        self.call("delete", mid)
        self.call("run", pending, ok=False)
        self.call("status", job["id"], ok=False)
        self.call("inspect", mid, ok=False)
        self.call("open", new_link, token=token, ok=False)
        self.assertEqual(self.call("list")["materials"], [])
        self.assertEqual(self.inspect(other, token=token)["id"], other)
        self.assertEqual(len(list(self.home.rglob("report.json"))), 1)
        replacement = self.imported(self.raw)
        self.assertNotEqual(mid, replacement)
        self.call("open", new_link, token=token, ok=False)
        self.call("inspect", replacement, token=token, ok=False)
        self.call("logout", token=token)
        self.call("whoami", token=token, ok=False)
        self.assertEqual(self.call("whoami")["name"], self.user)


    def keyboard(self, *args, ok=True):
        """Send the actual text command through a TTY with no display server."""
        start = instant()
        master, slave = pty.openpty()
        cmd = shlex.join([str(self.binary), "-home", str(self.home), *map(str, args)])
        settings = termios.tcgetattr(slave)
        settings[3] &= ~termios.ECHO
        termios.tcsetattr(slave, termios.TCSANOW, settings)
        data = bytearray()
        shell = subprocess.Popen(["/bin/sh", "-s"], stdin=slave, stdout=slave, stderr=slave,
                                 env=dict(self.env(), PS1="", PS2=""))
        os.close(slave)
        try:
            os.write(master, ("exec " + cmd + "\n").encode())
            while select.select([master], [], [], 30)[0]:
                try:
                    chunk = os.read(master, 65536)
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    break
                if not chunk:
                    break
                data.extend(chunk)
            shell.wait(timeout=3)
        finally:
            os.close(master)
            if shell.poll() is None:
                shell.kill()
                shell.wait()
        text = data.decode().replace("\r\n", "\n")
        self.assertTrue(self.token not in text)
        self.log(start, args[0], shell.returncode, text)
        self.assertEqual(shell.returncode, 0 if ok else 1)
        self.assertNotIn("\x1b", text)
        return text

    def test_text(self):
        help_text = self.keyboard("help")
        for command in ("import", "inspect", "status", "cancel", "retry", "support", "replay"):
            self.assertIn(command, help_text)
        queued = self.keyboard("import", "-queue", self.archive)
        job = re.search(r"任务 (\S+) 第 1 次尝试\s+排队", queued).group(1)
        self.assertIn("intake run " + job, queued)
        self.assertIn("已取消", self.keyboard("cancel", job))
        self.assertIn("retry " + job, self.keyboard("status", job))
        result = self.keyboard("retry", job)
        self.assertIn(job + " 第 2 次尝试", result)
        self.assertRegex(result, "可回看 是 轨道 commands 待分析 是")
        mid = re.search(r"材料 (\S+)", result).group(1)
        text = self.keyboard("inspect", mid)
        self.assertIn(file_digest(self.raw), text)
        self.assertIn(f"指令包 {len(self.oracle['packets'])} 个", text)
        self.assertRegex(text, r"构建 188329\s+存档码 0x44e666")
        self.assertIn("可读 是 可重演 否 可续演 否", text)
        self.assertRegex(text, r"缺轨[^\n]*\(position\)[^\n]*\n\s+当前录像解析器没有读取")
        self.assertIn("缺少获准引擎", self.keyboard("replay", mid))
        invalid = self.keyboard("support", "-save", "0x44e667", mid, ok=False)
        self.assertIn("失败 [mismatch]", invalid)
        self.assertIn("核对版本", invalid)
        bad = self.work / "broken.aoe2record"
        bad.write_bytes(self.raw.read_bytes()[:64])
        failure = self.keyboard("import", bad, ok=False)
        self.assertIn("失败", failure)
        self.assertIn("未发布", failure)
        self.assertRegex(failure, "intake retry [0-9a-f]+")

