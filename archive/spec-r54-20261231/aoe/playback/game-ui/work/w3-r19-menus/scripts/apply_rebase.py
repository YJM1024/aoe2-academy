#!/usr/bin/env python3
"""Rebase the w3-mainmenu-trial opt-in main menu (?mainmenu=1) onto the c6 default front-end.

Inputs (all inside work/w3-r19-menus/src):
  app.c6.js / app.c6.css / index.c6.html  -> byte snapshots of playback/game-ui/public at c6b32502
  mainmenu.snippet.js                     -> unchanged snippet from work/w3-mainmenu-trial/src
  mainmenu.append.css                     -> unchanged CSS block from work/w3-mainmenu-trial/public/app.css

Writes patched copies to work/w3-r19-menus/public/ (never touches production).
Every anchor must match exactly once, otherwise the script aborts without writing.
"""
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, 'src')
OUT = os.path.join(HERE, 'public')


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def replace_once(s, old, new, tag):
    n = s.count(old)
    if n != 1:
        raise SystemExit('anchor %s matched %d times (want 1)' % (tag, n))
    return s.replace(old, new, 1)


def main():
    app = read(os.path.join(SRC, 'app.c6.js'))
    css = read(os.path.join(SRC, 'app.c6.css'))
    html = read(os.path.join(SRC, 'index.c6.html'))

    snippet = read(os.path.join(SRC, 'mainmenu.snippet.js'))
    if not snippet.endswith('mmBind();\n'):
        raise SystemExit('unexpected snippet tail: %r' % snippet[-40:])

    # ---- app.js: 1) modal key handler + Esc opener ----
    app = replace_once(
        app,
        "  window.addEventListener('keydown', (e) => {\n"
        "    if (ST.statsOpen) { if (e.key === 'Escape') { e.preventDefault(); closeStats(); } return; }\n",
        "  window.addEventListener('keydown', (e) => {\n"
        "    if (ST.mmOpen) { mmKeydown(e); return; } // w3-r19-menus: menu modal key handling (Esc closes, arrows move focus, Enter activates)\n"
        "    if (ST.statsOpen) { if (e.key === 'Escape') { e.preventDefault(); closeStats(); } return; }\n",
        'keydown-head')

    app = replace_once(
        app,
        "      return;\n"
        "    }\n"
        "    if (e.target && ['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName)) return;\n",
        "      return;\n"
        "    }\n"
        "    if (MM_ENABLED && e.key === 'Escape' && !ST.statsOpen && !ST.endOpen) { e.preventDefault(); openMainMenu(); return; } // w3-mainmenu-trial: Esc opens the main menu (opt-in only)\n"
        "    if (e.target && ['INPUT', 'TEXTAREA', 'SELECT'].includes(e.target.tagName)) return;\n",
        'esc-open')

    # ---- app.js: 2) wheel guard ----
    app = replace_once(
        app,
        "    if (ST.endOpen || ST.statsOpen) return;\n",
        "    if (ST.endOpen || ST.statsOpen || ST.mmOpen) return;\n",
        'wheel-guard')

    # ---- app.js: 3) insert the unchanged snippet right before the debug API block ----
    api_marker = '/* ------------------------------ debug API ------------------------------- */\n'
    app = replace_once(app, api_marker, snippet + '\n' + api_marker, 'snippet-before-api')

    # ---- app.js: 4) debug API additions (same names as the trial) ----
    app = replace_once(
        app,
        "  setStatsTab(tab) { return setStatsTab(tab); },\n",
        "  setStatsTab(tab) { return setStatsTab(tab); },\n"
        "  // ---- w3-r19-menus API (rebased w3-mainmenu-trial; only effective with ?mainmenu=1; see engine-spec/W3-R19-MENUS-2026-12-22.md) ----\n"
        "  openMainMenu() { return openMainMenu(); },\n"
        "  closeMainMenu(resume = true) { return mmClose(!!resume); },\n"
        "  toggleMainMenu() { return ST.mmOpen ? mmClose(true) : openMainMenu(); },\n"
        "  getMainMenuState() { return mmState(); },\n"
        "  mainMenuAct(act) { const i = MM_ITEMS.findIndex((it) => it.act === act); if (i < 0) return null; mmActivate(i); return mmState(); },\n"
        "  mainMenuHover(i) { if (!MM_ENABLED) return mmState(); mmSetHover(i == null ? -1 : Number(i)); return mmState(); },\n"
        "  mainMenuFocus(i) { if (!MM_ENABLED) return mmState(); mmSetFocus(Number(i) || 0); return mmState(); },\n",
        'api-additions')

    # ---- index.html ----
    html = replace_once(
        html,
        '  <img class="ui menu-ico" src="/ui/MenuMenuNormal.png" style="left:1862.5px;top:12px;width:32px;height:32px" alt="菜单" title="菜单（装饰）">\n',
        '  <img class="ui menu-ico" id="menu-open" src="/ui/MenuMenuNormal.png" style="left:1862.5px;top:12px;width:32px;height:32px" alt="菜单" title="主菜单（Esc；仅 ?mainmenu=1 试验开关启用）">\n',
        'menu-open-img')
    html = replace_once(
        html,
        '    <div id="end-note" role="status" hidden>浏览器原型不可离开地图；请使用“返回地图”。</div>\n  </div>\n',
        '    <div id="end-note" role="status" hidden>浏览器原型不可离开地图；请使用“返回地图”。</div>\n  </div>\n'
        '  <!-- w3-mainmenu-trial: opt-in in-game main menu overlay (?mainmenu=1). Hidden by default; does not affect default path. Rebased onto c6 in w3-r19-menus. -->\n'
        '  <div id="mainmenu" hidden role="dialog" aria-modal="true" aria-label="主菜单" data-trial="w3-mainmenu-trial">\n'
        '    <canvas id="mmcanvas" width="1920" height="1080" aria-hidden="true"></canvas>\n'
        '    <button id="mm-close" type="button" class="mm-hit" tabindex="-1" aria-label="关闭主菜单（Esc）"></button>\n'
        '    <div id="mm-items"></div>\n'
        '    <div id="mm-note" role="status" hidden></div>\n'
        '  </div>\n',
        'mainmenu-container')

    # ---- app.css: append the unchanged mainmenu block (no full-file rewrite) ----
    if '#mainmenu {' in css or 'mmcanvas' in css:
        raise SystemExit('css already contains a mainmenu block')
    if not css.endswith('\n'):
        css += '\n'
    css += '\n' + read(os.path.join(SRC, 'mainmenu.append.css'))

    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'app.js'), 'w', encoding='utf-8', newline='') as f:
        f.write(app)
    with open(os.path.join(OUT, 'app.css'), 'w', encoding='utf-8', newline='') as f:
        f.write(css)
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8', newline='') as f:
        f.write(html)
    print('OK: patched public/app.js, public/app.css, public/index.html')


if __name__ == '__main__':
    sys.exit(main())
