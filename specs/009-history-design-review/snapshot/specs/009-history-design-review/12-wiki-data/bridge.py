"""跨组回查，按独立的排程、来源撤销及使用域重建。仅负责给定课堂输入。"""
from copy import deepcopy
from itertools import permutations, product
import json
from pathlib import Path
from runpy import run_path

K=Path(__file__).resolve().parent
A,B,C,D,E,F=[run_path(str(K/f'12{letter}.py')) for letter in 'ABCDEF']
W=K.parents[2]/'outputs/design-pilot/kpx-01/12/0002/out'

def stable(o):
    return json.dumps(o, sort_keys=True, allow_nan=False)

def number(n,unit):
    return dict(value=n,unit=unit,step=1)

def finish(at,p,slots):
    # 两个后续工序实际枚举顺序和槽的分配。最早开始均为 A 完成。
    plans=[]
    for durations in permutations([20000,30000]):
        for order in product(range(slots), repeat=2):
            until=[at+12000-p]*slots
            for time,slot in zip(durations,order):until[slot]+=time
            plans.append(max(until))
    return min(plans)

def expect(at,p,slots,deadline):
    ends=sorted(finish(at,q,slots) for q in ([0,min(11999,at)] if p is None else [p,p]))
    margins=[deadline-x for x in ends[::-1]]
    return dict(route='B+C',finish_ms=ends,margin_ms=margins,
                remaining_ms=[x-at for x in ends],
                feasible=(False if min(ends)>deadline else True if max(ends)<=deadline else None),
                due=dict(food=number(50,'food'),gold=number(60,'gold')))

def task():
    example=json.loads((K/'resume.json').read_text())
    request=example['request']
    hits=A['search']('G1','转运')
    assert len(hits)==2 and {r['kind'] for r in hits}=={'Technology','UnitType'}
    assert A['search']('G1','转运','Technology')==[request['ref']]
    assert not A['search']('G2','转运')
    wrong=next(h for h in hits if h['kind']=='UnitType')
    assert F['resume_reply'](dict(request,ref=wrong))['status']=='unavailable'
    assert F['reply'](request,'legacy')['status']=='invalid_request'
    assert stable(F['resume_reply'](request))==stable(example['expect'])
    n=0
    for slots,at in product([1,2],[0,1999,2000,5000,11999,12000,15000]):
        for p in sorted({0,min(11999,at),min(1999,at),min(2000,at)})+[None]:
            bound=finish(at,0 if p is None else p,slots)
            for deadline in sorted({bound-1,bound,bound+1,45000}):
                r=deepcopy(request)
                c=r['query']['context']
                c['at_ms']=at
                s=c['state']
                s.update(facilities=s['facilities'][:slots], deadline_ms=deadline)
                s['running'].update(progress_ms=p,checked_ms=at)
                before=stable(r)
                hyp=expect(at,p,slots,deadline)
                assert stable(B['resume'](c))==stable(hyp)
                out=F['resume_reply'](r)
                assert out['status']==('ok' if p is not None else 'unverified')
                data={'hypothesis':hyp}
                if p is None:data.update(gap='progress_ms')
                assert stable(data)==stable(out['data']) and before==stable(r)
                F['audit'](r,out)
                assert stable(out['parameters'])==stable(example['expect']['parameters'])
                assert stable(out['proof'])==stable(example['expect']['proof'])
                n+=1
    for f,g,p in product([0,49,50],[0,59,60],[None,5000]):
        if (f,g)==(50,60):continue
        r=deepcopy(request)
        s=r['query']['context']['state']
        s.update(food=f,gold=g)
        s['running']['progress_ms']=p
        out=F['resume_reply'](r)
        assert out['status']=='ok'
        assert out['data']=={'hypothesis':dict(feasible=False,route='B+C',due=hyp['due'],
                        shortage=dict(food=number(50-f,'food'),gold=number(60-g,'gold')))}
        F['audit'](r,out)
        for invalid in (True,-1,5001,12000):
            s['running']['progress_ms']=invalid
            assert F['resume_reply'](r)['status']=='invalid_request'
    for edit,status in [({'reader':'other'},'unavailable'),({'epoch':6},'refresh_scope')]:
        out=F['resume_reply'](dict(request,**edit))
        assert out['status']==status and set(out)=={'schema','status','request'}
    print('词典→选择→B 与 F 双算→回查',n,'组，另核 16 缺额、64 错参、旧端与权限')

def supply():
    read=F['published']
    names=['G1.outer','G1.short','G2.outer','G2.short']
    a,b=names[::2]
    for purpose in ('wiki','analysis'):
        c=C['sample']()
        c['purpose']=purpose
        source=C['derive'](c)
        props=D['propose'](source)
        s=E['publish'](source,props,epoch=7,purpose=purpose,evaluated=purpose=='analysis')
        for key in names:
            build,route=key.split('.')
            item=read(s,key,purpose=purpose)['item']
            fact=A['route'](build,route)
            expected=B['fg'](build,route)
            assert expected['distance_u']==item['distance']==fact['distance']
            # 送审按规则原件验齐，前台只读本题需要的条件，外路不依赖近路通行限定。
            complete=c['M']['rules']
            assert stable(item['rules'])==stable(complete) and len(complete)==7
            assert complete['short_only_if_clear'] is True
            use={k:v for k,v in complete.items() if route=='short' or k!='short_only_if_clear'}
            assert stable(fact['rules'])==stable(use) and len(use)==6+int(route=='short')
            assert expected['duration_ms']==item['value']==E['project'](s)['static'][key]
            assert read(s,key,purpose='analysis' if purpose=='wiki' else 'wiki')=={'status':'unavailable'}
        for loss in [[],['pair'],['M.R'],['M.G2.outer'],['M.G1.short','pair'],['M']]:
            stop=E['deny'](s,loss,8)
            projected=E['project'](stop)
            computed=B['available_routes']([x.removeprefix('M.') for x in loss])
            for key,v in zip(names,computed):
                out=read(stop,key,epoch=8,purpose=purpose)
                assert projected['static'].get(key)==v
                if v is None:assert out=={'status':'unavailable'}
                else:assert out['item']['value']==v
                assert read(stop,key,epoch=7,purpose=purpose)=={
                    'status':'unavailable' if v is None else 'refresh_scope'}
            assert projected['contrast']==({} if set(loss)&{'M','pair','M.G2.outer'} else
                {'delta_u':16} if 'M.R' in loss else
                {'delta_u':16,'delta_ms':8000,'swapped_ms':50000})
        for prep in (0,1,6000,6001,8001):
            z=E['project'](s,extra_ms=prep,start_ms=1522000)
            assert z['contrast']=={'delta_u':16,'delta_ms':8000-prep,'swapped_ms':50000+prep}
            assert z['team'][a]['selected_margin_ms']==-4000-prep
            assert z['team'][a]['margin_ms']==6000-prep
    old=E['snapshot']()
    new=E['snapshot'](['M'],'I',epoch=11)
    assert read(new,a,epoch=11,ref19=old['items'][a]['ref19'])=={'status':'unavailable'}
    assert read(new,a,epoch=11)['item']['value']==read(old,a)['item']['value']==42000
    assert not E['project'](new)['contrast'] and read(new,b,epoch=11)=={'status':'unavailable'}
    assert E['observation']()['arrived_ms']==1582000
    print('C→D→E→F，两个用途各核四路与 A、B，6 组依赖变化与 5 次加时，独立 I 另发后拒原定位')

def catalog_and_fields():
    # 先按两侧独立登记和移交范围检，部分重合不等于整项更名。
    for mode,i in product(['split','merge'],range(2)):
        sample=A['origin']()[mode]
        sample['edges'].pop(i)
        for backwards in (False,True):
            status,body=A['diff'](sample,None,reverse=backwards)
            assert status=='unverified'
            assert all(r['change']=='unpaired' for r in body['facts']['changes'])
    # 根据产品树的真实操作条件逐项问，而非只看包签名不同。
    assert len(A['search']('G1','海岸','Map'))==2
    control=[('coast1','standard',2,'small',80,80,100),('coast1','standard',2,'wide',96,80,160),
             ('coast1','custom',2,'c1',72,72,0),('coast1','custom',4,'c4',120,96,240),
             ('coast2','standard',2,'small',88,88,120),('coast2','custom',2,'c2',80,72,140)]
    for member,mode,n,size,w,h,food in control:
        r=F['map_request'](member,mode,n,size)
        out=F['reply'](r)
        assert out['status']=='ok',out
        answer=out['data']['facts']['options']
        assert answer==[dict(option=size,width=w,height=h,food=number(food,'food'))]
        F['audit'](r,out)
        missing=F['reply'](r,'map_food_missing')
        assert missing['status']=='unverified' and missing['data']['gap']=='food'
        assert missing['data']['facts']['options']==[dict(option=size,width=w,height=h)]
        F['audit'](r,missing)
    choose=F['reply'](F['map_request']())
    assert choose['status']=='choose_identity'
    assert [x['option'] for x in choose['data']['facts']['options']]==['small','wide']
    assert F['reply'](F['map_request']('coast1','standard',5,None))['status']=='inapplicable'
    # 观测只是固定时点有独立对照的实例。缺时代或席位不影响可独立求取的定义。
    r=B['comparison_request']()
    for given in ('','stats_missing_age','stats_missing_civ','stats_wrong_seat',
                  'stats_no_hit','stats_late','stats_different_loss'):
        out=F['reply'](r,given)
        status='ok' if not given else 'conflict' if given=='stats_different_loss' else 'unverified'
        assert out['status']==status,(given,out)
        F['audit'](r,out)
        facts=out['data']['facts']
        theory=out['data']['hypothesis']
        for col,base,active in [('unit',[40,8,1],[40,10,1]),('building',[180,5,3],[180,7,3])]:
            for source,values in ((facts,base),(theory,active)):
                assert [source[col][k]['value'] for k in ['life','attack','armor']]==values
        assert theory['damage']==number((10-3+4)*3//2,'hp')
        if status=='unverified':assert 'sample' not in facts
        else:assert facts['sample']['damage']['value']==(15 if given else 16)
    print('两组谱系各撤一边双向，六种地图配置及缺食，七组属性和实伤独立反查')

def openings():
    # 单轴在合法地图内逐格移动，对每个初始席位分别核自己闭区间的端点。
    f=json.loads((K/'12B-spawn.json').read_text())
    assert B['spawn_report'](f)['counts']==[4,1,1]
    n=0
    for side,axis,value in product(('1','2'),(0,1),range(80)):
        play=deepcopy(f)
        obs,=[row for row in play['observations'] if row['root']=='r2']
        obs['seats']={'1':[0,9],'2':[71,78]}
        obs['seats'][side][axis]=value
        res=B['spawn_report'](play)
        legal=value<10 if side=='1' else value>=70
        assert res['counts']==([5,0,1] if legal else [4,1,1])
        assert res['excluded']==['m4'] and set(res['details'])=={'r1','r2','r3'}
        assert res['details']['r2']['result'][side]==('inside' if legal else 'outside')
        n+=1
    print('两席两轴逐格临界与同源、异宽、缺位',n)

def editions():
    rows={}
    for extra in [None,0,3999,4000,4001,6000,6001,7000,7001,18001]:
        for shared,all_windows in [(False,False),(True,False),(False,True)]:
            if extra is None and all_windows:continue
            tag=E['book_ref'](extra,'test',shared=shared,all_windows=all_windows)
            assert tag not in rows
            rows[tag]=(extra,shared,all_windows)
    first=E['study'](7001,'book7001')
    whole=E['study'](7001,'book7001',old=first,shared=True)
    group=E['study'](7001,'book7001',old=whole,all_windows=True)
    assert [r['adopt'] for r in [first,whole,group]]==[[4,5],[4,5],[3,3]]
    assert len({r['rows']['FG-01/A']['dep66']['input'] for r in [first,whole,group]})==3
    zero=E['study'](0,'book0')
    extra=E['study'](6001,'book0',old=zero)
    assert extra['rows']['FG-01/A']['dep66']['input']!=zero['rows']['FG-01/A']['dep66']['input']
    print('目录值、分区与命中范围绑定不同身份',len(rows),'组。7001 及 book0 同号换规则通过')

def revisit():
    r=C['sample']()
    r['intake'][6]['payload']='U:power:7:hp|V:power:6:s'
    assert C['derive'](r)['quality']['builds']['G2']==dict(expected=2,registered=0,complete=0,conflicts=0)
    # 同一编辑单锁原截止，不把晚取得的反馈拼入。
    lesson=D['drill']()
    editor=lesson['editor']
    seen=set()
    for known,cut in product((7099,7100,7101),repeat=2):
        r=C['sample']()
        r['documents']['match']['known_ms']=known
        y=C['derive'](r,cutoff=cut)
        if known==7100:seen.add(y['digest'])
        assert y['cutoff']==cut
        state=D['correction'](y,editor,'Lee','d0')
        assert state==('clarify_only' if known<=7100 and cut==7100 else 'pending'),(known,cut,state)
    assert len(seen)==3
    r=C['sample']()
    r['documents']['match']['where']='O9/sideA/row5'
    y=C['derive'](r)
    assert D['correction'](y,editor,'Lee','d0')=='pending'
    fresh=C['derive'](C['sample']())
    event=D['submission'](fresh,1,None)
    p=D['judgment'](event,1,'limit')
    w=D['judgment'](event,2,'withdraw')
    for order in permutations('epw'):
        log=D['stream']()
        stopped=False
        for action in order+('e','p'):
            if action=='e':
                D['receive'](log,event,fresh)
            else:
                receipt={'w':w,'p':p}[action]
                D['resolve'](log,receipt,fresh,receipt)
                stopped|=action=='w'
            if stopped:assert D['projection'](log,fresh) is None,order
    for tier in ('E3','E4'):
        prompt=D['packet'](lesson['ambiguous'],4999,2,tier=tier)
        assert D['filter_reply'](prompt,lesson['reply'])=='proposal_only'
        for attr in ('alternatives','need'):
            reply=deepcopy(lesson['reply'])
            reply[attr]=dict.fromkeys(reply[attr],{'cost':30})
            assert D['filter_reply'](prompt,reply)=='quarantine'
    for purpose,start in product(('wiki','analysis'),(18,19,30)):
        r=C['sample']()
        r['purpose']=purpose
        r['grants']['M.R']['valid'][0]=start
        src=C['derive'](r)
        view=E['publish'](src,D['propose'](src),purpose=purpose,evaluated=purpose=='analysis')
        expected=start<=18
        assert E['project'](view)['contrast']==({'delta_u':16,'delta_ms':8000,'swapped_ms':50000}
                                                    if expected else {'delta_u':16})
        state=F['published'](view,'G1.outer',purpose=purpose)
        assert state['status']==('ok' if expected else 'unavailable')
    print('目录外计数、九组勘误时界和错行、六序撤回重放、两级建议及两用途取得时点')

def read_back(r,out,proof,env=''):
    result=F['read66'](r,out,env,receipt=proof)
    assert stable(result['request'])==stable(r) and result['environment']==env
    return result

def mismatch(r,out,proof,env):
    try:read_back(r,out,proof,env)
    except ValueError:pass
    else:raise AssertionError('读边须对应同次实际输入')

def recordings():
    # 相同的报文不足以恢复实际调用。失败时不能把已存的原查询改成另一个条件。
    for x,y in [(1,5),(3,4)]:
        r=F['map_request'](players=x)
        s=dict(F['map_request'](players=y),request=r['request'])
        first,stamp=F['invoke'](r)
        second,other=F['invoke'](s)
        assert stable(first)==stable(second)
        for q,expected,evidence in [(r,x,stamp),(s,y,other)]:
            log=read_back(q,first,evidence)
            assert log['selector']['setting']['players']==expected
            assert log['hits']==int(x==3)
        mismatch(s,first,stamp,'')
        mismatch(r,second,other,'')
        frozen=deepcopy(r)
        r['query']['setting']['players']=y
        mismatch(r,first,stamp,'')
        assert read_back(frozen,first,stamp)['selector']['setting']['players']==x
    r=B['comparison_request']()
    r['query']['context']['state']['effective_ms']=4999
    s=deepcopy(r)
    s['query']['context']['at_ms']=5001
    one,stamp=F['invoke'](r,'stats_wider')
    two,other=F['invoke'](s,'stats_wider')
    assert stable(one)==stable(two)
    mismatch(s,one,stamp,'stats_wider')
    mismatch(r,two,other,'stats_wider')
    for t,q,out,proof in [(5000,r,one,stamp),(5001,s,two,other)]:
        scan=read_back(q,out,proof,'stats_wider')['sample_scan']
        assert scan['cutoff_ms']==5003 and scan['hits']==0 and scan['source'] is None
        assert scan['window']==[t,t+1]
        assert [k for k in range(4999,5003) if scan['window'][0]<=k<scan['window'][1]]==[t]
    mismatch(r,one,stamp,'')
    print('异问同值的空答、有值和错时互换均拒，原凭据仍可查回。统计取用窗单点、截止及未命中')

def case_trace():
    # 例证的关联依据与词条本身分核，时长没变也要检查授权范围。
    changed=F['lesson']('A')['route'].__globals__
    fetch=changed['read']
    start=fetch(W/'fixture.json')
    three=json.loads((K/'12F-cases.json').read_text())[1:4]
    try:
        current=deepcopy(start)
        changed['read']=lambda p:deepcopy(current) if p.name=='fixture.json' else fetch(p)
        for x,v,near in [(84,2,36),(126,3,36),(84,3,36),(126,2,36),(84,2,45),(84,2,36)]:
            current['layouts']['G1'].update(outer_u=x,short_u=near)
            current['rules']['speed_u_per_s']=v
            supports=(x,v)==(84,2)
            results=[]
            for test in three:
                r,mode=test['request'],test['given']
                out,p=F['invoke'](r,mode)
                if p:read_back(r,out,p,mode)
                results.append(out)
            word,case,back=results
            assert word['status']=='ok' and word['data']['derived']['duration']['value']==(1000*x+v-1)//v
            assert bool(word['data']['cases'])==supports
            assert case['status']==back['status']==('ok' if supports else 'refresh_scope')
            if not supports:assert 'data' not in case and 'data' not in back
    finally:changed['read']=fetch
    print('词条、所附实例和原定位各六次。同值换材、改一项、只改无关近路与恢复')

def original_distance():
    # 全部其他支路都不可取时，编辑端不能因为距离为零而提前读入规则。
    n=0
    for purpose,root in product(('wiki','analysis'),('M','I')):
        keys=['G1.outer','G1.short','G2.outer','G2.short'] if root=='M' else ['G1.outer']
        for key in keys:
            build,role=key.split('.')
            others=[root+'.'+x for x in keys if x!=key]
            for kind,x in [('absent',None),('null',None),('bad',0),('bad',False),('ok',1)]:
                raw=C['sample']()
                raw['purpose']=purpose
                layout=raw[root]['layouts'][build]
                field=role+'_u'
                if kind=='absent':del layout[field]
                else:layout[field]=x
                if kind=='bad':
                    raw[root]['rules']['party']=3
                    del raw[root]['rules']['speed_u_per_s']
                c=C['derive'](raw,withdrawn=others)
                C['verify'](raw,c,withdrawn=others)
                read=any(r['origin']==root+'.R' for r in c['records19'].values())
                proposed=D['propose'](c,root)
                assert read==(kind=='ok')
                if read:
                    item=proposed[key]
                    assert item['distance']==1 and item['status']=='candidate' and item['value']==500
                    assert D['verify'](item,c)
                else:
                    assert key not in proposed or (proposed[key]['status']!='candidate' and proposed[key]['value'] is None)
                    assert not c['routes'][root].get(key,{}).get('review')
                n+=1
    assert n==50
    print('全族仅一项可取。无合法原距不得先读规则，合法 1 得 500 毫秒',n)

def limits():
    # C/D 审议与实际读者按相同布局算时。收录一份新稿和独立批准使用分开。
    top=2**63-1
    req={v['request']['request']:v['request'] for n in ('requests','ports')
         for v in json.loads((W/(n+'.json')).read_text())}
    origin=F['lesson']('A')['route'].__globals__
    take=origin['read']
    initial=take(W/'fixture.json')
    pairs=[(84,2),(1,top),(top,top),(top,1000),(top,999),
           (top//500,2),(top//500+1,2),(1,top+1),(top+1,1000)]
    def answer(name):
        q=req[name]
        out,p=F['invoke'](q)
        read_back(q,out,p)
        return out['status'],out.get('data',{})
    try:
        origin['read']=lambda path:deepcopy(fixture) if path.name=='fixture.json' else take(path)
        for x,v in pairs:
            fixture=deepcopy(initial)
            fixture['layouts']['G1']['outer_u']=x
            fixture['rules']['speed_u_per_s']=v
            q,rest=divmod(x*1000,v)
            duration=q+int(rest>0)
            valid_distance=1<=x<=top
            computable=valid_distance and 1<=v<=top and duration<=top
            status,body=answer('w0')
            assert (status=='ok')==computable,(x,v,status)
            assert body.get('derived',{}).get('duration',{}).get('value')==(duration if computable else None)
            lookup,material=answer('m1')
            assert (lookup=='ok')==valid_distance
            assert material.get('facts',{}).get('outer',{}).get('value')==(x if valid_distance else None)
            for name in ('m2','w2'):
                _,material=answer(name)
                measured=material.get('derived',{}).get('M',{}).get('duration',{}).get('value')
                assert measured==(duration if computable else None),(name,x,v,measured)
            raw=C['sample']()
            raw['I']['layouts']['G1']['outer_u']=x
            raw['I']['rules']['speed_u_per_s']=v
            batch=C['derive'](raw)
            C['verify'](raw,batch)
            proposal=D['propose'](batch,'I')
            entry=proposal.get('G1.outer',{})
            assert (entry.get('status')=='candidate')==computable
            assert entry.get('value')==(duration if computable else None)
            if valid_distance:assert entry.get('distance')==x
    finally:origin['read']=take
    print('临界原距、速度、计算中间数及最终毫秒。四条问路与收录提案各',len(pairs))

def record_limits():
    import csv
    with (W/'opportunities.csv').open(encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
    data=run_path(str(K/'downstream.py'))
    windows=[r['match']+'/'+r['opportunity'] for r in rows]
    top=2**63-1
    for all_w,delay in product([False,True],[top-42000,top-41999,top]):
        targets=windows if all_w else windows[:1]
        pending=targets if delay>top-42000 else []
        fixed=data['scope'](rows,delay,targets)
        revised=data['reslice'](rows,delay,targets)
        mech=B['ferry'](delay,targets)
        edit=D['ferry'](delay,targets)
        deploy=E['rejudge'](delay,all_windows=all_w)
        for obj in [revised,mech,edit,deploy]:
            assert obj.get('unknown_eligibility',[])==pending
        for i,(stat,measure) in enumerate([('windows','adopt'),('games','occurrence')],start=1):
            for mode,typ,counts in [('frozen','frozen',fixed[i]),('timely','revised',list(revised[stat][:2]))]:
                n=mech[mode][stat]
                assert counts==[len(n['yes']),n['known']]==edit[mode][stat]['ratio']==deploy[typ][measure]
        for k,r in zip(windows,rows,strict=True):
            a=mech['windows'][k]
            b=edit['rows'][k]
            c=deploy['rows'][k]
            margin=fixed[0][k]
            assert a['label']==c['original']==r['adopt']
            assert c['arrived_rel_ms']==b['arrived_ms']
            assert b['margin_ms']==c['margin_ms']==margin
            assert a['eligible']==b['eligible']==c['eligible']==(None if k in pending else margin>=0)
            assert a['timely']==b['timely']==c['timely']==revised['choice'].get(k)
            if k in pending:
                assert a['latest_ms'] is b['latest_ms'] is c['window'] is None
                assert b['original']==r['adopt']
                assert a['gap']==b['gap']==c['gap']=='duration_out_of_range'
        assert deploy['rows']['FG-02/B']['arrived_rel_ms']==3000
    print('B、D、E 和读者复算七窗。恰到上界和无法出值按不同原因记，已知原标签和独立实到不丢')

def editor_rules():
    # 编辑要能同时定位两项；维持独立距离，不把内部核查材料随净值交给读者。
    count=0
    for purpose,root in product(('wiki','analysis'),('M','I')):
        for corrected,speed_ready in product((False,True),repeat=2):
            raw=C['sample']()
            raw['purpose']=purpose
            rules=raw[root]['rules']
            if not corrected:rules['party']=3
            if not speed_ready:del rules['speed_u_per_s']
            c=C['derive'](raw)
            C['verify'](raw,c)
            prop=D['propose'](c,root)
            label='G1.outer'
            value=prop[label]
            issue=C['review_route'](c,root,label)
            expected=('conflict' if not corrected else 'unverified' if not speed_ready else 'candidate')
            if expected!='candidate':
                assert issue['status']==expected and issue['raw']==rules
                assert set(issue['conflicts'])==(set() if corrected else {'party'})
                assert set(issue['missing'])==(set() if speed_ready else {'speed_u_per_s'})
                assert len(issue['e65'])==1 and len(issue['deps'])==5
                assert not set(issue['e65']).intersection(value['dist65'])
            else:assert issue is None
            assert value['status']==expected and D['verify'](value,c)
            assert value['distance']==84 and value['value']==(42000 if expected=='candidate' else None)
            release=E['publish'](c,prop,purpose=purpose,evaluated=purpose=='analysis')
            assert ('G1.outer' in release['items'])==(expected=='candidate')
            item=release['items']['G1.outer.distance']
            assert item['value']==84 and 'review' not in item and 'rules' not in item
            if issue is not None:
                assert stable(value['review'])==stable(issue)
                assert not any(x in stable(item) for x in issue['e65']+issue['deps'])
            if expected!='candidate':
                assert F['published'](release,label,purpose=purpose)['status']=='unavailable'
                if root=='M':assert E['project'](release)['contrast']=={'delta_u':16}
            count+=1
        raw[root]['rules']['party']=3
        del raw[root]['rules']['speed_u_per_s']
        stopped=C['derive'](raw,withdrawn=[root+'.R'])
        assert C['review_route'](stopped,root,label) is None
        value=D['propose'](stopped,root)[label]
        assert value['status']=='unverified' and 'review' not in value and value['distance']==84
    print('两份独立原件两用途，分别补、同时补与撤规则',count,'加四次未取')

def same_course():
    # 条件试算虽是推演，采用的同一题设也须和已核登记、比赛及复盘相合。
    requests=json.loads((W/'requests.json').read_text())
    more=json.loads((W/'ports.json').read_text())
    cases={v['request']['request']:v['request'] for v in requests+more}
    ref=A['ref']
    state=dict(route='outer',terrain=ref('TerrainType','road'),clear=True,party=4,same_speed=True)
    context=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),at_ms=1512000,
                 scenario_mode='hypothetical',state=state)
    trial=dict(cases['h1'],request='travel',ref=ref('GameRule','outer1'),
               query=dict(mode='evaluate',field='route.travel_ms',context=context))
    def take(r):
        out,token=F['invoke'](r)
        log=read_back(r,out,token)
        return out,log['layout_scan']
    book=F['lesson']('A')['route'].__globals__
    fetch=book['read']
    initial=fetch(W/'fixture.json')
    try:
        material=deepcopy(initial)
        book['read']=lambda p:deepcopy(material) if p.name=='fixture.json' else fetch(p)
        for length,target,speed in [(95,117,3),(99,72,4),(84,100,2),(144,145,3)]:
            material=deepcopy(initial)
            material['rules']['speed_u_per_s']=speed
            material['layouts']['G1']['outer_u']=length
            material['layouts']['G2']['outer_u']=target
            duration=(length*1000+speed-1)//speed
            hypothetical=(target*1000+speed-1)//speed
            result,scan=take(trial)
            assert result['status']=='ok' and result['data']['hypothesis']['duration']['value']==duration
            assert all(ev['reads']['/rules']['value']['speed_u_per_s']==speed
                       for ev in scan['events'] if '/rules' in ev['reads'])
            answers={}
            for name in ('w0','w2','w4','w5','m1','m2'):
                out,record=take(cases[name])
                assert out['status']=='ok'
                answers[name]=out['data']
                if name!='m1':
                    assert any(ev['reads'].get('/rules',{}).get('value',{}).get('speed_u_per_s')==speed
                               for ev in record['events'])
            assert answers['w0']['derived']['duration']['value']==duration
            assert answers['w2']['derived']['M']['duration']['value']==duration
            assert answers['w4']['derived']['margin']['value']==48000-duration
            assert answers['w5']['derived']['base_slack']['value']==48000-duration
            assert answers['w5']['hypothesis']['margin']['value']==48000-hypothetical
            assert answers['m1']['facts']['outer']['value']==length
            assert answers['m2']['derived']['M']['duration']['value']==duration
            material['rules'].update(rounding='floor_ms',party=3)
            del material['rules']['speed_u_per_s']
            mixed,scan=take(trial)
            assert mixed['status']=='conflict'
            assert [(item['field'],item['status']) for item in mixed['data']['items']]==[
                ('G1.outer.rules.party','conflict'),('G1.outer.rules.rounding','conflict'),
                ('G1.outer.rules.speed_u_per_s','unverified')]
            blocked=deepcopy(trial)
            blocked['query']['context']['state']['clear']=False
            denied,scan=take(blocked)
            assert denied['status']=='inapplicable'
            assert all(e['op']=='member' for e in scan['events'])
    finally:book['read']=fetch
    print('同一布局的七个入口分别核四组速度和距离。另验两处矛盾又缺速、已知封路')

def rule_conflict():
    # 同一份规则含已证矛盾及缺项。不能漏交裁决、漏报补件，不能把异常变成有效耗时。
    known=F['lesson']('A')
    shared=known['route'].__globals__
    fetch=shared['read']
    fixture=fetch(W/'fixture.json')
    old=json.loads((W/'requests.json').read_text())
    more=json.loads((W/'ports.json').read_text())
    cases={v['request']['request']:v['request'] for v in old+more}
    names='w0 w1 w2 w3 w4 w5 m1 m2 m3 m4'.split()
    raw=deepcopy(fixture)
    wrong=dict(rounding='floor_ms',party=3,endpoint='exclusive',motion='fast',
               speed_u_per_s=0,preparation_ms=True)
    controls={name:F['invoke'](cases[name])[0] for name in names}
    changes=independent=0
    try:
        shared['read']=lambda p:deepcopy(raw) if p.name=='fixture.json' else fetch(p)
        for broken,missing in permutations(wrong,2):
            raw=deepcopy(fixture)
            updated=raw['rules']
            updated[broken]=wrong[broken]
            del updated[missing]
            for name in names:
                req=cases[name]
                out,token=F['invoke'](req)
                trace=read_back(req,out,token)
                seen=[event for event in trace['layout_scan']['events'] if '/rules' in event['reads']]
                if name in ('w1','w3','m1'):
                    assert not seen and out==controls[name]
                    independent+=1
                    continue
                assert out['status']=='conflict', (name,broken,missing,out)
                data=out['data']
                assert 'derived' not in data and 'hypothesis' not in data
                assert seen and all(e['status']=='conflict' for e in seen)
                fields=sorted((broken,missing))
                assert data['gap']==['rules.'+x for x in fields],data
                def state(x):return 'conflict' if x==broken else 'unverified'
                assert data['items']==[dict(field='G1.outer.rules.'+x,status=state(x),
                                       gaps=['/rules/'+x]) for x in fields],data
                scoped={k:v for k,v in updated.items() if k in wrong}
                for ev in seen:
                    item=ev['reads']['/rules']
                    assert set(item['fields'])==set(wrong)
                    assert stable(item['value'])==stable(scoped)
                    issues=ev['decision']['issues']
                    assert sorted(issues,key=lambda i:i['field'])==[
                        dict(build='G1',road='outer',status=state(x),
                             field='rules.'+x,source='/rules/'+x) for x in fields]
                if name=='w0':
                    assert data['facts']['distance']['value']==84
                if name in ('w2','w4','w5','m4'):
                    assert data['facts']['ready_ms']==1512000
                changes+=1
        assert (changes,independent)==(210,90)
    finally:shared['read']=fetch
    for name in names:
        assert F['invoke'](cases[name])[0]==controls[name]
    print('同件规则冲突叠缺项',changes,'次，独立项目',independent,'次，恢复十个入口')

def graph_pages():
    # 验收 w3 在每页只留一条关系时，学生仍能读到反例。每份证明只对应本页。
    questions=json.loads((W/'requests.json').read_text())
    original,=[x['request'] for x in questions if x['request']['request']=='w3']
    first=dict(original,page_size=1)
    result,token=F['invoke'](first)
    assert result['status']=='ok' and result['next']
    current=original['ref']
    facts=result['data']['facts']
    assert facts==dict(current=current,requires=[A['ref']('GameRule','outer1')])
    assert {p['ref']['id'] for p in result['proof']}=={'clause','layout1'}
    before=read_back(first,result,token)
    after=dict(first,request='next-page',cursor=result['next'])
    answer,key=F['invoke'](after)
    assert answer['status']=='ok' and answer['next'] is None
    assert answer['data']['facts']==dict(current=current,counter=[A['ref']('Case','case2')])
    assert {p['ref']['id'] for p in answer['proof']}=={'clause','counter'}
    receipt=read_back(after,answer,key)
    for index,row in enumerate((before,receipt)):
        scan=row['graph_scan']
        assert scan['candidates']==['requires','counter']
        assert scan['visible']==[scan['candidates'][index]]
        assert (scan['page']['start'],scan['page']['end'])==(index,index+1)
    mismatch(first,answer,key,'')
    mismatch(after,result,token,'')
    full,proof=F['invoke'](original)
    assert {**facts,**answer['data']['facts']}==full['data']['facts']
    assert receipt['counter_scan']==read_back(original,full,proof)['counter_scan']
    retry,t=F['invoke'](after)
    assert retry==answer and read_back(after,retry,t)==receipt
    for state in ('requires_hidden','contradictory_conditions'):
        stale,_=F['invoke'](after,state)
        assert stale['status']=='refresh_scope' and 'data' not in stale
    just_counter,_=F['invoke'](first,'requires_hidden')
    assert just_counter['data']==answer['data'] and not just_counter['next']
    for state in ('counter_hidden','counter_no_protocol'):
        wrong,old=F['invoke'](after,state)
        assert wrong['status']=='refresh_scope' and 'data' not in wrong
        latest,t=F['invoke'](first,state)
        assert latest['status']=='ok' and not latest['next'] and latest['data']['facts']==facts
        observed=read_back(first,latest,t,state)
        assert observed.get('counter_scan')!=before.get('counter_scan')
        new,t=F['invoke'](first)
        new_page=dict(first,request='reopen',cursor=new['next'])
        restored,t=F['invoke'](new_page)
        assert restored['data']==answer['data'] and read_back(new_page,restored,t)['counter_scan']==receipt['counter_scan']
    print('图谱的前提与反例分别续页，撤反例或缺原协议重取，逐页返查')

def route_readers():
    # 同一份外路布局可直接支持原轨、复盘和战情室，另有名称入口与两侧的配对证明。
    old=json.loads((W/'requests.json').read_text())
    queries={x['request']['request']:x['request'] for x in old}
    for x in json.loads((W/'ports.json').read_text()):
        q=x['request']
        if q['request'] in ('m1','m2','m3','m4'):
            queries[q['request']]=q
    lesson=F['lesson']('A')
    original=lesson['origin']
    source=original.__globals__
    initial=original()
    def ask(r):
        o,t=F['invoke'](r)
        if t is not None:
            log=read_back(r,o,t)
            assert log['proof']==o['proof']
        return o
    baseline={name:ask(q) for name,q in queries.items()}
    assert all(o['status']=='ok' for o in baseline.values())
    assert baseline['m1']['data']['facts']['outer']['value']==84
    assert baseline['m4']['data']==baseline['w2']['data']
    assert baseline['w5']['data']['hypothesis']['margin']['value']==-2000
    for name,r in queries.items():
        out,proof=F['invoke'](r)
        scan=read_back(r,out,proof)['layout_scan']
        calls=[i for use in scan['uses'] for i in range(use['start'],use['end'])]
        assert calls==list(range(len(scan['events'])))
        observed={path:item['value'] for event in scan['events'] for path,item in event['reads'].items()}
        assert observed['/layouts/G1/outer_u']==84
        assert observed['/routeMembers/0']['ref']==A['ref']('GameRule','outer1')
        assert ('/rules' in observed)==(name not in ('w1','w3','m1'))
        for key in ('/routePairs/0','/layouts/G2/outer_u','/routeMembers/1'):
            assert (key in observed)==(name in ('w1','w5'))
        if name in ('w1','w5'):
            assert observed['/layouts/G2/outer_u']==100
            assert observed['/routeMembers/1']['ref']==A['ref']('GameRule','outer2')
        assert all(not p.startswith(('/vocabulary','/words')) for p in observed)
    changed=0
    try:
        for build,cause in product(['G1','G2'],['duplicate','missing','replacement','other','reorder']):
            raw=deepcopy(initial)
            v,=[x for x in raw['vocabulary'] if x[0]==build and x[3]=='outer']
            rows=raw['words'][build]
            w,=[x for x in rows if x['id']==v[2]]
            if cause=='duplicate':
                raw['vocabulary'].append(deepcopy(v))
            if cause=='missing':
                rows.remove(w)
            if cause=='replacement':
                v[2]=w['id']='otherroute'
            if cause=='other':
                another=deepcopy(v)
                another[2]='otherroute'
                raw['vocabulary'].append(another)
                rows.append(dict(w,id=another[2]))
            if cause=='reorder':
                rows.reverse()
            lesson['origin']=source['origin']=lambda:deepcopy(raw)
            for name,r in queries.items():
                o=ask(r)
                lost=(build=='G1' and cause in ('duplicate','missing','replacement')
                      and name in ('w0','w1','w3'))
                if lost:
                    assert o['status']=='unavailable' and 'data' not in o
                    if name!='w0':
                        via=ask(dict(r,return_to=None))
                        assert via['status']=='ok' and via['data']==baseline[name]['data']
                else:
                    assert o['status']=='ok' and o['data']==baseline[name]['data']
                    assert o['proof']==baseline[name]['proof']
                changed+=1
        raw=deepcopy(initial)
        raw['routePairs']=[row for row in raw['routePairs'] if row[-1]!='outer']
        lesson['origin']=source['origin']=lambda:deepcopy(raw)
        actual={n:ask(r) for n,r in queries.items()}
        for n,o in actual.items():
            if n not in ('w1','w5'):
                assert o['data']==baseline[n]['data']
                continue
            assert o['status']=='unverified'
            assert all(t['ref']['id']!='pair' for t in o['proof'])
            d=o['data']
            if n=='w1':
                assert d['facts']==baseline[n]['data']['facts'] and 'derived' not in d
            else:
                assert d['derived']['base_slack']['value']==6000 and 'hypothesis' not in d
        assert A['pair'](A['layout']('G1','short'),A['layout']('G2','short'),raw=raw)==0
    finally:
        lesson['origin']=source['origin']=original
    for n,r in queries.items():
        assert ask(r)['data']==baseline[n]['data']
    print('两侧词录变化',changed,'次，旧来处另验，缺配对留基线与近路，补件重查')

def map_pages():
    # 全量、分两页和逐项明确选择必须指向同两项。不能以其他作用域的次页作答。
    complete=F['map_request']()
    result,proof=F['invoke'](complete)
    assert result['status']=='choose_identity' and read_back(complete,result,proof)['hits']==2
    expected=result['data']['facts']['options']
    assert [(x['option'],x['width'],x['height'],x['food']['value']) for x in expected]==[
        ('small',80,80,100),('wide',96,80,160)]
    first=dict(complete,page_size=1)
    after=None
    for k,x in enumerate(expected):
        r=dict(first,cursor=after,request='map-'+str(k))
        out,ticket=F['invoke'](r)
        assert out['status']=='choose_identity' and out['data']['facts']['options']==[x]
        assert out['proof'][0]['locator']=='/maps/coast1'
        scan=read_back(r,out,ticket)['name_scan']
        assert scan['page']['start']==k and scan['page']['end']==k+1
        assert any(u['consumer']=='map.options' for u in scan['uses'])
        after=out['next']
        assert bool(after)==(k==0)
        if after:
            for s in [F['map_request'](mode='custom'), F['map_request'](players=3),
                      F['map_request'](option='wide'),F['map_request']('coast2')]:
                retry,_=F['invoke'](dict(s,page_size=1,cursor=after))
                assert retry['status']=='refresh_scope' and 'data' not in retry
        q=F['map_request'](option=x['option'])
        detail,proof=F['invoke'](q)
        assert detail['status']=='ok' and detail['data']['facts']['options']==[x]
        assert read_back(q,detail,proof)['selector']['setting']['option']==x['option']
    for scope in ['standard','custom']:
        r=dict(F['map_request'](mode=scope),
               query=dict(mode='entry',field='definition',term='海岸',type='Map',examples=False))
        out,ticket=F['invoke'](r)
        path=out['proof'][0]['locator']
        assert path=='/words/G1/5'
        scan=read_back(r,out,ticket)['name_scan']
        event,=[ev for ev in scan['events'] if ev['op']=='definition']
        assert event['decision']['word']==path and scope in event['reads'][path]['value']['modes']
    print('两种模式的原词定位、地图整查、逐页、按项及异问续页')

def map_variants():
    # 任意顺序安排同一模板的有效行、另一模式和一次无效修订。依据必须落在有效行。
    original=A['origin']()
    j,=[i for i,x in enumerate(original['words']['G1']) if x['id']=='coast1']
    selected=original['words']['G1'][j]
    m=A['ref']('Map','coast1')
    count=0
    for modes in permutations(('standard','custom','invalid')):
        for chosen in ['standard','custom']:
            for key in ['海岸','coast']:
                x=deepcopy(original)
                entries=[dict(selected,modes=[mode]) if mode!='invalid'
                         else dict(selected,revision=True,meaning='错误修订') for mode in modes]
                x['words']['G1'][j:j+1]=entries
                proof={}
                status,item=A['definition']('G1',key,m,mode=chosen,raw=x,scan=proof)
                assert status=='ok' and item['facts']['modes']==[chosen]
                assert item['facts']['meaning']==selected['meaning']
                path='/words/G1/'+str(j+modes.index(chosen))
                actual=[e for e in proof['events'] if e['op']=='definition']
                assert len(actual)==1 and actual[0]['reads'][path]['value']['modes']==[chosen]
                assert A['definition']('G1',key,m,mode=chosen,raw=x,
                                    revoked=[('Map','coast1',1)])[0]=='unavailable'
                x['words']['G1'].append(dict(selected,modes=[chosen]))
                assert A['definition']('G1',key,m,mode=chosen,raw=x)[0]=='unavailable'
                count+=1
    print('模式分录、行序、名与原码、布尔混入、撤权与重复',count,'题')

def changed_name():
    book=A['origin']()['units']
    for index in (2,3):
        x=deepcopy(book)
        x['titleProof'][0][index]=('旧卫' if index==2 else '新卫')
        for direction in (False,True):
            for side,member in [(0,'old'),(0,'u1'),(1,'new'),(1,'u2')]:
                focus=dict(side=side,member=A['ref']('UnitType',member))
                status,report=A['diff'](x,focus,reverse=direction)
                if member in ('u1','u2'):
                    assert status=='conflict' and report['facts']['changes'][0]['change']=='unpaired'
                else:assert (status,report)==A['diff'](book,focus,reverse=direction)
                assert A['diff'](x,focus,reverse=direction,authorized=False)==('unavailable',None)
            assert A['diff'](x,None,reverse=direction)[0]=='conflict'
        status,pair=A['parallel_terms'](x)
        assert status=='conflict' and 'derived' not in pair
        assert [pair['facts'][s]['value'] for s in ('left','right')]==[30,35]
        x['titleProof']=[]
        assert A['parallel_terms'](x)[0]=='unverified' and A['diff'](x)[0]=='unverified'
    print('原名相斥与空证区分，两端合法值、无关增退均保留')

def title_and_transfer():
    # 从原有公开题的请求出发，只改变本次对照所实际持有的证据，观察合法端值和改名判定。
    ports={x['request']['request']:x['request'] for x in json.loads((W/'ports.json').read_text())}
    reasons={'conflict':'left right repeat disagree title title_right stat stat_right mixed',
             'unverified':'missing unscoped homonym','ok':'continued restored'}
    n=0
    for expected,kinds in reasons.items():
        for case in kinds.split():
            env='name_'+case
            for r in (ports['d5'],ports['d7'],F['term_pair_request']()):
                out,p=F['invoke'](r,env)
                data=out['data']
                assert out['status']==expected,(r['request'],env,out['status'])
                trace=read_back(r,out,p,env)['name_scan']['events']
                assert trace and any(s['reads'] for s in trace)
                assert any(s['status']==expected for s in trace)
                if case in ('left','right','missing'):
                    observed=[s['reads']['/units/titleProof'] for s in trace if '/units/titleProof' in s['reads']]
                    key=['u1','u2','旧卫' if case=='left' else '斥候','新卫' if case=='right' else '先遣']
                    rows=[key] if case!='missing' else []
                    assert observed and all(x['value']==rows and x['present'] for x in observed)
                mismatch(r,out,p,'')
                if r['query']['mode']=='catalog':
                    if r['request']=='d7' and case!='unscoped':
                        kinds_now=[v['change'] for v in data['facts']['changes']]
                        assert kinds_now[:2]==['added','removed'],(case,kinds_now)
                else:
                    assert data['facts']['left']==number(30,'hp')
                    if case=='mixed':assert 'right' not in data['facts']
                    else:assert data['facts']['right']==number(35,'hp')
                    if expected=='ok':
                        assert data['derived']==dict(mapping='continued' if case=='continued' else 'renamed',
                                                    delta=number(5,'hp'))
                    else:
                        assert 'derived' not in data
                        assert 'titleProof' not in {v['ref']['id'] for v in out['proof']}
                n+=1
    no_stat='name_no_stat'
    assert F['reply'](ports['d5'],no_stat)['status']=='ok'
    single=F['reply'](F['term_pair_request'](),no_stat)
    assert single['status']=='unverified' and 'derived' not in single['data']
    r=F['term_pair_request']()
    r['query']['unit']='wood'
    mixed,t=F['invoke'](r,'name_mixed')
    assert mixed['status']=='conflict' and mixed['data']['gap']==['mapping','profile','unit']
    assert 'derived' not in mixed['data'] and 'right' not in mixed['data']['facts']
    read_back(r,mixed,t,'name_mixed')
    print('目录、单组及属性比较',n,'题，缺右属性时仍保留目录对应，另验单位、配对与缺属性并存')

def ticket_time():
    # 时钟以系统秒计；未在游戏时刻截止前取得观测与当前是否准许用附件是两件事。
    checked=0
    for source,(attr,end) in product(
           ('match','bulletin','correction','gamma'),
           [('valid',[10,31]),('revoked_at',31),('retain_until',31)]):
        raw=C['sample']()
        if source=='match':raw['documents'][source]['known_ms']=7101
        if source in ('bulletin','correction'):raw['documents'][source]['text']=''
        raw['grants'][source][attr]=end
        batch=C['derive'](raw,['alpha'])
        C['verify'](raw,batch,['alpha'])
        for t in (29,30,31,32):
            # gamma 未使用。未来批不可倒读。许可三种右端均不含等。
            permitted=t>=30 and (source=='gamma' or t<31)
            try:opened=D['renew'](batch,use_at=t)
            except ValueError:assert not permitted,(source,attr,t)
            else:
                assert permitted,(source,attr,t,opened['ticket'])
                assert 'gamma' not in opened['grants']
                assert {'match','bulletin','correction'}<=set(opened['grants'])
                if t==30:ticket=opened
            if source!='gamma' and t>=31:
                assert D['correction'](batch,ticket,'Lee',ticket['baseline'],use_at=t)=='unavailable'
            checked+=1
    print('异议单实际受理',checked,'组，缺证、三类许可右端和无关资料分别核')

def independent_groups():
    data=A['origin']()['units']
    for conflict in ('edge','title'):
        x=deepcopy(data)
        if conflict=='edge':
            x['edges'].append(['old','new','all'])
        else:
            x['titleProof']*=2
        assert A['diff'](x,None)[0]=='conflict'
        for rev in (True,False):
            for i,uid in [(0,'old'),(1,'new'),(0,'u1'),(1,'u2')]:
                focus=dict(side=i,member=A['ref']('UnitType',uid))
                state,reply=A['diff'](x,focus,reverse=rev)
                related=(conflict=='edge')==(uid in ('old','new'))
                assert state==('conflict' if related else 'ok'),(uid,state)
                if not related:
                    assert (state,reply)==A['diff'](data,focus,reverse=rev)
                assert A['diff'](x,focus,reverse=rev,authorized=False)==('unavailable',None)
        if conflict=='edge':
            assert A['parallel_terms'](x)==A['parallel_terms'](data)
    print('不相关组的更名、增退、30→35 比较保留，全册如实报冲突')

def missing_build():
    sample=json.loads((W/'ports.json').read_text())
    search,=[r['request'] for r in sample if r['request']['request']=='s2']
    r=dict(search,ref=F['ref']('Technology','t1'),
           query=dict(search['query'],mode='entry',field='definition'))
    assert F['reply'](r)['status']=='ok'
    for absent,epoch in product([True,False],(6,7)):
        q=deepcopy(r)
        q['epoch']=epoch
        if absent:q['scopes'][0].update(dict.fromkeys(F['COMBINATION']))
        o,receipt=F['invoke'](q,'hidden_tech')
        assert o==dict(schema=1,status='unavailable',request=r['request']) and receipt is None
    print('撤去显式科技读权，构建已知或未定、当前或旧代均只提示不可读')

    by_id={r['request']['request']:r['request'] for r in sample}
    unknown=dict.fromkeys(F['COMBINATION'])
    problems=(by_id['t1'],by_id['h1'],json.loads((K/'resume.json').read_text())['request'],
              B['comparison_request']())
    for base in problems:
        assert F['invoke'](base)[0]['status']=='ok'
        for side,absent,epoch in product([search['scopes'][0],F['map_scope']()],[False,True],[6,7]):
            r=deepcopy(dict(base,scopes=[side],epoch=epoch))
            if absent:r['scopes'][0].update(unknown)
            out,receipt=F['invoke'](r)
            assert out==dict(schema=1,status='unavailable',request=r['request']) and receipt is None
        for epoch in (6,7):
            r=deepcopy(dict(base,epoch=epoch))
            r['scopes'][0].update(unknown)
            out,receipt=F['invoke'](r)
            if epoch==6:
                assert out==dict(schema=1,status='refresh_scope',request=r['request']) and receipt is None
            else:
                assert out['status']=='build_required' and out['data']==dict(gap='build')
                assert not out['proof'] and read_back(r,out,receipt)['hits']==0
            r['ref']['revision']=999
            out,receipt=F['invoke'](r)
            assert out==dict(schema=1,status='unavailable',request=r['request']) and receipt is None
    print('四道求值题，另核两种错侧和本侧的缺版、旧代及未登记修订')

def six_sides():
    ports={x['request']['request']:x['request'] for x in json.loads((W/'ports.json').read_text())}
    cases=[x['request'] for x in json.loads((W/'requests.json').read_text())]
    cases.extend([ports['d1'],ports['m1'],ports['t1'],F['term_pair_request']()])
    n=0
    for r in cases:
        for i,orig in enumerate(r['scopes']):
            for side in [F['scope'](1),F['scope'](2),F['scope'](1,True),F['map_scope']()]:
                if side['source']==orig['source']:continue
                for epoch,empty,loc in product([6,7],[True,False],[True,False] if r['return_to'] else [False]):
                    x=deepcopy(r)
                    x['epoch']=epoch
                    if not loc:x['return_to']=None
                    s=x['scopes'][i]
                    if empty:s.update(dict.fromkeys(F['COMBINATION']))
                    s.update(source=side['source'],source_sha256=side['source_sha256'])
                    o,p=F['invoke'](x)
                    assert o==dict(schema=1,status='unavailable',request=x['request']) and p is None
                    n+=1
    for mode,side in [('standard',F['map_scope']()),('custom',F['scope'](1))]:
        x=F['map_request'](mode=mode)
        x['scopes']=[side]
        for empty in [False,True]:
            if empty:side.update(dict.fromkeys(F['COMBINATION']))
            o,p=F['invoke'](x)
            assert o==dict(schema=1,status='refresh_scope',request=x['request']) and p is None
    print('六端点查，改变一侧来源',n,'次，均无登记，另核 4 次同对象改模式提示刷新')

def charged_once():
    seed=json.loads((K/'resume.json').read_text())['request']
    costs=json.loads((W/'vectors.json').read_text())['tech']
    for food,slots,env in product([49,50],[1,2],['','C1-resume']):
        q=deepcopy(seed)
        c=q['query']['context']
        s=c['state']
        s.update(food=food,facilities=s['facilities'][:slots])
        o,p=F['invoke'](q,env)
        rec=read_back(q,o,p,env)
        scan=rec['resume_scan']
        assert rec['resume_funded'] is (food==50)
        assert scan['conditions']==env and stable(scan['selector'])==stable(c)
        assert scan['due']==dict(food=50,gold=60)
        assert scan['tail_ms']==(30000 if slots==2 else 50000)
        rule=scan['reads']['route-a']['value']
        assert rule['goal']==['B','C']
        read=scan['reads'][rule['work']]
        assert read['locator']=='/tech' and read['file'].endswith('/vectors.json')
        assert read['value']=={k:costs[k] for k in ('work_s','food','gold','D')}
        h=o['data']['hypothesis']
        if food<50:
            assert 'finish_ms' not in h and h['shortage']['food']==number(1,'food')
        else:
            assert h['finish_ms']==([42000]*2 if slots==2 else [62000]*2)
        mismatch(q,o,p,'C1-resume' if not env else '')
    print('在研余额与同次排程，8 组欠款、足额、槽数与等值环境分别实读')

def current_history():
    """只动现行发布；已有合法历史不撤，单独验历史撤权和右侧发布变化。"""
    ports={x['request']['request']:x['request'] for x in json.loads((W/'ports.json').read_text())}
    cases=[x['request'] for x in json.loads((W/'requests.json').read_text())]
    cases.extend(ports[k] for k in ('d1','m1','t1','t3','h1'))
    cases.extend([F['term_pair_request'](),F['map_request'](),F['map_request'](mode='custom'),
                  B['comparison_request'](),json.loads((K/'resume.json').read_text())['request']])
    n=0
    for r in cases:
        for modes in product(['current','historical'],repeat=len(r['scopes'])):
            q=deepcopy(r)
            for s,mode in zip(q['scopes'],modes,strict=True):s['read_mode']=mode
            original,p=F['invoke'](q)
            assert p is not None and 'data' in original
            scenarios={'current_changed':'current' in modes}
            scenarios.update(right_changed=len(modes)==2 and modes[1]=='current')
            if len(modes)==1:scenarios['revoke_right']=False
            if 'historical' not in modes:scenarios['history_denied']=False
            for env,refresh in scenarios.items():
                o,t=F['invoke'](q,env)
                if refresh:
                    assert o==dict(schema=1,status='refresh_scope',request=q['request']) and t is None
                else:
                    assert stable(o)==stable(original),(q['request'],env,modes,o['status'],original['status'])
                    read_back(q,o,t,env)
                    mismatch(q,o,p,env)
                n+=1
            for env in (['history_denied'] if 'historical' in modes else [])+(['revoke_right'] if len(modes)==2 else []):
                o,t=F['invoke'](q,env)
                assert o==dict(schema=1,status='unavailable',request=q['request']) and t is None
                n+=1
    print('读历史与现行',len(cases),'题',n,'次对照，区分指定侧变更与历史许可收回')

def unknown_route():
    # 两个同刻空槽。独立列每一支的最早时刻与余额，只有完整目录才能从枚举得出全称。
    t,=[v['request'] for v in json.loads((W/'ports.json').read_text()) if v['request']['request']=='t3']
    n=0
    for done,(at,deadline),(food,gold) in product(
            ('','A','AB','AC','ABC','D'),
            [(3000,45000),(3001,45000),(0,41999),(0,42000),(0,45000),(5000,None)],
            [(90,100),(90,60),(89,100),(0,0)]):
        r=deepcopy(t)
        c=r['query']['context']
        c['at_ms']=at
        c['state'].update(food=food,gold=gold,deadline_ms=deadline,
                          completed=[A['ref']('Technology',k) for k in done])
        # (绝对时刻，食，金)。甲先修完再让两槽各占一项。乙的 D 为独立替代。
        options={}
        if 'D' not in done:
            prereq='A' not in done
            elapsed=12000*prereq + max(20000*('B' not in done),30000*('C' not in done))
            options['a']=(at+elapsed,40*prereq+50*('B' not in done),60*('C' not in done))
        if not {'B','C'}<=set(done):
            need='D' not in done
            options['b']=(at+45000*need,0,100*need)
        time={k for k,(end,_,_) in options.items() if deadline is None or end<=deadline}
        money={k for k,(_,f,g) in options.items() if food>=f and gold>=g}
        expected={'gap':'actor'}
        if not time&money:
            block={'feasible':False}
            if not time:block['within_deadline']=False
            if not money:block['affordable']=False
            expected['hypothesis']=block
        out,p=F['invoke'](r)
        assert out['status']=='unverified' and stable(out['data'])==stable(expected),(r,out,expected)
        scan=read_back(r,out,p)['route_scan']
        assert scan['catalog_complete'] and scan['exhaustive'] and not scan['common_missing']
        assert stable(scan['selector'])==stable(c)
        for k,(end,f,g) in options.items():
            item=scan['candidates'][k]
            assert not item['reasons'] and item['finish_ms']==end
            assert item['due']==dict(food=f,gold=g)
            assert item['within_deadline'] is (None if deadline is None else k in time)
            assert item['affordable'] is (k in money) and item['feasible'] is (k in time&money)
        if not time&money:
            alt,stamp=F['invoke'](r,'route_open')
            assert alt['status']=='unverified' and alt['data']==dict(gap='actor')
            assert not read_back(r,alt,stamp,'route_open')['route_scan']['exhaustive']
            mismatch(r,alt,p,'route_open')
        n+=1
    records=[]
    for done in ['B','ABCD']:
        r=deepcopy(t)
        r['query']['context']['state']['completed']=[A['ref']('Technology',k) for k in done]
        out,p=F['invoke'](r)
        assert out['status']=='conflict' and out['data']==dict(gap='completed',limitations=['actor'])
        assert not out['proof']
        scan=read_back(r,out,p)['route_scan']
        records.append((r,out,p))
        assert scan['common_missing']==({'B':['A']} if done=='B' else {})
        assert set(scan['candidates'])=={'a','b'}
        for k,item in scan['candidates'].items():
            reason='missing_prerequisite' if done=='B' else ('forbidden_D' if k=='a' else 'exclusive_BC')
            assert item['reasons']==[reason] and 'finish_ms' not in item
    r,out,p=records[0]
    s,other,q=records[1]
    assert stable(out)==stable(other)
    mismatch(s,out,p,'')
    mismatch(r,other,q,'')
    print('未知文明与共同约束',n,'组，缺先修与互斥冲突公答相同，检查依据可以区分')

def revisions():
    # 从逐窗时差和冻结声明重新求期望，不信任交接表和各专题的聚合值。
    import csv
    with (W/'opportunities.csv').open(encoding='utf-8-sig') as stream:rows=list(csv.DictReader(stream))
    data=run_path(str(K/'downstream.py'))
    times=[0,1,3999,4000,4001,4999,5000,5001,5999,6000,6001,6999,7000,7001,
           7999,8000,8001,12999,13000,13001,17999,18000,18001]
    full=[r['match']+'/'+r['opportunity'] for r in rows]
    n=0
    for extra,all_w in product(times,[True,False]):
        targets=full if all_w else ['FG-01/A']
        fixed=data['scope'](rows,extra,targets)
        latest=data['reslice'](rows,extra,targets)
        b=B['ferry'](extra,set(targets))
        e=E['rejudge'](extra,all_windows=all_w)
        for i,(tag,ref) in enumerate([('windows','adopt'),('games','occurrence')],start=1):
            snap=b['frozen'][tag]
            assert [len(snap['yes']),snap['known']]==fixed[i]==e['frozen'][ref]
            now=b['timely'][tag]
            assert [len(now['yes']),now['known']]==list(latest[tag][:2])==e['revised'][ref]
            assert len(now['unknown'])==latest[tag][2]
        for name,margin in fixed[0].items():
            br=b['windows'][name]
            er=e['rows'][name]
            assert br['eligible']==er['eligible']==(margin>=0)
            assert br['timely']==er['timely']==latest['choice'].get(name)
        n+=1
    for start,expected in [(-46000,'yes'),(-42001,'yes'),(-42000,'no')]:
        proof={'FG-02/B':start}
        b=B['ferry'](1,exact=proof)
        e=E['rejudge'](1,exact=proof)
        assert b['windows']['FG-02/B']['timely']==e['rows']['FG-02/B']['timely']==expected
    print('分别按原始分类、改窗重判逐项核 B 与 E 的七窗及整局',n,'组，另给同窗精确时间三项')

def deleted_tags():
    # 选择证据缺失仍可算行程和资格，另一窗必须单独核存留。
    for amount in (0,1,4000,4001,6001,7001,18001):
        for key in (None,'FG-02/A','FG-02/B','FG-05/A','FG-06/A'):
            e=E['rejudge'](amount,protocol=key is not None,withdrawn=[key] if key else [])
            b=B['ferry'](amount,evidence={key:False} if key else False)
            for tag,mode in [('frozen','frozen'),('revised','timely')]:
                for plane,indicator,bounds in [('windows','adopt','bounds'),('games','occurrence','game_bounds')]:
                    part=b[mode][plane]
                    assert e[tag][indicator]==[len(part['yes']),part['known']]
                    expected=part['bounds']
                    if expected:
                        lo,hi,n=expected
                        expected=[[lo,n],[hi,n]]
                    assert e[tag][bounds]==expected
            for name,row in e['rows'].items():
                assert b['windows'][name]['eligible']==row['eligible']
                assert b['windows'][name]['timely']==row['timely']
                if key is None or name==key:
                    assert row['original']=='unknown'
                if name=='FG-02/B':assert row['arrived_rel_ms']==3000
            if amount==0 and key in ('FG-02/A','FG-02/B'):
                assert e['revised']['occurrence']==[3,5]
                assert e['revised']['adopt']==[3,5]
                assert ('FG-02/B' in e['revised']['counter'])==(key=='FG-02/A')
    print('撤定义或单窗选择证据 35 组，另有已采用窗的局级存在性和独立实到不随之丢失')

def handoff_readers():
    # 同一份原证送知识编辑和图谱。原 V1 反例不因新题补件而改变。
    k='FG-02/B'
    original=D['ferry'](1)
    frozen=D['ferry_offer'](original,'frozen')
    later=D['ferry_offer'](original,'timely')
    assert (frozen['status'],later['status'])==('counterexample','pending')
    assert later['reads'][k]['window']==[-46000,-41999]
    assert later['reads'][k]['test_window']==[-46000,-42000]
    assert later['reads'][k]['start_scan']['hits']==0
    for point,label,verdict in [(-43000,'yes','counterexample'),(-42000,'no','pending')]:
        new=D['ferry'](1,exact={k:point})
        assert D['ferry_current'](frozen,new) and not D['ferry_current'](later,new)
        result=D['ferry_offer'](new,'timely')
        assert result['status']==verdict
        assert result['reads'][k]['point_ms']==point and result['reads'][k]['label']==label
        assert not D['ferry_current'](result,D['ferry'](1,withdrawn=['time:'+k]))
    for missing in ['arrival:'+k,'selection:'+k,'V1']:
        new=D['ferry'](1,withdrawn=[missing])
        assert not any(D['ferry_current'](ref,new) for ref in (frozen,later))
    for op,kw in [(B['ferry'],dict(evidence=False)),(D['ferry'],dict(evidence=False)),
                  (E['rejudge'],dict(protocol=False))]:
        for t,options in [(-42000,kw),(-41000,{})]:
            try:op(4001,exact={k:t},**options)
            except ValueError:pass
            else:raise AssertionError('须按原定义和原窗校验补件')
        op(4001,exact={k:-42000})
    w3,=[r['request'] for r in json.loads((W/'requests.json').read_text()) if r['request']['op']=='graph']
    for env in ('','counter_no_task','counter_no_protocol','counter_no_choice','counter_no_arrival'):
        out,stamp=F['invoke'](w3,env)
        scan=read_back(w3,out,stamp,env)['counter_scan']
        assert ('counter' in out['data']['facts'])==(env=='')
        if env:assert scan is None
        else:
            assert scan['choice']==E['rejudge']()['rows'][k]['reads']['frozen']
            assert scan['outcome']['point_ms']==3000 and scan['source']=='opportunities.csv#4'
    print('11 待审件与图谱原反例取相同依据，撤临界补件、原标签、授权与实到后分别重验')

def printed():
    table=[r.strip().strip('|').split('|') for r in (K/'12E.md').read_text().splitlines()
           if r.startswith('|book') and len(r.split('|'))==10]
    assert len(table)==6
    for cells,x in zip(table,[None,0,5999,6000,6001,7001],strict=True):
        flag,=[value for value in cells if value in ('是','否')]
        title,hits,travel,latest,margin,sel,group=[value for value in cells if value!=flag]
        name=title.split('，')[0]
        by_rule=42000+(x or 0)
        last=1560000-by_rule
        r=E['study'](x,name)
        w=r['rows']['FG-01/A']
        assert int(travel)==by_rule==w['travel_ms'] and int(latest)==last
        assert (flag=='是')==(1512000<=last)==w['eligible']
        assert int(hits)==int(x is not None)==w['dep66']['hits']
        assert int(margin.replace('−','-'))==last-1512000==w['margin_ms']
        assert list(map(int,sel.split('/')))==r['adopt']
        assert list(map(int,group.split('/')))==r['occurrence']
    print('交给编辑的勘误表逐行实读六组时间、资格、扫描和分母')

def vocabulary():
    # 从获准词表构造原码、原词和规范词。两同名 Ref 均须能点开且不误接对方释义。
    terms=json.loads((K/'12A-origin.json').read_text())
    port=json.loads((W/'ports.json').read_text())
    base,=[row['request'] for row in port if row['request']['request']=='s1']
    counts=[]
    for build,scope,mode in [('G1',F['scope'](1),'standard'),('G2',F['scope'](2),'standard'),
                             ('G1',F['map_scope'](),'custom')]:
        n=0
        probes={t for u in terms['vocabulary'] if u[0]==build for t in (u[3],u[5],' '+u[5]+' ')}
        probes|={u[3] for u in terms['commonAliases']}|{'斥候','不存在'}
        for term in sorted(probes):
            members=A['search'](build,term,mode=mode)
            r=dict(base,scopes=[scope],query=dict(mode='search',term=term,type=None,examples=False))
            result,proof=F['invoke'](r)
            assert result['data']['facts']['candidates']==members
            assert read_back(r,result,proof)['hits']==len(members)
            for member in members:
                q=dict(r,ref=member,query=dict(mode='entry',term=term,type=member['kind'],
                                             field='definition',examples=False))
                out,proof=F['invoke'](q)
                assert out['status']=='ok'
                read_back(q,out,proof)
                entry,=[x for x in terms['words'][build] if all(x[k]==v for k,v in member.items())]
                assert mode in entry['modes'] and out['data']['facts']['meaning']==entry['meaning']
                n+=1
        counts.append(n)
    assert counts==[28,14,6]
    print('获准词表各版各模式点读和反查',counts)

def reader():
    port={row['request']['request']:row for row in json.loads((W/'ports.json').read_text())}
    def call(name,epoch=7,given=None):
        row=port[name]
        return F['reply'](dict(row['request'],epoch=epoch),row['given'] if given is None else given)
    assert A['assemble'](A['cards'](),A['dictionary'](),'standard')['definitions']['N04']['effect']['channel']=='personal'
    port['t3']['request']['query']['context']['state']['completed']=[A['ref']('Technology','B')]
    t=call('t3')
    assert t['status']=='conflict' and t['data']==dict(gap='completed',limitations=['actor'])
    m=call('m1',given='build_missing')
    assert m['status']=='build_required' and m['data']==dict(gap='build') and not m['proof']
    assert not any(s.get('subject') or s.get('generation') for s in m['scopes'])
    port['d1']['request']['query']['focus']['member']['id']='old'
    port['h1']['request']['query']['context']['state']['tech']['revision']=True
    port['t1']['request']['query']['context']['state']['deadline_ms']=True
    for epoch in (6,7):
        assert call('d1',epoch)['status']=='unavailable'
        for item in ('h1','t1'):
            assert call(item,epoch)==dict(schema=1,request=item,status='invalid_request')
    pair=F['term_pair_request']()
    for env in ('','mapping_missing'):
        out,proof=F['invoke'](pair,env)
        facts=out['data']['facts']
        assert facts==dict(left=number(30,'hp'),right=number(35,'hp'),names=['斥候','先遣'])
        if env:
            assert out['status']=='unverified' and out['data']==dict(facts=facts,gap='mapping')
        else:
            assert out['status']=='ok' and out['data']['derived']==dict(mapping='renamed',delta=number(5,'hp'))
        assert read_back(pair,out,proof,env)['environment']==env
    r=F['map_request']('coast1','standard',2,'wide')
    s=dict(F['map_request']('coast1','standard',2,'small'),request=r['request'])
    for query,env in [(s,''),(r,'map_food_missing')]:
        out,proof=F['invoke'](r,env)
        mismatch(query,out,proof,'')
    stats=B['comparison_request']()
    for env,n in [('stats_wrong_seat',0),('',1)]:
        out,proof=F['invoke'](stats,env)
        log=read_back(stats,out,proof,env)
        assert log['sample_scan']['hits']==n and ('sample' in log)==bool(n)
    print('读端截断、硬冲突与证据不足同现、错构建与错窗、双版属性及样本空查')

def return_trip():
    keys=set()
    for term in (' 外路 ','外路','外圈','outer'):
        stamps=[]
        rows=F['case_messages'](term,receipts=stamps)
        seq=[F['reply'](r['request'],r['given']) for r in rows]
        assert len(seq)==len(stamps)
        for i,(r,res,key) in enumerate(zip(rows,seq,stamps,strict=True)):
            assert stable(res)==stable(r['expect'])
            if 'data' in res:
                edge=read_back(r['request'],res,key,r['given'])
                if i in (3,9):assert edge['original']==rows[i-2]['request']
            else:assert key is None
        assert [r['status'] for r in seq]==['ok']*4+['unavailable']*2+['ok']*4+['refresh_scope']
        for i in [4,5,10]:assert set(seq[i])=={'schema','status','request'}
        for j in (0,6):
            search,entry,visit,back=seq[j:j+4]
            assert entry['ref'] in search['data']['facts']['candidates']
            assert entry['data']['cases']==[visit['ref']]
            facts=visit['data']['facts']
            assert facts['window']=='FG-01/A' and facts['rule']==entry['ref']
            assert facts['ready_ms']==facts['at_ms']==1512000
            assert set(facts)=={'window','rule','subject','generation','at_ms','map','ready_ms'}
            pos=back['position']
            assert pos==rows[j+1]['request']['return_to']
            assert pos['query']==term and pos['filters']=={'type':None} and pos['scroll']==13
            assert back['data']==entry['data']
            assert entry['return_key']==visit['return_key']==back['return_key']
            keys.add(back['return_key'])
    assert len(keys)==8
    x=F['activity']()
    assert F['shared'](x)['reveal']
    for room in ['a','b']:
        y=deepcopy(x)
        y['locks'][room]['amy']='other'
        assert not F['shared'](y)['reveal']
    for key in ['series-2','bankB/multi','bankB/q9','FG-03/A','not-in-ledger']:
        y=deepcopy(x)
        y['seen']['ben'].add(key)
        assert F['shared'](y)==dict(visible=[],reveal=False,unseen=False)
    print('四个原词各 11 步，8 个回位，双室错答及已见或不明')

if __name__=='__main__':
    task()
    supply()
    catalog_and_fields()
    openings()
    editions()
    revisit()
    vocabulary()
    recordings()
    reader()
    return_trip()
    independent_groups()
    map_variants()
    map_pages()
    route_readers()
    graph_pages()
    rule_conflict()
    same_course()
    editor_rules()
    case_trace()
    original_distance()
    limits()
    record_limits()
    changed_name()
    title_and_transfer()
    ticket_time()
    missing_build()
    six_sides()
    current_history()
    charged_once()
    unknown_route()
    revisions()
    deleted_tags()
    handoff_readers()
    printed()
