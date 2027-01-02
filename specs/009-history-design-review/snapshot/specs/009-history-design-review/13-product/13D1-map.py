"""校验交接关系，可跟点编号、主对象编号、页面或验例查询。无服务、无写入。"""
from pathlib import Path
import csv,hashlib,json,collections,sys,re
from functools import lru_cache
COLS='点编号,交付等级,页面,验例,设计定位,实读,可证边界,生产责任,下一步验法,拒收或回退'.split(',')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
@lru_cache(None)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        tab=list(csv.DictReader(f))
    assert tab and all(None not in r and all(isinstance(x,str) and x.strip() for x in r.values()) for r in tab),p
    return tab
@lru_cache(None)
def log(p):
    x=json.loads(p.read_bytes())
    assert x['version']==sha(N/'index.html') and x['status']==0 and not x['errors'] and x['offline'],p
    assert p.name==x['role']+'-'+str(x['width'])+'.json',p
    return x['results']
@lru_cache(None)
def location(s):
    f,number=s.rsplit('#',1)
    p=(N/f).resolve()
    assert N.parent in p.parents and p.is_file() and p.suffix in ('.csv','.md','.json','.py'),s
    assert 1<=int(number)<=len(p.read_bytes().splitlines()),s
    lines=p.read_text(encoding="utf-8-sig").splitlines()
    i=int(number)-1
    line=lines[i]
    assert p.suffix!='.csv' or i>0,s
    if p.suffix=='.md' and i+1<len(lines):
        assert not (lines[i+1].strip().startswith('|') and not lines[i+1].strip().strip('|:- ')),s
    assert line.strip() and not re.fullmatch(r"[ |:\-]+",line),s
    return p
def entries(s):return [] if s=='-' else s.split()
def hit(s):
    f,num=s.rsplit('#',1)
    assert re.fullmatch('[a-z]+-[0-9]+',f) and int(num)>=1,s
    row=log(N/'visits'/(f+'.json'))[int(num)-1]
    assert row['kind']=='check' and json.dumps(row['actual'],sort_keys=True,allow_nan=False)==json.dumps(row['expected'],sort_keys=True,allow_nan=False),s
    return f.split('-')[1],row
def validate(t,r):
    assert list(r)==COLS and t['点编号']==r['点编号'],(list(r),r['点编号'])
    assert all(v.strip()==v and '\n' not in v for v in r.values())
    grade=r['交付等级']
    assert grade in ('片段','相关','设计','历史'),grade
    assert (grade=='历史')==(t['原范围']=='引擎历史')
    assert grade!='片段' or t['树']=='功能'
    assert set(entries(r['页面']))<={x['历史页号'] for x in read(N/'ownership-pages.csv')},r['页面']
    cases=entries(r['验例'])
    assert set(cases)<={x['id'] for x in read(N/'acceptance.csv')},cases
    assert r['设计定位']!='-'
    for x in entries(r['设计定位']):location(x)
    widths=set()
    for x in entries(r['实读']):
        width,row=hit(x)
        assert row['id'] in cases,(x,row['id'],cases)
        widths.add(width)
    if grade in ('片段','相关'):
        assert {'390','1440'}<=widths and entries(r['页面']),widths
    else:assert not widths
    assert all(r[k]!='-' for k in COLS[-4:])
def qa(rows):
    assert list(rows[0])=='验例,依据,输入与正验,反例与拒收,恢复,仍待实测'.split(',')
    assert len(rows)==36 and {t['验例'] for t in rows}=={t['id'] for t in read(N/'acceptance.csv') if t['level']=='契约'}
    for x in rows:
        assert entries(x['依据'])
        for t in entries(x['依据']):location(t)

N=Path(__file__).resolve().parent
ROOT=N.parents[2]
C9='70c501c6377a6d8d464774c82ae81b9b4eba5ea54eaa2f110ea44e6f152e12fe'
def check_source():
    files=read(N/'13D1-base.csv')
    items={x['包内路径']:x['SHA256'] for x in files}
    assert len(files)==len(items)==899
    canonical=''.join(f'{h}  {p}\n' for p,h in sorted(items.items()))
    assert hashlib.sha256(canonical.encode()).hexdigest()==C9
    for f,h in items.items():
        assert ROOT in (ROOT/f).resolve().parents and sha(ROOT/f)==h,f

def indexed(rows,k):
    tab={x[k]:x for x in rows}
    assert len(rows)==len(tab)
    return tab

def cross(a,b):
    return ' '.join(sorted(set(entries(a)) & set(entries(b)))) or '-'

def edge_rows(tree,points,p3):
    direct=set()
    for i,edge in enumerate(read(N/'ownership-edges.csv'),2):
        f,t=edge['功能'],edge['技术']
        assert (f,t) not in direct
        direct.add((f,t))
        sides=int(f in p3)+int(t in p3)
        for k,h in [('功能',f),('技术',t)]:
            assert tree[h]['树']==k and tree[h]['主对象ID']==edge[k+'主对象']
            assert read(N/'ownership.csv')[int(edge[k+'行'])-2]['点编号']==h
        control='只回查历史侧' if '引擎历史' in (edge['功能范围'],edge['技术范围']) else (
                '按组合另验' if '分项核验' in (edge['功能范围'],edge['技术范围']) else '两端分别验再联调')
        yield {'关系行':str(i),'功能':f,'技术':t,'功能行':edge['功能行'],'技术行':edge['技术行'],
               '主对象对':edge['功能主对象']+' '+edge['技术主对象'],'P3端数':str(sides),
               '功能交付':points[f]['交付等级'],'技术交付':points[t]['交付等级'],
               '所列页交集':cross(points[f]['页面'],points[t]['页面']),
               '所列题交集':cross(points[f]['验例'],points[t]['验例']),'联调边界':control}
    expected={'S2.02','V7.03','S4.01','S4.02','S4.03'}
    assert {k for k,x in tree.items() if x['对端编号']=='独立出口'}==expected
    for name in ('功能','技术'):
        assert direct=={(h,j) if name=='功能' else (j,h)
                       for h,x in tree.items() if x['树']==name and h not in expected
                       for j in entries(x['对端编号'])}

def rotated_key(role,n,w,row):
    # C9 题在两种起始宽度交替用键盘和指针，题内还改变尺寸。先逐档验证差异，再按原序号配对。
    size=[390,844] if w=='390' else [1440,900]
    tag='×'.join(map(str,size))
    label=row['label']
    val=row['actual']
    if role=='owner':
        assert n==233 and label=='R7 横竖屏大字 knowledge 初次返回'
        assert row['viewport']==val[1]==size and val[0]=='knowledge'
        val=[val[0],'起始档',val[2]]
    elif n==1057:
        assert label==f'C9 R7 M04 原复习已结束 · {tag} 只回合法分区及终态'
        assert row['viewport']==size and val==[0,0,True,True,'']
        label=label.replace(tag,'起始档')
    else:
        offset=130 if n>=925 else 0
        unit=n-offset
        scale='大字' if offset else '常规'
        slot,first=next((slot,first) for slot,first in
            [('knowledge',800),('report',824),('plan',848),('branch',874),('exercise',903)] if unit<=first+18)
        keyboard=(slot in ('knowledge','plan','exercise'))==(w=='390')
        mode='键盘' if keyboard else '指针'
        root=f'C9 R7 M04 {scale} · {slot} '
        assert label.startswith(root+mode+' ')
        suffix=label[len(root+mode):]
        if unit in (first,first+18):
            window='初次' if unit==first else tag
            assert suffix==f' {window} · 同趟标题字框、环四边与正文资格'
            assert val[0]==row['viewport']==size and len(val[1])==16
            assert val[1][0]==slot and val[1][-1] is (w=='1440')
            # 停靠只在宽档出现。保留正文、焦点、命中和其余所有业务判据。
            val=['起始档',val[1][:-1]+['按宽停靠'],*val[2:]]
            suffix=suffix.replace(tag,'起始档')
        elif unit==895:
            assert suffix==' 独立复习 提交前核本人内容' and row['viewport']==size
            assert val==[root+mode+' 独立复习','信心 81%']
            val=[root+'双输入 独立复习',val[1]]
        label=root+'双输入'+suffix
    return f'{n} '+label,val

def observation(v):
    # 比对同一试题。视口尺寸随宽度变化，界面指纹只在同一宽度内对照首份。
    w,r=hit(v)
    label=r['label']
    val=r['actual']
    name,index=v.split('#')
    role=name.split('-')[0]
    n=int(index)
    if (role=='owner' and n==233) or (role=='common' and (795<=n<=921 or 925<=n<=1051 or n==1057)):
        label,val=rotated_key(role,n,w,r)
    if v.startswith('screen-') and label=='视觉视口实际放大 200%，保留布局宽高':
        width,height=(390,844) if w=='390' else (1440,900)
        assert val==[width,height,1,2,width//2,height//2]
        val='视觉放大两倍'
    if v.startswith('screen-') and '像素画布 200% 等效重排' in label:
        width,height=(640,1280) if w=='390' else (1440,900)
        assert label==f'另测 {width}×{height} 像素画布 200% 等效重排'
        assert val==[width//2,height//2,2,1,width//2,height//2]
        label=val='两倍重排'
    if v.startswith('shell-') and '逐字与首份对照' in label:
        assert re.fullmatch('[a-f0-9]{64}',val[0]) and val[1] is False
        val='同宽首份一致且无后轨'
    return w,(v.split('-')[0],r['id'],r['route'],label,json.dumps(val,sort_keys=True))
def paircheck(h,r):
    obs=[observation(v) for v in entries(r['实读'])]
    def side(w):return collections.Counter(value for width,value in obs if width==w)
    assert side('390')==side('1440'),(h,side('390')-side('1440'),side('1440')-side('390'))

def detail(points):
    lookup=collections.defaultdict(list)
    for h,r in points.items():
        assert len(set(entries(r['实读'])))==len(entries(r['实读'])),h
        for v in entries(r['实读']):lookup[v].append(h)
    for v,s in sorted(lookup.items()):
        w,x=hit(v)
        file=v.split('#')[0]+'.json'
        yield {'实读':v,'页面或面板所在路由':x['route'] or '-','验例':x['id'],'判读项':x['label'],
               '结果值':json.dumps(x['actual'],ensure_ascii=False,separators=(',',':'),sort_keys=True),
               '结果文件':file,'引用点':' '.join(s)}

@lru_cache(None)
def upstream():
    # T082 的历史对照保留备查。按本包内已签阶段的实际修订重新取值。
    base=N.parent
    wiki=read(base/'12-wiki-data/trace.csv')
    know=read(base/'11-knowledge/trace.csv')
    historical=read(N/'ownership-p3.csv')
    assert len(wiki)==len(historical)==108 and len(know)==34
    result={};seen=set()
    roots={'09':'09-ai-review','10':'10-cross-match','11':'11-knowledge','12':'12-wiki-data'}
    for number,row in enumerate(historical,2):
        h=row['点编号']
        assert h not in result and int(row['009第12行'])==number
        w=wiki[number-2]
        assert w['点编号']==h and w['设计']==row['12设计'] and w['补充理由与验法']==row['12修订验法']
        refs=[f"../12-wiki-data/trace.csv#{number}"]
        answer=[('规则',refs[0],w['设计'],w['补充理由与验法'])]
        if row['009第11行']!='-':
            i=int(row['009第11行'])
            assert 2<=i<=len(know)+1 and i not in seen
            seen.add(i)
            k=know[i-2]
            assert k['点编号']==h
            loc=f"../11-knowledge/trace.csv#{i}"
            refs.append(loc)
            direct=[]
            for link in k['设计'].split():
                if link=='11B2.md#9':
                    direct.extend(f'11B2.md#{j}' for j in range(11,15))
                else:direct.append(link)
            refs.extend('../11-knowledge/'+v for v in direct)
            answer.append(('知识',loc,' '.join(direct),k['正验'],k['反验与边界']))
        else:
            assert h not in {r['点编号'] for r in know}
        for origin in row['009补充依据'].split(','):
            stage,file=origin.split('/',1)
            ref={'11/11D2-training.md#53':'11D2-training.md#57',
                 '11/11D2-training.md#72':'11D2-training.md#76'}.get(origin,file)
            link='../'+roots[stage]+'/'+ref
            path=location(link)
            title=path.read_text().splitlines()[int(ref.split('#')[1])-1]
            assert title.startswith('## '),link
            refs.append(link)
            answer.append(('补证',link,title))
        for link in refs:location(link)
        result[h]=answer
    assert seen==set(range(2,36))
    return result

def lookup(arg,tree,points,ent,p3):
    subset=[(h,x) for h,x in tree.items() if arg in {h,x['主对象ID'],*entries(points[h]['页面']),
             *entries(points[h]['验例']),*entries(x['试点关联页']),*entries(x['P3交接页'])}]
    if not subset: print(arg,'没有匹配条目')
    for h,x in subset:
        e=ent[x['主对象ID']]
        print('\n',h,x['末项'],x['原范围'],x['原树判据'])
        print('主对象',e['实体ID'],e['名称'],e['约束'])
        if h in p3:print('P3 原责任及试点口径',p3[h]['原责任'],p3[h]['试点口径'],'追加页',p3[h]['追加验收页'])
        if h in p3:
            for row in upstream()[h]:print('本版',*row)
        print('原对端',x['对端编号'])
        for k,v in points[h].items(): print(k,v)
        for v in entries(points[h]['实读']):
            _,r=hit(v)
            print(v,r['id'],r['route'],r['label'],repr(r['actual']))
        if x['对端编号']!='独立出口':
            for target in entries(x['对端编号']):
                print('对端',target,tree[target]['末项'],points[target]['交付等级'],points[target]['生产责任'])

def check():
    check_source()
    tree=indexed(read(N/'ownership.csv'),'点编号')
    ent=indexed(read(N/'ownership-entities.csv'),'实体ID')
    p3=indexed(read(N/'ownership-p3.csv'),'点编号')
    points=indexed(read(N/'13D1-points.csv'),'点编号')
    assert upstream().keys()==p3.keys()
    assert len(points)==816 and list(points)==list(tree) and len(p3)==108
    assert len(ent)==110 and len({x['主对象ID'] for x in tree.values()})==98
    for h,x in tree.items():
        validate(x,points[h])
        paircheck(h,points[h])
        assert h in entries(ent[x['主对象ID']]['主'+x['树']])
        assert (h in p3)==(x['P3专项行']!='-')
        if h in p3:assert p3[h]['总表行']==x['原索引及试点行']
    qa(read(N/'13D1-qa-cases.csv'))
    for code in ('F09.01.a','F14.01.a','F53.02','F54.02','F62.02','F66.02'):
        assert points[code]['交付等级']=='相关',code
    for code in ('F51.02','F54.01','F58.02','F58.04','F66.03'):
        assert points[code]['交付等级']=='片段',code
    for h,x in p3.items():
        assert set(entries(x['追加验收页']))<=set(entries(points[h]['页面'])),h
    for group,denom in ((tree,[144,334,323,15]),(p3,[32,57,19,0])):
        c=collections.Counter(points[h]['交付等级'] for h in group)
        nums=[c[k] for k in ('片段','相关','设计','历史')]
        assert nums==denom,nums
    edges=list(edge_rows(tree,points,p3))
    assert edges==read(N/'13D1-edges.csv')
    assert collections.Counter(x['P3端数'] for x in edges)=={'0':758,'1':52,'2':95}
    visits=list(detail(points))
    assert visits==read(N/'13D1-proof.csv')
    print('原包',C9,'关系',len(edges),'逐值实读去重',len(visits))
    for title,group in [('全树',tree),('P3',p3)]:
        print(title,len(group),collections.Counter((tree[h]['树'],points[h]['交付等级']) for h in group))
    for arg in sys.argv[1:]:lookup(arg,tree,points,ent,p3)

if __name__=='__main__':check()
