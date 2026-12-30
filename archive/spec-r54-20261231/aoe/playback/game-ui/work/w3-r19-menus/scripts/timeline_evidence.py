#!/usr/bin/env python3
"""W3-R19-MENUS 时间表 (achievements tab 6) evidence probe — READ-ONLY over workspace inputs.
Writes work/w3-r19-menus/evidence/timeline-evidence.json. Never touches production / app / data / timeline.
Run:  .venv-mac/bin/python playback/game-ui/work/w3-r19-menus/scripts/timeline_evidence.py
"""
import json, hashlib, re, sys, datetime
from collections import Counter
from pathlib import Path

DIR = Path(__file__).resolve().parent.parent          # work/w3-r19-menus
WS = DIR.parents[3]                                    # workspace root (aoe)
assert (WS / 'playback').is_dir(), WS
EVID = DIR / 'evidence'; EVID.mkdir(parents=True, exist_ok=True)

def file_meta(rel):
    p = WS / rel
    if not p.exists(): return {'path': rel, 'exists': False}
    b = p.read_bytes()
    return {'path': rel, 'exists': True, 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

REF_ACH = 'playback/engine-spec/research/research-percent/work/screenachievements.json'
REF_MAP = 'playback/ui-review/stats-assets/data-mapping.json'
REF_MAN = 'playback/ui-review/stats-assets/manifest.json'
REF_SCHEMA = 'replay-format/schema/state_schema.json'
HUD_PLAYERS = 'playback/game-ui/work/w3-r19-menus/data/hud-players.json'
HUD_EXTRA = 'playback/game-ui/work/w3-r19-menus/data/hud-extra.json'
LOGS = 'playback/game-ui/work/w3-r19-menus/data/logs.json'

out = {'generatedAt': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds'),
       'purpose': 'W3-R19-MENUS: can 时间表 (stats tab 6) get evidence-backed content? Answer: not implemented; exact gaps + what data exists.',
       'sources': {k: file_meta(v) for k, v in {'screenachievements': REF_ACH, 'dataMapping': REF_MAP, 'statsAssetsManifest': REF_MAN, 'stateSchema': REF_SCHEMA, 'hudPlayers': HUD_PLAYERS, 'hudExtra': HUD_EXTRA, 'logs': LOGS}.items()}}

# ---------- 1. original widget definition (structural evidence only, not a page screenshot) ----------
d = json.loads((WS / REF_ACH).read_text())
C = d['Collection']; root = C['Widgets'][0]['Widget']

def find(o, name):
    res = []
    if isinstance(o, dict):
        if o.get('Name') == name: res.append(o)
        for v in o.values(): res += find(v, name)
    elif isinstance(o, list):
        for v in o: res += find(v, name)
    return res

vp = lambda w: {k: w.get('ViewPort', {}).get(k) for k in ('xorigin', 'yorigin', 'width', 'height')}
ta = find(root, 'TimeAnchor')[0]
timeline_widget = [list(c.values())[0] for c in ta['ChildWidgets'] if list(c.values())[0]['Name'] == 'Timeline'][0]
surround = [list(c.values())[0] for c in ta['ChildWidgets'] if list(c.values())[0]['Name'] == 'Background'][0]
key = [list(c.values())[0] for c in ta['ChildWidgets'] if list(c.values())[0]['Name'] == 'KeyAnchor'][0]
legend = []
for c in key['ChildWidgets']:
    w = list(c.values())[0]
    sm = w.get('StateMaterials', {})
    legend.append({'name': w['Name'], 'type': w['Type'], 'viewport': vp(w), 'image': w.get('Image'),
                   'normalMaterial': sm.get('StateNormal', {}).get('Material'), 'normalColor': sm.get('StateNormal', {}).get('Color'),
                   'disabledColor': sm.get('StateDisabled', {}).get('Color'),
                   'label': [{'text': list(cc.values())[0].get('Text'), 'viewport': vp(list(cc.values())[0])} for cc in w.get('ChildWidgets', [])]})
simple = lambda w: {'type': w.get('Type'), 'name': w.get('Name'), 'viewport': vp(w), 'text': w.get('Text'), 'help': w.get('Help'), 'hasChildren': bool(w.get('ChildWidgets')), 'childCount': len(w.get('ChildWidgets', []))}
btn = find(root, 'ButtonTimelineTab')[0]
out['originalDefinition'] = {
    'source': REF_ACH, 'rootViewport': C['ViewPort'], 'rootWidget': {k: root.get(k) for k in ('Type', 'Name', 'ViewPort')},
    'pageOrder': [{'name': p.get('Name'), 'initialPage': p.get('InitialPage'), 'pages': p.get('Pages')} for p in C['PageOrder']],
    'buttonTimelineTab': {'name': btn['Name'], 'viewport': vp(btn), 'text': btn.get('Text'), 'help': btn.get('Help'), 'clickSound': btn.get('ClickSound'),
                          'stateMaterials': {k: v.get('Material') for k, v in btn.get('StateMaterials', {}).items()}},
    'timeAnchor': {'note': 'TimeAnchor is the page/panel mounted for the tab (structurally inferred from name + sibling tabs; the page definition itself carries NO rows, data fields or event bindings)',
                   'type': ta.get('Type'), 'anchor': ta.get('Anchor'),
                   'directChildren': [simple(list(c.values())[0]) for c in ta['ChildWidgets']]},
    'timeDisplayLabel': {'text': '00:00:00', 'note': 'literal placeholder; font 56px @3840 design root; viewport 2750,470 500x74 = 2x design coords → /2 for 1920'},
    'surroundBackground': {'viewport': vp(surround), 'box': surround.get('Box'), 'stateMaterialNames': sorted(surround.get('StateMaterials', {}).keys())},
    'legend': legend,
    'timelineWidget': {'type': timeline_widget['Type'], 'name': timeline_widget['Name'], 'viewport': vp(timeline_widget), 'help': timeline_widget.get('Help'),
                        'image': timeline_widget.get('Image'), 'childCount': len(timeline_widget.get('ChildWidgets', [])),
                        'note': 'TimeLine is a single primitive with an Image 1884x1096 and NO children / NO row, column, marker or scrollbar definitions → internal layout (row order, axis, tick format, marker shapes, zoom/scroll) is NOT recoverable from this definition alone.'},
    'designToScreenshotScale': 'viewports use a 3840x2160 design root (Collection.ViewPort); the reference screenshots are 1920x1080. Existing stats tabs were built by dividing by 2 (stats-implementation.md). Not independently validated for this page.',
    'rawSubtreeBytes': len(json.dumps(ta)),
}

# ---------- 2. what the existing reference set actually contains ----------
dm = json.loads((WS / REF_MAP).read_text())
refs_dir = WS / 'playback/reference/supplement/game'
refs = []
for n in ('07-final-stats-technology.png', '08-final-stats-society.png', '09-final-stats-timeline.png'):
    p = refs_dir / n
    refs.append({'file': 'playback/reference/supplement/game/' + n, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
out['references'] = {'files07_08_09': refs,
                     'finding': '08 and 09 share byte-identical content with 07 (same sha256) → only ONE distinct page is actually captured among these three names; 09 is a file-name collision, not a 时间表 screenshot.',
                     'dataMappingOtherTabs': {k: {kk: v.get(kk) for kk in ('status', 'ref', 'statusNote', 'note') if kk in v} for k, v in dm.get('otherTabs', {}).items()},
                     'dataMappingQuote': '没有页面截图（唯一名为 timeline 的 09 是社会页）… 不应实现或显示编造内容。'}

# ---------- 3. timeline-class assets available (icons only) ----------
man = json.loads((WS / REF_MAN).read_text())
assets = []
from PIL import Image
tdir = WS / 'playback/ui-review/stats-assets/extras/timeline'
for p in sorted(tdir.glob('*.png')):
    im = Image.open(p); b = p.read_bytes()
    assets.append({'file': 'playback/ui-review/stats-assets/extras/timeline/' + p.name, 'size': list(im.size), 'mode': im.mode, 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()})
out['assets'] = {'count': len(assets), 'files': assets,
                 'manifestRolesExcerpt': {k: man.get('roles', {}).get(k) for k in ('other_tabs_or_optional', 'timeline_or_other_tabs', 'row_badge')},
                 'finding': 'Assets are icons/badges for a world-population-over-time graph (legend materials Age2Event/Age3Event/Age4Event/BattleEvent/WonderConstruction/WonderDestruction) plus misc badges; no chart image, no page background, no text layout.'}

# ---------- 4. data probe: what time-series EXISTS for this replay ----------
hp = json.loads((WS / HUD_PLAYERS).read_text()); frames = hp['frames']
he = json.loads((WS / HUD_EXTRA).read_text())
ks = sorted({r['k'] for fr in frames[:50] for r in fr['p']})
allk = sorted({r['k'] for fr in frames for r in fr['p']})
def fmt(ms): s = ms // 1000; return '%02d:%02d:%02d' % (s // 3600, s % 3600 // 60, s % 60)
world = [sum(r['pop'] for r in fr['p'] if r['k'] != 0) for fr in frames]
samples = []
for target in range(0, 13 * 60 + 1, 60):
    idx = next((i for i, fr in enumerate(frames) if fr['t'] >= target * 1000), len(frames) - 1)
    fr = frames[idx]
    samples.append({'clockApprox': '%02d:%02d' % (target // 60, target % 60), 'frame': idx, 't_ms': fr['t'], 'worldPop': world[idx], 'players': {str(r['k']): r['pop'] for r in fr['p'] if r['k'] != 0}})
# age-up derivation (first frame with age >= n) and cross-check against hud-extra.ageUps
derived = {}; mism = []
for k in range(1, 9):
    ages = [None, None, None]
    for i, fr in enumerate(frames):
        row = next((r for r in fr['p'] if r['k'] == k), None)
        if row is None: continue
        for n in (1, 2, 3):
            if row['age'] >= n and ages[n - 1] is None: ages[n - 1] = {'frame': i, 't_ms': fr['t'], 'clock': fmt(fr['t'])}
    ex = {u['to']: u for u in he['players'][str(k)]['ageUps']}
    for n in (1, 2, 3):
        e = ex.get(n)
        if (ages[n - 1] or {}).get('frame') != (e or {}).get('endFrame'): mism.append({'k': k, 'to': n, 'derived': ages[n - 1], 'hudExtraEndFrame': (e or {}).get('endFrame')})
    derived[str(k)] = {'name': he['players'][str(k)]['name'], 'ageUpDerived': ages, 'hudExtraAgeUps': he['players'][str(k)]['ageUps']}
states = {}
for k in range(1, 9):
    seq = []
    for i, fr in enumerate(frames):
        row = next((r for r in fr['p'] if r['k'] == k), None)
        if row is None: continue
        sig = (row.get('st'), row.get('res'))
        if not seq or seq[-1]['sig'] != sig: seq.append({'sig': sig, 'frame': i, 't_ms': fr['t'], 'clock': fmt(fr['t']), 'age': row['age'], 'pop': row['pop']})
    states[str(k)] = {'name': he['players'][str(k)]['name'], 'resigningAtEnd': '是' if seq and seq[-1]['sig'][1] == 1 else seq and seq[-1]['sig'][1], 'transitions': seq}
out['dataProbe'] = {'hudPlayers': {'frames': len(frames), 'tFirst': frames[0]['t'], 'tLast': frames[-1]['t'], 'frameKeys': sorted(frames[0].keys()), 'playerRowKeys': sorted(frames[0]['p'][1].keys()), 'playerIndexes': allk,
                                    'note': 'hud-players is a full per-frame (all 9487 frames) HUD data table produced by the replay→HUD pipeline; per-player pop/cap/age/score/st/res are present for k=1..8 (+ k=0 Gaia). It is engine-extracted state, not an original 时间表 screen capture.'},
                      'worldPopByClock_sumPlayers1to8': samples, 'worldPopMin': min(world), 'worldPopMax': max(world), 'worldPopFirst': world[0], 'worldPopLast': world[-1],
                      'ageUps': derived, 'ageUpCrossCheck': {'mismatches': mism, 'derivedCount': sum(1 for k in derived.values() for x in k['ageUpDerived'] if x), 'matchesHudExtraAgeUps': len(mism) == 0},
                      'playerStatusSequences': states}
lg = json.loads((WS / LOGS).read_text())
entries = lg['entries']
def kw(s): return [w for w in ('wonder', '奇观', 'battle', '战斗', 'relic', '圣物', 'castle', '城堡', 'age', '升级', 'resign', '投降', 'destroy', '摧毁') if w in s]
branches = Counter(e.get('branch') for e in entries); tids = Counter(str(e.get('templateId')) for e in entries)
kw_hits = {}
for e in entries:
    for w in kw(' '.join(str(e.get(k, '')) for k in ('branch', 'templateId', 'text', 'source'))):
        kw_hits[w] = kw_hits.get(w, 0) + 1
age_events = [{'frame': e.get('frame'), 'timeMs': e.get('timeMs'), 'clock': fmt(e.get('timeMs') or 0), 'ownerId': e.get('ownerId'), 'text': e.get('text')} for e in entries if e.get('templateId') == 'log.age_advanced']
out['dataProbe']['logs'] = {'entries': len(entries), 'branches': dict(branches), 'templateIds': dict(tids), 'keywordHits': kw_hits, 'banners': lg.get('banners'), 'ageAdvancedEvents': age_events,
                           'stats': {k: ({kk: (vv if not isinstance(vv, list) else 'list[%d]' % len(vv)) for kk, vv in v.items()} if isinstance(v, dict) else v) for k, v in lg.get('stats', {}).items()}}
sc = (WS / REF_SCHEMA).read_text()
out['dataProbe']['stateSchema'] = {'path': REF_SCHEMA, 'bytes': len(sc), 'wordCounts': {w: len(re.findall(w, sc, re.I)) for w in ('timeline', 'popHistory', 'history', 'population', 'ageUp', 'ageup')},
                                   'note': 'the replay state snapshot schema has no timeline / population-history field; per-frame pop exists only because hud-players.json was extracted as a HUD data stream.'}

# ---------- 5. gaps + verdict ----------
out['gaps'] = [
 'G1 布局/像素参考缺失: 参考集无任何时间表页截图；09-final-stats-timeline.png 与 07 字节相同（文件名误导），其画面是统计表而非时间轴。原版页面纵轴名条、行高、时间刻度密度、字体、颜色、标记形状均未验证。',
 'G2 控件原语不透明: 原定义只给出 TimeLine 原语 2600x1250（设计域）+ Image 1884x1096，无行列/刻度/子控件定义；内部绘制规则（人口折线/条形分玩家颜色、事件标记落在哪个玩家行）不可从定义恢复。',
 'G3 事件数据缺口: 参考图例含 6 类事件标记 FeudalAge/CastleIcon/ImperialIcon/BattleIcon/CreationIcon(WonderConstruction)/DestructionIcon(WonderDestruction)。本地 log.json 通知仅 age_advanced(21)/trained/research/tribute/resigned 等，无战斗胜负、奇观开建/建成/摧毁、圣物夺取的时间戳事件流；damage 等只存在聚合计数里。因此最多能诚实呈现 21 个升时代标记 + 人口曲线候选，无法还原完整图例语义。',
 'G4 文本本地化缺失: 只拿到 Text/Help 的字符串键（IDS_ACHIEVEMENTS_TIMELINE / _HELP_TEXT、IDS_ACHIEVEMENTS_PLAYER_POP_PERCENTAGE、IDS_ACHIEVEMENTS_WORLD_POP_AND_TIME / _HELP_TEXT、IDS_RESULTS_FEUDAL_AGE/CASTLE_AGE/IMPERIAL_AGE/BATTLE/WONDER_CONSTRUCTION/WONDER_DESTRUCTION），对应中文文案表不在可读提取物里。',
 'G5 数据语义未校验: HUD per-frame pop/age 已可读，但原版时间表用的是世界人口还是玩家人口百分比/是否含 Gaia/投降玩家、采样与插值、是否随播放头联动、hover/缩放行为全部未知；hud-extra 只有 P1 有拟合过的 age-up 起止时间（其他玩家只有结束帧）。',
 'G6 交互未知: 未观察到原版的时间表截帧、悬停提示、滚动/缩放或空数据态，因此无法判定期望的空态文案与交互。'
]
out['verdict'] = {'implemented': False, 'decision': 'W3-R19-MENUS does NOT draw or fake 时间表 content; c6 default already shows its explicit empty state for tab 6 and it is left untouched. This is deliberate: rendering a chart/table would be an unverified invention.',
                  'whatIsAvailable': 'For this replay: per-frame world population curve for players 1..8 (9487 frames, 124..773272 ms) and 21 age-up markers (Feudal/Castle/Imperial) derivable from hud-players per-player age, cross-checked against hud-extra.ageUps; resign banner at 9486 (乐进). Asset legend icons exist.',
                  'whatWouldBeNeeded': 'At least one genuine 时间表 reference frame (+ hover state), localized strings, and a time-stamped event source for battle / wonder-construction / wonder-destruction markers and verified marker-row semantics; then a separate evidence-backed rendering task with pixel diff against that reference.',
                  'noActionTaken': 'No production/default file changed; no timeline.json/hud data altered; no fake events.'}
(EVID / 'timeline-evidence.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
print('wrote', EVID / 'timeline-evidence.json',
      '| frames', len(frames), '| worldPop first/last/min/max', world[0], world[-1], min(world), max(world),
      '| age mismatches', len(mism), '| logs', len(entries), dict(branches), '| assets', len(assets))
print('ageAdvanced events:', len(age_events), '| first', age_events[0] if age_events else None, '| last', age_events[-1] if age_events else None)
