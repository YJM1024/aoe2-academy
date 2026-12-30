#!/usr/bin/env python3
"""W5-R22 archive summary: builds results/gate-summary.json + results/gate-junit.xml from already-captured
evidence only (NO new browser/tests). 2026-12-23 archive after user pause + scope narrowing."""
import json, hashlib, datetime
from pathlib import Path
from collections import Counter

W = Path('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w5-r22-hud-gate')
ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

sw = json.loads((W / 'results/switchcheck.json').read_text())
rd = json.loads((W / 'results/resource-deps.json').read_text())
smoke = {}
for lab, f in (('base', 'basic-smoke-base.json'), ('cand', 'basic-smoke-r19c.json'), ('cand_attempt1', 'basic-smoke-r19c.attempt1.json')):
    d = json.loads((W / 'results' / f).read_text()); ch = d['checks']; nf = d.get('networkFailures', [])
    smoke[lab] = dict(file='results/' + f, checks=len(ch), passed=sum(1 for x in ch if x['ok']), failed=[x['name'] for x in ch if not x['ok']],
                      exceptions=len(d.get('exceptions', [])), consoleErrors=len(d.get('consoleErrors', [])),
                      httpErrors=[{'url': e.get('url'), 'status': e.get('status'), 'phase': e.get('phase')} for e in d.get('httpErrors', [])],
                      networkFailures=len(nf), canceled=sum(1 for x in nf if x.get('canceled')),
                      nonCanceled=sum(1 for x in nf if not x.get('canceled')),
                      nonCanceledBreakdown=dict(Counter(f"{x.get('errorText')}|{x.get('phase')}|{x.get('type')}" for x in nf if not x.get('canceled'))),
                      nonCanceledUrlsTop=Counter(x.get('url', '').split('?')[0] for x in nf if not x.get('canceled')).most_common(8),
                      loadavgAtStart=d.get('loadavgAtStart'), generatedAt=d.get('generatedAt'), browser=d.get('browser'),
                      transport=(d.get('transport') or {}).get('mode'), variant=d.get('variant'))

anchors = [l.strip() for l in (W / 'logs/anchors-base.log').read_text().splitlines() if 'ok=' in l]
shots = sorted((W / 'shots/anchors-base').glob('hd-*.png'))

gates = [
 dict(id='C1', group='correctness', title='补丁可复现（c6 → r19c）', status='PASS',
      evidence=['logs/patch-dryrun.log', 'logs/patch-apply.log', 'results/hashes-base.json', 'results/hashes-r19c.json'],
      reason='patch clean（2 files，无 fuzz/offset）；cand app.js 6ae1c525… == R19 产物，app.css abc0d7c3…；index.html/ui-fonts.js 未变（已复核 sha256）'),
 dict(id='C2', group='correctness', title='?r19 开关语义（默认四部件 / none / rt）', status='PASS',
      evidence=['results/switchcheck.json', 'logs/switchcheck.log'],
      reason=f"{sum(1 for c in sw['checks'] if c['ok'])}/{len(sw['checks'])} checks PASS；默认 __R19__ 五键 true；?r19=none 全 false 且 DOM 签名 == base（sha {sw['signatureBaseVsNone']['baseSigSha256']}）；?r19=rt 仅 rt；headless=true，httpBad=[]，exceptions=[]，consoleErrors=[]"),
 dict(id='C3', group='correctness', title='行为 smoke（base 27 项 / cand 变体化 29 项）', status='FAIL',
      evidence=['results/basic-smoke-base.json', 'results/basic-smoke-r19c.json', 'results/basic-smoke-r19c.attempt1.json', 'prereg/DEVIATIONS.md'],
      reason=f"base {smoke['base']['passed']}/{smoke['base']['checks']}，cand {smoke['cand']['passed']}/{smoke['cand']['checks']}；唯一共享 FAIL 为 default load 检查（exceptions 0/consoleErrors 0）。但 cand 有 {smoke['cand']['nonCanceled']} 条非取消网络失败 net::ERR_NETWORK_CHANGED（default-load；35 Fetch /api + 20 Image），base 非取消=0 → 不满足 C3「非取消类网络失败=0」。根因未查明。cand 首跑因 0.5× 槽位移（D1）在 .speed-btn[data-speed=\"0.5\"] 处 TypeError 中止（非产品回归），D1 修正后重跑；2 条 r19c 契约检查 PASS（含程序化 0.5×）。"),
 dict(id='C4', group='correctness', title='run29 行为清单（49 项）', status='NOT_RUN', evidence=[], reason='暂停/收窄后未启动'),
 dict(id='C5', group='correctness', title='资源/404', status='FAIL',
      evidence=['results/resource-deps.json', 'results/basic-smoke-base.json', 'results/basic-smoke-r19c.json', 'results/switchcheck.json'],
      reason=f"静态 PASS：新增引用 17 个原版图（6 字面量 + 11 模板拼接）全部存在，allAddedPresent={rd['allAddedPresent']}，totalAddedBytes={rd['totalAddedBytes']}，removedFromBase={len(rd['removedFromBase'])}；switchcheck 默认页 85 请求 bad=[]。运行期 FAIL：HTTP ≥400 仅既有 /ui-afri/civ/incas.png 404 ×2（base 同），但 cand 有 {smoke['cand']['nonCanceled']} 条非取消网络失败，不满足「除取消外网络失败=0」"),
 dict(id='P1', group='pixel', title='?r19=none == base（18 锚点像素+状态）', status='NOT_EVALUATED',
      evidence=['shots/anchors-base/hd-01..09.png', 'logs/anchors-base.log'],
      reason='仅抓到 base 9/18 张（hd-01..09），无 results/anchors-base.json、无 none/cand 锚点；score_r22.py 未运行；无任何 P1 判定'),
 dict(id='P2', group='pixel', title='只动 HUD（cand vs base，18 锚点 diff）', status='NOT_EVALUATED', evidence=[], reason='无 cand 锚点，无法 diff'),
 dict(id='P3', group='pixel', title='视觉正向（同环境 SSIM vs 参考 18 帧）', status='NOT_EVALUATED', evidence=[], reason='未计算任何 SSIM Δ；不引用 R19 自报数字。另：本门禁默认锚点捕获为暂停态，而 ref 01–08 为播放态表象（W3），捕获协议本身需状态匹配'),
]
for gid, title in [('G1', 'rAF p50/p90 不退化'), ('G2', 'draws/s 不退化'), ('G3', 'trueDrawMsPerDraw 不退化'), ('G4', 'RSS/JSHeap 不退化'), ('G5', '长帧/稳定性')]:
    gates.append(dict(id=gid, group='performance', title=title, status='NOT_RUN', evidence=[], reason='零性能数据：5 对安静交错 30s 稳态未开始（暂停 + 收窄不续跑）；未继承 R21 基线'))

external = dict(source='playback/engine-spec/W3-R22-HUD-COMPOSE-2026-12-23.md (w3-r22-hud-compose 独立复核)',
                behavior_tradeoff='r19c btnbot 把原生底栏 0.5× 槽替换为 #btn-play-go；native 下 #seekbar 隐藏（#speed-group 在内）→ 0.5× 鼠标入口消失，仅脚本可达（无键盘 0.5 键）',
                visible_state_defect='参考 01–08 = {PauseNormal, DefaultSpeedActive}（播放态），09–18 = {PauseActive, DefaultSpeedNormal}（暂停态）；r19c 全部截图在暂停初始态取得 → 01–08 共 8/18 帧两槽与参考状态相反（槽 MAE bot1 25.10 vs 若对上 16.73；bot3 23.43 vs 11.61）',
                lead_decision='18:00 CST: r19c 暂不具升默认资格；不恢复长跑，仅归档')

out = dict(
 schema='aoe-w5-r22-hud-gate/1', generatedAt=now,
 status='ARCHIVED_NOT_ACHIEVED', completed=False, gatePassed=False,
 recommendation='DO_NOT_PROMOTE_DEFAULT', disposition='r19c archived as unachieved candidate; keep isolated in work/w3-r19-hud; no integration into production',
 reason_codes=['external_behavior_tradeoff:0.5x_mouse_entry_lost', 'external_visible_state_defect:refs01-08_playing_vs_paused_capture', 'C3_fail:_55_non_canceled_ERR_NETWORK_CHANGED_in_cand', 'C5_runtime_fail:same_55_network_failures', 'C4_not_run', 'P1_P2_P3_not_evaluated', 'G1-G5_not_run'],
 objects=dict(base=dict(app_js_sha256='c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b', app_js_bytes=250927, app_css_sha256=sha(W / 'snapshot-base/app.css'), index_html_sha256=sha(W / 'snapshot-base/index.html'), ui_fonts_sha256=sha(W / 'snapshot-base/ui-fonts.js'), snapshot='playback/game-ui/work/w5-r22-hud-gate/snapshot-base/'),
            cand=dict(app_js_sha256=sha(W / 'snapshot/app.js'), app_js_bytes=(W / 'snapshot/app.js').stat().st_size, app_css_sha256=sha(W / 'snapshot/app.css'), index_html_sha256=sha(W / 'snapshot/index.html'), ui_fonts_sha256=sha(W / 'snapshot/ui-fonts.js'), snapshot='playback/game-ui/work/w5-r22-hud-gate/snapshot/', matches_r19c_artifacts=True),
            prereg=dict(path='playback/game-ui/work/w5-r22-hud-gate/prereg/PREREG.md', sha256=sha(W / 'prereg/PREREG.md'), written_at='2026-12-23T09:08+08:00'),
            deviations=[dict(id='D1', file='prereg/DEVIATIONS.md', summary='cand smoke 变体感知：speed 按钮 [2,8,1]（base [2,8,0.5,1]）+ 新增 2 条 r19c 契约检查；文档化 0.5× 可见性变化与 netFail 已知缺陷')]),
 gates=gates,
 gate_tally=dict(PASS=sum(1 for g in gates if g['status'] == 'PASS'), FAIL=sum(1 for g in gates if g['status'] == 'FAIL'), NOT_RUN=sum(1 for g in gates if g['status'] == 'NOT_RUN'), NOT_EVALUATED=sum(1 for g in gates if g['status'] == 'NOT_EVALUATED')),
 correctness=dict(switchcheck=dict(checks=len(sw['checks']), passed=sum(1 for c in sw['checks'] if c['ok']), ok=sw['ok'], httpBad=sw.get('httpBad'), exceptions=sw.get('exceptions'), consoleErrors=sw.get('consoleErrors')),
                  resourceDeps=dict(allAddedPresent=rd['allAddedPresent'], added=len(rd['addedByCandidate']), templateBuilt=len(rd['templateBuiltByCandidate']), totalAddedBytes=rd['totalAddedBytes'], removedFromBase=len(rd['removedFromBase']), generatedAt=rd['generatedAt']),
                  smoke=smoke),
 pixel=dict(status='NOT_EVALUATED', anchorsBaseCaptured=len(shots), anchorsBaseExpected=18, anchorsBaseNames=[p.name for p in shots], anchorsNoneCaptured=0, anchorsCandCaptured=0,
            anchorsBaseLogLines=anchors, results_anchors_base_json=False, score_r22_run=False, any_ssim_computed=False,
            captured_state='paused initial (anchors.mjs default main view) — refs 01–08 are playing-appearance per W3'),
 performance=dict(status='NOT_RUN', runsCompleted=0, plan='5 interleaved pairs (base/cand) × 30s steady-state', any_perf_data=False),
 external_findings=external,
 production=dict(modified_by_this_task=False, app_js_sha256_at_pause='c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b',
                 app_js_sha256_at_archive=sha(ROOT / 'playback/game-ui/public/app.js'), app_js_bytes_at_archive=(ROOT / 'playback/game-ui/public/app.js').stat().st_size,
                 app_css_sha256_at_archive=sha(ROOT / 'playback/game-ui/public/app.css'), index_html_sha256_at_archive=sha(ROOT / 'playback/game-ui/public/index.html'),
                 note='归档时 app.js 为 d8baf5bb…，系暂停期间他方 R23 fog-tone-smooth 晋升（见 R23-FOG-TONE-SMOOTH-PROMOTION-2026-12-23.md），非本任务；r19c 针对 c6 制作，若重启示须对当前默认 rebase。本任务未写 public、未触碰 :54420、未动用户 Chrome。'),
 cleanup=dict(paused_at='2026-12-23T10:06+08:00', anchorsJobKilled=True, leftoverProcesses=False, newBrowsersAfterPause=0, longRunsResumed=False),
 artifacts=dict(report='playback/engine-spec/W5-R22-HUD-GATE-2026-12-23.md', report_sha256_note='see sibling .sha256 file', gate_summary='playback/game-ui/work/w5-r22-hud-gate/results/gate-summary.json', junit='playback/game-ui/work/w5-r22-hud-gate/results/gate-junit.xml', pause_state='playback/game-ui/work/w5-r22-hud-gate/prereg/PAUSE-STATE.md', prereg='playback/game-ui/work/w5-r22-hud-gate/prereg/PREREG.md', deviations='playback/game-ui/work/w5-r22-hud-gate/prereg/DEVIATIONS.md'),
 limitations=['门禁未完成：C4、P 组、G 组均未运行/未评估', 'cand 的 55 条 ERR_NETWORK_CHANGED 根因未查明，不能归因或免责', '无任何性能结论；不继承 R21 或任何前轮基线', '锚点仅 base 前 9 帧且为暂停态；不构成 none==base 或视觉正向证据', '生产默认在暂停期间已由他方改为 d8baf5bb，本报告只针对 c6 基线', '参考/捕获状态不匹配（01–08 播放态）由 W3 发现，本门禁未重测验证'],
)
(W / 'results/gate-summary.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))

# ---- JUnit-style conclusion
from xml.sax.saxutils import escape, quoteattr
cases = []
for g in gates:
    nm = f"[{g['status']}] {g['id']} {g['title']}"
    if g['status'] == 'PASS':
        cases.append(f'  <testcase classname="W5-R22-HUD-GATE" name="{escape(nm)}" time="0"/>')
    elif g['status'] == 'FAIL':
        cases.append(f'  <testcase classname="W5-R22-HUD-GATE" name="{escape(nm)}" time="0">\n    <failure message={quoteattr(g["reason"])} type="gate-failure">{escape(g["reason"])}</failure>\n  </testcase>')
    else:
        cases.append(f'  <testcase classname="W5-R22-HUD-GATE" name="{escape(nm)}" time="0">\n    <skipped message={quoteattr(g["reason"])}/>\n  </testcase>')
verdict = ('[FAIL] GATE VERDICT: r19c eligible for default promotion — NOT ACHIEVED (archived). '
           'External: 0.5x mouse entry lost + refs 01–08 playing vs paused capture (8/18 frames two slots mismatch, W3-R22-HUD-COMPOSE). '
           'Internal: C3/C5 runtime FAIL (55 non-canceled net::ERR_NETWORK_CHANGED in cand default-load), C4/P1–P3/G1–G5 not run/evaluated. Recommendation: DO NOT PROMOTE DEFAULT.')
cases.append(f'  <testcase classname="W5-R22-HUD-GATE" name="[FAIL] GATE VERDICT: r19c eligible for default promotion" time="0">\n    <failure message="gate verdict: NOT ACHIEVED / DO_NOT_PROMOTE_DEFAULT" type="gate-verdict">{escape(verdict)}</failure>\n  </testcase>')
cases.append('  <testcase classname="W5-R22-HUD-GATE" name="[PASS] production untouched by W5 (no writes to public, :54420 untouched, no leftover processes, no new browsers after pause)" time="0"/>')
total = len(cases); fails = 3; skips = sum(1 for g in gates if g['status'] in ('NOT_RUN', 'NOT_EVALUATED'))
xml = ['<?xml version="1.0" encoding="UTF-8"?>',
       f'<testsuite name="W5-R22-HUD-GATE" tests="{total}" failures="{fails}" errors="0" skipped="{skips}" time="0" timestamp="{now}" hostname="MacBookPro18,1">',
       '  <properties>',
       '    <property name="schema" value="aoe-w5-r22-hud-gate-junit/1"/>',
       '    <property name="status" value="ARCHIVED_NOT_ACHIEVED"/>',
       '    <property name="recommendation" value="DO_NOT_PROMOTE_DEFAULT"/>',
       f'    <property name="base.app.js.sha256" value="{sha(W / "snapshot-base/app.js")}"/>',
       f'    <property name="cand.app.js.sha256" value="{sha(W / "snapshot/app.js")}"/>',
       '    <property name="archive.note" value="Paused 2026-12-23 10:06 CST; scope narrowed 18:00 CST; no new tests/browsers; evidence only."/>',
       '  </properties>'] + cases + ['</testsuite>', '']
(W / 'results/gate-junit.xml').write_text('\n'.join(xml))
print('wrote gate-summary.json + gate-junit.xml; gates:', [(g['id'], g['status']) for g in gates])
print('smoke:', {k: (v['passed'], v['checks'], v['networkFailures'], v['canceled'], v['nonCanceled']) for k, v in smoke.items()})
print('tally', out['gate_tally'], 'junit tests/failures/skipped', total, fails, skips)
