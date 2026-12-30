import json, sys

ROOT = 'playback/game-ui/work/w1-r26-world-tone'
base = open(ROOT + '/snapshot/app.js.base-4818bdd9').read()
lut = json.load(open(ROOT + '/analysis/lut-r25.json'))

TINT_LINE = "const TINT_MODE = TINT_Q === null ? 't3' : (TINT_PRESETS[TINT_Q] ? TINT_Q : null);\n"
assert base.count(TINT_LINE) == 1
FOG_ANCHOR = "  // W2 HP bars: drawn after the world post-pass (vignette) so the bottom soft-shadow does not tint them; the native\n"
assert base.count(FOG_ANCHOR) == 1


def consts(allow_lut):
    arrs = "\n".join(
        "const WTONE_LUT_%s = new Uint8Array([%s]);" % (ch, ",".join(str(v) for v in lut[ch]))
        for ch in "RGB"
    )
    mod = ("WTONE_Q === 'filter' ? 'filter' : WTONE_Q === 'lut' ? 'lut' : null" if allow_lut
           else "WTONE_Q === 'filter' ? 'filter' : null")
    return (
        "\n// W1-R26-WTONE-FILTER: opt-in world tone calibration (default off = unchanged R25 path; ?wtone=filter or ?wtone=off).\n"
        "// Same per-channel 256-entry LUT as the R25 ?wtone=lut candidate, applied to the #map canvas after fog and before\n"
        "// HP bars through a 2D-context SVG filter (url(#wtone-lut), feComponentTransfer table) -- NO getImageData/putImageData\n"
        "// readback. Near-black guard (max(R,G,B) <= 10 untouched) is realised inside the same filter graph.\n"
        "// Evidence: playback/engine-spec/R26-B-WORLD-TONE-2026-12-24.md\n"
        "const WTONE_Q = new URLSearchParams(location.search).get('wtone');\n"
        "const WTONE_MODE = " + mod + ";\n" + arrs + "\n"
        "let WTONE_FILTER_EL = null;\n"
        "function wtoneFilterInstall() {\n"
        "  if (WTONE_FILTER_EL) return;\n"
        "  const tbl = (a) => Array.from(a, (v) => ((v + 0.5) / 255).toFixed(7)).join(' ');\n"
        "  const thr = '0 '.repeat(11) + '1 '.repeat(244) + '1';   // 1 where channel > 10, 0 otherwise (256 entries)\n"
        "  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');\n"
        "  svg.setAttribute('width', '0'); svg.setAttribute('height', '0'); svg.setAttribute('aria-hidden', 'true');\n"
        "  svg.style.position = 'absolute'; svg.style.left = '0'; svg.style.top = '0';\n"
        "  svg.innerHTML = '<defs><filter id=\"wtone-lut\" color-interpolation-filters=\"sRGB\" x=\"0\" y=\"0\" width=\"100%\" height=\"100%\">' +\n"
        "    '<feComponentTransfer result=\"tone\"><feFuncR type=\"table\" tableValues=\"' + tbl(WTONE_LUT_R) + '\"/><feFuncG type=\"table\" tableValues=\"' + tbl(WTONE_LUT_G) + '\"/><feFuncB type=\"table\" tableValues=\"' + tbl(WTONE_LUT_B) + '\"/></feComponentTransfer>' +\n"
        "    '<feComponentTransfer in=\"SourceGraphic\" result=\"gt\"><feFuncR type=\"table\" tableValues=\"' + thr + '\"/><feFuncG type=\"table\" tableValues=\"' + thr + '\"/><feFuncB type=\"table\" tableValues=\"' + thr + '\"/></feComponentTransfer>' +\n"
        "    '<feColorMatrix in=\"gt\" type=\"matrix\" values=\"0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1 1 1 0 0\" result=\"mask\"/>' +\n"
        "    '<feComposite in=\"tone\" in2=\"mask\" operator=\"in\" result=\"toneIn\"/><feComposite in=\"SourceGraphic\" in2=\"mask\" operator=\"out\" result=\"origOut\"/>' +\n"
        "    '<feMerge><feMergeNode in=\"toneIn\"/><feMergeNode in=\"origOut\"/></feMerge></filter></defs>';\n"
        "  document.body.appendChild(svg);\n"
        "  WTONE_FILTER_EL = svg;\n"
        "}\n"
    )


def draw_block(allow_lut):
    b = (
        "  // W1-R26-WTONE-FILTER post-pass (opt-in ?wtone=filter): tone LUT on the world canvas only, after fog, before HP bars.\n"
        "  // Self drawImage through an SVG filter; no readback. State saved/restored so the rest of draw() is unaffected.\n"
        "  if (WTONE_MODE === 'filter') {\n"
        "    if (!WTONE_FILTER_EL) wtoneFilterInstall();\n"
        "    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';\n"
        "    ctx.filter = 'url(#wtone-lut)'; ctx.drawImage(cv, 0, 0); ctx.restore();\n"
        "  }\n"
    )
    if allow_lut:
        b += (
            "  // A/B control only: R25 reference implementation (?wtone=lut, getImageData/putImageData).\n"
            "  if (WTONE_MODE === 'lut') {\n"
            "    const im = ctx.getImageData(0, 0, 1920, 1080), d = im.data;\n"
            "    for (let i = 0; i < d.length; i += 4) { const r0 = d[i], g0 = d[i + 1], b0 = d[i + 2]; if ((r0 > 10 || g0 > 10 || b0 > 10)) { d[i] = WTONE_LUT_R[r0]; d[i + 1] = WTONE_LUT_G[g0]; d[i + 2] = WTONE_LUT_B[b0]; } }\n"
            "    ctx.putImageData(im, 0, 0);\n"
            "  }\n"
        )
    return b


def build(allow_lut):
    out = base.replace(TINT_LINE, TINT_LINE + consts(allow_lut), 1)
    out = out.replace(FOG_ANCHOR, draw_block(allow_lut) + FOG_ANCHOR, 1)
    assert out.count("WTONE_FILTER_EL") >= 3
    return out


for allow_lut, name in ((False, 'wtone-filter.js'), (True, 'wtone-both.js')):
    txt = build(allow_lut)
    open(ROOT + '/variants/' + name, 'w').write(txt)
    print(name, len(txt), 'bytes sha', __import__('hashlib').sha256(txt.encode()).hexdigest()[:16])
