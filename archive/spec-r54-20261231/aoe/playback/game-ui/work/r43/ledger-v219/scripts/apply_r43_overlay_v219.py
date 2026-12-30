#!/usr/bin/env python3
"""v2.19 strict re-count for the R42 merged default (public app.js 494cd0d5, promoted 09:48-09:52).
Reads immutable replica-metrics-v2.18.json, writes replica-metrics-v2.19.json.
Fixed weights (35/25/10/15/15), formulas, 33 leaves / 22 gates; no threshold changed.
Only evidence measured on the current default bytes (app.js 494cd0d5) counts.
"""
from __future__ import annotations
from copy import deepcopy
from datetime import datetime, timezone, timedelta
from pathlib import Path
import hashlib, json, re

HERE = Path(__file__).resolve().parent
PLAYBACK = HERE.parent.parent
SRC = HERE / "replica-metrics-v2.18.json"
DST = HERE / "replica-metrics-v2.19.json"
W = "game-ui/work/"
R42 = W + "r42/merge/results/"
PARENT_SHA = "10aa6e83d8e9ed7f10e6e692e78dfa879b6d17dd38452c709c90be1f950a93fb"

APP = "494cd0d57120b459af3a37ed10ee397c0f7a6f403044ff216eb4a2f5d191a8ef"
CSS = "868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3"
INDEX = "68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a"
COMPOSE = "3f1904942b9e305ca88bd8b19da4e6f25f7a3803e6e65e5f0ffa61e8df15d856"
COLORLIGHT = "8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81"
UIFONTS = "10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b"
AUDIO_MUSIC = "7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8"
AUDIO_MUSIC_PRE_R43 = "4cc450e93cae468749a3421dd8b75565d216041c7411ecdfaa64b7d339707c1e"
AUDIOGM = "82b0f20ed14edb54e9483550c8ae579a2d16c236d1aeff52aa53ad3b4ee0cdd3"
AUDIOVOL = "599f8baf82ddbd82e84a3259f41e5857266c84bfa2850c9be964dd450751371d"
AUDIOUI = "b6b728dbcef883169b35dd26065c5313f7931debbe7f19b0756d9e9ffc7b722c"
AUDIOVOICE = "ba5b8f1cb4a4ff0e1ce10f0dbeb173b4e33ae77bb721c55527520e6f48727351"
OPTIONS = "ebb508e631f1c7e6bc29bcfa1756dbf6c829b103482189cf030d6be6f4d43ce1"
SERVER = "a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f"
PRE_R42_APP = "d5f8f71ff869441d9f5de3d469024d8b34ecd1707f931d0e721b44680c04e4f7"
PRE_R42_INDEX = "ecaba693188a3d1f8facaa553f5c2b48d40d8cea035a3da92f0be9b654457b15"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def now():
    return datetime.now(timezone(timedelta(hours=8)))


def mtime_str(p: Path) -> str:
    return datetime.fromtimestamp(p.stat().st_mtime, timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S")


def main():
    j = json.loads(SRC.read_text())
    parent_sha = sha256(SRC)
    assert parent_sha == PARENT_SHA, parent_sha
    stamp = now(); time_str = stamp.strftime("%Y-%m-%d %H:%M:%S Asia/Shanghai")
    leaves = {x["id"]: x for d in j["dimensions"] for g in d["groups"] for x in g["leaves"]}
    assert len(leaves) == 33
    old_scores = {k: x["score"] for k, x in leaves.items()}
    old_states = {k: x["state"] for k, x in leaves.items()}
    old_dim = {d["id"]: d["score"] for d in j["dimensions"]}
    old_index = j["index"]["score"]
    changed_fields = []

    def upd(lid, **kw):
        leaf = leaves[lid]; diffs = []
        for k in kw:
            if leaf.get(k) != kw[k]:
                diffs.append({"field": k, "before": leaf.get(k), "after": kw[k]})
        leaf.update(kw)
        if diffs: changed_fields.append({"leaf": lid, "fields": diffs})

    pub = PLAYBACK / "game-ui/public/"
    for fn, h, sz in (("app.js", APP, 418276), ("app.css", CSS, 29308), ("index.html", INDEX, 21839),
                      ("colorcompose.js", COMPOSE, 15618), ("colorlight.js", COLORLIGHT, 32653),
                      ("ui-fonts.js", UIFONTS, 14378),
                      ("audio-music.js", AUDIO_MUSIC, 16073), ("audio-game-music.js", AUDIOGM, 23454), ("audio-volume.js", AUDIOVOL, 10781),
                      ("audio-ui-sounds.js", AUDIOUI, 16747), ("audio-voice.js", AUDIOVOICE, 21332),
                      ("mainmenu/options/options.js", OPTIONS, 46929)):
        assert sha256(pub / fn) == h, fn
        assert (pub / fn).stat().st_size == sz, fn
    assert sha256(PLAYBACK / "game-ui/server.mjs") == SERVER
    assert (PLAYBACK / "game-ui/server.mjs").stat().st_size == 20432
    app_mtime = mtime_str(pub / "app.js"); css_mtime = mtime_str(pub / "app.css"); index_mtime = mtime_str(pub / "index.html")
    compose_mtime = mtime_str(pub / "colorcompose.js")
    server_mtime = mtime_str(PLAYBACK / "game-ui/server.mjs")

    # R42 merge gate on the candidate snapshot = current default bytes
    d = {}
    for nm in ("smoke", "ctl", "av", "flags", "hudfaces", "terlayer"):
        x = json.loads((PLAYBACK / R42 / f"r42-merge-{nm}.json").read_text())
        assert x.get("ok") is True and all(c.get("ok") is True for c in x["checks"]), nm
        assert x["hashes"]["snapshot/app.js"]["sha256"] == APP and x["hashes"]["served:/app.js"]["sha256"] == APP, nm
        assert x["hashes"]["snapshot/app.css"]["sha256"] == CSS and x["hashes"]["snapshot/index.html"]["sha256"] == INDEX, nm
        assert x["hashes"]["snapshot/ui-fonts.js"]["sha256"] == UIFONTS, nm
        assert not x.get("exceptions") and not x.get("consoleErrors") and not x.get("logErrors") and not x.get("httpErrors"), nm
        d[nm] = x
    assert [len(d[n]["checks"]) for n in ("smoke", "ctl", "av", "flags", "hudfaces", "terlayer")] == [36, 13, 27, 18, 9, 4]
    live = json.loads((PLAYBACK / R42 / "r42-merge-smoke-live.json").read_text())
    assert live.get("ok") is True and len(live["checks"]) == 36 and all(c.get("ok") is True for c in live["checks"])
    assert not live.get("exceptions") and not live.get("consoleErrors")
    lv = json.loads((PLAYBACK / R42 / "r42-merge-live-after.json").read_text())
    assert lv["ok"] is True and lv["serverFile"]["sha256"] == SERVER and lv["serverFile"]["listsColorcompose"] is True
    for fn, h in (("app.js", APP), ("index.html", INDEX), ("colorcompose.js", COMPOSE), ("colorlight.js", COLORLIGHT), ("app.css", CSS)):
        assert lv["files"][fn]["match"] is True and lv["files"][fn]["sha256_served"] == h and lv["files"][fn]["sha256_disk"] == h, fn
    ua = json.loads((PLAYBACK / R42 / "r42-merge-unit-agebar.json").read_text())
    ue = json.loads((PLAYBACK / R42 / "r42-merge-unit-ageera.json").read_text())
    uc = json.loads((PLAYBACK / R42 / "r42-merge-unit-counters.json").read_text())
    uau = json.loads((PLAYBACK / R42 / "r42-merge-unit-audio.json").read_text())
    assert ua["failed"] == 0 and len(ua["cases"]) == 16 and all(c.get("ok") is True for c in ua["cases"])
    assert ue["failed"] == 0 and ue["total"] == 35 and len(ue["cases"]) == 35
    assert uc["failed"] == 0 and uc["passed"] == 14 and len(uc["results"]) == 14
    assert uau["ok"] is True and uau["pass"] == 37 and uau["total"] == 37
    cap = json.loads((PLAYBACK / R42 / "r42-merge-capture.json").read_text())
    assert cap["ok"] is True and len(cap["records"]) == 36
    cand = [r for r in cap["records"] if r["variant"] == "cand"]
    base = [r for r in cap["records"] if r["variant"] == "base"]
    assert len(cand) == 18 and len(base) == 18
    refs = json.loads((PLAYBACK / "engine-spec/camera/reference-cameras.json").read_text())["references"][:18]
    assert [r["frame"] for r in cand] == [r["frame"] for r in refs]
    assert all(r.get("stateSettled", {}).get("frame") == r["frame"] and r.get("failuresSoFar") == 0 for r in cand)
    assert cap["hashes"]["cand"]["app"] == APP and cap["hashes"]["cand"]["index"] == INDEX
    assert cap["hashes"]["cand"]["servedApp"] == APP and cap["hashes"]["cand"]["servedAppMatchesDisk"] is True
    assert cap["hashes"]["cand"]["uiFonts"] == UIFONTS and cap["hashes"]["cand"]["css"] == CSS
    assert (PLAYBACK / R42 / "r42-merge-capture-alpha0.json").exists()
    assert cap["network"]["cand"]["httpErrors"] in (0, []) and cap["network"]["cand"]["failureTotal"] == 0
    assert cap["network"]["cand"]["exceptions"] in (0, []) and cap["network"]["cand"]["consoleErrors"] in (0, [])
    pix = json.loads((PLAYBACK / R42 / "pixdiff18-merge.json").read_text())
    assert abs(pix["summary"]["meanDiffPct"] - 0.5869) < 0.01 and pix["summary"]["frames"] == 18 and pix["summary"]["minDiffPct"] == 0.2284 and pix["summary"]["maxDiffPct"] == 1.0559, pix["summary"]
    # ?r42alpha=0 reproduces R41 default frames byte-exactly
    c0 = json.loads((PLAYBACK / R42 / "cmp18-alpha0-off.json").read_text())
    cs = c0["summary"]
    assert cs["frames"] == 18 and cs["byteIdenticalFrames"] == 18 and cs["zeroPixelDiffFrames"] == 18 and cs["maxDiffPct"] == 0.0, cs

    # perf: 5 usable runs on the R42 default bytes (R42 merge 2 + independent A/B recheck 3)
    RCK = W + "r42/perf-recheck/results/"
    perf_files = ["r42-merge-new-r1", "r42-merge-new-r2"]
    rck_files = ["r42-recheck-new-r1", "r42-recheck-new-r2", "r42-recheck-new-r3"]
    base_files = ["r42-merge-base-r1", "r42-merge-base-r2"]
    rck_base_files = ["r42-recheck-base-r1", "r42-recheck-base-r2", "r42-recheck-base-r3"]
    runs, bm, bm_rck = [], [], []
    for nm in perf_files:
        runs.append((nm, json.loads((PLAYBACK / R42 / f"{nm}.json").read_text())))
    for nm in rck_files:
        runs.append((nm, json.loads((PLAYBACK / RCK / f"{nm}.json").read_text())))
    for nm in base_files:
        bm.append((nm, json.loads((PLAYBACK / R42 / f"{nm}.json").read_text())))
    for nm in rck_base_files:
        rbx = json.loads((PLAYBACK / RCK / f"{nm}.json").read_text())
        assert rbx["inputs"]["appSha256"] == PRE_R42_APP and rbx["inputs"]["indexHtmlSha256"] == PRE_R42_INDEX, nm
        assert rbx["inputs"].get("headless") is True and rbx["inputs"].get("disableGpu") is False and not rbx.get("consoleErrors"), nm
        bm_rck.append((nm, rbx))
    def bin_min(x):
        tr = x["perf"]["trace"]; b0 = tr[0]["ms"]; b = {}
        for q in tr:
            k = int((q["ms"] - b0) // 6000); b[k] = b.get(k, 0) + 1
        return min(v for k, v in b.items() if k < max(b))
    tds, p50s, p90s, aprs, fps_s, pages, draws, bins_min = [], [], [], [], [], [], [], []
    wall_fps, lost_wall = [], []
    for nm, x in runs:
        i = x["inputs"]
        assert i["appSha256"] == APP and i["appCssSha256"] == CSS and i["indexHtmlSha256"] == INDEX and i["uiFontsJsSha256"] == UIFONTS, nm
        assert i.get("headless") is True and i.get("disableGpu") is False and not x.get("consoleErrors"), nm
        p = x["perf"]; r = x["render"]; raf = p["raf"]
        assert raf["intervals"]["p50"] is not None
        if nm in rck_files:
            ck = p["clock"]
            assert ck["lostToWallMs"] < 1000 and ck["wallPlayWindowMs"] >= 39000, (nm, ck)
            assert "sleep" not in str(x.get("consoleErrors") or []).lower(), nm
            wall_fps.append(round(ck["wallFpsSteady"], 2)); lost_wall.append(ck["lostToWallMs"])
        tds.append(r["trueDrawMsPerDraw"]); p50s.append(raf["intervals"]["p50"]); p90s.append(raf["intervals"]["p90"])
        aprs.append(p["interp"]["activePaintRate"]); fps_s.append(raf["observedFpsSteady"]); pages.append(p["pageWindowMs"])
        draws.append(p["interp"]["playingDraws"])
        bins_min.append(bin_min(x))
    for nm, x in bm + bm_rck:
        assert x["inputs"]["appSha256"] == PRE_R42_APP, nm
    assert len(tds) == 5, tds
    assert [round(v, 3) for v in tds] == [10.247, 7.214, 7.245, 7.236, 8.028], tds
    med_td = round(sorted(tds)[2], 4)
    assert med_td == 7.245, med_td
    d1_ratio = round(33.3 / (33.3 + med_td), 15)
    assert all(abs(v - 16.7) < 0.05 for v in p50s) and all(16.6 <= v <= 16.85 for v in p90s), (p50s, p90s)
    assert min(aprs) >= 0.5 and min(bins_min) >= 60
    assert len(aprs) >= 5 and len(bins_min) >= 5
    # recheck report presence
    assert (PLAYBACK / (W + "r42/perf-recheck/REPORT.md")).exists()
    assert (PLAYBACK / (W + "r42/perf-recheck/results/bench-ab-summary.json")).exists()

    # fresh hash manifests (v219 verify log)
    vh = (HERE / "v219-verify-hashes.log").read_text()
    assert "exit=0" in vh and "bad 0, missing 0" in vh and "bad total 0, missing total 0" in vh and "uncovered(non-work)=0" in vh
    assert "entries 159" in vh and "checked total 3455" in vh and "deliverables listed=3296" in vh
    ev_lines = [l for l in (PLAYBACK / "game-ui/evidence/SHA256SUMS").read_text().splitlines() if l.strip()]
    dv_lines = [l for l in (PLAYBACK / "game-ui/evidence/deliverables-sha256.txt").read_text().splitlines() if l.strip()]
    assert len(ev_lines) == 159 and len(dv_lines) == 3296, (len(ev_lines), len(dv_lines))
    assert any(APP in l and "public/app.js" in l for l in dv_lines)
    n_dv = len(dv_lines)
    vh_sha = sha256(HERE / "v219-verify-hashes.log")
    cov_live = int(re.search(r"files=(\d+)", vh).group(1))
    shasums = sha256(PLAYBACK / "game-ui/evidence/SHA256SUMS")
    deliv = sha256(PLAYBACK / "game-ui/evidence/deliverables-sha256.txt")

    # strict reset: every leaf starts NOT_RUN 0 with its v2.18 reading preserved in boundary only
    marker = "【v2.18 旧默认 dc5121da 读数，仅参考、不计分；v2.19 未在 R42 新默认 494cd0d5 上计分】"
    for lid, leaf in leaves.items():
        b = leaf.get("boundary", "")
        if marker not in b:
            b = (b.rstrip() + " " if b else "") + marker + "旧状态 " + str(old_states[lid]) + "、旧比例 " + str(leaf.get("ratio")) + "、旧得分 " + str(old_scores[lid]) + "；旧实测全文见 replica-metrics-v2.18.json。"
        upd(lid, state="NOT_RUN", ratio=0.0,
            ratio_rule="v2.19 严格口径：未在 R42 新默认 494cd0d5 上取得可计分证据 → NOT_RUN 计 0（v2.18 旧默认读数仅作参考，不计分）",
            measured="v2.19 严格口径：未在 R42 新默认 494cd0d5（app.js 418,276B）上取得可计分证据（未测、或证据不满足计分门槛）；v2.18 旧默认读数只保存在 boundary 中作参考，不进入得分。",
            boundary=b)

    # fresh verdicts on 494cd0d5
    perf_src = [R42 + f"{n}.json" for n in perf_files] + [RCK + f"{n}.json" for n in rck_files]
    upd("D1", state="PASS", ratio=d1_ratio,
        measured=(f"R42 默认字节（app.js 494cd0d5，418,276B）上的性能实测：5 次可用运行——R42 合并门禁 2 次（r42-merge-new-r1/r2，各 45 s）与独立 A/B 复测线 3 次（r42-recheck-new-r1/2/3，各 40 s，交替配对），无头 Chrome、GPU 可用、1920×1080。"
                  f"trueDraw {tds[0]:.3f} / {tds[1]:.3f} / {tds[2]:.3f} / {tds[3]:.3f} / {tds[4]:.3f} ms，中位 {med_td} ms ≤ 33.3 ms → PASS。连续余量分 33.3/(33.3+{med_td})={d1_ratio:.6f}；权重 4。"
                  f"N=5（v2.18 为 6 次）。复测线 3 次墙钟帧率 {wall_fps} fps、页内时钟损失 {lost_wall} ms，均无睡眠事件。对照基线 R41 默认 d5f8f71f 复测 3 次 {[round(x['render']['trueDrawMsPerDraw'],3) for _, x in bm_rck]} ms 与合并线 2 次 {[round(x['render']['trueDrawMsPerDraw'],3) for _, x in bm]} ms（对照，不计分）。"),
        ratio_rule=f"连续余量分：33.3/(33.3+{med_td})={d1_ratio:.6f}；权重 4；5 次可用运行中位 ≤ 33.3 ms → PASS，沿用 v2.13 起同一公式（D1 门槛文本未设最小 N；N=5 已在 measured 明示）",
        source=perf_src)
    upd("D2", state="PASS", ratio=1.0,
        measured=(f"v2.19：R42 默认 494cd0d5 上 5 次可用运行（合并 2 + 复测 3）全部满足：逐 6 s 完整窗口绘制最低 {bins_min} 次，均 ≥ 60；"
                  f"可用进程 N=5 ≥ 5 → PASS 1.0。10:43 初版曾因仅 2 次可用运行记 NOT_RUN 0；11:22 复测 3 次落盘后按同一门槛重评通过（门槛未改）。"),
        ratio_rule="v2.19 口径：可用运行 N=5 ≥ 5，且每次运行每个 6 s 窗口绘制 ≥ 60 次 → PASS 1.0",
        source=perf_src)
    upd("D3", state="PASS", ratio=1.0,
        measured=(f"R42 默认 494cd0d5：5 次可用运行 activePaintRate 分别 {aprs}，均 ≥ 50% → PASS 1.0。与 v2.13–v2.18 口径一致：perf JSON 没有 active 期 paint 计时，p90 ≤ 0.5 ms 从未测量，本叶只按 activePaintRate ≥ 50% 判分。"),
        ratio_rule=f"activePaintRate {len(aprs)}/{len(aprs)} 均 ≥ 50% → PASS 1.0（p90 paint 计时未测，沿历史口径）",
        source=perf_src)
    upd("D4", state="PASS", ratio=1.0,
        measured=f"R42 默认 494cd0d5：5 次可用运行 rAF 间隔 p50 均为 {p50s} ms ≤ 16.7 ms → PASS 1.0。",
        ratio_rule=f"rAF p50 {sorted(set(p50s))} ms ≤ 16.7 ms → PASS 1.0", source=perf_src)
    upd("D5", state="PASS", ratio=1.0,
        measured=f"R42 默认 494cd0d5：5 次可用运行 rAF 间隔 p90 分别 {p90s} ms，最大 {max(p90s)} ms ≤ 33.3 ms → PASS 1.0。",
        ratio_rule=f"rAF p90 最大 {max(p90s)} ms ≤ 33.3 ms → PASS 1.0", source=perf_src)
    upd("E6", state="PASS", ratio=1.0,
        measured=(f"R42 晋升后清单独立复核 exit 0：evidence/SHA256SUMS 159 条 0 bad / 0 missing；deliverables-sha256.txt {n_dv} 条 0 bad / 0 missing；"
                  f"检查合计 {159 + n_dv} 条；uncovered(non-work)=0；R43 音频晋升后实服 54420 十三文件（app.js、index.html、colorcompose.js、colorlight.js、app.css 与 8 个音频模块）服务字节与磁盘一致。"),
        ratio_rule=f"达线（evidence 159/159 + deliverables {n_dv}/{n_dv}，合计 {159 + n_dv} 条 0 mismatch、0 missing、0 uncovered）→ PASS 0.5",
        source=["engine-spec/metrics/v219-verify-hashes.log", "game-ui/evidence/SHA256SUMS", "game-ui/evidence/deliverables-sha256.txt", R42 + "r42-merge-live-after.json", R42 + "r42-merge-capture.json", W + "r43/merge-audio/results/r43-merge-live-after.json"])
    upd("C2", state="NOT_RUN", ratio=0.0,
        measured=("v2.19：R42 默认 494cd0d5 上门禁实测全 0 FAIL——r39 冒烟 36/36、r40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18、界面人脸 9/9、地形图层 4/4、单元测试 16/35/14/37、表完整性 PASS、18 帧抓图 18/18、实服五文件哈希一致、晋升后实服冒烟 36/36。"
                  "但固定门槛要求的『规则验收』与『独立静态检查』本轮仍未在 494cd0d5 上重跑，门禁集不完整 → 严格口径不改判 PASS，也不判 FAIL → NOT_RUN 0。"),
        ratio_rule="v2.19 严格口径：已跑门禁全 0 FAIL，但固定门槛要求的规则验收与静态检查未重跑 → 条件未满足，不计分 NOT_RUN 0",
        source=[R42 + n for n in ("r42-merge-smoke.json", "r42-merge-ctl.json", "r42-merge-av.json", "r42-merge-flags.json", "r42-merge-hudfaces.json", "r42-merge-terlayer.json", "r42-merge-unit-audio.json", "r42-merge-unit-agebar.json", "r42-merge-unit-ageera.json", "r42-merge-unit-counters.json", "r42-merge-capture.json", "r42-merge-smoke-live.json", "r42-merge-live-after.json")] + ["engine-spec/metrics/v219-verify-hashes.log"])
    upd("C3", state="NOT_RUN", ratio=0.0,
        measured="v2.19：C3 的统一交互探针 107 项与 ORDER 11 项未在 494cd0d5 上重跑（R42 门禁只跑了 r40 交互探针 13 项、开关矩阵 18 项、界面人脸 9 项等专项，口径不同、不可替代统一探针）→ NOT_RUN 0。",
        ratio_rule="v2.19 严格口径：C3 107/107 与 ORDER 11/11 统一口径未在 494cd0d5 上重跑 → NOT_RUN 0",
        source=[R42 + "r42-merge-ctl.json", R42 + "r42-merge-flags.json"])
    upd("C1", state="NOT_RUN", ratio=0.0,
        measured="v2.19：旧 run29 行为清单（49 项）未在 494cd0d5 上重跑；R42 门禁不含该清单 → NOT_RUN 0。",
        ratio_rule="v2.19 严格口径：run29 行为清单未在 494cd0d5 上重跑 → NOT_RUN 0", source=[])
    upd("A1", state="NOT_RUN", ratio=0.0,
        measured="v2.19：R42 门禁只做了 18 帧抓图（18/18 ok、帧号等于参考锚点；相对 R41 默认逐帧像素差 0.23%–1.06%、均值 0.59%；?r42alpha=0 时 18 帧与晋升前逐字节相同），未做与参考图的 SSIM 对照 → A1 未测 NOT_RUN 0。",
        ratio_rule="v2.19 严格口径：18 帧 SSIM 与参考对照未在 494cd0d5 上测 → NOT_RUN 0",
        source=[R42 + "r42-merge-capture.json", R42 + "pixdiff18-merge.json", R42 + "cmp18-alpha0-off.json"])
    upd("A6", state="NOT_RUN", ratio=0.0,
        measured="v2.19：R42 门禁只做了 18 帧抓图，未做 HUD 关键区 SSIM 对照 → NOT_RUN 0。",
        ratio_rule="v2.19 严格口径：HUD 关键区 SSIM 未在 494cd0d5 上测 → NOT_RUN 0",
        source=[R42 + "r42-merge-capture.json", R42 + "pixdiff18-merge.json"])

    # recompute
    for leaf in leaves.values():
        leaf["ratio"] = float(leaf["ratio"])
        leaf["score"] = round(leaf["weight"] * leaf["ratio"], 6); leaf["score_raw"] = leaf["score"]
    for d in j["dimensions"]:
        for g in d["groups"]:
            g["score"] = round(sum(x["score"] for x in g["leaves"]), 6); g["score_raw"] = g["score"]; g["score_display"] = f"{g['score']:.2f}"
        d["score"] = round(sum(x["score"] for g in d["groups"] for x in g["leaves"]), 6); d["score_raw"] = d["score"]; d["score_display"] = f"{d['score']:.2f}"
        d["percent"] = d["score"] / d["weight"] * 100 if d["weight"] else 0; d["percent_display"] = f"{d['percent']:.1f}%"
    total = round(sum(d["score"] for d in j["dimensions"]), 6)
    for it in j["gates"]["items"]:
        leaf = leaves[it["leaf"]]
        for f in ("name", "state", "measured", "threshold", "threshold_origin", "source", "weight"): it[f] = deepcopy(leaf.get(f))
    lcounts = {s: sum(x["state"] == s for x in leaves.values()) for s in ("PASS", "FAIL", "NOT_RUN")}
    gcounts = {s: sum(x["state"] == s for x in j["gates"]["items"]) for s in ("PASS", "FAIL", "NOT_RUN")}
    gcounts["total"] = len(j["gates"]["items"])
    j["gates"]["summary"] = gcounts
    pass_leaves = [k for k in sorted(leaves) if leaves[k]["state"] == "PASS"]
    gate_pass = [g["id"] for g in j["gates"]["items"] if g["state"] == "PASS"]
    d1_score = leaves["D1"]["score"]

    idx = j["index"]; idx["score"] = total; idx["score_display"] = f"{total:.2f}"
    idx["engineering_credit"] = 0.0; idx["fidelity_credit"] = total
    idx["definition"] = ("严格加权指数 = Σ（叶子权重 × 证据比例）；未测 / 未在新默认重测 / 旧快照 / old-default 读数 / opt-in / lab 一律计 0。"
                         "v2.19 继续执行 AGENTS §9 口径：只计在当前生产默认（app.js 哈希钉住 494cd0d5）上取得的实测证据；旧默认上的读数只作参考、不进得分。")
    idx["delta_vs_v2_18"] = round(total - old_index, 6)
    idx["delta_reason_vs_v2_18"] = (f"相对 v2.18（{old_index:.2f}）：当前默认由 R40 合并版 dc5121da 换为 R42 合并版 494cd0d5。"
        f"同一口径下重计：D1 由 6 次中位 7.0765 ms 改为 5 次中位 {med_td} ms，PASS 部分分 {d1_score}（较 v2.18 的 3.298949 {d1_score - 3.298949:+.6f}）；"
        f"D3、D4、D5 在新默认 5 次可用运行上 PASS（各 1.0 / 5.0 / 1.0）；D2 在 5 次可用运行上 PASS 1.0（10:43 初版曾因仅 2 次可用运行记 NOT_RUN 0；11:22 复测 3 次落盘后按同一门槛重评 PASS，门槛未改）；E6 清单重算 159 + {n_dv} = {159 + n_dv} 条 exit 0，PASS 0.5。"
        f"其余叶子未在 494cd0d5 重测记 NOT_RUN 0。指数 {old_index:.2f} → {total:.2f}（Δ {total - old_index:+.2f}，含部分分与样本量差异，不是能力变化，非完成度）。"
        f"版本沿革：10:43 初版指数 10.67（N=2，D2 NOT_RUN 0）；11:22 并入独立复测 3 次后 N=5，D1 中位降为 {med_td} ms，D2 转 PASS，指数 11.79。")
    j["schema"] = "aoe-replica-metrics-v2/1+r33-strict-recount-v2.19"
    j["title"] = "1:1 复刻保真指标 v2.19（v2.19 严格口径：R42 新默认 494cd0d5；仅计在 494cd0d5 实测的证据）"
    j["generated_at"] = stamp.isoformat(); j["generated_local"] = time_str
    j["status"] = {"code": "IN_PROGRESS", "label": "进行中 · 不可签收", "signoff": False,
        "reason": (f"v2.19 严格重计：指数 {total:.2f}/100（v2.18 {old_index:.2f}）。当前默认 R42 合并版 494cd0d5（app.js 418,276B）。"
                   f"硬门 {gcounts['PASS']} PASS / {gcounts['FAIL']} FAIL / {gcounts['NOT_RUN']} NOT_RUN；叶 {lcounts['PASS']} PASS / {lcounts['FAIL']} FAIL / {lcounts['NOT_RUN']} NOT_RUN。"
                   f"已计分的 R42 新默认实测：D1（PASS {d1_score}，部分分，5 次可用运行）、D3、D4、D5（PASS）、E6（PASS）；"
                   "D2 在 5 次可用运行上 PASS 1.0（10:43 初版 N=2 时记 NOT_RUN 0，11:22 复测 3 次落盘后重评）；C2 已跑门禁全 0 FAIL 但缺规则验收与静态检查 → NOT_RUN 0；C1/C3 未在新默认重跑 → NOT_RUN 0；A1/A6 未做参考 SSIM 对照 → NOT_RUN 0。"
                   "画面、音频、全量遍历、听感均未在新默认取得可计分证据。不可签收。")}
    j["verdict"] = (f"严格加权证据指数 {total:.2f}/100（v2.18 {old_index:.2f}；变化含部分分与样本量差异，不是完成度）。硬门 {gcounts['PASS']} PASS / {gcounts['FAIL']} FAIL / {gcounts['NOT_RUN']} NOT_RUN：通过的硬门为 {'、'.join(gate_pass)}，其余 {gcounts['NOT_RUN']} 条未测或未计分；叶级 PASS 为 {'、'.join(pass_leaves)}。"
        f"在 R42 新默认 494cd0d5 上有 5 次可用性能运行（无头 Chrome、GPU 可用）：trueDraw 中位 {med_td} ms、rAF p50/p90 16.7/16.7–16.8 ms；D2 在 5 次运行上 PASS。不能替代真机/签章（D6）与 golden（D7）。画面与音频未在新默认取得可计分证据。不可签收。")
    j["revision_basis"] = ("v2.19 沿用固定权重 35/25/10/15/15、公式与 33 叶 / 22 硬门结构；依据 R42 合并晋升（2026-12-28 09:48–09:52 public/app.js d5f8f71f→494cd0d5，418,276B；index.html ecaba693→68584084，21,839B；新增 colorcompose.js 3f190494，15,618B；app.css、colorlight.js 未变；server.mjs→a3062f4e 仅白名单加 /colorcompose.js）。"
        "按 AGENTS §9 与 v2.18 口径严格计分：只计在当前默认字节（= R42 合并候选快照，R42 门禁与性能运行的服务哈希与 public 一致）上实测的证据；D1 连续余量分沿用；D2 在 5 次可用运行（合并 2 + 复测 3）上 PASS；C2 门禁全过但缺规则验收/独立静态检查、C1/C3 未重跑、A1/A6 未做参考 SSIM 对照 → NOT_RUN 0；旧默认读数只留 boundary 参考。"
        "v2.19 于 2026-12-28 11:22 由 10:43 初版（仅 2 次可用运行）修订为并入独立 A/B 复测线 3 次有效运行（work/r42/perf-recheck，交替配对、墙钟帧率 60.00/60.01/58.34、无错误无睡眠）后的 N=5 版本；门槛与权重未改。"
        "R42 带来的逻辑台账更新（SP-17、HUD-F-10-03、TER-16/18、COL-22、COL-01/TER-01 候选、MUS-17/20、VOI-04）记录在 logic_consistency_r42，不折合为数值叶分。"
        "11:33 R43 音频线晋升：默认音频三文件刷新（audio-music.js 7f28509e 16073B 含 Exp1 内点与 dB 对数换算；audio-game-music.js 82b0f20e 23454B 仅注释；audio-volume.js 599f8baf 10781B 仅注释），app.js 仍 494cd0d5；逻辑台账 MUS-17 由证据级→已接入（默认开；未做运行期实测与听感签章，保留边界）；音频数值叶严格照规则仍 NOT_RUN 0。")

    # production default / snapshots / freshness
    pd = j["production_default"]
    pd.update({"app_js_sha256": APP, "app_js_bytes": 418276, "app_js_mtime": app_mtime,
               "app_css_sha256": CSS, "app_css_bytes": 29308, "app_css_mtime": css_mtime,
               "index_html_sha256": INDEX, "index_html_bytes": 21839, "index_html_mtime": index_mtime,
               "server_mjs_sha256": SERVER, "server_mjs_bytes": 20432, "server_mjs_mtime": server_mtime,
               "colorlight_js_sha256": COLORLIGHT, "colorlight_js_bytes": 32653,
               "colorcompose_js_sha256": COMPOSE, "colorcompose_js_bytes": 15618, "colorcompose_js_mtime": compose_mtime,
               "audio_music_js_sha256": AUDIO_MUSIC, "audio_music_js_bytes": 16073,
               "audio_game_music_js_sha256": AUDIOGM, "audio_game_music_js_bytes": 23454,
               "audio_volume_js_sha256": AUDIOVOL, "audio_volume_js_bytes": 10781,
               "audio_ui_sounds_js_sha256": AUDIOUI, "audio_ui_sounds_js_bytes": 16747,
               "audio_voice_js_sha256": AUDIOVOICE, "audio_voice_js_bytes": 21332,
               "mainmenu_options_js_sha256": OPTIONS, "mainmenu_options_js_bytes": 46929,
               "rollback": "R42 晋升前默认（R41 合并版 d5f8f71f app.js）备份在 game-ui/work/r42/merge/backup/（app.d5f8f71f.pre-r42.js、index.ecaba693.pre-r42.html、server.4035fee9.pre-r42.mjs、SHA256SUMS.pre-r42.txt、deliverables-sha256.pre-r42.txt）；"
                           "运行时开关 ?r42alpha=0（队伍色 alpha 回退）、?ageera=0（早期文明时代名回退）、?terlayer=0（地形图层类型回退）、?compose=1 才开统一全屏合成（默认关闭）；以及沿用的 ?r38=0 ?r39cache=0 ?hpclassic=1 ?camlegacy=1 ?clockfit=1 ?hudfix=all 等。回滚 = 恢复 backup 三文件并移除 public/colorcompose.js 与 server.mjs 白名单行。",
               "decision": "R42 合并晋升：在 R41 合并版 d5f8f71f 上并入四条线实现——统一全屏合成候选（colorcompose.js，默认关闭，?compose=1 才开）、sprites 队伍色 alpha 校正（默认开，?r42alpha=0 回退）、早期文明时代名（默认开，?ageera=0 回退）、地形图层类型全量（默认开，?terlayer=0 回退）；服务器白名单加 /colorcompose.js。"
                           "v2.19 按严格口径只计 494cd0d5 上的实测。",
               "evidence": [W + "r42/merge/PROMOTION.md", W + "r42/merge/MERGE.md", R42 + "r42-merge-live-after.json", "engine-spec/metrics/v219-verify-hashes.log"]})
    for s in j["snapshots"]:
        if s["id"] == "current":
            s.update({"sha256": APP, "sha_short": "494cd0d5", "mtime": app_mtime, "matches_current": True, "stale": False, "bytes": 418276,
                      "note": "R42 合并晋升后的当前默认 494cd0d5（app.js 418,276B；css 868f40f1 / index 68584084 / colorcompose.js 3f190494 / server a3062f4e；colorlight.js 未变；audio-music.js 7f28509e 16073B、audio-game-music.js 82b0f20e 23454B（仅注释）、audio-volume.js 599f8baf 10781B（仅注释）于 R43 音频线晋升 2026-12-28 11:33 刷新，其余音频模块未变）。"})
        else:
            s["matches_current"] = False; s["stale"] = True
            if not str(s.get("note", "")).startswith("v2.19：旧读数"):
                s["note"] = "v2.19：旧读数，仅参考不计分。" + str(s.get("note", ""))
    for sid, label, path, note in (
            ("r42_promoted", "R42 合并候选快照（= 生产 public 逐字节一致）", W + "r42/merge/cand/app.js",
             "R42 合并候选快照；R42 门禁、18 帧抓图与性能运行加载同字节快照（served app 494cd0d5）。"),
            ("r42_from_base", "R42 晋升前默认 d5f8f71f（对照备份）", W + "r42/merge/backup/app.d5f8f71f.pre-r42.js",
             "R42 晋升前默认 d5f8f71f；仅作 R42 性能 A/B 与 18 帧对照的基线臂，不计入默认得分。")):
        if not any(s["id"] == sid for s in j["snapshots"]):
            p = PLAYBACK / path
            h = sha256(p)
            j["snapshots"].append({"id": sid, "label": label, "path": path, "sha256": h, "sha_short": h[:8], "bytes": p.stat().st_size,
                                   "mtime": mtime_str(p), "matches_current": h == APP, "stale": h != APP, "note": note})
    for s in j["snapshots"]:
        if s["id"] == "r40_promoted": s["matches_current"] = False; s["stale"] = True
        if s["id"] == "r42_from_base": assert s["sha_short"] == "d5f8f71f"
    fr = j["freshness"]
    fr.update({"current_app_sha256": APP, "current_app_sha_short": "494cd0d5", "current_app_bytes": 418276, "current_app_mtime": app_mtime,
               "current_server_sha256": SERVER, "current_server_sha_short": "a3062f4e", "current_app_css_sha256": CSS, "current_index_html_sha256": INDEX,
               "current_audio_music_sha256": AUDIO_MUSIC, "current_audio_music_sha_short": "7f28509e", "current_audio_music_bytes": 16073,
               "current_audio_game_music_sha256": AUDIOGM, "current_audio_volume_sha256": AUDIOVOL,
               "audio_default_refreshed_at": "2026-12-28 11:33 Asia/Shanghai（R43 音频线晋升；app.js 仍 494cd0d5）",
               "audio_default_refresh_note": "R42 后的 R43 音频线晋升改 3 个音频文件：audio-music.js（逻辑：Exp1 内点 + dB 对数换算）、audio-game-music.js 与 audio-volume.js（仅注释）。R42 门禁/性能证据所测字节含旧音频文件；变化仅音量链路内点（默认 100/100 增益逐字段相同、18 帧抓图逐字节同），已由 R43 合并门禁（单元 72/72、音频冒烟 27/27、冒烟 36/36、flags 18/18、实服 13 文件一致）复核。计分叶不变（音频 B1–B6 需实时非静音/听感/事件对拍，仍 NOT_RUN 0）。",
               "measured_default_app_sha_short": "494cd0d5", "stats_current": False, "stats_stale": True, "stats_exact": False,
               "w1_current": False, "w1_stale": True, "w5_current": False, "w5_stale": True, "w5reg_current": False,
               "w1_revalidated": False, "stats_revalidated": False, "any_stale": True, "stats_final_app_measured": False,
               "overlay_status": "r42-strict-recount-v2.19",
               "evidence_policy": "v2.19 严格口径（AGENTS §9）：只计在当前默认 494cd0d5 上实测的证据。R42 合并门禁（smoke 36/36、ctl 13/13、av 27/27、flags 18/18、hudfaces 9/9、terlayer 4/4、单元 16/35/14/37、18 帧抓图 18/18、清单 exit 0、实服五文件哈希一致、实服冒烟 36/36）与性能 5 次可用运行（合并门禁 2 次 + 独立 A/B 复测 3 次）在字节一致的新默认快照上完成；旧默认 dc5121da 及更早读数不计分，保留在 boundary。"})
    fr["r42_hash_manifests"] = {"verify_log": "engine-spec/metrics/v219-verify-hashes.log", "log_sha256": vh_sha, "evidence_entries": 159,
                                "deliverables_entries": n_dv, "checked_total": 159 + n_dv, "bad": 0, "missing": 0, "uncovered_nonwork": 0,
                                "coverage_files": cov_live, "deliverables_listed": 3296,
                                "sha256sums_sha256": shasums, "deliverables_sha256": deliv}

    # candidate evidence
    j["candidate_evidence"]["r42_gate_and_perf"] = {
        "role": "fresh_evidence_for_current_default_R42_494cd0d5", "app_sha256": APP, "bytes": 418276,
        "smoke": {"pass": 36, "total": 36, "ok": True}, "ctl_probe": {"pass": 13, "total": 13, "ok": True},
        "av_smoke": {"pass": 27, "total": 27, "ok": True}, "flags": {"pass": 18, "total": 18, "ok": True},
        "hudfaces": {"pass": 9, "total": 9, "ok": True}, "terlayer": {"pass": 4, "total": 4, "ok": True},
        "unit_agebar": {"pass": 16, "total": 16}, "unit_ageera": {"pass": 35, "total": 35},
        "unit_counters": {"pass": 14, "total": 14}, "unit_audio": {"pass": 37, "total": 37},
        "capture18": {"ok": True, "records_cand": 18, "records_base": 18, "refFramesMatch": True,
                      "pixdiff_vs_R41_default_pct": {"min": 0.2284, "max": 1.0559, "mean": 0.5869},
                      "alpha0_off_same_as_R41": 18, "hashes": {"app": APP, "css": CSS, "index": INDEX, "uiFonts": UIFONTS}},
        "live_post_promotion_smoke": {"pass": 36, "total": 36},
        "live_files_served_equal_disk": {"app.js": True, "index.html": True, "colorcompose.js": True, "colorlight.js": True, "app.css": True},
        "perf_trueDraw_ms": [round(v, 3) for v in tds], "perf_trueDraw_median_ms": med_td, "perf_raf_p50_ms": p50s, "perf_raf_p90_ms": p90s,
        "perf_activePaintRate": aprs, "perf_fpsSteady": fps_s, "perf_pageWindowMs": pages, "perf_playsDraws": draws,
        "perf_6s_bin_min_draws": bins_min, "perf_runs": perf_files + rck_files, "perf_baseline_arm_runs": base_files + rck_base_files,
        "perf_recheck_wallFpsSteady": wall_fps, "perf_recheck_lostToWallMs": lost_wall,
        "perf_baseline_recheck_trueDraw_ms": [round(x["render"]["trueDrawMsPerDraw"], 3) for _, x in bm_rck],
        "perf_baseline_trueDraw_ms": [round(x["render"]["trueDrawMsPerDraw"], 3) for _, x in bm],
        "perf_note": "5 次可用运行：R42 合并门禁 2 次（r42-merge-new-r1/r2，各 45 s）+ 独立 A/B 复测线 3 次（r42-recheck-new-r1/2/3，各 40 s，交替配对，工作目录 work/r42/perf-recheck），均无头 Chrome GPU 可用 1920×1080、无 console error、复测 3 次无睡眠事件（页内时钟损失 1.9–3.2 ms）。基线臂 d5f8f71f 合并 2 次 + 复测 3 次（对照，不计分）。",
        "scored_leaves": ["D1", "D2", "D3", "D4", "D5", "E6"],
        "not_measured_or_insufficient": ["D6 真机/签章", "D7 golden 9/9", "C3 107/107 + ORDER 11/11", "run29 49-item behavior list", "rules gate", "static checks", "SSIM vs reference (A1/A6/A3/A4/A5/A7)", "full 9487 tour", "audio realtime/listening"],
        "note": "R42 合并门禁与性能在 R42 晋升后的当前默认快照上运行（served app 494cd0d5）；C2 已跑门禁全 0 FAIL 但固定门槛缺规则验收/独立静态检查；A1/A6 未做参考 SSIM 对照。D2 在 5 次可用运行上 PASS 1.0。"}
    if "r41_gate_and_perf" in j["candidate_evidence"]:
        g = j["candidate_evidence"]["r41_gate_and_perf"]; g["scored_in_v219"] = False
        if not str(g.get("note", "")).startswith("【v2.19 起为旧默认"):
            g["note"] = "【v2.19 起为旧默认（dc5121da），仅参考不计分】" + str(g.get("note", ""))

    # logic consistency (R42) — recorded, not converted into numeric leaf scores
    j["logic_consistency_r42"] = {
        "note": "R42 逻辑验收台账更新（据 Lead 任务书与 work/r42/merge 报告记录）。本台账的数值叶（A/B/C/D/E）没有与这些规则编号一一映射的实测分；逻辑结论单独记录，不折合为数值分，也不改变任何叶的 PASS/NOT_RUN。",
        "updates": [
            {"id": "SP-17", "before": "CONFLICT（R41 台账）", "after": "已接入（默认开启，?r42alpha=0 可回退）", "boundary": "队伍色 alpha 校正已并入默认；未做与参考图的逐像素精确对比，精确对比归第二步"},
            {"id": "HUD-F-10-03", "before": "缺失（R41 台账）", "after": "已接入（早期文明时代名，默认开启，?ageera=0 可回退）", "boundary": "盾牌材质 HUD-F-10-04 仍缺，未证部分保留"},
            {"id": "TER-16 / TER-18", "before": "缺失（R41 台账）", "after": "地形图层类型全量接入（默认开启，?terlayer=0 可回退）", "boundary": "10 个图层纹理只在由 ?terlayer 路径提供时可得，已在 R42 报告登记"},
            {"id": "COL-01 / TER-01", "before": "CONFLICT", "after": "仍为 CONFLICT（候选统一合成默认关闭，?compose=1 才开）", "boundary": "按口径仅试验开关可开的计 0；候选存在，未证输入保持 0/不启用"},
            {"id": "COL-22", "before": "19 套色彩预设", "after": "19 套色彩预设 0 差异（证据）", "boundary": "证据级更新，未改默认行为，不折合分数"},
            {"id": "MUS-17", "before": "证据级（R41 台账；R42 只有证据未接默认）", "after": "已接入（R43 音频线晋升 2026-12-28 11:33：Exp1 float32 内点求值 + 原版 dB 对数换算，默认开；audio-music.js 7f28509e）", "boundary": "已接入默认：单元 72/72、音频浏览器冒烟 27/27、冒烟 36/36、flags 18/18、实服 13 文件一致；未做运行期实测（实时非静音/事件对拍）与听感签章，B 类数值叶仍计 0"},
            {"id": "MUS-20 / VOI-04", "before": "证据/部分（R41 台账）", "after": "只有证据未接默认（VOI-04 接入方案已有、未改代码）", "boundary": "按口径仍计 0 / 仅补证据，不折合分数"},
            {"id": "CTL-07 / CTL-10 / CTL-11", "before": "未接入", "after": "未变", "boundary": "R42 未改动默认行为"}],
        "r41_baseline_counts": {"total": 351, "ALIGNED": 91, "ABSENT": 79, "PARTIAL": 130, "UNPROVEN": 40, "OPTIN": 9, "CONFLICT": 2},
        "reading_note": "R42 尚未产出新的逐条逻辑验收报告；上表是 R42 四条线的改动对 R41 台账的影响记录，逻辑验收结论以 R41 台账 + R42 改动记录为准。R43 音频线（2026-12-28 11:33 晋升）只改 MUS-17 一条：证据级 → 已接入（默认开，未做运行期实测与听感签章，边界保留）。",
        "r43_audio_note": "R43 音频线晋升：audio-music.js 7f28509e（Exp1 float32 内点求值 + 原版 dB 对数换算）、audio-game-music.js 82b0f20e（仅注释）、audio-volume.js 599f8baf（仅注释）；app.js/index.html/colorcompose.js/colorlight.js/app.css/server.mjs 未变。来源 game-ui/work/r43/merge-audio/PROMOTION.md、MERGE.md、work/r43/audio-exp1/REPORT.md。逻辑台账 MUS-17 由证据级 → 已接入；数值叶不变（音频 B1–B6 仍 NOT_RUN 0）。"}

    # narrative
    j["alerts"] = [
        {"level": "warn", "text": f"v2.19 当前默认换为 R42 合并版 494cd0d5；指数 {total:.2f}/100（v2.18 {old_index:.2f}，Δ {total - old_index:+.2f}）。变化来自默认换代后的同口径重计（D1 中位由 6 次的 7.0765 ms 变为 5 次的 {med_td} ms；D2 在 5 次可用运行上 PASS 1.0），不是能力变化或签收。"},
        {"level": "warn", "text": "v2.19 修订：10:43 初版只有 R42 合并门禁的 2 次可用运行，指数 10.67、D2 记 NOT_RUN 0；11:22 独立 A/B 复测线 3 次有效运行落盘后 N=5，D1 中位 7.245 ms、D2 转 PASS 1.0，指数 11.79。门槛与权重未改。"},
        {"level": "ok", "text": "R42 合并门禁（新默认 494cd0d5）：r39 冒烟 36/36、r40 交互探针 13/13、音频浏览器冒烟 27/27、开关矩阵 18/18、界面人脸 9/9、地形图层 4/4、单元 16/35/14/37、18 帧抓图 18/18、清单 exit 0、实服五文件哈希一致、晋升后实服冒烟 36/36；?r42alpha=0 时 18 帧与晋升前逐字节同。"},
        {"level": "ok", "text": f"R42 新默认 5 次可用运行：trueDraw {tds} ms（中位 {med_td} ms ≤ 33.3 → D1 PASS 部分分 {d1_score}），rAF p50/p90 16.7/16.7–16.8 ms（D4/D5 PASS），activePaintRate {aprs}（D3 PASS）；每 6 s 窗口绘制最低 {min(bins_min)} 次 ≥ 60 且 N=5 ≥ 5，D2 PASS 1.0。对照 R41 默认 d5f8f71f 5 次 trueDraw {[round(x['render']['trueDrawMsPerDraw'],3) for _, x in bm + bm_rck]} ms（对照，不计分）。"},
        {"level": "warn", "text": f"硬门 {gcounts['PASS']} PASS / {gcounts['FAIL']} FAIL / {gcounts['NOT_RUN']} NOT_RUN（PASS：{'、'.join(gate_pass)}）；叶 {lcounts['PASS']} PASS / {lcounts['FAIL']} FAIL / {lcounts['NOT_RUN']} NOT_RUN（PASS：{'、'.join(pass_leaves)}）。"},
        {"level": "warn", "text": "C3 统一交互探针 107 项与 ORDER 11 项、旧 run29 行为清单、规则验收、独立静态检查、与参考图的 SSIM 对照均未在 494cd0d5 上重跑，按严格口径一律 NOT_RUN 0；C2 已跑门禁全 0 FAIL，但固定门槛要求的规则验收与静态检查缺位，不改判 PASS。"},
        {"level": "warn", "text": "画面与音频（A1/A3/A4/A5/A7、B1–B6）未在新默认取得可计分证据（NOT_RUN 0）；全量 9,487 帧遍历（E1a/E4）、逐像素全片与连续播放（E1b）、音画全链对拍与听感签章（E2/E3）未测。"},
    ]
    j["boundaries"] = [
        {"misread": f"「指数 {total:.2f}」= 接近完成", "reality": "指数是证据强度加权和，不是完成度、不是通过率；本次仅性能与清单类 5 叶计分，画面 0、音频 0、行为 0（均未在新默认计分）。"},
        {"misread": "「指数降了」= 产品变差", "reality": f"v2.18→v2.19 变化来自默认换代后的同口径重计：D1 用 5 次运行的中位数 {med_td} ms（v2.18 为 6 次中位 7.0765 ms），D2 在 5 次运行上 PASS；不代表 R42 合并候选性能回退或提升。R42 报告与复测报告如实记录重负载配对中两臂同时掉帧、个别配对有差异，来源未确认。"},
        {"misread": "「D4/D5 PASS」= 性能已签收", "reality": f"仅 5 次无头 Chrome（GPU 可用）运行；D6 真机/多浏览器签章与 D7 golden 未测。硬门整体仍 {gcounts['PASS']} PASS / {gcounts['FAIL']} FAIL / {gcounts['NOT_RUN']} NOT_RUN，不可签收。"},
        {"misread": "「D2 10:43 仍是 NOT_RUN」", "reality": f"10:43 初版因可用运行只有 2 次 < 5 记 NOT_RUN 0；11:22 复测 3 次落盘后 N=5，每次运行每 6 s 窗口绘制最低 {min(bins_min)} 次 ≥ 60，按同一门槛重评 PASS 1.0（门槛未改）。"},
        {"misread": "「C3/C1 仍为 0」= 产品回归", "reality": "C3 统一探针 107 项 / ORDER 11 项与 run29 清单未在 494cd0d5 上重跑，按 AGENTS §9 未在新默认计分记 NOT_RUN 0；不代表新默认行为回退，待重跑后可重评。"},
        {"misread": "「C2 已跑门禁全过」= C2 PASS", "reality": "固定门槛写明 smoke、规则验收、专项检查、静态检查均 0 FAIL；本轮仍缺规则验收与独立静态检查，条件未完全满足，按严格口径 NOT_RUN 0。"},
        {"misread": "「R42 逻辑台账变化已计分」", "reality": "SP-17、HUD-F-10-03、TER-16/18、COL-22 等逻辑验收更新单独记录在 logic_consistency_r42，账本数值叶没有对应实测分，不折合分数；COL-01/TER-01 候选默认关闭，仍 CONFLICT。"},
        {"misread": "「v2.18 读数沿用」", "reality": "v2.18 全部读数只留在 boundary 作参考，不计分；当前默认 494cd0d5 的精灵队伍色、早期文明时代名、地形图层与合成文件均变化，必须在新默认重测。"},
    ]
    j["facts"] = [
        {"k": f"{total:.2f}", "t": "严格加权证据指数（v2.19，R42 新默认 494cd0d5）", "p": "含部分分；指数是证据强度，不是完成度，不可签收。"},
        {"k": "494cd0d5", "t": "R42 合并晋升后的当前默认 app.js（418,276B；css 868f40f1 / index 68584084 / colorcompose.js 3f190494 / server a3062f4e）", "p": "新增 colorcompose.js（统一全屏合成候选，默认关闭 ?compose=1 才开）；队伍色 alpha、早期文明时代名、地形图层全量默认开。旧默认 d5f8f71f 备份在 game-ui/work/r42/merge/backup/。"},
        {"k": f"{gcounts['PASS']} / {gcounts['FAIL']} / {gcounts['NOT_RUN']}", "t": "硬门 PASS / FAIL / NOT_RUN（22 条）", "p": f"硬门 PASS：{'、'.join(gate_pass)}；其余 {gcounts['NOT_RUN']} 条 NOT_RUN 0。叶级 PASS：{'、'.join(pass_leaves)}。"},
        {"k": f"{med_td} ms（5 次）", "t": f"R42 新默认 5 次可用运行 trueDraw {tds} ms、中位 {med_td} ms；rAF p50 16.7 ms、p90 16.7–16.8 ms", "p": "5 次无头 Chrome GPU 可用运行（合并 2 次 45 s + 复测 3 次 40 s 交替配对）；D2 在 N=5 上 PASS 1.0；真机未测。"},
        {"k": f"159 + {n_dv} = {159 + n_dv}", "t": "清单独立复核：evidence 159 条 + deliverables 3,296 条 = 3,455 条，0 不一致 / 0 缺失 / 0 未覆盖", "p": f"v219-verify-hashes.log exit 0（R43 音频晋升后重跑）；coverage {cov_live:,} 文件未覆盖 0。"},
    ]
    j["maturity"] = {"summary": (f"截至 v2.19 / R42 合并默认 494cd0d5（app.js 418,276B）。新默认有 R42 门禁（smoke 36、ctl 13、av 27、flags 18、hudfaces 9、terlayer 4、单元 16/35/14/37、18 帧抓图、清单、实服哈希、实服冒烟 36）与性能 5 次可用运行（合并 2 + 复测 3）。"
                                 f"指数 {total:.2f}/100；不可签收（硬门 {gcounts['PASS']} PASS / {gcounts['FAIL']} FAIL / {gcounts['NOT_RUN']} NOT_RUN）。画面、音频、全量遍历、听感未在新默认计分；C3/C1/C2 未在新默认取得完整门槛证据。"),
                   "meters": [{"k": "AUDIO / EVENTS", "v": "未在新默认计分（NOT_RUN 0）", "n": "R42 音频浏览器冒烟 27/27 与单元 37/37 只覆盖音量选项与界面声音链路，未含实时非静音/听感/事件对拍。"},
                              {"k": "VISUAL / UI", "v": "未在新默认计分（NOT_RUN 0）", "n": "R42 只抓图 18 帧（ok、与参考锚点帧一致；相对 R41 默认逐帧像素差 0.23–1.06%；?r42alpha=0 逐字节同），未做参考图 SSIM 对照。"},
                              {"k": "PERF", "v": "60 fps 档（5 次可用运行）", "n": f"trueDraw 中位 {med_td} ms（D1 PASS {d1_score} 部分分，5 次）；rAF p50 16.7、p90 16.7–16.8 ms（D4/D5 PASS）；activePaintRate 5 次 {min(aprs)}–{max(aprs)}（D3 PASS）；D2 在 N=5 上 PASS 1.0；真机/签章与 golden 未测。"},
                              {"k": "BEHAVIOR", "v": "门禁通过但 C2/C3/C1 未计分", "n": "smoke 36/36、ctl 13/13、av 27/27、flags 18/18、hudfaces 9/9、terlayer 4/4、实服冒烟 36/36；统一探针 107/ORDER 11 与 run29 未重跑。"},
                              {"k": "LISTENING / E2E", "v": "未在新默认计分（NOT_RUN 0）", "n": "无盲听、无全链对拍、无全片像素对比、无连续播放签章。"}],
                   "rows": [], "historical_detail_block": "v2.18 及更早读数保留在 replica-metrics-v2.18.json 与各叶 boundary，仅作参考。"}
    j["warnings"] = ["INDEX_IS_EVIDENCE_STRENGTH_NOT_COMPLETION", "NOT_A_SIGNOFF_REPORT", "SSIM_IS_NOT_PERCEPTUAL_1TO1",
                     "V2_19_ONLY_CURRENT_DEFAULT_494CD0D5_COUNTS", "D1_D3_D4_D5_FROM_5_AVAILABLE_RUNS", "D2_PASS_ON_N5_AFTER_RECHECK_INCORPORATED", "V2_19_REVISED_1122_BEFORE_NOTRUN_BY_N2",
                     "C3_C1_NOT_RERUN_ON_NEW_DEFAULT_NOT_RUN_0", "C2_GATES_PASSED_BUT_RULES_STATIC_NOT_RERUN_NOT_RUN",
                     "A1_A6_SSIM_NOT_MEASURED_ON_NEW_DEFAULT", "D1_PARTIAL_CREDIT_FOLLOWS_FIXED_FORMULA",
                     "D4_D5_PASS_HEADLESS_GPU_AVAILABLE_CHROME_ONLY", "AUDIO_NOT_MEASURED_ON_NEW_DEFAULT", "FULL_9487_TOUR_NOT_RERUN", "R43_AUDIO_PROMOTION_1133_HASH_PIN_REFRESHED_MUS17_LOGGED_AUDIO_LEAVES_STILL_NOT_RUN",
                     "NO_TRUE_DEVICE_GPU_SIGNOFF", "OLD_DEFAULT_READINGS_REFERENCE_ONLY", "R42_LOGIC_LEDGER_UPDATES_NOT_SCORED_AS_NUMERIC_LEAVES"]
    j["need_refresh"] = ["已完成（R42 默认 494cd0d5）：R42 门禁 smoke 36/36、ctl 13/13、av 27/27、flags 18/18、hudfaces 9/9、terlayer 4/4、单元 16/35/14/37、18 帧抓图 18/18、哈希清单 exit 0、实服五文件哈希一致、实服冒烟 36/36；性能 5 次可用运行（合并 2 + 独立 A/B 复测 3，N≥5 达标，D2 PASS）。",
                         "未完成：C3 统一探针 107 项/ORDER 11 项、run29 行为清单、规则验收、独立静态检查的 494cd0d5 重跑（C1/C2/C3）。",
                         "未完成：与参考图的 SSIM 对照（A1/A6/A3/A4/A5/A7）。",
                         "未完成：全量 9,487 帧顺序遍历（E1a）、逐帧像素（E4）、逐像素全片与自然连续播放（E1b）。",
                         "未完成：音频实时输出与听感/事件/音画全链对拍（B1–B6、E2、E3）；真机 GPU/多浏览器签章（D6）、D7 golden 9/9；参考素材审计（E5）。",
                         "未完成：R42 逐条逻辑验收报告（逻辑台账当前只记录改动影响）。"]
    j["needs_followup"] = ["当前默认是 R42 合并版 494cd0d5（app.js 418,276B）；不要回写 dc5121da 或 2a1092c7 为当前。",
                           "性能 N≥5 已在 11:22 补齐（合并 2 + 复测 3）并在同一门槛下重评 D1–D5；后续若复测线再有有效运行，按同一门槛并入并重算中位。",
                           "补齐 494cd0d5 上的规则验收、独立静态检查与 C3 统一探针 107 项 / ORDER 11 项、run29 清单，使 C2、C3、C1 可重评（v2.18 中三叶合计 9.27 分因未重跑归 0；不是产品回归）。",
                           "补 18 帧与参考图的 SSIM 对照（A1/A6），以及统计页 5 页重拍与字形专项（A3/A4/A5）、动态层（A7）。",
                           "性能线：5 次无头 Chrome（GPU 可用）；仍需真机/多浏览器复跑与签章（D6）、golden 9/9（D7）。",
                           "音频线：实时非静音/事件对拍/听感签章（B1–B6、E2、E3）与全量遍历（E1a/E1b/E4）仍为缺口。",
                           "逻辑线：补齐 R42 逐条逻辑验收报告；COL-01/TER-01 统一合成候选未证输入保持关闭。"]

    j["method"]["version_note"] = ("v2.19：固定叶权/阈值，只按当前最终默认（R42 合并版 494cd0d5）上的新证据重评；未在新默认计分记 NOT_RUN 0，旧默认读数仅参考。"
                                   f"weights/公式/33 叶/22 硬门不变。D1 连续余量分（33.3/(33.3+{med_td})={d1_ratio:.6f}）沿用，5 次可用运行（R42 合并 2 + 独立复测 3）；"
                                   "D2 在 5 次可用运行上 PASS 1.0（10:43 初版 N=2 时曾 NOT_RUN 0，11:22 复测并入后重评）；D3 沿用只按 activePaintRate ≥ 50% 判；D4/D5 实测 p50 16.7 / p90 16.7–16.8 ms → PASS；"
                                   "E6 清单 159 + 3,296 = 3,455 条 exit 0 → PASS；C2 已跑门禁全 0 FAIL 但固定门槛缺规则验收/静态检查 → NOT_RUN 0；C3/C1 未在新默认重跑 → NOT_RUN 0；A1/A6 未做参考 SSIM 对照 → NOT_RUN 0。")
    j["weights_design"] = "固定100权：画面35 / 音频25 / 状态与交互10 / 性能15 / 验收与覆盖15。叶权重与门槛沿用 v2.3–v2.18，不因结果调整。"
    rd = j["method"]["reading"]
    rd[1] = (f"v2.19 口径下，R42 新默认 494cd0d5 上的计分证据：D1（PASS，连续余量分 {d1_ratio:.6f}×4={d1_score} 部分分）、D3（PASS 1.0）、D4（PASS 5.0）、D5（PASS 1.0）、E6（PASS 0.5）——合计 {total}；"
             "D2 在 5 次可用运行上 PASS 1.0（10:43 初版 N=2 时曾 NOT_RUN 0）；C3、C1、C2、A1、A6 及其余叶均 NOT_RUN 0。")
    rd[2] = "未测 / 未在新默认计分 / 旧快照 / old-default 读数 / opt-in / lab 一律 0 分。指数含部分分，是证据强度，不是完成度、不是通过率。"
    rd[-1] = ("v2.19 继续严格执行 AGENTS §9：只计在当前默认 494cd0d5 上实测的证据；v2.18 及更早默认的读数一律不再计分。"
              "画面、音频、全量遍历、听感仍未在新默认计分，不可签收。")
    di = {d["id"]: d for d in j["dimensions"]}
    di["visual"]["note"] = "v2.19：画面 0.00/35（0.0%）。R42 门禁只做 18 帧抓图（18/18 ok、与参考锚点帧一致、相对 R41 默认逐帧像素差 0.23–1.06%、?r42alpha=0 逐字节同），未做参考图 SSIM 对照 → A1–A7 全部 NOT_RUN 0。"
    di["visual"]["lost_note"] = "全部画面叶未在新默认取得可计分证据（参考 SSIM 对照未做）。"
    di["audio"]["note"] = "v2.19：音频 0.00/25（0.0%）。R43 音频线晋升（11:33）后默认音频三文件刷新，R43 合并门禁：单元 72/72（Exp1）、音频单元 37/37、音频浏览器冒烟 27/27、冒烟 36/36、flags 18/18、实服 13 文件哈希一致、18 帧抓图与晋升前逐字节同；MUS-17 已接入默认（Exp1 内点 + 原版 dB 对数）。但这些只覆盖音量选项与界面声音链路，音频叶 B1–B6 要求的实时非静音/听感/事件对拍与 E2/E3 未测 → 全部仍 NOT_RUN 0。"
    di["audio"]["lost_note"] = "全部音频叶 0 分：新默认未测实时音频与听感。"
    di["behavior"]["note"] = "v2.19：状态与交互 0.00/10（0.0%）。R42 门禁实测 smoke 36/36、ctl 13/13、av 27/27、flags 18/18、hudfaces 9/9、terlayer 4/4 全 0 FAIL，但 C2 缺规则验收/静态检查未过固定门槛；C3 统一探针 107/ORDER 11 与 C1 run29 清单未在新默认重跑 → 三叶均 NOT_RUN 0（v2.18 的 6.27 分随默认更换归 0；非产品回归）。"
    di["behavior"]["lost_note"] = "C1/C2/C3 未在新默认取得完整门槛证据；不等于行为回退或保真通过。"
    di["performance"]["note"] = f"v2.19：性能 {di['performance']['score']:.2f}/15（{di['performance']['percent_display']}）。D1 PASS 得 {d1_score}（中位 {med_td} ms，5 次可用运行，连续余量分）；D3/D4/D5 PASS（各 1.0 / 5.0 / 1.0）；D2 在 5 次可用运行上 PASS 1.0（10:43 初版 N=2 时曾记 NOT_RUN 0）；D6 真机签章、D7 golden 未测。"
    di["performance"]["lost_note"] = "D1 按余量公式只给部分分；D6 真机/签章、D7 golden 未测。"
    di["acceptance"]["note"] = f"v2.19：验收与覆盖 0.50/15（3.3%）。E6 PASS 0.5（清单 159 + {n_dv} = {159 + n_dv} 条 exit 0）；E1a/E1b/E2/E3/E4/E5 未计分。"
    di["acceptance"]["lost_note"] = "仅 E6；全量遍历、对拍、听感、签收未测。"
    for d in j["dimensions"]:
        for g in d["groups"]:
            if g.get("note") and not g["note"].startswith("【v2.18 及更早读数"):
                g["note"] = "【v2.18 及更早读数：仅参考、v2.19 不计分】" + g["note"]
            g["tables"] = []
    di["performance"]["intro"] = (f"把主线程 JS 预算与帧间隔分开。R42 新默认 494cd0d5 在无头 Chrome（GPU 可用）5 次可用运行：trueDraw 中位 {med_td} ms（{tds[0]:.3f} / {tds[1]:.3f} / {tds[2]:.3f} / {tds[3]:.3f} / {tds[4]:.3f}；D1 PASS 部分分 {d1_score}）、rAF p50 16.7 / p90 16.7–16.8 ms（D4/D5 PASS）、"
        f"activePaintRate 5 次 {min(aprs)}–{max(aprs)}（D3 PASS）。D2 在 N=5 上 PASS 1.0（每次运行每 6 s 窗口绘制最低 {min(bins_min)} 次 ≥ 60）。真机 / 多浏览器签章与 golden 未测。")
    for g in di["performance"]["groups"]:
        if g["id"] == "js":
            g["intro"] = (f"R42 新默认 494cd0d5 实测：5 次可用运行（R42 合并门禁 r42-merge-new-r1/r2，45 s；独立 A/B 复测 r42-recheck-new-r1/2/3，40 s；均 headless、GPU 可用、1920×1080）trueDraw {tds} ms，中位 {med_td} ms，"
                          f"每 6 s 窗口绘制最低 {min(bins_min)} 次、activePaintRate {aprs}；D1 按 v2.13 起同一连续余量公式给部分分（N=5）；D2 在 N=5 上 PASS 1.0。")
        if g["id"] == "pacing":
            g["intro"] = f"rAF 实际间隔决定体感流畅度：R42 新默认 494cd0d5 的 5 次可用运行 p50 均为 16.7 ms、p90 为 {p90s} ms（约 60 fps 档），D4/D5 PASS；仅无头 Chrome（GPU 可用）且 N=5，真机未测。"
    for g in di["visual"]["groups"]:
        if g["id"] == "stats":
            g["intro"] = "终局统计五页与提示条字形：本轮未在 494cd0d5 上重拍或做 SSIM 对照 → 不计分 NOT_RUN 0（历史读数见各叶 boundary，仅参考）。"
    di["behavior"]["intro"] = ("维度回答：界面状态是否在正确的时机、以正确的行为发生。v2.19 严格口径：R42 新默认 494cd0d5 上实跑的门禁全 0 FAIL，"
        "但 C1（旧 run29 清单）、C2（规则验收与独立静态检查缺位）、C3（统一探针 107 项 / ORDER 11 项）均未取得完整门槛证据 → 三叶均 NOT_RUN 0。")
    for g in di["behavior"]["groups"]:
        if g["id"] == "func":
            g["intro"] = "旧 run29 行为清单（49 项）未在 494cd0d5 上重跑 → C1 NOT_RUN 0；v2.18 及更早读数仅作参考。"
        if g["id"] == "smoke":
            g["intro"] = ("默认入口 smoke 与静态检查：R42 门禁在 494cd0d5 上实跑全 0 FAIL（smoke 36/36、ctl 13/13、av 27/27、flags 18/18、hudfaces 9/9、terlayer 4/4、实服冒烟 36/36），"
                          "但规则验收与独立静态检查未重跑，C2 记 NOT_RUN 0。")
    di["acceptance"]["intro"] = ("回答：证据覆盖了多少参考、多少帧，以及是否形成了可签收的证据链。v2.19 严格口径：仅 E6 完整性清单计分（0.50）；"
        "全量 9,487 帧遍历、逐像素 / 连续播放、音画全链对拍与签收均未在新默认取得可计分证据。")
    for g in di["acceptance"]["groups"]:
        if g["id"] == "afunc":
            g["intro"] = f"v2.19：仅 E6 清单完整性 PASS（159 + {n_dv} = {159 + n_dv} 条 exit 0）；E1a/E1b/E2/E3/E4/E5 未在新默认取得可计分证据 → NOT_RUN 0。"
    for d in j["dimensions"]:
        j[d["id"]] = deepcopy(d)

    # outputs/integrity
    j["outputs"] = {"json": "replica-metrics-v2.19.json", "markdown": "../../game-ui/work/r43/ledger-v219/REPORT.md",
                    "verify": "verify_v219.py", "audit": "v219-consistency-audit.json", "verify_hashes_log": "v219-verify-hashes.log",
                    "input_overlay_json": "replica-metrics-v2.18.json", "apply_script": "apply_r43_overlay_v219.py",
                    "brief_report": "game-ui/work/r43/ledger-v219/REPORT.md"}
    th_old = json.loads(SRC.read_text())
    old_leaf = {x["id"]: x for d in th_old["dimensions"] for g in d["groups"] for x in g["leaves"]}
    th_changes = {k: {"before": old_leaf[k].get("threshold"), "after": leaves[k].get("threshold")} for k in leaves if old_leaf[k].get("threshold") != leaves[k].get("threshold")}
    old_w = {k: old_leaf[k]["weight"] for k in leaves}
    w_changes = {k: {"before": old_w[k], "after": leaves[k]["weight"]} for k in leaves if old_w[k] != leaves[k]["weight"]}
    th_orig_changes = {k: (old_leaf[k].get("threshold_origin"), leaves[k].get("threshold_origin")) for k in leaves if old_leaf[k].get("threshold_origin") != leaves[k].get("threshold_origin")}
    assert not th_changes and not w_changes and not th_orig_changes
    j["integrity"] = {"note": ("v2.19 = strict re-count overlay on immutable replica-metrics-v2.18.json for the R42 promoted default 494cd0d5. Weights, formulas, 33 leaves / 22 gates unchanged; no threshold changed. "
                               "Only evidence measured on the current default bytes counts: R42 merge gate on 494cd0d5 (smoke 36/36, ctl 13/13, av 27/27, flags 18/18, hudfaces 9/9, terlayer 4/4, units 16/35/14/37, capture 18 frames, hash manifests 159 + 3,296 = 3,455, live hashes) and 5 usable performance runs (r42-merge-new-r1/r2, 45 s; independent A/B recheck r42-recheck-new-r1/2/3, 40 s, work/r42/perf-recheck). "
                               "D1 PASS with fixed continuous margin formula on N=5 (median 7.245 ms); D3/D4/D5 PASS on N=5; D2 PASS 1.0 on N=5 (10:43 first issue had N=2 and scored D2 NOT_RUN 0; revised 11:22 when the 3 recheck runs landed, same threshold); E6 PASS on 3,455 entries. C3/C1 not rerun -> NOT_RUN 0; C2 gates all 0 FAIL but rules/static not rerun -> NOT_RUN 0; A1/A6 no SSIM comparison -> NOT_RUN 0; all other old readings kept in boundary only. R42 logic ledger updates recorded separately, not scored as numeric leaves."),
                       "generated_at": stamp.isoformat(), "parent_sha256": parent_sha, "parent_ledger": "replica-metrics-v2.18.json",
                       "changed_leaves": sorted({c["leaf"] for c in changed_fields}), "changed_fields": changed_fields,
                       "score_before": old_index, "score_after": total, "weights_before_after_unchanged": True, "threshold_changes": th_changes,
                       "state_changes": {k: {"before": old_states[k], "after": leaves[k]["state"]} for k in sorted(old_states) if old_states[k] != leaves[k]["state"]},
                       "score_changes": {k: {"before": old_scores[k], "after": leaves[k]["score"]} for k in sorted(old_scores) if abs(old_scores[k] - leaves[k]["score"]) > 1e-9}}
    refreshed = []
    for sd in j["sources"]:
        if isinstance(sd, dict) and sd.get("exists"):
            pp = PLAYBACK / sd["path"]
            if pp.exists() and pp.is_file():
                hh = sha256(pp); bb = pp.stat().st_size
                if sd.get("sha256") != hh or sd.get("bytes") != bb:
                    refreshed.append({"path": sd["path"], "sha256_before": sd.get("sha256"), "sha256_after": hh})
                    sd["sha256"] = hh; sd["sha256_short"] = hh[:16]; sd["bytes"] = bb; sd["mtime"] = mtime_str(pp)
    j["integrity"]["sources_refreshed"] = refreshed
    j["integrity"]["hash_manifest_refresh"] = {"evidence_entries": 159, "deliverables_entries": n_dv, "checked_total": 159 + n_dv,
                                               "bad": 0, "missing": 0, "uncovered_nonwork": 0, "verify_log": "engine-spec/metrics/v219-verify-hashes.log",
                                               "verify_log_sha256": vh_sha, "new_sha256sums_sha256": shasums, "new_deliverables_sha256": deliv,
                                               "coverage_files": cov_live, "previous_manifests_v218": {"evidence_entries": 159, "deliverables_entries": 3295, "checked_total": 3454},
                                               "previous_manifests_v219_1124": {"sha256sums_sha256": "02c0bb5bab1c87867a4304104490e388249fcac32adef0266b41d70c6ac548a3", "deliverables_sha256": "eecf4b384cfa7c47f9a49a1caa3b376862fa42ce0683422e5e58724dcfca5782", "coverage_files": 110660}}

    # R43 audio promotion evidence
    R43A = W + "r43/merge-audio/"
    a_av = json.loads((PLAYBACK / (R43A + "results/r43-merge-av.json")).read_text())
    a_sm = json.loads((PLAYBACK / (R43A + "results/r43-merge-smoke.json")).read_text())
    a_fl = json.loads((PLAYBACK / (R43A + "results/r43-merge-flags.json")).read_text())
    a_ls = json.loads((PLAYBACK / (R43A + "results/r43-merge-smoke-live.json")).read_text())
    a_e1 = json.loads((PLAYBACK / (R43A + "results/r43-merge-unit-exp1.json")).read_text())
    a_ua = json.loads((PLAYBACK / (R43A + "results/unit-audio-r43.json")).read_text())
    a_lv = json.loads((PLAYBACK / (R43A + "results/r43-merge-live-after.json")).read_text())
    a_px = json.loads((PLAYBACK / (R43A + "results/r43-merge-pixdiff18.json")).read_text())
    assert a_av.get("ok") is True and len(a_av["checks"]) == 27 and all(c.get("ok") for c in a_av["checks"]), "r43 av"
    assert a_sm.get("ok") is True and len(a_sm["checks"]) == 36 and all(c.get("ok") for c in a_sm["checks"]), "r43 smoke"
    assert a_fl.get("ok") is True and len(a_fl["checks"]) == 18 and all(c.get("ok") for c in a_fl["checks"]), "r43 flags"
    assert a_ls.get("ok") is True and len(a_ls["checks"]) == 36 and all(c.get("ok") for c in a_ls["checks"]), "r43 live smoke"
    assert a_e1.get("ok") is True and a_e1.get("pass") == a_e1.get("total") == 72, "r43 unit exp1"
    assert a_ua.get("ok") is True and a_ua.get("pass") == a_ua.get("total") == 37, "r43 unit audio"
    assert a_lv.get("ok") is True and len(a_lv["files"]) == 13 and all(v.get("match") is True for v in a_lv["files"].values()), "r43 live"
    for fn, h in (("audio-music.js", AUDIO_MUSIC), ("audio-game-music.js", AUDIOGM), ("audio-volume.js", AUDIOVOL)):
        assert a_lv["files"][fn]["sha256_served"] == h and a_lv["files"][fn]["sha256_disk"] == h, fn
    assert a_px["summary"]["frames"] == 18 and a_px["summary"]["byteIdenticalFrames"] == 18, "r43 pixdiff"
    assert (PLAYBACK / (R43A + "PROMOTION.md")).exists() and (PLAYBACK / (R43A + "MERGE.md")).exists()

    # sources registration
    new_src = [(R42 + "r42-merge-smoke.json", "R42 冒烟 36/36（494cd0d5）"), (R42 + "r42-merge-ctl.json", "R42 交互探针 13/13（494cd0d5）"),
               (R42 + "r42-merge-av.json", "R42 音频浏览器冒烟 27/27（494cd0d5）"), (R42 + "r42-merge-flags.json", "R42 开关/回退矩阵 18/18（494cd0d5）"),
               (R42 + "r42-merge-hudfaces.json", "R42 界面人脸 9/9（494cd0d5）"), (R42 + "r42-merge-terlayer.json", "R42 地形图层 4/4（494cd0d5）"),
               (R42 + "r42-merge-capture.json", "R42 18 帧抓图（cand+base 36 条）"), (R42 + "r42-merge-capture-alpha0.json", "R42 ?r42alpha=0 抓图"),
               (R42 + "pixdiff18-merge.json", "R42 候选相对 R41 默认 18 帧像素差 0.23–1.06%"), (R42 + "cmp18-alpha0-off.json", "R42 ?r42alpha=0 18 帧与 R41 默认逐字节同"),
               (R42 + "r42-merge-unit-audio.json", "R42 音频单元 37/37"), (R42 + "r42-merge-unit-agebar.json", "R42 时代条单元 16/16"),
               (R42 + "r42-merge-unit-ageera.json", "R42 时代名单元 35/35"), (R42 + "r42-merge-unit-counters.json", "R42 资源条单元 14/14"),
               (R42 + "r42-merge-smoke-live.json", "R42 晋升后实服冒烟 36/36"), (R42 + "r42-merge-live-after.json", "R42 实服 54420 五文件哈希一致"),
               ("engine-spec/metrics/v219-verify-hashes.log", "v2.19 verify-hashes 独立复核（exit0；159 + 3,296 = 3,455 条）"),
               ("game-ui/evidence/SHA256SUMS", "证据哈希清单（R42 晋升后）"), ("game-ui/evidence/deliverables-sha256.txt", "交付物哈希清单（R42 晋升后：3,296 条）"),
               (W + "r42/merge/PROMOTION.md", "R42 合并晋升记录（09:48–09:52）"), (W + "r42/merge/MERGE.md", "R42 合并报告（门禁、像素差、性能 A/B）"),
               (W + "r42/merge/cand/app.js", "R42 合并候选快照 app.js（= public 当前 494cd0d5）"),
               (W + "r42/merge/backup/app.d5f8f71f.pre-r42.js", "R42 晋升前默认 app.js（d5f8f71f，对照臂）")]
    for nm in perf_files:
        new_src.append((R42 + f"{nm}.json", "R42 合并候选性能运行记录（494cd0d5，45 s）"))
    for nm in rck_files:
        new_src.append((RCK + f"{nm}.json", "R42 性能独立 A/B 复测 candidate 臂运行记录（494cd0d5，40 s；11:11–11:17）"))
    for nm in rck_base_files:
        new_src.append((RCK + f"{nm}.json", "R42 性能独立 A/B 复测 baseline 臂运行记录（d5f8f71f，40 s；仅对照不计分）"))
    new_src.append((W + "r42/perf-recheck/results/bench-ab-summary.json", "R42 复测线 A/B 汇总（3 对交替；wallFps、配对差、有效臂判定）"))
    new_src.append((W + "r42/perf-recheck/REPORT.md", "R42 复测线报告（有效臂、无睡眠事件、主机负载说明）"))
    for rel, role in ((R43A + "PROMOTION.md", "R43 音频线晋升记录（11:26–11:33；三文件哈希）"), (R43A + "MERGE.md", "R43 音频线合并报告（门禁、像素差、哈希清单）"),
                      (R43A + "results/r43-merge-av.json", "R43 音频浏览器冒烟 27/27（新默认音频三文件）"), (R43A + "results/r43-merge-smoke.json", "R43 冒烟 36/36"),
                      (R43A + "results/r43-merge-flags.json", "R43 开关/回退矩阵 18/18"), (R43A + "results/r43-merge-smoke-live.json", "R43 晋升后实服冒烟 36/36"),
                      (R43A + "results/r43-merge-live-after.json", "R43 实服 54420 13 文件哈希一致（含三新音频文件）"), (R43A + "results/r43-merge-unit-exp1.json", "R43 Exp1 单元 72/72"),
                      (R43A + "results/unit-audio-r43.json", "R43 音频单元 37/37（适配版）"), (R43A + "results/r43-merge-unit-agebar.json", "R43 时代条单元 16/16"),
                      (R43A + "results/r43-merge-unit-counters.json", "R43 资源条单元 14/14"), (R43A + "results/r43-merge-pixdiff18.json", "R43 18 帧抓图与晋升前逐字节同（byteIdenticalFrames 18）"),
                      (W + "r43/audio-exp1/REPORT.md", "R43 音频 Exp1 候选报告（曲线与 dB 换算依据、数值核对、门禁）")):
        new_src.append((rel, role))
    for nm in base_files:
        new_src.append((R42 + f"{nm}.json", "R42 性能基线臂运行记录（d5f8f71f，仅对照不计分）"))
    have = {x["path"] if isinstance(x, dict) else x for x in j["sources"]}
    for rel, role in new_src:
        p = PLAYBACK / rel
        assert p.exists(), rel
        if rel in have:
            for s in j["sources"]:
                if isinstance(s, dict) and s.get("path") == rel: s["role"] = role
            continue
        h = sha256(p)
        j["sources"].append({"path": rel, "exists": True, "sha256": h, "sha256_short": h[:16], "bytes": p.stat().st_size, "mtime": mtime_str(p), "role": role})
        have.add(rel)
    for d in j["dimensions"]:
        for g in d["groups"]:
            for x in g["leaves"]:
                seen = []
                for s in x.get("source", []):
                    if s not in seen: seen.append(s)
                x["source"] = seen
    for gate in j["gates"]["items"]:
        gate["source"] = deepcopy(leaves[gate["leaf"]]["source"])
    for d in j["dimensions"]:
        j[d["id"]] = deepcopy(d)

    # delta table
    j["score_delta_table_history_v218"] = j.get("score_delta_table")
    j["score_delta_table"] = [{"dimension": d["name"], "v2_18_score": f"{old_dim[d['id']]:.2f}", "v2_19_score": d["score_display"], "changed": abs(d["score"] - old_dim[d["id"]]) > 1e-9} for d in j["dimensions"]]
    j["score_delta_table"].append({"dimension": "合计", "v2_18_score": f"{old_index:.2f}", "v2_19_score": idx["score_display"], "changed": True})

    j["revision_notes"].append({"version": "v2.19", "time": time_str,
        "change": (f"v2.19 严格重计（AGENTS §9）：当前默认换为 R42 合并版 494cd0d5（app.js 418,276B；index 68584084；新增 colorcompose.js 3f190494；server a3062f4e 白名单加 /colorcompose.js；css/colorlight 未变）。"
                   f"默认升级：队伍色 alpha（?r42alpha=0 回退）、早期文明时代名（?ageera=0 回退）、地形图层类型全量（?terlayer=0 回退）；统一全屏合成默认关闭（?compose=1 才开）。"
                   f"依 R42 门禁与性能 5 次可用运行计分（R42 合并 2 + 独立 A/B 复测 3）：D1 PASS {d1_score}（中位 {med_td} ms，N=5）、D2 1.0、D3 1.0、D4 5.0、D5 1.0、E6 0.5；其余未在新默认重测记 NOT_RUN 0。"
                   f"10:43 初版仅 N=2 时指数 10.67、D2 记 NOT_RUN 0；11:22 复测 3 次落盘后重评 N=5，D2 转 PASS 1.0，指数 {total:.2f}；门槛与权重未改。"
                   f"指数 {old_index:.2f} → {total:.2f}。另记逻辑台账更新：SP-17 冲突→已接入（未做逐像素精确对比）、HUD-F-10-03 缺失→已接入（HUD-F-10-04 仍缺）、TER-16/18 图层类型全量完成、COL-22 19 套预设 0 差异；COL-01/TER-01 候选默认关闭仍 CONFLICT；MUS-17/20、VOI-04 只有证据未接默认；CTL-07/10/11 未变。这些逻辑结论单独记入 logic_consistency_r42，不折合数值叶分。")})

    j["revision_notes"].append({"version": "v2.19", "time": time_str,
        "change": ("11:33 R43 音频线晋升后的哈希钉刷新与逻辑台账更新（不改变数值叶）：默认音频三文件换为 audio-music.js 7f28509e9866c342…（16,073B，逻辑：Exp1 float32 内点求值 + 原版 dB 对数换算）、"
                   "audio-game-music.js 82b0f20ed14e…（23,454B，仅注释）、audio-volume.js 599f8baf82dd…（10,781B，仅注释）；app.js 494cd0d5、index.html 68584084、colorcompose.js 3f190494、colorlight.js 8a22c920、app.css 868f40f1、server.mjs a3062f4e 均未变。"
                   "据此刷新 production_default 与 freshness 的默认哈希钉，并重跑哈希清单复核（159 + 3,296 = 3,455 条，exit 0）与 verify_v219.py。"
                   "逻辑台账 MUS-17 由「证据级」改为「已接入」（Exp1 + dB 对数换算，默认开）；边界保留：未做运行期实测（实时非静音/事件对拍）与听感签章，B1–B6、E2/E3 仍 NOT_RUN 0。"
                   "音频叶按原规则逐条核对后仍全部 0：R43 门禁只覆盖音量选项与界面声音链路/开关/哈希，不满足实时非静音或听感/事件对拍门槛。指数不变 11.79。")})

    DST.write_text(json.dumps(j, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({"out": str(DST), "score": total, "display": idx["score_display"], "dimensions": {d["id"]: d["score"] for d in j["dimensions"]},
                      "leaves": lcounts, "gates": gcounts, "states": {k: leaves[k]["state"] for k in sorted(leaves) if leaves[k]["state"] != "NOT_RUN"},
                      "d1_ratio": d1_ratio, "med_td": med_td, "sources": len(j["sources"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
