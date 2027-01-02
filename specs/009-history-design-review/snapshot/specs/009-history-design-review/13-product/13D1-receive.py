"""按交接题重建成员并交叉核对两档浏览器实读。只用于给定合成题，不提供服务。"""
from pathlib import Path
import csv, json, hashlib
from functools import lru_cache

N = Path(__file__).resolve().parent
T = N.parent / '10-cross-match'
S = N.parents[2] / 'outputs/design-pilot/kpx-01/10/0001/out'
H = hashlib.sha256((N/'index.html').read_bytes()).hexdigest()

def records(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

def key(row):
    return tuple(row[k] for k in ('match','actor','slot','source','window'))

def rebuild():
    lines = (N/'13D1-start.md').read_text().splitlines()
    table = [x.strip('|').split('|') for x in lines if x.startswith(('|match|','|FG-01|'))]
    a = dict(zip(*table, strict=True))
    assert a.pop('formed') == '1488'
    data = {key(a): a}
    for group in ('prefix','action','result'):
        rows = records(T/f'10A-{group}.csv')
        keys = {key(r) for r in rows}
        assert len(rows) == len(keys) == 6 and key(a) not in keys
        if group != 'prefix':
            assert keys == data.keys()-{key(a)}
        for r in rows:
            data.setdefault(key(r),{}).update(r)
    old = records(S/'signals.csv')
    assert len(old) == len(data) == 7 and all(data[key(t)] == t for t in old)
    goals = json.loads((T/'10A-data.json').read_bytes())['window_goals']
    seconds = [1499,1749,1499,1489,1508,1509]
    assert '、'.join(map(str,seconds)) in '\n'.join(lines)
    for c,s in zip('bcdefg',seconds):
        g = goals[c]
        r = data[tuple(map(str,g['key']))]
        assert g['formed_ms'] == s*1000 and g['deadline_ms'] == int(r['deadline'])*1000
        assert r['source'] == c and g['item'] == 'V'+r['match'][-2:]+('-c' if c=='c' else '')
    return {r['source']:dict(r,formed=1488 if r==a else goals[r['source']]['formed_ms']//1000)
            for r in data.values()}

def count(rows):
    # 保留不同指标各自的未知。此题每个仍获准的候选窗均已证可行。
    out = [{},{},{}]
    by_game = {}
    for c,r in rows.items():
        lo = max(r['formed'],int(r['receipt']),int(r['free']))
        hi = int(r['deadline'])-int(r['travel'])
        assert r['path']=='open' and lo<=hi and r['slot']=='1' and r['actor']=='U'
        assert not r['start'] or int(r['start'])>=lo
        timely = bool(r['start']) and int(r['start'])<=hi
        picked = (True if timely and r['route']=='outer' else
                  False if r['order_covered']=='full' and r['start'] and
                  (not timely or r['route']=='short') else None)
        by_game.setdefault(r['match'][-2:],[]).append(picked)
        out[0][c] = picked
        out[2][c] = int(r['arrival'])<=int(r['deadline']) if r['arrival'] else None
    for m,seq in by_game.items():
        out[1][m] = True if any(seq) else None if None in seq else False
    members = [[sorted(k for k,x in metric.items() if x is v) for v in (True,False,None)] for metric in out]
    return [f'{len(y)}/{len(y)+len(n)}' if y or n else '不可算' for y,n,_ in members],members

@lru_cache(None)
def results(role,w):
    p = json.loads((N/'visits'/f'{role}-{w}.json').read_bytes())
    assert p['version']==H and not p['errors'] and p['status']==0 and p['offline']
    assert p['role']==role and p['width']==w
    return p['results']

def check(role,n,ac,page,value):
    for w in (390,1440):
        x = results(role,w)[n-1]
        assert x['kind']=='check' and x['id']==f'AC{ac:03}' and x['route']=='#'+page
        assert strict(x['actual'])==strict(x['expected'])==strict(value),(role,w,n,x['actual'],value)

def ferry():
    base = rebuild()
    for label,patch,ac,idx,want in (
        ('原案',{},50,249,['4/6','3/5','3/6']),
        ('遮路径',{'d':'unknown'},50,242,['3/5','2/4','3/6']),
        ('改近路',{'d':'short'},50,256,['3/6','2/5','3/6']),
        ('整局撤',{'f':None},51,282,['4/5','3/4','2/5']),
        ('另取整批',{},51,289,['4/6','3/5','3/6'])):
        rows = {c:dict(r,route=patch.get(c,r['route'])) for c,r in base.items() if patch.get(c,True)}
        observed,members = count(rows)
        assert observed==want
        for page,t in [('M07',idx),('K02',idx+1),('M07',idx+3)]:
            check('study',t,ac,page,observed)
        print(label,observed,'各项按 是/否/未知 分列',members)
    assert count({'d':dict(base['d'],route='unknown')})[0]==['不可算','不可算','1/1']
    check('study',247,50,'M04',['FG-03/A','路线未知','1518000 毫秒','1560000 毫秒','完整'])
    check('study',281,51,'M01',['#M01',False,0])
    check('study',286,51,'M07',False)
    a=base['a']
    latest=int(a['deadline'])-int(a['travel'])
    mobile=max(a['formed'],int(a['free']),int(a['receipt']))
    check('journey',31,108,'B02',['B02',f'拟启超{1522-latest}秒',f'初始余量+{latest-mobile}秒'])
    assert latest*1000-1518001==-1 and latest-max(mobile,1522)==-4

def wiki():
    def active(t,has_b=True):
        return ('甲' if 36000<=t<37800 else '乙' if has_b and 37800<=t<39600 else None)
    assert active(37800,False) is None and active(39600) is None
    check('wiki',157,73,'W04',['中间补丁未证','2026-12-29 UTC'])
    check('wiki',158,73,'W04',['适用'+active(37799)+'版','[10:00, 10:30)'])
    check('wiki',161,73,'W04',['适用'+active(37800)+'版','[10:30, 11:00)'])
    check('wiki',162,73,'W04',['当前时刻缺补丁生效证','不退回甲'])
    check('wiki',163,73,'W04',[])
    check('wiki',164,73,'W04',['适用'+active(37800)+'版'])
    check('wiki',165,73,'W04',['生效表第 2 行','[10:30, 11:00) UTC','启用回执'])
    check('wiki',167,73,'W04',['超出演练覆盖时段'])

def classroom():
    def see(n,fields,case=83):
        check('lesson',n,case,'K05',dict(actual=fields,leaks=[]))
    for n in (33,127):
        see(n,['仍在等待确认','已锁 1/2 房'],82)
    see(567,['L@3 / ca-2@1','已确认本房'])
    see(568,['仍在等待确认','已锁 1/2 房'])
    see(574,['L@3 / cb-2@1','已确认本房'])
    see(575,['原答 2/2 份','房内确认 2/2 处','已锁 2/2 房'])
    see(576,['第 2 轮','全员和主持许可已核'])
    see(577,['本轮已统一揭晓',f'152 秒脱险 · 提前 {155-152} 秒',f'162 秒确认 · 晚 {162-160} 秒'])

def strict(v):
    return json.dumps(v,ensure_ascii=False,allow_nan=False,sort_keys=True)

def one_trip(width,rows):
    # 从用户的每一次点击出发，按真实顺序核身份、前态、目标、来处与关闭。
    pos=154
    for slot,button,target,content in (
        ('knowledge','继续读外路启动窗口','K01',['外路启动窗口','25:18']),
        ('report','续读报告','M06',['F303','续投令']),
        ('exercise','继续复习','K04',['题三 · 已见，只复习','149 秒']),
        ('plan','重开赛前计划','B01',['计划 P@1','SER-3@1','SET@1']),
        ('branch','重开渡口分支','B01',['预置版 1','25:22','西坡 2 倍'])):
        other='report' if slot!='report' else 'knowledge'
        for mode,prior in [('直达',[]),('只开本人',[slot]),('只开他行',[other])]:
            def take(stage,page):
                nonlocal pos
                row=rows[pos]
                pos+=1
                assert row['label']==f'S02 单次 {slot} {mode} {stage}'
                assert row['kind']=='check' and row['id']=='AC101' and row['route']=='#'+page
                assert strict(row['viewport'])==strict([width,844 if width==390 else 900])
                assert strict(row['actual'])==strict(row['expected'])
                return row
            base=['G2','斥候',True]
            assert strict(take('原资料','W01')['actual'])==strict(base)
            assert strict(take('前态','W01')['actual'])==strict([button,prior,True])
            assert take('目标',target)['actual']==['#'+target,content]
            if target=='K04':assert take('揭晓',target)['actual'] is True
            back=take('本行展开及焦点','W01')
            detail,expanded,desk=back['actual']
            assert strict(desk)==strict(base) and expanded==sorted(set(prior+[slot]))
            assert detail['slot']=='svAt-'+slot and detail['row']==slot and detail['action']==button
            assert detail['desk']=='我的学院' and detail['note']==''
            fields={'expanded','detail','active','inside','hit','ring','frame'}
            assert all(detail[k] is True for k in fields)
            assert back['focus'][0]=='BUTTON' and back['focus'][2:]==['svContinue',button]
            done=take('关闭仍在底页','W01')
            assert strict(done['actual'])==strict(['#W01',True,base])
            assert done['focus'][2]=='access'
    assert pos==232 and len(rows)==246
    large_type(width,rows)

def arrival():
    # 资料点、交接目标、时点、实际地点分别取证。与演算题和双方读值核对。
    facts=json.loads((N.parent/'09-ai-review'/'09C-vectors.json').read_bytes())
    sources={a['id']:a for a in facts['responses']}
    plan=sources['C1']['cells']['plan']
    arrival_key,=sources['C3']['cells']['arrival']
    actual=sources['C3']['proofs'][arrival_key]
    assert actual['task_root']=='FG-01/A/1' and actual['units']==['a9','a10','a11','a12']
    assert actual['target']==plan['target']=='G/inside' and actual['locator']=='E08/arrival'
    assert actual['kind']=='arrival' and plan['inclusive'] is True
    t=actual['at_ms']
    breach=json.loads((N.parent/'09-ai-review'/'bridge.json').read_bytes())['after']['breach_ms']
    assert type(t) is type(plan['arrive_by_ms']) is type(breach) is int
    assert (t,t-plan['arrive_by_ms'],t-breach)==(1582000,22000,12000)
    receipt=['proof-arrival',actual['locator'],actual['task_root'],'首代 a9～a12','东门内侧 '+actual['target'],f'{t} 毫秒']
    check('report',9482,26,'M04',['E08.arrive',receipt,'四骑于 26:22 抵达东门内侧，'])
    check('report',9498,27,'M04',[['C1.plan',actual['task_root'],'首代 a9～a12','东门内侧 '+plan['target'],str(plan['arrive_by_ms'])+' 毫秒含等'],'E06.a','四骑比计划交接时刻晚到 22 秒。'])
    for number,terms in (
        (564,['26:22','东门内侧 G/inside','晚交接 22 秒','晚破口 12 秒','实隔 42 秒','C3.arrival','FG-01/A/1','渡口 · 仅为手选场景']),
        (565,['E08.order','E08.accept','E08.start','E08.arrive','1540000','1582000']),
        (566,['未取地点','晚交接 22 秒','晚破口 12 秒']),
        (567,['26:22','晚破口 12 秒','实隔 42 秒'])):
        check('trial',number,45,'M04',[[terms,[]],[terms,[]]])
    text=(N.parent/'11-knowledge'/'11D1.md').read_text().splitlines()[4]
    assert '西坡四骑于 26:22 实到东门内侧，比 26:00 的交接期限晚 22 秒' in text
    assert '抵达渡口' not in text and '实到渡口' not in text
    print('交接、实际到齐与手选点分开，实际两差分别为 22 秒和 12 秒。')

def returning():
    # 比较同一路由上的三个不同状态。只查 W01 无法发现跳过窗口的旧错。
    for width in (390,1440):
        rows=results('common',width)
        for n,caption in ((651,'续读报告'),(658,'继续读外路启动窗口'),(674,'重开赛前计划')):
            panel,focus,closed=rows[n-1:n+2]
            for x in (panel,focus,closed):
                assert x['kind']=='check' and x['id']=='AC101' and x['route']=='#W01'
                assert strict(x['actual'])==strict(x['expected'])
            assert panel['actual']==[1,'我的学院']
            assert all(x['focus'][2:4]==['svContinue',caption] for x in (panel,focus))
            assert strict(focus['actual'])==strict([True]*4)
            assert closed['focus'][2]==closed['actual']['focus']=='access'
        assert rows[667]['focus'][1]=='svLearning'
        assert rows[668]['actual']==['本轮已结束','已交回执 0 份']
        owner=results('owner',width)
        one_trip(width,owner)
        for n,base in ((141,'W01'),(147,'W04'),(152,'B01')):
            row,expanded,exit_row=owner[n-1:n+2]
            for record in (row,expanded,exit_row):
                assert record['route']=='#'+base and record['id']=='AC101' and record['kind']=='check'
                assert strict(record['actual'])==strict(record['expected'])
            slot='knowledge' if n==141 else 'report'
            action='继续读外路启动窗口' if n==141 else '续读报告'
            assert row['focus'][2:]==expanded['focus'][2:]==['svContinue',action]
            assert row['actual']==['我的学院',action,slot,'']
            assert strict(expanded['actual'])==strict(['svAt-'+slot,True,True,True])
            assert exit_row['focus'][2]=='access' and strict(exit_row['actual'])==strict(['#'+base,True])
    check('owner',144,101,'W01',['G2','斥候'])
    check('lesson',870,80,'K01',['#K01',1])
    check('lesson',871,80,'M01',['#M01',False,True])
    check('shell',70,2,'B01',['赛制出处','查看赛制出处',True,True])
    check('lesson',757,80,'K04',[True,'101'])
    print('S02 逐层返回与终态、S04 查证和 K04 首错通过双宽交叉核对')

def observed_track():
    # D08 只在内存改已获准的合成观察。按原接口问完整观察、无权观察和决定前缀。
    import runpy,copy,io,contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        native=runpy.run_path(str(T/'research.py'))
        ctl=runpy.run_path(str(N/'13D1-current.py'))
        calc=runpy.run_path(str(N/'13D1-decision.py'))
        qa=runpy.run_path(str(N/'13D1-qa.py'))
    task=native['dat']()
    example=task['cases']['expansion']
    req=example['request']
    auth=task['grants'][example['given']]
    view=native['read']
    state=view.__globals__
    original=state['sample']
    baseline=view(req,auth)
    assert baseline['status']==200
    def stage_c(rows):
        return ctl['rates'](ctl['expansion'](rows,30000))
    def stage_d(rows):
        return calc['measure'](calc['ec']([20000,30000],rows))[0]
    def evaluate(i,patch,valid):
        doc=original()
        game=doc['rows'][i]['game']
        prefix=native['qualify_prefix'](doc,game)
        doc['rows'][i].update(patch)
        # 同一个候选、每一步取同一原件的全新副本，恢复后下一试题必从原始状态开始。
        state['sample']=lambda:copy.deepcopy(doc)
        try:
            unseen=view(req,auth|{'rights':[]})
            assert unseen['status']==403 and unseen['data'] is None
            assert native['qualify_prefix'](doc,game)==prefix
            answer=view(req,auth)
            assert answer['status']==(200 if valid else 409),(game,patch,answer['status'])
            obs=doc['rows'][-1]
            assert qa['rescore'](obs['start'],obs['work_closed'],False,doc=doc)==403
            verdict=qa['rescore'](obs['start'],obs['work_closed'],True,doc=doc)
            if not valid:
                assert answer['data'] is None and answer['snapshot'] is None and verdict==409
                for f in (stage_c,stage_d):
                    try:f(copy.deepcopy(doc['rows']))
                    except ValueError:pass
                    else:raise AssertionError((f.__name__,game,patch,'时序冲突却仍给汇总'))
            else:
                v=answer['data']['score']
                assert stage_c(doc['rows'])==verdict[1:]==(tuple(v['adoption']),tuple(v['arrival']))
                assert stage_d(doc['rows'])==(v['adoption'],v['appearance'],v['arrival'])
        finally:
            state['sample']=original
        assert view(req,auth)==baseline
    for flag in (True,False):
        for start in (99998,99999,100000,110000,110001,111000,None):
            evaluate(-1,dict(start=start,work_closed=flag),start is None or start>=100000)
        for patch in (dict(start=100001,order=100002),dict(start=146001),
                      dict(building_done=110999),dict(tech_done=99999),dict(first_work=146001)):
            evaluate(-1,dict(patch,work_closed=flag),False)
        for event in ('building_done','first_work','delivered'):
            for at in (110000,110001):
                evaluate(-2,{event:at,'work_closed':flag},not flag or at>110000)
    print('D08 完整观察 36 组，有效 19，冲突 17。逐组核无权拒绝、同时点前缀与恢复。')

def large_type(width,rows):
    # 正常回位后改变视口，再在个人层点另一条。分别读取行名、按钮环及遮挡。
    captions={'knowledge':'继续读外路启动窗口','report':'续读报告','plan':'重开赛前计划','branch':'重开渡口分支'}
    size=[width,900 if width==1440 else 844]
    i=232
    for slot,caption in captions.items():
        for visit in ('初次返回','844','390'):
            if visit=='844':size=[844,390]
            elif visit=='390':size=[390,844]
            row=rows[i];i+=1
            assert row['label']==f'R7 横竖屏大字 {slot} {visit}'
            assert row['id']=='AC101' and row['kind']=='check' and row['route']=='#W01'
            assert row['heading']=='我的学院' and strict(row['viewport'])==strict(size)
            assert row['focus']==['BUTTON','','svContinue',caption]
            data=row['actual']
            assert strict(data)==strict(row['expected']) and len(data)==3
            assert data[0]==slot and strict(data[1])==strict(size)
            identity,opened,content,active,ring,hit,title,whole,font,note=data[2]
            assert identity==slot and note=='' and font=='17.5px'
            assert all(ok is True for ok in (opened,content,active,ring,hit,title,whole))
    raw=rows[245]
    assert raw['kind']=='mark' and raw['id']=='AC101' and len(raw['actual'])==12
    assert raw['label']=='R7 本人四行十二次排版边界原数' and raw['route']=='#W01'
    for index,(item,size,geometry) in enumerate(raw['actual'],232):
        assert strict([item,size])==strict(rows[index]['actual'][:2])
        low,high,*text,upper,lower,height=geometry
        assert height>0 and all(type(t) in (float,int) for t in (low,high,upper,lower,height,*[v for pair in text for v in pair]))
        assert 0<=low<=upper<lower<=high<=size[1]
        assert text and all(low<=a<b<=high for a,b in text)
    # M04 是另一趟，独立取其可见区、字框与焦点环，不能借 W01 的坐标。
    other=results('common',width)[954]
    assert other['route']=='#M04' and other['id']=='AC101' and other['viewport']==[844,390]
    assert other['focus']==['BUTTON','','svContinue','续读报告']
    geo=other['actual']
    device='指针' if width==390 else '键盘'
    label=f'C9 R7 M04 大字 · report {device} 844×390 · '
    assert other['kind']=='mark' and other['label']==label+'当前面板、字框及焦点环'
    facts=['report','svAt-report','双汊渡口 · 第 03 章','续读报告','17.5px',
           True,True,True,4,True,True,True,True,True,'',False]
    assert geo['view']==other['viewport'] and strict(geo['facts'])==strict(facts)
    assert 'F303' in geo['text'] and '续投令' in geo['text']
    next_row=results('common',width)[955]
    assert next_row['kind']=='check' and next_row['label']==label+'同趟标题字框、环四边与正文资格'
    for k in ('route','focus','id','viewport','heading'):
        assert next_row[k]==other[k]
    expected=[[844,390],facts,True,['knowledge','report'],'#M04',[1,'我的学院']]
    assert strict(next_row['actual'])==strict(next_row['expected'])==strict(expected)
    x,y,u,v=geo['port']
    assert 0<=x<u<=844 and 0<=y<v<=390
    assert geo['headline'] and all(x<=a<c<=u and y<=b<d<=v for a,b,c,d in geo['headline'])
    a,b,c,d=geo['button']
    assert c-a>=44 and d-b>=44
    assert x<=a-4<a<c<c+4<=u and y<=b-4<b<d<d+4<=v
    closed=rows[i]
    assert strict(closed['viewport'])==strict([390,844])
    assert closed['route']=='#W01' and closed['focus'][2]=='access'
    assert closed['id']=='AC101' and closed['kind']=='check' and closed['label']=='R7 横竖屏大字 保留底页'
    assert strict(closed['actual'])==strict(closed['expected'])==strict(['#W01','G2','斥候',True])

if __name__ == '__main__':
    ferry()
    wiki()
    classroom()
    arrival()
    returning()
    observed_track()
    print('13H057～059 合成题双宽实读一致', H)
