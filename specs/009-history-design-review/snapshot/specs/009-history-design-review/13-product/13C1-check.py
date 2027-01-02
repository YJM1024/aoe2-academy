"""13C1 检查实走记录绑定、逐题覆盖及关键交接。不会启动浏览器。"""
from collections import Counter,defaultdict
from pathlib import Path
import csv,hashlib,json,re
N=Path(__file__).resolve().parent
Q=N.parent/'09-ai-review'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    with p.open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def key(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,allow_nan=False)
def terms(s):
    for group in s.split():
        lo,*hi=map(int,group.split('..'))
        end=hi[0] if hi else lo
        assert 0<lo<=end
        yield from range(lo,end+1)
def check_return(entries,width):
    # 逐趟按原始顺序及实际类型查验。分别达标的旧焦点和另一趟预开状态不能拼成通过。
    starts=[i for i,r in enumerate(entries) if r['label'].startswith('S02 单次 ')]
    assert len(starts)==78 and starts==list(range(starts[0],starts[0]+78))
    pos=starts[0]
    base=['G2','斥候',True]
    for place,page,action,terms in [
            ('knowledge','K01','继续读外路启动窗口',['外路启动窗口','25:18']),
            ('report','M06','续读报告',['F303','续投令']),
            ('exercise','K04','继续复习',['题三 · 已见，只复习','149 秒']),
            ('plan','B01','重开赛前计划',['计划 P@1','SER-3@1','SET@1']),
            ('branch','B01','重开渡口分支',['预置版 1','25:22','西坡 2 倍'])]:
        for prior,opened in [('直达',[]),('只开本人',[place]),('只开他行',['knowledge' if place=='report' else 'report'])]:
            tag=f'S02 单次 {place} {prior} '
            back=dict(desk='我的学院',action=action,row=place,slot='svAt-'+place,expanded=True,detail=True,
                      active=True,inside=True,hit=True,ring=True,frame=True,note='')
            wanted=[('原资料','W01',base),('前态','W01',[action,opened,True]),('目标',page,['#'+page,terms])]
            if place=='exercise':wanted.append(('揭晓',page,True))
            wanted.extend([('本行展开及焦点','W01',[back,sorted({place,*opened}),base]),
                           ('关闭仍在底页','W01',['#W01',True,base])])
            for phase,route,value in wanted:
                r=entries[pos];pos+=1
                assert r['label']==tag+phase and r['route']=='#'+route and r['kind']=='check' and r['id']=='AC101'
                assert key(r['viewport'])==key([width,844 if width==390 else 900])
                assert key(r['actual'])==key(r['expected'])==key(value),(phase,pos)
                if phase=='本行展开及焦点':
                    assert r['focus'][0]=='BUTTON' and r['focus'][2:]==['svContinue',action]
                if phase=='关闭仍在底页':assert r['focus'][2]=='access'
    assert pos==starts[-1]+1

def check_arrival(records):
    responses={r['id']:r for r in json.loads((Q/'09C-vectors.json').read_text())['responses']}
    event,=responses['C3']['cells']['arrival']
    arrival=responses['C3']['proofs'][event]
    plan=responses['C1']['cells']['plan']
    breach=json.loads((Q/'bridge.json').read_text())['after']['breach_ms']
    assert key(arrival)==key(dict(kind='arrival',target='G/inside',units=['a9','a10','a11','a12'],
                                  task_root='FG-01/A/1',at_ms=1582000,locator='E08/arrival'))
    assert plan['target']==arrival['target'] and plan['inclusive'] is True
    assert type(plan['arrive_by_ms']) is type(breach) is int
    assert (arrival['at_ms']-plan['arrive_by_ms'],arrival['at_ms']-breach)==(22000,12000)
    expected=['26:22','东门内侧 G/inside','晚交接 22 秒','晚破口 12 秒','实隔 42 秒']
    def expect(name,parts):
        r,=[r for r in records if r['label']=='R4 '+name and r['kind']=='check']
        assert r['id']=='AC045' and key(r['actual'])==key([[parts,[]],[parts,[]]]),name
    expect('到齐与手选位置分开',expected+['C3.arrival','FG-01/A/1','渡口 · 仅为手选场景'])
    expect('时点回执不带地点、路段、两差',['E08.order','E08.accept','E08.start','E08.arrive','1540000','1582000'])
    expect('地点另取，两差独立保留',['未取地点','晚交接 22 秒','晚破口 12 秒'])
    expect('撤交接比较只留破口差',['26:22','晚破口 12 秒','实隔 42 秒'])
    for wrong in ['原件误标渡口','原件误标门外','原件只写东门','原件换任务','原件少一骑','原件晚一毫秒','原件换席','原件换构建']:
        expect(wrong+' 隔离原件',['25:40','26:00'])
        expect(wrong+' 后退仍停用',['25:40'])
        expect(wrong+' 核准后仍需重签',['25:40'])
        expect(wrong+' 重签后重算',expected)

def check_rotation(entries,width):
    # 同次的真实文字边界与命中、按钮环及切换后的保留条件。键序按本次记录核。
    group=[i for i,r in enumerate(entries) if r['label'].startswith('R7 横竖屏大字 ')]
    assert group==list(range(232,245))
    size=[width,844 if width==390 else 900]
    for n,(name,title) in enumerate((('knowledge','继续读外路启动窗口'),('report','续读报告'),
                                    ('plan','重开赛前计划'),('branch','重开渡口分支'))):
        for j,label in enumerate(('初次返回','844','390')):
            if j:size=[844,390] if j==1 else [390,844]
            row=entries[232+n*3+j]
            assert row['id']=='AC101' and row['kind']=='check' and row['route']=='#W01'
            assert row['label']==f'R7 横竖屏大字 {name} {label}'
            assert row['heading']=='我的学院' and row['focus']==['BUTTON','','svContinue',title]
            expect=[name,size,[name,True,True,True,True,True,True,True,'17.5px','']]
            assert key(row['viewport'])==key(size)
            assert key(row['actual'])==key(row['expected'])==key(expect)
    row=entries[244]
    assert row['id']=='AC101' and row['kind']=='check' and row['route']=='#W01'
    assert row['label']=='R7 横竖屏大字 保留底页' and row['focus'][2]=='access'
    assert key(row['viewport'])==key([390,844])
    assert key(row['actual'])==key(row['expected'])==key(['#W01','G2','斥候',True])
    assert len(entries)==246
    raw=entries[245]
    assert raw['id']=='AC101' and raw['kind']=='mark' and raw['label']=='R7 本人四行十二次排版边界原数'
    for step,(slot,view,limits) in zip(entries[232:244],raw['actual'],strict=True):
        assert [slot,view]==step['actual'][:2]
        top,end,*lines,ring_top,ring_end,row_height=limits
        assert 0<=top<=ring_top<ring_end<=end<=view[1] and row_height>0
        assert lines and all(top<=lo<hi<=end for lo,hi in lines)

def check_bounds(rows):
    # 从字框原数和按钮坐标再算，不单凭原型检查所给的布尔标记。
    slots=Counter()
    scale=Counter()
    for step in rows:
        if step['kind']!='mark' or not step['label'].endswith('面板内界、整行、逐行标题、按钮与命中'):continue
        g=step['actual']
        x,y,right,bottom=g['area']
        w,h=step['viewport']
        assert 0<=x<right<=w and 0<=y<bottom<=h
        def inside(rect,pad=0):
            a,b,c,d=rect
            return x<=a-pad and a<c and c+pad<=right and y<=b-pad and b<d and d+pad<=bottom
        ink=g['ink']
        assert ink and all(inside(r) for r in ink) and inside(g['button'],4)
        if g['row'][3]-g['row'][1]<=bottom-y:assert inside(g['row'])
        flags=g['checks']
        assert flags['modal'] is (w<960)
        assert all(flags[q] is True for q in ['inkInside','inkClear','fit','open','readable','focus','visible','hit'])
        slot=flags['rowKey']
        assert step['focus'][2]=='svContinue' and flags['action']==['svContinue',slot]
        assert flags['details']=='svAt-'+slot and flags['view']==step['viewport']
        assert flags['outline']==['solid','2px','2px']
        slots[slot]+=1
        scale[flags['font']]+=1
    assert slots==dict(knowledge=40,report=44,plan=40,branch=40,exercise=48)
    assert scale=={'17.5px':106,'14px':106}

def inspect():
    assert __debug__
    h=sha(N/'index.html')
    cases={r['id']:r for r in read(N/'acceptance.csv') if r['level']=='操作'}
    assert len(cases)==74
    covered=defaultdict(set)
    tested={}
    index={}
    for log in sorted((N/'visits').glob('*.json')):
        data=json.loads(log.read_text())
        role,w=data['role'],data['width']
        assert log.name==f'{role}-{w}.json'
        assert data['status']==0 and data['offline'] is True and data['files']==1 and data['errors']==[]
        assert data['version']==h and data['runner']==sha(N/'checks/run.cjs')
        assert data['suite']==sha(N/'checks'/(role+'.cjs'))
        entries=data['results']
        tested[(role,w)]=entries
        assert data['count']==sum(r['kind']=='check' for r in entries)>0
        for n,r in enumerate(entries,1):
            ac=r['id']
            assert ac in cases and r['kind'] in ('mark','check') and r['label']
            assert len(r['viewport'])==2 and len(r['focus'])>=3
            if r['kind']=='check':
                assert key(r['actual'])==key(r['expected']),(log,n)
                covered[w].add(ac)
            index.setdefault((ac,role,w),[]).append(n)
    assert covered[1440]==covered[390]==set(cases)
    for w in (1024,768):assert {'AC038','AC039'}<=covered[w]
    for r in read(N/'13C1-index.csv'):
        i,k,w=r['验例'],r['检查作者'],int(r['宽度'])
        assert r['HTML摘要']==h and r['结果原件']==f'visits/{k}-{w}.json'
        c=cases[i]
        assert [r['题'],r['所经页'],r['观察目标']]==[c['family'],c['pages'],c['expect']]
        ids=index.pop((i,k,w))
        assert list(terms(r['操作前后记录号']))==ids
        assert sum(tested[k,w][j-1]['kind']=='check' for j in ids)==int(r['逐值核对数'])
        assert r['落点']==' '.join(sorted({tested[k,w][j-1]['route'] for j in ids}))
    assert not index
    for width in (390,1440):
        tests={r['label']:r['actual'] for r in tested['owner',width] if r['kind']=='check' and r['label'].startswith('P01 ')}
        for i,signal,root,start in [('3','FG-03/A','m4','1518000 毫秒 · 外路'),('2','FG-02/B','m3','1758000 毫秒 · 外路'),('5','FG-05/A','m6','1540000 毫秒 · 近路')]:
            raw=tests['P01 独立基线 原窗 0'+i]
            assert raw[:3]==[signal,'命令根 '+root,start]
            for mode in ('独立基线','已改路','未确认'):
                assert raw==tests['P01 '+mode+' 原窗 0'+i]==tests['P01 '+mode+' 前进回原窗 0'+i]
            assert tests['P01 回原研究，另查不改成员 0'+i]==[['0/1','0/1','1/1'],['FG-03/A']]
            assert tests['P01 本批假设未改写 0'+i] is True
    for width in (390,1440):
        tests=[r for r in tested['owner',width] if r['kind']=='check' and r['label'].startswith('J01 ')]
        for name,answer in [('03 改近路',['0/1','0/1','1/1']),('03 路径未知',['不可算','不可算','1/1'])]:
            one={r['label'].split(' · ')[-1]:r['actual'] for r in tests if name in r['label']}
            assert one['同批返回K02']==one['退回同批']==answer
            assert one['仅冻结03']==one['原样本与条件未变']==one['前进仍为原样本']
            assert one['仅冻结03'][:2]==[answer,['FG-03/A']]
            assert one['独立打开另取全体']==['4/6','3/5','3/6']
    for width in (390,1440):
        expected=set('E04.first E04.order E05.destroy E06.a E07.scout E07.free E07.commit E06.seen E06.d E06.b E07.block E07.receipt E08.order E08.accept E08.start E09.attack E06.a:due E09.breach E08.arrive'.split())
        for code in ('AC045','AC046'):
            data=[r for r in tested['owner',width] if r['id']==code]
            marked=[r['actual'] for r in data if r['label'].startswith('V01 原选择 ')]
            verified=[r['label'].split()[1] for r in data if r['kind']=='check' and r['label'].endswith(' 不露旧时限') and r['actual']==[False,False]]
            assert len(marked)==19 and set(marked)==expected and marked==verified
            assert any('保留原定目标时点' in r['label'] and r['actual']==['26:00 · E06.a:due'] for r in data)
            assert any('仍可辨原始估时' in r['label'] and r['actual']==[True,False,False] for r in data)
            assert any('到场仍可独立复算' in r['label'] and r['actual']==[['26:22 · E08.arrive'],['22 秒','12 秒']] for r in data)
    wanted_files={(k,w) for k in "report screen trial study wiki plan lesson series economy match learn team shell common visual journey owner gallery".split()
                  for w in ([1440,390,1024,768] if k in ('plan','wiki') else [1440,390,320] if k=='gallery' else [1440,390])}
    assert len(wanted_files)==41 and set(tested)==wanted_files
    assert {p.stem for p in (N/'views').glob('*.png')}=={
        page+'-'+str(w) for page in "M01 M04 M04arrival M06 M07 W01 W02 W03 K01 K02 K04 B01 B02 B03 B04".split()
        for w in (1440,390,320)}
    print('HTML',h,'实走记录',len(tested),'逐值核对',sum(r['kind']=='check' for run in tested.values() for r in run))
    print('按初始宽度去重，跨档布局另计',{k:len(v) for k,v in covered.items()})
    dimensions=[(1440,900),(1024,768),(768,1024),(390,844),(320,640),(844,390),
                *((w,820) for w in (759,760,959,960,1199,1200))]
    wanted={(r['历史页号'],w,y) for r in read(N/'ownership-pages.csv') if r['历史页号'][0]!='S'
            for j,(w,y) in enumerate(dimensions) if j<5 or r['历史页号'].endswith('01')}
    assert len(wanted)==128
    got=Counter()
    large=[]
    for r in tested['screen',1440]:
        a=r.get('actual')
        if r['id']=='AC103' and r['kind']=='mark' and isinstance(a,dict) and {'route','viewport','theme','demo'}<=set(a):
            slot=(a['route'].lstrip('#'),*a['viewport'])
            assert a['route']==r['route'] and a['viewport']==r['viewport'],slot
            if r['label'].startswith('320 大字、紧凑、低动、文字'):
                large.append(slot)
            else:
                assert r['label'].startswith('后 · 材料与范围'),r['label']
                got[slot]+=1
    assert large==[('M04',320,640)]
    assert got==Counter(wanted),(wanted-set(got),set(got)-wanted)
    print('逐页及断点',len(got),'组授权、材料、入口与布局')
    sentences=read(Q/'09F-sentences.csv')
    claims=read(Q/'09F-claims.csv')
    pairs=Counter((r['claim'],t) for r in claims for t in r['support'].split())
    for w in (1440,390):
        def labels(role,num):
            return [r['label'] for r in tested[role,w] if r['id']==num and r['kind']=='check']
        jobs=labels('common','AC002')
        for m in 'MWKB':
            for i in range(1,5):
                name=f'{m}01 → S0{i}'
                assert sum(t.startswith(name) for t in jobs)>=2,(w,name)
        assert {s[:2] for s in labels('journey','AC108') if s[:2] in ['F'+str(i) for i in range(1,9)]}=={'F'+str(i) for i in range(1,9)}
        def one(role,label):
            hits=[r for r in tested[role,w] if r['label']==label and r['kind']=='check']
            assert len(hits)==1,(role,label,w)
            return hits[0]
        check_arrival(tested['trial',w])
        check_return(tested['owner',w],w)
        check_rotation(tested['owner',w],w)
        check_bounds(tested['shell',w])
        for src,name in (('W01','knowledge'),('W04','report'),('B01','report')):
            back=f'R5 {src} → {name}'
            row=one('owner',back+' 重返本人原行并聚焦')
            heading,caption,selected,private=row['actual']
            assert row['route']=='#'+src and heading=='我的学院' and caption.strip()
            assert row['focus'][2]=='svContinue' and selected==name and private==''
            detail=one('owner',back+' 键盘返回同槽展开且详情可读')
            assert detail['route']==row['route'] and detail['focus']==row['focus']
            assert key(detail['actual'])==key(['svAt-'+name,True,True,True])
            closed=one('owner',back+' 再关闭才回底页及工具按钮')
            assert closed['focus'][2]=='access' and closed['actual']==['#'+src,True]
        assert one('owner','R5 W01 → knowledge 原构建和检索均保留')['actual']==['G2','斥候']
        assert one('shell','R5-S02 浏览器后退至本人原报告行')['actual']==['#W01',True,'我的学院','svContinue/report',1,True]
        for task in ('S02','S04'):
            for mod in 'MWKB':
                pick='R5-'+task+' '+mod+'01 → '+task+' '
                assert any(t.startswith(pick) and '焦点落在原行且控件全可见' in t for t in jobs),(pick,w)
        for label,ret in [
            ('关层后的底页可读且实际焦点唯一',['#K01',1,True]),
            ('本人层打开时后退只关层，底页仍是 K01',['#K01',1]),
            ('离开底页必须再退一步，回真实 M01',['#M01',False,True])]:
            row=one('lesson','R5/R6 '+label)
            assert row['route']==ret[0] and key(row['actual'])==key(ret)
        assert one('lesson','首错 · 移开焦点并等待超过 4.5 秒仍有说明')['actual']==[True,'101']
        assert any('信心 101 即时播报并关联' in t for t in labels('lesson','AC080'))
        actual=labels('report','AC027')
        assert {r['id']+' 分段' for r in sentences}<=set(actual)
        assert {'正文 · '+r['claim'] for r in claims}<=set(actual)
        assert Counter(tuple(s.split(' 原子 · ')) for s in actual if ' 原子 · ' in s)==pairs
        print(w,'四入口各四项公共任务，八题，报告逐句、子句、原子',len(sentences),len(claims),sum(pairs.values()))
    for p in sorted((N/'views').glob('*.png')):
        page,w=p.stem.split('-')
        assert any(sha(p) in r['label'] and r['route'].endswith(page[:3]) for r in tested['gallery',int(w)])
    print('首屏快照',len(list((N/'views').glob('*.png'))),'张。视觉判断另见自查，脚本不能证明实际体验。')
if __name__=='__main__':inspect()
