#!/usr/bin/env python3
"""Independent consistency + source audit for replica-metrics-v2.19.json (R42 default 494cd0d5)."""
import hashlib, json, sys
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
PLAYBACK = HERE.parent.parent
PUB = PLAYBACK / "game-ui/public"
J = json.loads((HERE / "replica-metrics-v2.19.json").read_text())
P = json.loads((HERE / "replica-metrics-v2.18.json").read_text())
R42 = "game-ui/work/r42/merge/results/"
checks = []


def check(name, cond, detail=None):
    checks.append({"name": name, "ok": bool(cond), "detail": detail if not cond else None})
    if not cond:
        print("FAIL:", name, detail)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def wd(rel):
    return PLAYBACK / rel


APP = "494cd0d57120b459af3a37ed10ee397c0f7a6f403044ff216eb4a2f5d191a8ef"
CSS = "868f40f1c0d7f4b9e770a0aa8fe4a923e070c1b0158c9c5c3eeea0ac5b3074a3"
INDEX = "68584084ddc37b849bf687b752cf121672d6ed5a2c32d94fc95c3258e9dd245a"
COLOR = "8a22c920201ddb16a71c67c3925e6025a656be2220b73965a6d4a8a3be126d81"
COMPOSE = "3f1904942b9e305ca88bd8b19da4e6f25f7a3803e6e65e5f0ffa61e8df15d856"
UIFONTS = "10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b"
AUDIO_MUSIC = "7f28509e9866c3427ee658752ffba6deb4ccd62a8801061353c2fc3cf97309f8"
AUDIOGM = "82b0f20ed14edb54e9483550c8ae579a2d16c236d1aeff52aa53ad3b4ee0cdd3"
AUDIOVOL = "599f8baf82ddbd82e84a3259f41e5857266c84bfa2850c9be964dd450751371d"
AUDIOUI = "b6b728dbcef883169b35dd26065c5313f7931debbe7f19b0756d9e9ffc7b722c"
AUDIOVOICE = "ba5b8f1cb4a4ff0e1ce10f0dbeb173b4e33ae77bb721c55527520e6f48727351"
OPTIONS = "ebb508e631f1c7e6bc29bcfa1756dbf6c829b103482189cf030d6be6f4d43ce1"
SERVER = "a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f"
PRE = "d5f8f71ff869441d9f5de3d469024d8b34ecd1707f931d0e721b44680c04e4f7"
PARENT_SHA = "10aa6e83d8e9ed7f10e6e692e78dfa879b6d17dd38452c709c90be1f950a93fb"

for fn, h in (("app.js", APP), ("app.css", CSS), ("index.html", INDEX), ("colorlight.js", COLOR),
              ("colorcompose.js", COMPOSE), ("ui-fonts.js", UIFONTS), ("audio-music.js", AUDIO_MUSIC), ("audio-game-music.js", AUDIOGM),
              ("audio-volume.js", AUDIOVOL), ("audio-ui-sounds.js", AUDIOUI), ("audio-voice.js", AUDIOVOICE),
              ("mainmenu/options/options.js", OPTIONS)):
    check(f"default {fn} hash", sha(PUB / fn) == h)
check("default server.mjs hash", sha(PLAYBACK / "game-ui/server.mjs") == SERVER)
check("pre-R42 backup app hash", sha(wd("game-ui/work/r42/merge/backup/app.d5f8f71f.pre-r42.js")) == PRE)

pd = J["production_default"]
check("pd app", pd["app_js_sha256"] == APP and pd["app_js_bytes"] == 418276)
check("pd css", pd["app_css_sha256"] == CSS and pd["app_css_bytes"] == 29308)
check("pd index", pd["index_html_sha256"] == INDEX and pd["index_html_bytes"] == 21839)
check("pd server", pd["server_mjs_sha256"] == SERVER and pd["server_mjs_bytes"] == 20432)
check("pd colorlight", pd.get("colorlight_js_sha256") == COLOR and pd.get("colorlight_js_bytes") == 32653)
check("pd colorcompose", pd.get("colorcompose_js_sha256") == COMPOSE and pd.get("colorcompose_js_bytes") == 15618)
check("pd audiomusic", pd.get("audio_music_js_sha256") == AUDIO_MUSIC and pd.get("audio_music_js_bytes") == 16073)
check("pd audiogm", pd.get("audio_game_music_js_sha256") == AUDIOGM and pd.get("audio_game_music_js_bytes") == 23454)
check("pd audiovol", pd.get("audio_volume_js_sha256") == AUDIOVOL and pd.get("audio_volume_js_bytes") == 10781)
check("pd audioui", pd.get("audio_ui_sounds_js_sha256") == AUDIOUI and pd.get("audio_ui_sounds_js_bytes") == 16747)
check("pd audiovoice", pd.get("audio_voice_js_sha256") == AUDIOVOICE and pd.get("audio_voice_js_bytes") == 21332)
check("pd options", pd.get("mainmenu_options_js_sha256") == OPTIONS and pd.get("mainmenu_options_js_bytes") == 46929)

check("parent ledger hash", sha(HERE / "replica-metrics-v2.18.json") == J["integrity"]["parent_sha256"] == PARENT_SHA)
leaves = {x["id"]: x for d in J["dimensions"] for g in d["groups"] for x in g["leaves"]}
pl = {x["id"]: x for d in P["dimensions"] for g in d["groups"] for x in g["leaves"]}
check("33 leaves", len(leaves) == 33)
check("22 gates", len(J["gates"]["items"]) == 22)
check("leaf ids same as v2.18", set(leaves) == set(pl))
check("gate ids same", [g["id"] for g in J["gates"]["items"]] == [g["id"] for g in P["gates"]["items"]])
check("weights unchanged", all(leaves[k]["weight"] == pl[k]["weight"] for k in leaves))
check("thresholds unchanged", all(leaves[k].get("threshold") == pl[k].get("threshold") for k in leaves))
check("threshold_origin unchanged", all(leaves[k].get("threshold_origin") == pl[k].get("threshold_origin") for k in leaves))
check("threshold_changes empty", J["integrity"]["threshold_changes"] == {})
check("weights_before_after_unchanged", J["integrity"]["weights_before_after_unchanged"] is True)
check("dimension weights", [d["weight"] for d in J["dimensions"]] == [35, 25, 10, 15, 15])
for k, x in leaves.items():
    check(f"{k} score=weight*ratio", abs(x["score"] - round(x["weight"] * x["ratio"], 6)) < 1e-9, (x["score"], x["weight"] * x["ratio"]))
    check(f"{k} ratio in [0,1]", 0 <= x["ratio"] <= 1)
    if x["state"] == "NOT_RUN":
        check(f"{k} NOT_RUN ratio 0", x["ratio"] == 0 and x["score"] == 0)
    check(f"{k} boundary has v2.18 marker", "v2.18 旧默认 dc5121da 读数" in x.get("boundary", ""))
for d in J["dimensions"]:
    s = round(sum(g["score"] for g in d["groups"]), 6)
    check(f"dim {d['id']}=sum groups", abs(d["score"] - s) < 1e-9)
    check(f"dim {d['id']}=sum leaves", abs(d["score"] - sum(x["score"] for g in d["groups"] for x in g["leaves"])) < 1e-9)
    check(f"dim {d['id']} percent", abs(d["percent"] - d["score"] / d["weight"] * 100) < 1e-9)
total = round(sum(d["score"] for d in J["dimensions"]), 6)
check("index=sum dims", abs(J["index"]["score"] - total) < 1e-9, (J["index"]["score"], total))
check("index display", J["index"]["score_display"] == f"{total:.2f}")
for k in ("visual", "audio", "behavior", "performance", "acceptance"):
    check(f"copied dim {k}", J[k]["score"] == next(d["score"] for d in J["dimensions"] if d["id"] == k))
for it in J["gates"]["items"]:
    l = leaves[it["leaf"]]
    for f in ("name", "state", "measured", "threshold", "threshold_origin", "source", "weight"):
        check(f"gate {it['id']} {f} mirrors leaf", it[f] == l.get(f))
gs = Counter(x["state"] for x in J["gates"]["items"]); ls = Counter(x["state"] for x in leaves.values())
check("gate summary", J["gates"]["summary"] == {"PASS": gs["PASS"], "FAIL": gs["FAIL"], "NOT_RUN": gs["NOT_RUN"], "total": 22}, J["gates"]["summary"])
check("leaf states 6/0/27", (ls.get("PASS", 0), ls.get("FAIL", 0), ls.get("NOT_RUN", 0)) == (6, 0, 27), dict(ls))
check("gate states 4/0/18", (gs.get("PASS", 0), gs.get("FAIL", 0), gs.get("NOT_RUN", 0)) == (4, 0, 18), dict(gs))
exp = {"D1", "D2", "D3", "D4", "D5", "E6"}
check("expected PASS leaves", all(leaves[k]["state"] == "PASS" for k in exp))
check("all others NOT_RUN", all(leaves[k]["state"] == "NOT_RUN" and leaves[k]["ratio"] == 0 and leaves[k]["score"] == 0 for k in leaves if k not in exp))
check("gate PASS set", {g["leaf"] for g in J["gates"]["items"] if g["state"] == "PASS"} == {"D1", "D4", "D5", "E6"})
check("D2 PASS 1.0 on N=5", leaves["D2"]["state"] == "PASS" and leaves["D2"]["ratio"] == 1.0 and leaves["D2"]["score"] == 1.0)
r1 = 33.3 / (33.3 + 7.245)
check("D1 ratio", abs(leaves["D1"]["ratio"] - r1) < 1e-9, leaves["D1"]["ratio"])
check("D1 score", abs(leaves["D1"]["score"] - round(4 * r1, 6)) < 1e-9, leaves["D1"]["score"])
for k in ("D2", "D3", "D4", "D5", "E6"):
    check(f"{k} PASS ratio 1", leaves[k]["state"] == "PASS" and leaves[k]["ratio"] == 1.0)
exp_total = round(round(4 * r1, 6) + 1.0 + 1.0 + 5.0 + 1.0 + 0.5, 6)
check("expected total", abs(total - exp_total) < 1e-9, (total, exp_total))
check("delta vs v2.18", abs(J["index"]["delta_vs_v2_18"] - (total - P["index"]["score"])) < 1e-9)
check("history v218 kept", "score_delta_table_history_v218" in J and J["score_delta_table_history_v218"] == P["score_delta_table"])
check("v2.18 score unchanged", P["index"]["score"] == 11.798949)
check("signoff false", J["status"]["signoff"] is False and J["index"]["is_completion"] is False and J["index"]["is_official_pass_rate"] is False)
check("schema", J["schema"] == "aoe-replica-metrics-v2/1+r33-strict-recount-v2.19")
check("title", "494cd0d5" in J["title"] and "v2.19" in J["title"])
check("revision note v2.19", J["revision_notes"][-1]["version"] == "v2.19")
check("delta table total row", J["score_delta_table"][-1]["dimension"] == "合计" and J["score_delta_table"][-1]["v2_19_score"] == f"{total:.2f}")
check("outputs keys", all(k in J["outputs"] for k in ("json", "markdown", "verify", "audit", "verify_hashes_log", "input_overlay_json", "apply_script", "brief_report")))
check("logic ledger block", J.get("logic_consistency_r42", {}).get("updates") and len(J["logic_consistency_r42"]["updates"]) >= 6)
ch = J["integrity"]["changed_leaves"]
check("all 33 leaves re-counted", sorted(ch) == sorted(leaves), len(ch))
check("no state change vs v2.18", J["integrity"]["state_changes"] == {}, J["integrity"]["state_changes"])
check("E6 weight 0.5 ratio 1", leaves["E6"]["weight"] == 0.5 and leaves["E6"]["score"] == 0.5)

# raw R42 evidence on the promoted default
for nm, n in (("smoke", 36), ("ctl", 13), ("av", 27), ("flags", 18), ("hudfaces", 9), ("terlayer", 4)):
    x = json.loads(wd(R42 + f"r42-merge-{nm}.json").read_text())
    check(f"{nm} raw {n}/{n}", x["ok"] is True and len(x["checks"]) == n and all(c.get("ok") is True for c in x["checks"]))
    check(f"{nm} app hash", x["hashes"]["snapshot/app.js"]["sha256"] == APP)
    check(f"{nm} css hash", x["hashes"]["snapshot/app.css"]["sha256"] == CSS)
    check(f"{nm} index hash", x["hashes"]["snapshot/index.html"]["sha256"] == INDEX)
    check(f"{nm} ui-fonts hash", x["hashes"]["snapshot/ui-fonts.js"]["sha256"] == UIFONTS)
    check(f"{nm} no errors", not x.get("exceptions") and not x.get("consoleErrors") and not x.get("logErrors") and not x.get("httpErrors"))
sm = json.loads(wd(R42 + "r42-merge-smoke.json").read_text())
check("smoke served app", sm["hashes"]["served:/app.js"]["sha256"] == APP)
lv = json.loads(wd(R42 + "r42-merge-live-after.json").read_text())
check("live ok and server", lv["ok"] is True and lv["serverFile"]["sha256"] == SERVER and lv["serverFile"]["listsColorcompose"] is True)
for fn, h in (("app.js", APP), ("index.html", INDEX), ("colorcompose.js", COMPOSE), ("colorlight.js", COLOR), ("app.css", CSS)):
    check(f"live {fn}", lv["files"][fn]["match"] is True and lv["files"][fn]["sha256_served"] == h and lv["files"][fn]["sha256_disk"] == h)
live = json.loads(wd(R42 + "r42-merge-smoke-live.json").read_text())
check("live smoke 36/36", live["ok"] is True and len(live["checks"]) == 36 and all(c.get("ok") is True for c in live["checks"]))
uau = json.loads(wd(R42 + "r42-merge-unit-audio.json").read_text())
ua = json.loads(wd(R42 + "r42-merge-unit-agebar.json").read_text())
ue = json.loads(wd(R42 + "r42-merge-unit-ageera.json").read_text())
uc = json.loads(wd(R42 + "r42-merge-unit-counters.json").read_text())
check("unit audio 37/37", uau["ok"] is True and uau["pass"] == uau["total"] == 37)
check("unit agebar 16", len(ua["cases"]) == 16 and ua["failed"] == 0)
check("unit ageera 35", ue["failed"] == 0 and len(ue["cases"]) == 35)
check("unit counters 14", uc["failed"] == 0 and uc["passed"] == 14 and len(uc["results"]) == 14)
cap = json.loads(wd(R42 + "r42-merge-capture.json").read_text())
cand = [r for r in cap["records"] if r["variant"] == "cand"]; base = [r for r in cap["records"] if r["variant"] == "base"]
check("capture 18 cand + 18 base", cap["ok"] is True and len(cap["records"]) == 36 and len(cand) == 18 and len(base) == 18)
refs = json.loads(wd("engine-spec/camera/reference-cameras.json").read_text())["references"][:18]
check("cand frames = reference anchors", [r["frame"] for r in cand] == [r["frame"] for r in refs])
check("cand settled at frame, 0 failures", all(r["stateSettled"]["frame"] == r["frame"] and r["failuresSoFar"] == 0 for r in cand))
hs = cap["hashes"]["cand"]
check("capture hashes", hs["app"] == APP and hs["css"] == CSS and hs["index"] == INDEX and hs["uiFonts"] == UIFONTS and hs["servedApp"] == APP and hs["servedAppMatchesDisk"] is True)
nc = cap["network"]["cand"]
check("capture network clean", nc["httpErrors"] in (0, []) and nc["failureTotal"] == 0 and nc["exceptions"] in (0, []) and nc["consoleErrors"] in (0, []), nc)
pix = json.loads(wd(R42 + "pixdiff18-merge.json").read_text())["summary"]
check("pixdiff summary", pix["frames"] == 18 and pix["minDiffPct"] == 0.2284 and pix["maxDiffPct"] == 1.0559 and abs(pix["meanDiffPct"] - 0.5869) < 1e-9, pix)
c0 = json.loads(wd(R42 + "cmp18-alpha0-off.json").read_text())["summary"]
check("alpha0 off byte-identical to pre-R42", c0["frames"] == 18 and c0["byteIdenticalFrames"] == 18 and c0["zeroPixelDiffFrames"] == 18 and c0["maxDiffPct"] == 0.0, c0)

# perf raw: 5 usable runs on 494cd0d5 (R42 merge 2 + independent A/B recheck 3)
RCK = "game-ui/work/r42/perf-recheck/results/"
runs = [json.loads(wd(R42 + f"r42-merge-new-r{n}.json").read_text()) for n in (1, 2)]
runs += [json.loads(wd(RCK + f"r42-recheck-new-r{n}.json").read_text()) for n in (1, 2, 3)]
bases = [json.loads(wd(R42 + f"r42-merge-base-r{n}.json").read_text()) for n in (1, 2)]
rck_bases = [json.loads(wd(RCK + f"r42-recheck-base-r{n}.json").read_text()) for n in (1, 2, 3)]
check("perf 5 new runs app", len(runs) == 5 and all(x["inputs"]["appSha256"] == APP for x in runs))
check("perf new css/index/fonts pin", all(x["inputs"]["appCssSha256"] == CSS and x["inputs"]["indexHtmlSha256"] == INDEX and x["inputs"]["uiFontsJsSha256"] == UIFONTS for x in runs))
check("perf base runs pre-R42", all(x["inputs"]["appSha256"] == PRE for x in bases + rck_bases))
check("recheck base index pre-R42", all(x["inputs"]["indexHtmlSha256"] == "ecaba693188a3d1f8facaa553f5c2b48d40d8cea035a3da92f0be9b654457b15" for x in rck_bases))
tds = [x["render"]["trueDrawMsPerDraw"] for x in runs]
check("trueDraw list", [round(v, 3) for v in tds] == [10.247, 7.214, 7.245, 7.236, 8.028], tds)
med = round(sorted(tds)[2], 4)
check("median 7.245", med == 7.245, med)
check("D1 measured has median", "7.245" in leaves["D1"]["measured"])
p50 = [x["perf"]["raf"]["intervals"]["p50"] for x in runs]; p90 = [x["perf"]["raf"]["intervals"]["p90"] for x in runs]
check("p50 16.7", all(abs(v - 16.7) < 0.05 for v in p50), p50)
check("p90 16.6-16.85", all(16.6 <= v <= 16.85 for v in p90), p90)
aprs = [x["perf"]["interp"]["activePaintRate"] for x in runs]
check("activePaintRate >= 0.5", all(v >= 0.5 for v in aprs), aprs)
mins = []
for x in runs:
    tr = x["perf"]["trace"]; b0 = tr[0]["ms"]; b = {}
    for q in tr:
        k = int((q["ms"] - b0) // 6000); b[k] = b.get(k, 0) + 1
    mins.append(min(v for k, v in b.items() if k < max(b)))
check("6s bins >= 60", all(m >= 60 for m in mins), mins)
check("N=5 >= 5 usable processes", len(runs) >= 5 and len(mins) >= 5)
walls = [round(runs[i]["perf"]["clock"]["wallFpsSteady"], 2) for i in (2, 3, 4)]
check("recheck wall fps", walls == [60.0, 60.01, 58.34], walls)
lost = [runs[i]["perf"]["clock"]["lostToWallMs"] for i in (2, 3, 4)]
check("recheck lostToWall small (no sleep)", all(v < 1000 for v in lost), lost)
check("recheck no console errors", all(not x.get("consoleErrors") for x in runs))
d1src = leaves["D1"]["source"]
check("D1 sources include 5 perf files", all(any(nm in s for s in d1src) for nm in ("r42-merge-new-r1", "r42-merge-new-r2", "r42-recheck-new-r1", "r42-recheck-new-r2", "r42-recheck-new-r3")))
check("D2 sources include 5 perf files", all(any(nm in s for s in leaves["D2"]["source"]) for nm in ("r42-merge-new-r1", "r42-merge-new-r2", "r42-recheck-new-r1", "r42-recheck-new-r2", "r42-recheck-new-r3")))
check("recheck report + summary exist", (wd("game-ui/work/r42/perf-recheck/REPORT.md")).exists() and (wd(RCK + "bench-ab-summary.json")).exists())

# R43 audio promotion evidence and MUS-17 ledger update
R43A = "game-ui/work/r43/merge-audio/"
a_av = json.loads(wd(R43A + "results/r43-merge-av.json").read_text())
a_sm = json.loads(wd(R43A + "results/r43-merge-smoke.json").read_text())
a_fl = json.loads(wd(R43A + "results/r43-merge-flags.json").read_text())
a_ls = json.loads(wd(R43A + "results/r43-merge-smoke-live.json").read_text())
a_e1 = json.loads(wd(R43A + "results/r43-merge-unit-exp1.json").read_text())
a_ua = json.loads(wd(R43A + "results/unit-audio-r43.json").read_text())
a_lv = json.loads(wd(R43A + "results/r43-merge-live-after.json").read_text())
a_px = json.loads(wd(R43A + "results/r43-merge-pixdiff18.json").read_text())
check("r43 av 27/27", a_av.get("ok") is True and len(a_av["checks"]) == 27 and all(c.get("ok") for c in a_av["checks"]))
check("r43 smoke 36/36", a_sm.get("ok") is True and len(a_sm["checks"]) == 36 and all(c.get("ok") for c in a_sm["checks"]))
check("r43 flags 18/18", a_fl.get("ok") is True and len(a_fl["checks"]) == 18 and all(c.get("ok") for c in a_fl["checks"]))
check("r43 live smoke 36/36", a_ls.get("ok") is True and len(a_ls["checks"]) == 36 and all(c.get("ok") for c in a_ls["checks"]))
check("r43 unit exp1 72/72", a_e1.get("ok") is True and a_e1.get("pass") == a_e1.get("total") == 72)
check("r43 unit audio 37/37", a_ua.get("ok") is True and a_ua.get("pass") == a_ua.get("total") == 37)
check("r43 live 13 files match", a_lv.get("ok") is True and len(a_lv["files"]) == 13 and all(v.get("match") is True for v in a_lv["files"].values()))
for fn, h in (("audio-music.js", AUDIO_MUSIC), ("audio-game-music.js", AUDIOGM), ("audio-volume.js", AUDIOVOL)):
    check(f"r43 live {fn}", a_lv["files"][fn]["sha256_served"] == h and a_lv["files"][fn]["sha256_disk"] == h)
check("r43 18 frames byte-identical", a_px["summary"]["frames"] == 18 and a_px["summary"]["byteIdenticalFrames"] == 18)
check("r43 promotion docs exist", (wd(R43A + "PROMOTION.md")).exists() and (wd(R43A + "MERGE.md")).exists())
upd = J["logic_consistency_r42"]["updates"]
m17 = [u for u in upd if u["id"] == "MUS-17"]
check("MUS-17 one entry", len(m17) == 1, m17)
check("MUS-17 after 已接入", m17 and "已接入" in m17[0]["after"] and "Exp1" in m17[0]["after"] and "默认开" in m17[0]["after"])
check("MUS-17 boundary keeps runtime/listening gap", m17 and "未做运行期实测" in m17[0]["boundary"] and "听感签章" in m17[0]["boundary"])
check("MUS-20 / VOI-04 still evidence-only", any(u["id"] == "MUS-20 / VOI-04" and "未接默认" in u["after"] for u in upd))
check("r43 audio note in ledger", "r43_audio_note" in J["logic_consistency_r42"])
check("freshness audio pins", J["freshness"].get("current_audio_music_sha256") == AUDIO_MUSIC and J["freshness"].get("current_audio_game_music_sha256") == AUDIOGM and J["freshness"].get("current_audio_volume_sha256") == AUDIOVOL)
check("audio leaves still NOT_RUN 0", all(leaves[k]["state"] == "NOT_RUN" and leaves[k]["ratio"] == 0 and leaves[k]["score"] == 0 for k in ("B1", "B2", "B3a", "B3b", "B4a", "B4b", "B5a", "B5b", "B6")))
check("audio dim still 0", next(d for d in J["dimensions"] if d["id"] == "audio")["score"] == 0)
check("R43 revision note recorded", any("R43 音频线晋升" in (n.get("change") or "") and n.get("time", "").startswith("2026-12-28 11:") for n in J["revision_notes"]))
check("R43 sources registered", any(isinstance(s, dict) and "merge-audio/results/r43-merge-av.json" in s["path"] for s in J["sources"]) and any(isinstance(s, dict) and "merge-audio/PROMOTION.md" in s["path"] for s in J["sources"]))

# hash manifests
vh = (HERE / "v219-verify-hashes.log").read_text()
check("v219 hash log exit 0", "exit=0" in vh and "bad 0, missing 0" in vh and "bad total 0, missing total 0" in vh and "uncovered(non-work)=0" in vh)
check("hash log totals", "entries 159" in vh and "checked total 3455" in vh and "deliverables listed=3296" in vh)
ev = [l for l in (PLAYBACK / "game-ui/evidence/SHA256SUMS").read_text().splitlines() if l.strip()]
dv = [l for l in (PLAYBACK / "game-ui/evidence/deliverables-sha256.txt").read_text().splitlines() if l.strip()]
check("evidence manifest 159", len(ev) == 159)
check("deliverables manifest 3296", len(dv) == 3296, len(dv))
check("deliverables includes 494cd0d5 app.js", any(APP in l and "public/app.js" in l for l in dv))
hm = J["integrity"]["hash_manifest_refresh"]
check("integrity refresh counts", hm["checked_total"] == 3455 and hm["deliverables_entries"] == 3296 and hm["evidence_entries"] == 159 and hm["bad"] == 0 and hm["missing"] == 0)
bad_src = [s["path"] for s in J["sources"] if isinstance(s, dict) and s.get("exists") and s.get("sha256") and (wd(s["path"])).exists() and sha(wd(s["path"])) != s["sha256"]]
check("sources registry hashes valid", not bad_src, bad_src[:4])
check("all source paths exist", all((wd(s["path"])).exists() for s in J["sources"] if isinstance(s, dict) and s.get("exists")))
check("current snapshot mark", sorted(s["id"] for s in J["snapshots"] if s.get("matches_current")) == ["current", "r42_promoted"])
check("snapshot current app", next(s for s in J["snapshots"] if s["id"] == "current")["sha256"] == APP)
check("freshness current", J["freshness"]["current_app_sha256"] == APP and J["freshness"]["any_stale"] is True)
check("freshness r42 manifests", J["freshness"]["r42_hash_manifests"]["checked_total"] == 3455)
check("manifest sha pinned after R43", hm["new_sha256sums_sha256"] == sha(PLAYBACK / "game-ui/evidence/SHA256SUMS") and hm["new_deliverables_sha256"] == sha(PLAYBACK / "game-ui/evidence/deliverables-sha256.txt"))
check("freshness log sha current", J["freshness"]["r42_hash_manifests"]["log_sha256"] == sha(HERE / "v219-verify-hashes.log"))
check("freshness manifest sha current", J["freshness"]["r42_hash_manifests"]["sha256sums_sha256"] == sha(PLAYBACK / "game-ui/evidence/SHA256SUMS") and J["freshness"]["r42_hash_manifests"]["deliverables_sha256"] == sha(PLAYBACK / "game-ui/evidence/deliverables-sha256.txt"))

npass = sum(1 for c in checks if c["ok"]); nfail = len(checks) - npass
audit = {"schema": "aoe-v219-consistency-audit/1", "ledger": "replica-metrics-v2.19.json",
         "ledger_sha256": sha(HERE / "replica-metrics-v2.19.json"), "audit": "independent consistency + raw-evidence + hash audit for the R42 default 494cd0d5",
         "score": total, "display": f"{total:.2f}", "dimension_scores": {d["id"]: d["score"] for d in J["dimensions"]},
         "leaf_counts": dict(ls), "gate_counts": dict(gs), "checks_total": len(checks), "checks_passed": npass, "checks_failed": nfail,
         "failures": [c for c in checks if not c["ok"]], "checks": checks,
         "artifacts": {"verify_log": "v219-verify-hashes.log", "parent": "replica-metrics-v2.18.json", "parent_sha256": PARENT_SHA,
                       "apply_script": "apply_r43_overlay_v219.py"}, "ok": nfail == 0}
(HERE / "v219-consistency-audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=1))
print(json.dumps({"checks": len(checks), "passed": npass, "failed": nfail, "score": total, "display": f"{total:.2f}"}, ensure_ascii=False))
sys.exit(0 if nfail == 0 else 1)
