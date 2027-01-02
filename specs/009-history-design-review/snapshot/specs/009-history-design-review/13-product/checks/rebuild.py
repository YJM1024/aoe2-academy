"""009 离线设计稿。仅拼合本轮编辑片段和已锁定的合成材料。"""
from pathlib import Path
import re,json,subprocess,hashlib,csv,sys,os
D=Path(__file__).resolve().parents[2]
N=D/'13-product'
C=N/'sources'
def rows(path,header=True):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f)) if header else list(csv.reader(f))[1:]
def pack(data):
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def digest(b):
    return hashlib.sha256(b).hexdigest()
def make():
    # 只读取有显式名单的本轮素材，原稿只静态比对。
    included=set()
    def source(name):
        if name in included or not re.fullmatch(r'[a-z-]+\.(inc|css|js)',name):raise ValueError(name)
        included.add(name)
        x=(C/name).read_text(encoding='utf-8')
        return re.sub(r'/\*@include ([a-z-]+\.inc)\*/',lambda m:source(m[1]),x)
    P=D.parents[1]/'outputs/design-pilot/kpx-01/11/0002/out'
    idx={k:rows(P/(k+'.csv'),False) for k in ('professions','questions')}
    assert [len(i) for i in idx.values()]==[99,83]
    q=D/'09-ai-review'
    report={'sentences':rows(q/'09F-sentences.csv'),'claims':rows(q/'09F-claims.csv'),
            'layers':rows(N/'13B1-layers.csv'),'fields':rows(N/'13B1-fields.csv')}
    assert [len(i) for i in report.values()]==[109,349,23,64]
    report['atoms']=json.loads((q/'09F-input.json').read_text())['atoms']
    assert len(report['atoms'])==64
    report['economy']=json.loads((q/'economy.json').read_text())
    assert len(report['economy']['rows'])==6
    css='\n'.join(source(k+'.css') for k in 'base m w k b report study lesson series team shared economy trial skin'.split())
    js="'use strict';\nconst Trials={},KPX="+pack(idx)+",REPORT="+pack(report)+";\n"
    for name in 'shell art trial m w k b'.split():
        text=source(name+'.js')
        js+='\n// 009 / '+name+'\n'+text+'\n;\n'
    js+='\nstart();\n'
    assert {f.name for f in C.glob('*.inc')}<=included
    if re.search(r'</script',js,re.I) or re.search(r'</style',css,re.I):raise ValueError('内联终止')
    subprocess.run(['node','--check'],input=js,text=True,check=True)
    html='''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0b1522">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>帝国学院 · 合成教学</title>
<style>'''+css+'''</style>
</head>
<body>
<a class="skip" href="#main" data-a="skip">跳到正文</a>
<div id="app"><noscript>请在启用 JavaScript 的本地浏览器中打开离线设计稿。</noscript></div>
<dialog id="panel" class="light" aria-labelledby="ptitle">
 <div class="panel-head">
  <h2 id="ptitle" tabindex="-1"></h2>
  <div class="bar">
   <button id="previous" type="button" class="quiet" data-a="close" hidden>上一层</button>
   <button type="button" class="quiet" aria-label="资料范围与设置" data-a="access">资料</button>
   <button type="button" class="quiet" data-a="close" aria-label="关闭当前层">关闭</button>
  </div>
 </div>
 <div id="pbody"></div>
</dialog>
<div id="toast" role="status" aria-live="polite" hidden></div>
<script>'''+js+'''</script>
</body>
</html>
'''
    return html.encode(),included
if __name__=='__main__':
    raw,names=make()
    assert raw==(N/'index.html').read_bytes(),'原型与分片不一致'
    print(len(names),'片段一致',len(raw),digest(raw))
