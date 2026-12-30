#!/usr/bin/env python3
"""R28 W3 界面证据审计：由 widgetui JSON 推导 1920x1080 位置，与生产默认值对比。
只读游戏安装与 playback/game-ui/public；输出 out/widgetui-compare.json。
规则：设计空间 3840x2160 → 1080p 乘 0.5（实测映射，非已证实的引擎公式）；
子控件 alignment 语义见 playback/ui/README.md §1.1（本脚本只做算术复算，不改生产）。
"""
import json, os, sys

G = os.path.expanduser('~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data/widgetui')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out')


def load(name):
    return json.load(open(os.path.join(G, name)))['Collection']


def rect_of(vp, parent=None, screen=(0, 0, 3840, 2160)):
    """Return design-space rect (l,t,w,h). parent None => against screen."""
    if parent is None:
        parent = screen
    L, T, W, H = parent
    al = vp['alignment']
    x, y, w, h = vp['xorigin'], vp['yorigin'], vp['width'], vp['height']
    if al == 'TopLeft':
        l, t = L + x, T + y
    elif al == 'TopCentre':
        l, t = L + x - w / 2, T + y
    elif al == 'TopRight':
        l, t = L + x - w, T + y
    elif al == 'CentreLeft':
        l, t = L + x, T + y - h / 2
    elif al == 'CentreCentre':
        l, t = L + x - w / 2, T + y - h / 2
    elif al == 'CentreRight':
        l, t = L + x - w, T + y - h / 2
    elif al == 'BottomLeft':
        l, t = L + x, T + y - h
    elif al == 'BottomCentre':
        l, t = L + x - w / 2, T + y - h
    elif al == 'BottomRight':
        l, t = L + x - w, T + y - h
    else:
        raise ValueError(al)
    return (l, t, w, h)


def find(w, name):
    if w.get('Name') == name:
        return w
    for c in w.get('ChildWidgets', []):
        r = find(c['Widget'], name)
        if r:
            return r
    return None


def r1080(r):
    return [round(r[0] / 2, 2), round(r[1] / 2, 2), round(r[2] / 2, 2), round(r[3] / 2, 2)]


out = {'rule': 'design 3840x2160 -> x0.5; alignment per playback/ui/README.md §1.1; production read from public/index.html + app.css + app.js (sha256 at run time)'}

# ---------- 1. resource panel sample ----------
rp = load('resourcepanel.json')
bg = rp['Widgets'][0]['Widget']
coll = rp['ViewPort']
root_rect = rect_of(coll)
bg_rect = rect_of(bg['ViewPort'], root_rect)
items = {}
for nm in ['Wood', 'Food', 'Gold', 'Stone', 'Population']:
    w = find(bg, nm)
    r = rect_of(w['ViewPort'], bg_rect)
    items[nm] = {'json_1080': r1080(r)}
for nm in ['WoodStorage', 'FoodStorage', 'GoldStorage', 'StoneStorage', 'PopulationCount']:
    w = find(bg, nm)
    r = rect_of(w['ViewPort'], bg_rect)
    items[nm] = {'json_1080': r1080(r)}
idle = find(bg, 'Idle'); r = rect_of(idle['ViewPort'], bg_rect); items['Idle'] = {'json_1080': r1080(r)}
iw = find(bg, 'IdleWorkers'); r = rect_of(iw['ViewPort'], bg_rect); items['IdleWorkers'] = {'json_1080': r1080(r)}
au = find(bg, 'AgeUp'); r = rect_of(au['ViewPort'], bg_rect); items['AgeUp'] = {'json_1080': r1080(r)}
ab = find(bg, 'AgeBar'); r = rect_of(ab['ViewPort'], bg_rect); items['AgeBar'] = {'json_1080': r1080(r)}
atl = find(ab, 'AgeTextLabel'); r2 = rect_of(atl['ViewPort'], r); items['AgeTextLabel'] = {'json_1080': r1080(r2), 'text_anchor': atl.get('TextAnchor')}
out['resourcepanel'] = {'collection_viewport': coll, 'background_1080': r1080(bg_rect), 'items': items}

# production current values (from index.html inline styles + app.css #res-* etc.)
out['resourcepanel']['prod_compare'] = {
    'note': 'prod icons 42x42 at (7.5,7.5),(107.5,7.5),(207.5,7.5),(307.5,7.5); pop (406.5,9) 42x42',
    'json_icons_42x42': {'Wood': [15, 15], 'Food': [115, 15], 'Gold': [215, 15], 'Stone': [315, 15], 'Population': [406.5, 15]},
    'text_lefts_json': {'WoodStorage': 54, 'FoodStorage': 154, 'GoldStorage': 254, 'StoneStorage': 355, 'PopulationCount': 455},
    'text_tops_json': {'WoodStorage': 21.5, 'AgeTextLabel': 15.5},
    'prod_text_lefts': {'wood': 54, 'food': 154, 'gold': 254, 'stone': 355, 'pop': 455},
    'prod_font_px': {'res': 20, 'age': 22, 'clock': 22},
    'json_font_px_x05': {'ResStorage PointSize34': 17, 'PopulationCount 34': 17, 'AgeTextLabel 44': 22, 'WorldTimer 40': 20},
}

# ---------- 2. minimap ----------
mp = load('mappanel.json')
mroot = rect_of(mp['ViewPort'])
mbg = rect_of(mp['Widgets'][0]['Widget']['ViewPort'], mroot)
mb = mp['Widgets'][0]['Widget']
mbw = mb  # Background widget itself
mv = find(mb, 'MapView'); mv_r = rect_of(mv['ViewPort'], mbg)
img = mv['Image']; img_r = rect_of(img, mv_r)
mmbtn = {}
for nm in ['ButtonFlare', 'ButtonPlayer', 'ButtonFilter', 'ButtonColor']:
    w = find(mb, nm); mmbtn[nm] = r1080(rect_of(w['ViewPort'], mbg))
out['mappanel'] = {'collection_viewport': mp['ViewPort'], 'background_1080': r1080(mbg), 'mapview_1080': r1080(mv_r),
                   'map_image_1080': r1080(img_r), 'buttons_1080': mmbtn,
                   'prod': {'map_bg': [1489.5, 873, 430, 206.5], 'minimap_canvas': [1555.5, 891, 348, 187.5],
                            'hudnext_img': {'flare': [1565, 920, 34, 34, 0.92], 'stats': [1860, 920, 35, 35], 'filter': [1861, 1015, 34, 34]}}}

# ---------- 3. menu ----------
mn = load('menupanel.json')
mroot = rect_of(mn['ViewPort'])
bg = rect_of(mn['Widgets'][0]['Widget']['ViewPort'], mroot)
menu = {}
for c in mn['Widgets'][0]['Widget']['ChildWidgets']:
    w = c['Widget']; r = rect_of(w['ViewPort'], bg)
    menu[w['Name']] = r1080(r)
out['menupanel'] = {'collection_viewport': mn['ViewPort'], 'background_1080': r1080(bg), 'buttons_1080': menu,
                    'prod_lefts': {'Objectives': 1688.5, 'Chat': 1732.5, 'Diplomacy': 1776, 'Settings': 1819, 'Menu': 1862.5, 'Techtree': 1599}}

# ---------- 4. worldtimer ----------
wt = load('worldtimerpanel.json')
wroot = rect_of(wt['ViewPort'])
# WorldTimer is itself an Anchor widget at Widgets[0]
anc = wt['Widgets'][0]['Widget']
ax, ay = anc['Anchor']['xorigin'], anc['Anchor']['yorigin']
lab = find(anc, 'WorldTimerLabel')
out['worldtimerpanel'] = {'anchor_1080': [ax / 2, ay / 2],
                          'label_1080': [ax / 2 + lab['ViewPort']['xorigin'] / 2, ay / 2 + lab['ViewPort']['yorigin'] / 2, lab['ViewPort']['width'] / 2, lab['ViewPort']['height'] / 2],
                          'label_font': 'FontIndex 3 / PointSize 40 -> 20 px @0.5; white',
                          'prod': {'clock_left_top_width': [850, 0, 500], 'canvas_baseline_y': 23, 'canvas_px': 22, 'colour': '#ffedc4'}}

# ---------- 5. scorepanel ----------
sp = load('scorepanel.json')
sroot = rect_of(sp['ViewPort'])
sbg = rect_of(find(sp['Widgets'][0]['Widget'], 'Background')['ViewPort'], sroot)
fnt = find(sp['Widgets'][0]['Widget'], 'FontsHolder')
out['scorepanel'] = {'collection_viewport': sp['ViewPort'], 'background_1080': r1080(sbg), 'fontsholder_anchor': fnt.get('Anchor'),
                     'prod': {'left_top_w_h': [1564, 685, 356, 214], 'rows_top': 694, 'pitch': 24, 'block': 19, 'right': 1857}}

# ---------- 6. command panel ----------
cp = load('commandpanel.json')
croot = rect_of(cp['ViewPort'])
bl = None; br = None
for c in cp['Widgets']:
    if c['Widget'].get('Name') == 'BackgroundLeft':
        bl = c['Widget']
    if c['Widget'].get('Name') == 'BackgroundRight':
        br = c['Widget']
bl_r = rect_of(bl['ViewPort'], croot)
rb = find(bl, 'ReplayButtons')
rbanch = rb['Anchor']
rbx = bl_r[0] + rbanch['xorigin']; rby = bl_r[1] + rbanch['yorigin']
rp = {}
for c in rb['ChildWidgets']:
    w = c['Widget']; vp = w.get('ViewPort')
    if not vp:
        continue
    al = vp['alignment']; x, y, ww, hh = vp['xorigin'], vp['yorigin'], vp['width'], vp['height']
    if al == 'TopLeft':
        l, t = rbx + x, rby + y
    elif al == 'CentreCentre':
        l, t = rbx + x - ww / 2, rby + y - hh / 2
    else:
        raise ValueError(al)
    rp[w['Name']] = r1080((l, t, ww, hh))
out['commandpanel'] = {'collection_viewport': cp['ViewPort'], 'backgroundleft_1080': r1080(bl_r),
                       'backgroundright_literal_from_parent': r1080(rect_of(br['ViewPort'], croot)),
                       'replaybuttons_1080': rp,
                       'prod': {'rg_art': [0, 889, 250, 190.5], 'watch_player': [22.5, 922, 171.5, 20.5],
                                'checks_y': [942, 959.5, 977, 994.5], 'prev_next': [[174.5, 981], [212.5, 981]],
                                'transport_y': 1019, 'transport_x': [22.5, 60.5, 98.5, 136.5, 174.5, 212.5],
                                'record_table': [258, 873, 684, 206.5], 'sel_bg': [258, 873, 684, 206.5]}}

# ---------- 7. notification / banner ----------
np_ = load('notificationpanel.json')
nroot = rect_of(np_['ViewPort'])
ev = next(c['Widget'] for c in np_['Widgets'] if c['Widget'].get('Name') == 'EventBackground')
ch = next(c['Widget'] for c in np_['Widgets'] if c['Widget'].get('Name') == 'ChatBackground')
out['notificationpanel'] = {'collection_1080': r1080(nroot), 'event_1080': r1080(rect_of(ev['ViewPort'], nroot)),
                            'chat_1080': r1080(rect_of(ch['ViewPort'], nroot)),
                            'prod': {'event': [20, 152.5, 300, 125], 'chat': [20, 302.5, 300, 250]}}
gn = load('GameNotificationPanel.json')
groot = rect_of(gn['ViewPort'])
out['gamenotificationpanel'] = {'collection_1080': r1080(groot), 'prod_banner': [570, 55, 260, 50]}

# ---------- 8. blank top/bottom bars ----------
bt = load('blanktoppanel.json'); bb = load('blankbottompanel.json')
out['blankbars'] = {'top_collection': bt['ViewPort'], 'top_bg_1080': r1080(rect_of(bt['Widgets'][0]['Widget']['ViewPort'], rect_of(bt['ViewPort']))),
                    'bottom_collection': bb['ViewPort'], 'bottom_bg_1080': r1080(rect_of(bb['Widgets'][0]['Widget']['ViewPort'], rect_of(bb['ViewPort']))),
                    'prod': {'hudfix_top': [0, 0, 1920, 26], 'hudfix_bottom': [0, 1044, 1920, 36, 'clip inset(0 420px 0 900px)']}}

os.makedirs(OUT, exist_ok=True)
json.dump(out, open(os.path.join(OUT, 'widgetui-compare.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
