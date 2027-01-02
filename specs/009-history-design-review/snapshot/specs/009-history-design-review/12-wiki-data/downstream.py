"""消费方从教学输入作独立验算。只在这些已知字段上验证判据，不是产品实现。"""
import csv
import json
from pathlib import Path
from copy import deepcopy
from collections import Counter

K=Path(__file__).resolve().parent
W=K.parents[2]/'outputs/design-pilot/kpx-01/12/0002/out'

def get(path):
    return json.loads(path.read_text(encoding='utf-8'))

MAX_MS=2**63-1

def check_set(names, selected):
    if (not isinstance(selected,(list,tuple,set,frozenset,dict))
        or not all(isinstance(s,str) for s in selected)
        or len(set(selected))!=len(selected) or not set(selected)<=set(names)):
        raise ValueError('未识别的窗口集合')

def scope(rows, extra=0, applies=(), missing=()):
    names=[r['match']+'/'+r['opportunity'] for r in rows]
    if type(extra) is not int or not 0<=extra<=MAX_MS or len(names)!=len(set(names)):
        raise ValueError('不合格的增量或重复行')
    check_set(names,applies)
    check_set(names,missing)
    margins={}
    by_match={}
    chosen=[]
    for row in rows:
        key=row['match']+'/'+row['opportunity']
        assert key not in margins
        duration=1000*int(row['outer_s'])+(extra if key in applies else 0)
        x=None if key in missing or duration>MAX_MS else -1000*int(row['ready_rel_s'])-duration
        margins[key]=x
        if x is None or x<0:continue
        by_match.setdefault(row['match'],[]).append(row['adopt'])
        if row['adopt']!='unknown':chosen.append(row['adopt'])
    yes=sum('yes' in vals for vals in by_match.values())
    pending={name.split('/')[0] for name,m in margins.items() if m is None}
    no=sum(set(vals)=={'no'} and name not in pending for name,vals in by_match.items())
    return margins,[chosen.count('yes'),len(chosen)],[yes,yes+no]

def changes():
    with (W/'opportunities.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    assert len(rows)==7
    base=scope(rows)
    pivot=['FG-01/A']
    local=scope(rows,6001,pivot)
    full=scope(rows,6001,base[0])
    assert base[1:]==([4,6],[3,5]) and local[1:]==([4,5],[3,4])
    assert full[1:]==([3,4],[3,4]) and full[0]['FG-05/A']==999
    assert [k for k,x in full[0].items() if x>=0]==['FG-02/A','FG-03/A','FG-04/A','FG-05/A']
    unknown=scope(rows,missing=pivot)
    assert unknown[1:]==local[1:] and unknown[0]['FG-01/A'] is None and local[0]['FG-01/A']==-1
    assert scope(rows,7000,base[0])[1:]==full[1:] and scope(rows,7001,base[0])[1:]==([3,3],[3,3])
    assert scope(rows,0,base[0])==base
    assert base[0]['FG-02/B']==4000
    assert scope(rows,4000,base[0])[0]['FG-02/B']==0
    assert scope(rows,4001,base[0])[0]['FG-02/B']==-1
    print('重切资格后原 V1 标签，余量 ms、采用、出现，原始 / 缺证 / 单窗 / 全窗',base,unknown,local,full)
    definitions(rows)
    exceptional_duration(rows)

def reslice(rows,extra=0,targets=None,evidence=True,exact=None):
    """仅以 V1 分类判断原窗口的子区间。外部给出 exact 时先假定已核同一局和任务。"""
    names=[r['match']+'/'+r['opportunity'] for r in rows]
    ids=set(names)
    if targets is None:targets=ids
    if exact is None:exact={}
    check_set(ids,targets)
    if (len(ids)!=len(rows) or type(extra) is not int or not 0<=extra<=MAX_MS or type(evidence) is not bool
        or type(exact) is not dict or not exact.keys()<=ids or (exact and not evidence)):
        raise ValueError('补件或试算不属于给定口径')
    if not evidence:return None
    buckets={}
    choices={}
    pending=[]
    for row in rows:
        k=row['match']+'/'+row['opportunity']
        earliest=1000*int(row['ready_rel_s'])
        latest=-1000*int(row['outer_s'])
        duration=-latest+(extra if k in targets else 0)
        assert earliest<=latest and duration>=-latest
        flag=row['adopt']
        if k in exact:
            # 本题仅补充原本已登记为 yes 的同次外路启动，其他输入另审。
            t=exact[k]
            if (type(t) is not int or flag!='yes' or not earliest<=t<=latest):
                raise ValueError('与原标签不符，先隔离及复核')
        if duration>MAX_MS:
            pending.append(k)
            continue
        bound=-duration
        if k in exact:current='yes' if exact[k]<=bound else 'no'
        elif flag=='yes' and bound<latest:
            current='unknown'
        else:current=flag
        # 新窗失格不取消对原件和补件的核对，该点不进新窗任何分母。
        if earliest>bound:continue
        choices[k]=current
        buckets.setdefault(row['match'],set()).add(current)
    present={m:'yes' if 'yes' in opts else 'no' if opts=={'no'} else 'unknown'
             for m,opts in buckets.items()}
    for window in pending:
        match=window.split('/')[0]
        if present.get(match)=='no':present[match]='unknown'
    def counts(labels):
        # 依次为是、可判、待补。可判为零时不得计算百分比。
        n=Counter(labels.values())
        return (n['yes'],n['yes']+n['no'],n['unknown'])
    out=dict(choice=choices,by_game=present,windows=counts(choices),games=counts(present))
    if pending:out['unknown_eligibility']=pending
    return out

def exceptional_duration(rows):
    original=deepcopy(rows)
    keys=[r['match']+'/'+r['opportunity'] for r in rows]
    for targets in (keys,keys[:1],keys[1:2],keys[2:3],[]):
        for delay in (MAX_MS-42000,MAX_MS-41999,MAX_MS):
            frozen=scope(rows,delay,targets)
            result=reslice(rows,delay,targets,exact={'FG-02/B':-43000})
            pending=targets if delay>MAX_MS-42000 else []
            assert result.get('unknown_eligibility',[])==pending
            for k in keys:
                if k in pending:assert frozen[0][k] is None
                elif k in targets:assert frozen[0][k]<0
                else:assert frozen[0][k]==scope(rows)[0][k]
                assert (k in result['choice'])==(k not in targets)
            assert list(result['windows'][:2])==frozen[1]
            assert list(result['games'][:2])==frozen[2]
            if targets==keys:
                assert result['windows']==result['games']==(0,0,0)
            elif 'FG-02/A' in targets or 'FG-02/B' in targets:
                assert result['by_game']['FG-02']=='yes'
    for fn in (scope,reslice):
        for delay in (-1,True,0.5,MAX_MS+1):
            try:fn(rows,delay,keys)
            except ValueError:pass
            else:raise AssertionError('增量范围')
    try:reslice(rows,MAX_MS,keys,exact={'FG-02/B':-41999})
    except ValueError:pass
    else:raise AssertionError('不得跳过对补件的核查')
    assert rows==original and scope(rows)[1:]==([4,6],[3,5])
    print('五种命中集合、可签上界及两种越界。按窗判断待核，保留独立一窗和原记录')


def definitions(rows):
    # 直接追到这张表所属的原始研究词义，用同一登记重新判定允许的时间集合。
    source=W.parents[2]/'source/docs/architecture/cross-match'
    assert (source/'opportunities.csv').read_bytes()==(W/'opportunities.csv').read_bytes()
    original=(source/'cases.md').read_text().splitlines()
    assert '采用指在安全时段内经外路启动，迟发和选择其他路线记未采用' in original[6]
    assert 'FG-02 / B' in original[12] and '| 是 | +3 |' in original[12]
    index={r['match']+'/'+r['opportunity']:r for r in rows}
    b=index['FG-02/B']
    assert b['reason']=='interrupted' and b['adopt']=='yes' and 'start_rel_s' not in b
    ready,duration,arrive=(int(b[k]) for k in ['ready_rel_s','outer_s','arrive_rel_s'])
    witnesses=[(s,wait) for s,wait in [(-43,4),(-42,3),(-41,2)] if ready<=s and s+duration+wait==arrive]
    allowed=[s for s,_ in witnesses if s<=-duration]
    assert allowed==[-43,-42]
    assert reslice(rows,evidence=False) is None
    minus_one=reslice(rows,1,index)
    assert minus_one['choice']['FG-02/B']=='unknown'
    for s,v in [(-43000,'yes'),(-42001,'yes'),(-42000,'no')]:
        new=reslice(rows,1,index,exact={'FG-02/B':s})
        assert new['choice']['FG-02/B']==v
    for extra in [1,4001]:
        for key,t in [('FG-02/B',-41000),('FG-02/B',-46001),('FG-02/C',-43000),
                      ('FG-05/A',-44000),('FG-02/B',True),('FG-06/A',-45500)]:
            try:reslice(rows,extra,index,exact={key:t})
            except ValueError:pass
            else:raise AssertionError('补件与原窗、身份或标记冲突')
    assert reslice(rows,4001,index,exact={'FG-02/B':-43000})==reslice(rows,4001,index)
    assert reslice(rows)['windows']==(4,6,1) and reslice(rows)['games']==(3,5,1)
    assert reslice(rows,6001,['FG-01/A'])['windows']==(4,5,1)
    assert reslice(rows,6001,['FG-01/A'])['games']==(3,4,1)
    for amount,counts in [(6001,(0,1,3)),(7000,(0,1,3)),(7001,(0,0,3))]:
        corrected=reslice(rows,amount,index)
        assert corrected['windows']==corrected['games']==counts
    print('原 V1 已证及时但不定位到点，增 1 毫秒后两解分离。重判 6001 及 7001（是、可判、待补）',
          [reslice(rows,n,index)['windows'] for n in (6001,7001)])

def economy():
    data=get(K.parent/'09-ai-review/economy.json')
    assert [data[k] for k in ('build','rules','fact')]==['EC1','ER1','EF1']
    p=data['plan']
    def one(row,second):
        t=p['decision']
        payment={p['wood']-p['held']+p['deposit']*before for before in (False,True)
                 if row['deposit_ms']==t or before==(row['deposit_ms']<t)}
        a=p['research_ms'][0]
        # 直接比较两项研究实际占槽的两个合法顺序和建筑分支。
        calendars=[(a,second)] if row['slots']==2 else [(a,a+second),(a+second,second)]
        end=t+min(max(p['build_ms'],*pair) for pair in calendars)+p['train_ms']
        outcomes={x>=p['price'] and end<=p['deadline'] for x in payment}
        eligible=next(iter(outcomes)) if len(outcomes)==1 else None
        actual=row['start']
        selected=(t<=actual<=p['latest_start'] if actual is not None else
                  False if row['work_closed'] else None)
        delivered=row['delivered']
        arrival=None if delivered is None else delivered<=p['deadline']
        return sorted(payment),end,eligible,selected,arrival
    a=[one(r,p['research_ms'][1]) for r in data['rows']]
    b=[one(r,36000) for r in data['rows']]
    assert [r[2] for r in a]==[True,False,False,None,True,True]
    assert a[3][0]==[60,90] and a[1][0]==[60]
    assert [r[1] for r in a]==[140000,140000,160000,140000,140000,140000]
    assert [r[1] for r in b]==[146000,146000,166000,146000,146000,146000]
    assert not any(r[2] is not False for r in b)
    assert [r[3:] for r in a if r[2]]==[(True,True),(None,True),(False,False)]
    assert [r[3:] for r in a]==[r[3:] for r in b]
    print('EC 原版可用木、最早、资格、实启和交付',a,'改版资格',[r[2] for r in b])

def handoff(x, readers):
    assert readers and set(readers)<=set(x['team'])
    return [(label,value) for label,seat,t,k,permit,value in x['evidence']
            if seat==x['subject'] and x['seat_since_ms']<=t<=k<=x['cutoff_ms']
            and set(readers)<=set(permit)]

def class_use(x, allowed, current):
    # 接收同一教学活动中已核名册、真实学员原答与各房签认，不操作课堂服务。
    # 回看原登记，不允许删减班级、变更用途所在的空间或借别的活动签认。
    record=get(K/'transfer.json')
    for field in ('activity','class_space','item','paper','rule_edition','host','rooms','team',
                  'aliases','subject','seat_since_ms','cutoff_ms','roots'):
        if json.dumps(record[field],sort_keys=True)!=json.dumps(x.get(field),sort_keys=True):return False
    if current!=x['rule_edition'] or x['space_state']!='active':return False
    team=set(x['team'])
    if not team or len(team)!=len(x['team']) or not x['rooms']:return False
    if not (team|{x['host']})<=set(allowed):return False
    if x['room'] not in x['rooms'] or x['room_states']!={r:'locked' for r in x['rooms']}:return False
    if set().union(*map(set,x['rooms'].values()))!=team:return False
    refs={}
    for learner,item,rev,key,basis,plan,confidence in x['answers']:
        if type(rev) is not int or (item,rev)!=(x['item'],x['paper']) or learner not in team:return False
        if learner in refs or not key or key in refs.values():return False
        if not plan or type(confidence) is not int or not 0<=confidence<=100:return False
        if basis not in dict(handoff(x,[learner])):return False
        refs[learner]=key
    if set(refs)!=team:return False
    for room,need in x['rooms'].items():
        if not need or len(set(need))!=len(need):return False
        rows=[(person,state,key) for tenant,here,person,item,rev,state,key in x['assignments']
              if type(rev) is int and (tenant,here,item,rev)==(x['class_space'],room,x['item'],x['paper'])]
        if sorted(rows)!=sorted((who,'locked',refs[who]) for who in need):return False
    return True

def unseen(x,who):
    accounts=x['aliases'].get(who)
    if not accounts or not x['roots']:return None
    roots=set(x['roots'])
    roster=get(K/'transfer.json')['aliases'].get(who)
    if not roster:return None
    if any(roots.intersection(x['seen'].get(key,[])) for key in set(accounts)&set(roster)):return False
    if sorted(accounts)!=sorted(roster):return None
    if (not x['seen_closed'] or not x['roots_closed']
        or any(key not in x['seen'] for key in accounts)):return None
    return True

def invitation(x,other):
    if x['team'] and all(unseen(x,p) is True for p in x['team']):return 'new'
    return 'replace' if other else 'tutor-or-defer'

def comeback(x,now,readable,location):
    orig=x['archive']
    if not readable or orig[:3]!=now[:3]:return 'unavailable'
    if orig[3:5]!=now[3:5]:return 'refresh_scope'
    return orig[5:] if location==orig[5:-1] else 'query_again'

def classroom():
    x=get(K/'transfer.json')
    team=x['team']
    prefix=handoff(x,team)
    assert prefix==[('时限','1560000'),('可动','1512000')]
    assert handoff(x,['甲'])==prefix+[('笔记','甲的个人提示')]
    y=deepcopy(x)
    y['evidence'][-1][-1]='尚未抵达'
    y['evidence'].append(['旁题','P2',1511000,1511100,'乙','另一种解释'])
    assert handoff(y,team)==prefix
    y['evidence'][2][3]+=1
    assert handoff(y,team)==prefix[:1]
    assert handoff(dict(x,seat_since_ms=1512000),team)==prefix[1:]
    assert [unseen(x,p) for p in team]==[False,True] and invitation(x,True)=='replace'
    assert not unseen(dict(x,item='reissue'),team[0])
    assert not unseen(dict(x,roots=['series-a','new-window']),team[0])
    assert unseen(dict(x,seen={}),team[0]) is None
    assert unseen(dict(x,aliases={'甲':['甲新号']}),'甲') is None
    assert unseen(dict(x,aliases={'甲':['甲旧号']}),'甲') is False
    assert invitation(dict(x,seen_closed=False),False)=='tutor-or-defer'
    fresh={k:[] for k in x['seen']}
    assert invitation(dict(x,seen=fresh),False)=='new'
    assert invitation(dict(x,seen=fresh,roots_closed=False),True)=='replace'
    assert invitation(dict(x,seen={'甲新号':[],'乙号':[]}),False)=='tutor-or-defer'
    allowed=team+[x['host']]
    edition=x['rule_edition']
    assert not class_use(x,allowed,edition)
    assert not class_use(dict(x,room='R2'),allowed,edition)
    y=deepcopy(x)
    y['assignments'][1][-2]='locked'
    assert not class_use(y,allowed,edition)
    y['room_states']['R1']='locked'
    assert class_use(y,allowed,edition) and class_use(dict(y,room='R2'),allowed,edition)
    assert not class_use(y,team,edition) and not class_use(y,['甲',x['host']],edition)
    assert not class_use(y,allowed,'G2-std/1') and not class_use(y,allowed,'G1-std/8')
    for change in ('another','dup','otheranswer','early','solo','swap','stop','note','nocertainty','missing'):
        z=deepcopy(y)
        if change=='another':z['answers'].append(['乙','c-17',1,'pb2','时限','改答',60])
        if change=='dup':z['assignments'].append(z['assignments'][0])
        if change=='otheranswer':z['assignments'][2][-1]='pa'
        if change=='early':z['room_states']['R2']='ended'
        if change=='solo':z['rooms']['solo']=['甲']
        if change=='swap':z['paper']=2
        if change=='stop':z['space_state']='closed'
        if change=='note':z['answers'][1][4]='笔记'
        if change=='nocertainty':z['answers'][1][-1]=None
        if change=='missing':z['assignments'].pop(1)
        assert not class_use(z,allowed,edition),change
    for change in (dict(activity='lesson-7'),dict(paper=True),dict(host='乙'),
                   dict(rooms={'R1':team},room_states={'R1':'locked'}),dict(cutoff_ms=1512001)):
        assert not class_use(dict(y,**change),allowed,edition)
    saved=x['archive']
    place=saved[5:-1]
    assert comeback(x,saved[:5],True,place)==place+[12]
    assert comeback(x,saved[:5],True,place[:-1])=='query_again'
    assert comeback(x,saved[:4]+[8],True,place)=='refresh_scope'
    assert comeback(x,saved[:4]+[8],False,place)=='unavailable'
    assert comeback(x,['甲校']+saved[1:5],True,place)=='unavailable'
    print('共同已知',prefix,'单人提示另取。两号一人、全根首见、两室一答、全员锁定和回位。十种锁答错误与五种登记变动均不揭晓')

def totals(x,withdrawn=()):
    claims={(key,version) for key,version,state,src in x['claims']
            if state=='approved' and src not in withdrawn}
    good={(k,v) for k,v,where in x['projections']} & claims
    current=Counter(bucket for q,bucket,needs in x['catalogue']
                    if needs and all((k,1) in good for k in needs))
    registered=Counter(bucket for q,bucket,needs in x['catalogue'])
    return len(good), {b:[current[b],n] for b,n in registered.items()}

def coverage():
    x=get(K/'transfer.json')
    base=totals(x)
    assert base==(2,{'tempo':[1,1],'cost':[0,2]})
    assert totals(dict(x,projections=x['projections']*2+[['other',1,'新目录']]))==base
    assert totals(x,['outer-source'])==(1,{'tempo':[0,1],'cost':[0,2]})
    y=deepcopy(x)
    y['claims'][0][1]+=1
    assert totals(y)==totals(x,['outer-source'])
    y['claims'][0][1]=1
    y['claims'][2][2]='approved'
    assert totals(y)==(3,{'tempo':[1,1],'cost':[1,2]})
    assert totals(y,['outer-source'])[1]['cost']==[0,2]
    assert totals(dict(x,catalogue=[]))[1]=={}
    print('获批且有匹配入口的主张、登记问题按组',base,'撤源',totals(x,['outer-source']))

if __name__=='__main__':
    changes()
    economy()
    classroom()
    coverage()
