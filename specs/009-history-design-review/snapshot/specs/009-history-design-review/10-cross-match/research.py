"""合成登记只读验算。许可与快照来自教学服务端；无网络、生产鉴权或业务写入。"""
from pathlib import Path
from fractions import Fraction
from copy import deepcopy
import runpy,json,hashlib
P=Path(__file__).resolve().parent
provider=runpy.run_path(str(P/'10A.py'))
get=provider['build']
analysis=runpy.run_path(str(P/'10D.py'))
effect=analysis['evaluate']
economy=runpy.run_path(str(P/'economics.py'))
def digest(d):
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def exact(a,b):return digest(a)==digest(b)
def pick(o,keys):
    return {k:o[k] for k in keys.split()}
def dat():
    return json.loads((P/'research.json').read_text())
def sample():
    return economy['sample']()
def require(ok,what):
    if not ok:raise ValueError(what)

def ec_input(doc,game=None):
    """检查已获准的题设与行。单局不校验后效，观察不纳入独立比较账。"""
    header=pick(doc,'origin build fact rules clock')
    require(header==dict(origin='synthetic teaching only',build='EC1',fact='EF1',
                         rules='ER1',clock='integer game ms'),'edition')
    plan=pick(doc['plan'],'decision deadline wood held price research_ms build_ms train_ms')
    fixed=dict(decision=100000,deadline=145000,price=80,research_ms=[20000,30000],
               build_ms=25000,train_ms=10000)
    require(all(exact(plan[key],x) for key,x in fixed.items()),'ER1 terms')
    valid=lambda x:type(x) is int and x>=0
    require(valid(plan['wood']) and valid(plan['held']),'inventory')
    require(type(doc['rows']) is list,'roster')
    if game is None:
        rows=doc['rows']
        require(sorted(row['game'] for row in rows)==[f'EC-0{i}' for i in range(1,7)],'roster')
    else:
        require(game in [f'EC-0{i}' for i in range(1,7)],'match')
        rows=[row for row in doc['rows'] if type(row) is dict and row.get('game')==game]
        require(len(rows)==1,'duplicate or missing')
    projected=[]
    for row in rows:
        v=pick(row,'game slots deposit_ms')
        x=v['deposit_ms']
        require(type(v['slots']) is int and v['slots'] in (1,2),'slots')
        require(x is None or valid(x),'deposit time')
        if game is None or (x is not None and x<plan['decision']):
            require(valid(doc['plan']['deposit']),'amount')
            plan['deposit']=doc['plan']['deposit']
        if game is None:
            v.update(pick(row,'order start work_closed delivered'))
            for name in ('building_done','tech_done','first_work'):
                if name in row:v[name]=row[name]
        projected.append(v)
    return dict(header,plan=plan,rows=sorted(projected,key=lambda r:r['game']))

def qualify_prefix(doc,game):
    doc=ec_input(doc,game)
    p=doc['plan']
    v,=[v for v in doc['rows'] if v['game']==game]
    x=v['deposit_ms']
    credit='pending' if x in (None,p['decision']) else 'credited' if x<p['decision'] else 'not_credited'
    visible=pick(p,'decision deadline wood held price research_ms build_ms train_ms')
    if credit=='credited':
        visible.update(credited_at=x,deposit=p['deposit'])
    return dict(match=game,actor='X',slot=1,source='e',window=1,build=doc['build'],fact=doc['fact'],rule=doc['rules'],slots=v['slots'],
                credit=credit,plan=visible,clock='game-ms',view='prefix')

def appearance(lines):
    # 名册完整并不表示每窗资格已知。先保留同局全部候选，再判断能否给出全局否定。
    games={}
    for x in lines:
        assert x.get('survey',True) is True
        games.setdefault(x['match'],[]).append(x)
    yes=no=0
    for windows in games.values():
        choices=[x['adopt'] for x in windows if x['eligible'] is True]
        if 'yes' in choices:
            yes+=1
        elif choices and all(c=='no' for c in choices) and all(x['eligible'] is not None for x in windows):
            no+=1
    return [yes,yes+no]

def check_actions(lines):
    """研究出口再次核已准交付的逐窗行。任务键和采用证据都不依赖到场。"""
    assigned=set()
    for row in lines:
        root=row['root']
        if root is not None:
            require(type(root) is str and root and root==root.strip(),'order')
            key=(row['match'],row['actor'],row['slot'],root)
            require(key not in assigned,'shared root')
            assigned.add(key)
        start=row['start_ms']
        lower=dict(a=1488,b=1499,c=1749,d=1499,e=1489,f=1508,g=1509)[row['source']]*1000
        outside=start is not None and (start<lower or row['source']=='b' and start>=1749000)
        require(row.get('start_conflict')=='OUTSIDE_TASK' if outside else 'start_conflict' not in row,'start ownership')
        if row['eligible'] is not True:
            require(row['adopt']=='na' and row['scan']=='na','ineligible')
            continue
        require(row['route'] in ('outer','short','unknown'),'route')
        timely=not outside and start is not None and row['ready_ms']<=start<=row['latest_ms']
        if timely and row['route']=='outer':use='yes'
        elif timely and row['route']=='unknown':use='unknown'
        else:use='no' if row['scan']=='full' else 'unknown'
        require(row['adopt']==use,'choice evidence')

def completion_limits(admitted):
    """独立核对已授权的七窗。按采用分组求两臂极值，无须把推测填回逐窗行。"""
    if not admitted:return None,'no_eligible_window'
    # 已处理的窗数中，采用数、采用成功下上限、其他成功下上限。
    states={(0,0,0,0,0)}
    for x in admitted:
        name=x['source']
        open_at=1000*dict(a=1488,b=1499,c=1749,d=1499,e=1489,f=1508,g=1509)[name]
        upper=1749000 if name=='b' else None
        lower=max(open_at,x['goal_ms'],x['receipt_ms'],x['free_ms'])
        start=x['start_ms']
        conflict=x.get('result_conflict')
        if conflict is None:conflict=x.get('refs',{}).get('result_conflict')
        if isinstance(conflict,dict):conflict=conflict['reason']
        if ('start_conflict' in x or conflict in ('WINDOW_UNKNOWN','START_OUTSIDE') or
                upper is not None and lower>=upper or
                start is not None and (start<lower or upper is not None and start>=upper)):
            return None,'unresolved_task_binding'
        # 每组先分配未知选择，再按实启和时限判断已隔离或缺测的终点能否达标。
        end=x['deadline_ms']
        possible=max(lower,start if start is not None else lower)
        can_meet=possible<=end and (upper is None or possible<upper)
        y=x['on_time']
        low=int(y is True)
        high=int(y is True or y is None and can_meet)
        use=x['adopt']
        take=use!='no'
        if use=='unknown':
            last=end-x['travel_ms']
            if upper is not None:last=min(last,upper-1)
            if x['arrival_ms'] is not None:last=min(last,x['arrival_ms'])
            if x['scan']=='full':
                take=start is not None and lower<=start<=last and x['route']=='unknown'
            else:
                take=lower<=last and not (start==lower==last and x['route']=='short')
        new=set()
        for n,a,b,c,d in states:
            if use!='yes':new.add((n,a,b,c+low,d+high))
            if take:new.add((n+1,a+low,b+high,c,d))
        states=new
    extrema=[]
    for n,a,b,c,d in states:
        other=len(admitted)-n
        if n and other:
            extrema.extend((Fraction(a,n)-Fraction(d,other),Fraction(b,n)-Fraction(c,other)))
    if not extrema:return None,'no_defined_completion'
    return [[v.numerator,v.denominator] for v in (min(extrema),max(extrema))],None

def audit(lines,score):
    require(len({(x['match'],x['actor'],x['slot'],x['source'],x['window']) for x in lines})==len(lines),'duplicate')
    require(all((x['eligible'] is None or type(x['eligible']) is bool) and
                (x['on_time'] is None or type(x['on_time']) is bool) and
                x.get('survey',True) is True for x in lines),'window state')
    def rate(lst):return [lst.count(True),lst.count(True)+lst.count(False)]
    admitted=[x for x in lines if x['eligible'] is True]
    require(all((x['adopt'] in ['yes','no','unknown'] if x['eligible'] is True else x['adopt']=='na') for x in lines),'adoption state')
    def outcomes(arm):return rate([x['on_time'] for x in admitted if x['adopt']==arm])
    uses=[x['adopt'] for x in admitted]
    # 仅支持本次发布的单席、窗口名册已列全案例，不把动作缺轨当作全局未采用。
    must=dict(adoption=[uses.count('yes'),len(uses)-uses.count('unknown')],
              appearance=appearance(lines),
              arrival=rate([x['on_time'] for x in admitted]),use_arrival=outcomes('yes'),other_arrival=outcomes('no'))
    for k,v in must.items():
        # 10D 原生空比例为空，EC 计数对保留零分母；二者都没有数值比例。
        require(exact(score[k],None if v[1]==0 and 'delta' in score else v),k)
    if 'delta' in score:
        x,y=outcomes('yes'),outcomes('no')
        diff=Fraction(*x)-Fraction(*y) if x[1] and y[1] else None
        require(exact(score['delta'],None if diff is None else [diff.numerator,diff.denominator]),'delta')
        limits,reason=completion_limits(admitted)
        require('bounds' in score and exact(score['bounds'],limits),'bounds')
        return reason

def verified_economy(doc):
    # 对同一份完整观察，首次计算与提交前校验执行同一组规则。
    # 先按列投影，再核原局轨道与跨局分母，所有验证通过才取得合法修订。
    inputs=ec_input(doc)
    cohort=economy['cohort'](inputs)
    audit(cohort['rows'],cohort['score'])
    return cohort,digest(inputs)

def observations(study,case,*,source=None):
    if study=='R-EC':
        require(case=='base','scenario')
        ec,revision=verified_economy(sample())
        gaps=[kind for kind in ('start_gap','delivery_gap') if any(kind in row['reasons'] for row in ec['rows'])]
        x=dict(n20='Econ-1',method='ec-compare/1',rule=ec['rule'],branch='observed',
               rows=ec['rows'],score=ec['score'],limits=['teaching','descriptive',*gaps,'no_spend_receipt'])
    else:
        require(study=='R-FERRY' and case in ['base','late','gap','omit5','withdraw','recover'],'scenario')
        # 登记约定决定“按时”及机会含义，不能用本批算出的结果证实约定。
        require(provider['protocol_ok'](),'protocol_conflict')
        a=get(case)
        analysis['require_protocol'](a,provider)
        b=effect(a,issuer=provider)
        revision=a['observed_digest']
        if source is not None:source['bundle']=a
        lines=[]
        for row in a['rows']:
            require(row['survey'] is True,'coverage')
            item=pick(row,'match actor slot source window build fact eligible reason on_time goal_ms receipt_ms free_ms ready_ms deadline_ms travel_ms latest_ms slack_ms route root start_ms arrival_ms scan')
            item['adopt']='na' if row['eligible'] is not True else {True:'yes',False:'no',None:'unknown'}[row['adopt']]
            if 'start_conflict' in row:item['start_conflict']=row['start_conflict']
            # 输出定位，不下发服务端许可、身份票、整条扫描或对手视角。
            paths=pick(row['refs'],'item prefix action result goal')
            if row['source']=='a' and case=='late':
                paths['prefix']=[z for z in paths['prefix'] if z!='E06.c']+['10A-data.json#variants.late.a']
            if row['source']=='a' and item['eligible'] is True:
                paths['scan']='C5@'+a['snapshot']
            if row['source']!='a':paths['scan']='signals.csv/'+row['source']+'/order_covered'
            if 'result_conflict' in row['refs']:
                conflict=row['refs']['result_conflict']
                require(row['on_time'] is row['arrival_ms'] is None and
                        conflict['reason'] in ('WINDOW_UNKNOWN','BEFORE_WINDOW','AFTER_WINDOW',
                                               'START_OUTSIDE','BEFORE_START'),'result conflict')
                item['result_conflict']=conflict['reason']
            item['refs']=paths
            lines.append(item)
        check_actions(lines)
        gaps=['selection_or_outcome_missing'] if any(row['eligible'] is True and
              (row['adopt']=='unknown' or row['on_time'] is None) for row in lines) else []
        if any('start_conflict' in row for row in lines):gaps.append('start_outside_task')
        if any(row['adopt']=='yes' and row['scan'] in ('gap','unscanned') for row in lines):
            gaps.append('positive_without_full_scan')
        if b['unknown']['execution']:gaps.append('execution_unconfirmed')
        x=dict(n20=a['snapshot'],method=b['method'],branch=a['branch'],rows=lines,
               score=pick(b,'adoption appearance arrival use_arrival other_arrival delta bounds'),
               limits=['teaching','descriptive',*gaps,'no_causal_claim'])
        missing={k:b['unavailable'][k] for k,v in x['score'].items() if v is None}
        if missing:x['unavailable']=missing
    reason=audit(x['rows'],x['score'])
    if study=='R-FERRY':
        require(x.get('unavailable',{}).get('bounds')==reason,'bound status')
        analysis['require_protocol'](a,provider)
    if source is not None:source['revision']=revision
    return x

def permitted(access):
    # 有权服务提供登记域内每局复核后的读白名单。无条件拒绝空名单和错误形态。
    rows=access.get('matches')
    if type(rows) is not list or not all(type(x) is str and x for x in rows) or len(set(rows))!=len(rows):return set()
    return set(rows)

def approved(q,access,view,body):
    # 教学签发目录由独立的登记给定。不能依据应用传来的版本号或当前快照猜历史成员。
    key=(q['study'],q['snapshot'])
    registered={('R-EC','Econ-1'):'base',('R-FERRY','Ferry-1'):'base'}
    registered.update({('R-FERRY','Ferry-1-'+c):c for c in ['late','gap','omit5','withdraw','recover']})
    target=registered.get(key)
    active=(q['study'],access.get('active'))
    if type(active[1]) is not str or not target or active not in registered or registered[active]!=access.get('case'):return None
    label='FG' if q['study']=='R-FERRY' else 'EC'
    members={f'{label}-0{i}' for i in range(1,7) if not(target=='omit5' and i==5)}
    if view=='prefix':
        match=body.get('match')
        if q['study']!='R-EC' or type(match) is not str or match not in members:return None
        members={match}
    retired=access.get('retired',[])
    if type(retired) is not list or any(type(s) is not str or not s for s in retired):return None
    if len(set(retired))!=len(retired) or active[1] in retired or any((key[0],s) not in registered for s in retired):return None
    if not members.issubset(permitted(access)):return None
    # 当前权利须另含目标快照的定位资格。未知目标和无权读取的旧目标行为相同。
    if key!=active and q['snapshot'] not in retired:return None
    return members

EC_ID=dict(issuer='EC-provider',tenant='demo',subject='research-service',use='study',
           study='R-EC',rev='V1',snapshot='Econ-1',build='EC1',fact='EF1',rule='ER1',epoch=1)
EC_FIELDS=('prefix','action','result','lookup','summary')
EC_GAMES=tuple(f'EC-0{i}' for i in range(1,7))
ec_grant=dict(EC_ID,rows={key:dict.fromkeys(EC_FIELDS,True) for key in EC_GAMES})

def ec_allowed(selection):
    """资料方按登记原局和列组核权。只审本次所需项目，单独撤权不污染其它读域。"""
    if type(ec_grant) is not dict or not selection:return False
    if any(type(ec_grant.get(k)) is not type(v) or ec_grant[k]!=v for k,v in EC_ID.items()):
        return False
    rows=ec_grant.get('rows')
    if type(rows) is not dict:return False
    for game,fields in selection:
        auth=rows.get(game)
        if type(auth) is not dict or not all(auth.get(key) is True for key in fields):return False
    return True

def source_allowed(access,selection=None,*,witness=None):
    if access.get('study')=='R-EC':
        if not ec_allowed(selection):return False
        # 同步演练用原供应者重新取可读句柄。拒绝、失联和缺凭据一律不发。
        # 这里不按未申请列求值或计摘要。生产签发服务用同域复核回执。
        try:
            doc=sample()
            if doc is None:return False
        except (OSError,ValueError,TypeError,KeyError):
            return False
        if not ec_allowed(selection):return False
        if witness is not None:witness.append(doc)
        return True
    if access.get('study')!='R-FERRY':return False
    case=access.get('case')
    return (case in ('base','late','gap','withdraw','omit5','recover')
            and analysis['upstream'](provider,case))

def same_grant(issued,current):
    try:return exact(issued,current)
    except (TypeError,ValueError,OverflowError):return False

def ec_revision(doc,selection):
    # 仅比较实际请求的原件。与读取路径共用列投影，不将后效引入前缀。
    if len(selection)==1 and selection[0][1]==('prefix',):
        return digest(qualify_prefix(doc,selection[0][0]))
    require(sorted(k for k,_ in selection)==list(EC_GAMES)
            and all(set(fields)==set(EC_FIELDS) for _,fields in selection),'incomplete request')
    return verified_economy(doc)[1]

def confirm_ec(doc,selection,revision):
    try:seen=ec_revision(doc,selection)
    except OSError:return 403
    except (KeyError,ValueError,IndexError,TypeError,OverflowError):return 409
    return 200 if seen==revision else 410

def same_ferry_protocol(bundle,issuer,calculator):
    """同一份已授权、未退役研究在资格、效果、交接都须按同一登记解释。"""
    try:
        calculator['require_protocol'](bundle,issuer)
        return True
    except (ValueError,TypeError,KeyError,OverflowError):
        return False

def confirm_ferry(bundle,issuer,calculator):
    """仅已授权的完整观察。再看当前修订，变动时复取以区分换版与矛盾。"""
    try:
        if not same_ferry_protocol(bundle,issuer,calculator):return 409
        if issuer['revisions_equal'](bundle) is not True:
            calculator['same_packet'](bundle,issuer['build'](bundle['scenario']))
            return 409
    except OSError:return 403
    except (KeyError,ValueError,IndexError,TypeError,OverflowError) as err:
        return {'DENIED':403,'source_replaced':410}.get(str(err),409)
    return 200 if same_ferry_protocol(bundle,issuer,calculator) else 409

def read(q,access,*,source=None):
    """已完成身份核验的独立请求。登记和重放由共用约定约束，脚本只比较单次读结果。"""
    if type(q) is not dict:q={}
    key=q.get('key')
    def err(code):
        return dict(wire='study/1',key=key if type(key) is str and key.strip() else None,
                    status=dict(DENIED=403,RETIRED=410,CONFLICT=409,INVALID=422)[code],code=code,snapshot=None,data=None)
    # 身份、用途和范围只由受理时留存的副本决定。可撤原登记仅用来复核。
    grant=deepcopy(access)
    if type(grant) is not dict or grant.get('target') not in ('editor','pupil') or grant.get('tenant')!='demo':
        return err('DENIED')
    if type(grant.get('epoch')) is not int or grant['epoch']<1 or grant.get('use')!={'editor':'authoring','pupil':'lesson'}[grant['target']]:
        return err('DENIED')
    body=q.get('body')
    if not grant.get('rights') or q.get('study')!=grant.get('study'):return err('DENIED')
    selection=None
    def current(witness=None):
        # 当期受托服务的来源读权，不能由接收者的凭证代替。
        return same_grant(grant,access) and source_allowed(grant,selection,witness=witness) and same_grant(grant,access)
    if q.get('study')=='R-FERRY' and not current():return err('DENIED')
    if type(body) is not dict or set(q)!=set('wire key op study rev snapshot body'.split()) or any(type(x) is not str or not x.strip() for k,x in q.items() if k!='body'):
        return err('INVALID')
    view=body.get('view')
    if view not in ('observations','prefix') or q['op']!='research_view' or q['wire']!='study/1':return err('INVALID')
    if set(body)!=({'view'} if view=='observations' else {'view','match'}):return err('INVALID')
    required={'prefix','action','result','lookup','summary'} if view=='observations' else {'prefix'}
    rights=grant['rights']
    if type(rights) is not list or not all(type(t) is str for t in rights) or not required.issubset(rights):return err('DENIED')
    if len(rights)!=len(set(rights)) or set(rights)-{'prefix','action','result','lookup','summary'}:return err('DENIED')
    members=approved(q,grant,view,body)
    if not members:return err('DENIED')
    if q['study']=='R-EC':
        selection=tuple((k,tuple(sorted(required))) for k in sorted(members))
        if not current():return err('DENIED')
        if source is not None:source.setdefault('selections',[]).append(selection)
    if q['snapshot'] in grant.get('retired',[]):return err('RETIRED')
    if q['rev']!='V1' or q['snapshot']!=grant['active']:return err('CONFLICT')
    bound=source if source is not None else {}
    try:
        if view=='prefix':
            data=qualify_prefix(sample(),body['match'])
            bound['revision']=digest(data)
            partial=data['credit']=='pending'
        else:
            data=observations(q['study'],grant['case'],source=bound)
            require({x['match'] for x in data['rows']}==members,'membership')
            require(data['n20']==q['snapshot'],'catalog mismatch')
            partial=any('result_conflict' in x or x['eligible'] is None or
                        q['study']=='R-FERRY' and any(x[t] is None for t in ('receipt_ms','free_ms','travel_ms','deadline_ms')) or
                        x['eligible'] is True and
                        (x['adopt']=='unknown' or x['on_time'] is None) for x in data['rows'])
            if q['study']=='R-FERRY':
                partial=partial or any(flag in data['limits'] for flag in
                          ('start_outside_task','positive_without_full_scan','execution_unconfirmed'))
            else:
                # 可独立判明能否负担，仍然没有交存先后证据。
                partial=partial or any('deposit_unordered' in x['reasons'] for x in data['rows'])
    except (KeyError,TypeError,ValueError,IndexError,OSError) as issue:
        # 即使前置校验已通过，逐段请求仍可能被资料方拒绝。
        if isinstance(issue,OSError) or issue.args==('DENIED',) or not current():
            return err('DENIED')
        return err('RETIRED' if str(issue)=='source_replaced' else 'CONFLICT')
    data.update(study=q['study'],rev=q['rev'],snapshot=q['snapshot'],**pick(grant,'target epoch use tenant'))
    data['content']=digest(data)
    witness=[]
    if not current(witness):return err('DENIED')
    if selection:
        check=confirm_ec(witness[0],selection,bound['revision'])
        if not same_grant(grant,access) or not ec_allowed(selection) or check==403:return err('DENIED')
        if check!=200:return err('CONFLICT' if check==409 else 'RETIRED')
    else:
        check=confirm_ferry(bound['bundle'],provider,analysis)
        if check==403 or not current():return err('DENIED')
        if not same_ferry_protocol(bound['bundle'],provider,analysis):return err('CONFLICT')
        if check!=200:return err('CONFLICT' if check==409 else 'RETIRED')
    return dict(wire=q['wire'],key=key,status=200,code='PARTIAL' if partial else 'OK',snapshot=q['snapshot'],data=data)

def results(d):
    return {name:read(c['request'],d['grants'][c['given']]) for name,c in d['cases'].items()}
def limits_test(d):
    # 分别填齐行动、结果，再撤回其中一项。只在内存改题，不改签发历史。
    def trial(name,complete):
        c=d['cases'][name]
        result=read(c['request'],d['grants'][c['given']])
        assert result['status']==200 and result['code']==('OK' if complete else 'PARTIAL'),result['code']
        return result['data']
    env=read.__globals__
    original=env['sample']
    try:
        for start in [None,102000]:
            for arrival in [None,143000]:
                doc=original()
                doc['rows'][3].update(deposit_ms=100001,work_closed=True)
                doc['rows'][4].update(start=start,work_closed=start is not None,delivered=arrival)
                env['sample']=lambda:doc
                result=trial('expansion',bool(start and arrival))
                gaps=[k for k,v in [('start_gap',start),('delivery_gap',arrival)] if v is None]
                assert result['rows'][4]['reasons']==gaps
                assert result['limits']==['teaching','descriptive',*gaps,'no_spend_receipt']
    finally:env['sample']=original
    import csv
    reader=csv.DictReader
    edit={}
    class Edit(reader):
        def __next__(self):
            row=super().__next__()
            if row.get('source')=='e' and 'arrival' in row:row['arrival']=arrival
            if row.get('source')=='g' and 'order_covered' in row:row['order_covered']=coverage
            if row.get('source')=='d' and 'orders' in row:row.update(edit)
            return row
    try:
        csv.DictReader=Edit
        for coverage in ['gap','full']:
            for arrival in ['','1559']:
                complete=bool(coverage=='full' and arrival)
                result=trial('baseline',complete)
                assert ('selection_or_outcome_missing' in result['limits']) is (not complete)
                assert all(not any('revision' in k for k in row['refs']) for row in result['rows'])
        for edit,flags,adopt in [
            ({'order_covered':'gap'},['positive_without_full_scan'],'yes'),
            ({'order_covered':'unscanned'},['positive_without_full_scan'],'yes'),
            ({'start':''},['execution_unconfirmed'],'no'),
            ({'start':'1'},['start_outside_task','execution_unconfirmed'],'no'),
            ({},[],'yes')]:
            result=trial('baseline',not flags)
            x,=[row for row in result['rows'] if row['source']=='d']
            assert x['adopt']==adopt and all(f in result['limits'] for f in flags)
            if not flags:assert result['limits']==['teaching','descriptive','no_causal_claim']
    finally:csv.DictReader=reader
    print('8 withdrawal and recovery cases, 5 independent action conditions, prompts follow actual unknowns')
def main():
    d=dat()
    limits_test(d)
    answers=results(d)
    for k,a in answers.items():require(exact(a,d['cases'][k]['response']),k)
    assert all(a['data'] is None and a['snapshot'] is None for a in answers.values() if a['status']!=200)
    def pick_data(tag):return answers[tag]['data']
    assert pick_data('baseline')['score']['delta']==[1,6]
    assert pick_data('gap')['score']['arrival']==[3,6]
    assert pick_data('late')['score']['arrival']==[3,5]
    assert pick_data('omit5')['score']['arrival']==[2,5]
    assert not any(x['match']=='FG-05' for x in pick_data('omit5')['rows'])
    assert 'E06.d' not in str(pick_data('withdraw'))
    assert pick_data('baseline')['score']==pick_data('regrant')['score']
    assert pick_data('baseline')['content']!=pick_data('regrant')['content']
    assert pick_data('expansion')['score']['arrival']==[2,3]
    assert 'deposit' not in pick_data('pay_late')['plan']
    assert pick_data('pay_tie')['credit']=='pending'
    for k in ['pay_early','pay_late','pay_tie']:
        assert all(t not in json.dumps(pick_data(k)) for t in ['delivered','start_ms','on_time','arrival','net_delta','100001'])
    for k in ('baseline','late','withdraw','gap','regrant','omit5'):
        require(not any(t in json.dumps(pick_data(k)) for t in ['E09.breach','E08.journey','seen_ms','research-service','garrison']),'excess')
    for x in ('denied','partial_rights','paid_outside','spoof','stale','old','wrong_view'):
        assert answers[x]['status']==dict(spoof=422,old=410,stale=409).get(x,403)
    for name in ['one_only','wrong_rev_narrow','absent_narrow','retired_narrow','absent_omit','lost_replay']:
        assert answers[name]['status']==403
    g=d['grants']['withdraw']
    orphan=dict(g,active='missing')
    del orphan['case']
    for malformed in [orphan,dict(g,retired=g['retired']+[g['active']]),dict(g,retired=g['retired']+['absent']),
                      dict(g,retired=g['retired']*2),dict(g,rights=g['rights']*2),dict(g,rights=g['rights']+['extra'])]:
        for name in ['old','withdraw']:
            res=read(d['cases'][name]['request'],malformed)
            assert res['status']==403 and res['data'] is res['snapshot'] is None
    assert answers['one_only']['status']==403 and pick_data('late')['branch']=='test'
    for k in ('baseline','expansion','withdraw','gap','regrant','omit5'):
        q=d['cases'][k]['request']
        g=d['grants'][d['cases'][k]['given']]
        for field in ['rights','matches']:
            for missing in g[field]:
                diminished=dict(g,**{field:[v for v in g[field] if v!=missing]})
                for snapshot in [q['snapshot'],'missing','Ferry-1','Econ-2']:
                    for rev in ('V1','V2'):
                        denied=read(dict(q,snapshot=snapshot,rev=rev),diminished)
                        assert denied['status']==403 and denied['snapshot'] is denied['data'] is None
    original=d['cases']['baseline']['request']
    for key,bad in [('wire','bad'),('op',None),('body',{'view':'observations','epoch':0}),('key',True)]:
        assert read(dict(original,**{key:bad}),d['grants']['research'])['status']==422
    print('handoff',len(answers),'requests. Scores rebuilt; recipient, epoch, snapshot, support, omission and refusal checked.')
if __name__=='__main__':main()
