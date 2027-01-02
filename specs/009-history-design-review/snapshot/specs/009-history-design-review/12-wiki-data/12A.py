"""009 T039。有限教学演算，不查真实授权、运行库或原试点程序。"""
import csv
import hashlib
import json
import re
import unicodedata
from collections import defaultdict
from copy import deepcopy
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W = ROOT / 'outputs/design-pilot/kpx-01/12/0002/out'
ENT = ROOT / 'docs/architecture/entities'
KINDS = dict(zip('N03 08 N04 10 N05 11 12 09 N06 N07'.split(),
                 'GameBuild Ruleset GameRule Civilization Technology UnitType BuildingType Map ResourceType TerrainType'.split()))
UNIT = "illustrative_distance"


def require(test, issue):
    if not test:
        raise ValueError(issue)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), 'duplicate key')
    return d


def read(path):
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def origin():
    return read(HERE / '12A-origin.json')


def canon(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False,
                      separators=(',', ':'), sort_keys=True).encode('utf-8')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def ref(k, i, v=1):
    return dict(kind=k, id=i, revision=v)


def valid(r, kind):
    return (type(r) is dict and set(r) == {'kind','id','revision'} and
            r['kind'] == kind and type(r['id']) is str and bool(r['id'].strip())
            and type(r['revision']) is int and r['revision'] > 0)


def norm(term):
    require(type(term) is str and term.strip(), 'term')
    return unicodedata.normalize("NFC", term.strip())


NAME_CASES={'name_'+case for case in (
    'left right repeat disagree title title_right stat stat_right mixed no_stat no_name '
    'missing restored unscoped mapping_denied continued homonym word index alias').split()}


def name_fixture(given=''):
    """变更原始证据，不改判据。未设名称变体时只读原件。"""
    require(type(given) is str and (not given.startswith('name_') or given in NAME_CASES),'unknown name case')
    raw=deepcopy(origin())
    x=raw['units']
    if given not in NAME_CASES or given=='name_restored':
        return raw
    if given in ('name_left','name_mixed','name_right','name_repeat','name_disagree',
                 'name_unscoped','name_continued','name_homonym'):
        rows=x.get('titleProof')
        if type(rows) is not list or not rows or type(rows[0]) is not list or len(rows[0])!=4:
            return raw
        p=rows[0]
    if given in ('name_left','name_mixed'):
        p[2]='旧卫'
        if given=='name_mixed':
            x['edges']=[]
            x.get('stats',{}).get('u2',{}).pop('hp',None)
    elif given=='name_right':
        p[3]='新卫'
    elif given in ('name_repeat','name_disagree'):
        x['titleProof'].append(p.copy())
        if given=='name_disagree':
            x['titleProof'][1][3]='新卫'
    elif given=='name_missing':
        x['titleProof']=[]
    elif given in ('name_title','name_title_right','name_stat','name_stat_right'):
        i,name=('u2','新卫') if given.endswith('_right') else ('u1','旧卫')
        if given.startswith('name_title'):
            x['titles'][i]=name
        else:
            x['stats'][i]['name']=name
    elif given=='name_mapping_denied':
        for k in ('titleProof','edges'):
            x.pop(k,None)
        x['_mappingDenied']=True
    elif given=='name_unscoped':
        p[0]=None
    elif given=='name_no_stat':
        x.get('stats',{}).pop('u2',None)
    elif given=='name_no_name':
        x.get('stats',{}).get('u2',{}).pop('name',None)
    elif given in ('name_continued','name_homonym','name_word','name_index'):
        selected=[w for w in raw['words']['G2'] if word_key(w,'G2','UnitType','u2','standard')]
        terms=[v for v in raw['vocabulary'] if type(v) is list and len(v)==6
               and v[:3]==['G2','UnitType','u2']]
        if len(selected)!=1 or len(terms)!=1:
            return raw
        word,term=selected[0],terms[0]
        if given=='name_index':
            term[5]='异名'
        elif given=='name_word':
            word['name']='异名'
        else:
            p[3]=x['titles']['u2']=x['stats']['u2']['name']=word['name']=term[5]='斥候'
            raw['aliases']=[row for row in raw['aliases'] if row[:2]!=['u1','u2']]
            word['aliases']=[]
            if given=='name_homonym':
                x['edges']=[]
                x['titleProof'].clear()
    elif given=='name_alias':
        raw['aliases'][0][3]='异名'
    return raw


class NameTrace:
    """在实际查证处取原行。申请不改变裁决，内部证据不进入公开消息。"""
    def __init__(self,scan,op,**selector):
        self.reads={}
        self.skipped={}
        self.event=dict(op=op,selector=deepcopy(selector),reads=self.reads,skipped=self.skipped)
        if scan is not None:
            scan.setdefault('events',[]).append(self.event)

    def take(self,source,key,root='/units',fields=None):
        path=root+'/'+str(key)
        present=type(source) is dict and key in source
        value=source[key] if present else None
        if fields is not None and type(value) is dict:
            value={k:value[k] for k in fields if k in value}
        item=dict(file='12A-origin.json',locator=path,present=present,value=deepcopy(value))
        if fields is not None:
            item['fields']=list(fields)
        self.reads[path]=item
        return value

    def end(self,status,data,**decision):
        self.event.update(status=status,decision=deepcopy(decision))
        return status,data


def same_profile(i,s):
    # 独立登记的 G1、G2 标准早期未升级行。换展示方向不换原件归属。
    return (type(s) is dict and (i,s.get('build')) in (('u1','G1'),('u2','G2'))
            and type(s.get('revision',1)) is int and s.get('revision',1)==1
            and s.get('mode')=='standard' and s.get('age')=='early' and s.get('upgrade') is False)


def rename_status(facts,left,right,a,b,*,authorized=True,scan=None):
    """确认实际两端，不能用左端到另一同名成员的关系代替。"""
    if authorized is not True:
        return 'unavailable'
    states=[]
    for side,i in enumerate((left,right)):
        focus=dict(side=side,member=ref('UnitType',i))
        states.append(diff(facts,focus,scan=scan))
    if any(s=='unavailable' for s,_ in states):
        return 'unavailable'
    if any(s=='conflict' for s,_ in states):
        return 'conflict'
    if any(s!='ok' for s,_ in states):
        return 'unverified'
    row=states[0][1]['facts']['changes'][0]
    titles=facts.get('titles') or {}
    if (row['change'] not in ('renamed','continued')
        or row['right']!=[ref('UnitType',right)] or titles.get(left)!=a or titles.get(right)!=b):
        return 'unverified'
    return 'ok'


def verified_rename(facts,left,right,a,b,*,authorized=True,scan=None):
    return a!=b and rename_status(facts,left,right,a,b,authorized=authorized,scan=scan)=='ok'


def modes_ok(modes):
    return (type(modes) is list and bool(modes)
            and all(m in ('standard','custom') for m in modes)
            and len(set(modes))==len(modes))


def word_key(row,build,kind,member,mode):
    """按登记身份归组。严格首版，不把布尔真或浮点 1 当修订号。"""
    return (type(row) is dict and row.get('kind')==kind and row.get('id')==member
            and row.get('build',build)==build and type(row.get('revision')) is int
            and row['revision']==1 and modes_ok(row.get('modes')) and mode in row['modes'])


def select_words(build,term,kind,*,language,historical,revoked,mode,raw,scan):
    """每项同时携带 Ref、实际定位和已读行。点读只投影这次检索的结果。"""
    require(build in ('G1','G2') and type(historical) is bool,'scope')
    require(kind is None or kind in KINDS.values() or kind in registry().values(),'kind')
    require(endpoint(language),'language')
    require(mode in ('standard','custom'),'mode')
    token=norm(term) if term is not None else None
    tr=NameTrace(scan,'search',build=build,term=term,kind=kind,language=language,
                 historical=historical,mode=mode)
    denied=set(revoked)
    hits,tests={},[]

    def rows(path,seq,accept):
        selected=[]
        for pos,row in enumerate(seq if type(seq) is list else []):
            if accept(row):
                ptr=path+'/'+str(pos)
                value=deepcopy(row)
                tr.reads[ptr]=dict(file='12A-origin.json',locator=ptr,present=True,value=value)
                selected.append((ptr,value))
        if not selected and not any(p.startswith(path+'/') for p in tr.reads):
            tr.skipped[path]='no_permitted_match'
        elif selected:
            tr.skipped.pop(path,None)
        return selected

    def catalogue(g,k,i=None):
        return rows('/vocabulary',raw.get('vocabulary'),
                    lambda v:type(v) is list and len(v)>=3 and v[0]==g
                    and endpoint(v[1]) and v[1] in KINDS.values() and endpoint(v[2])
                    and (k is None or v[1]==k) and (i is None or v[2]==i)
                    and (v[1],v[2],1) not in denied)

    def unique_word(candidates,v):
        g,k,i=v[:3]
        if sum(x[:3]==v[:3] for _,x in candidates)!=1:
            return None
        if len(v)!=6 or v[4]!='zh-CN' or not endpoint(v[3]) or not endpoint(v[5]):
            return None
        directory=raw.get('words')
        entries=rows('/words/'+g,directory.get(g) if type(directory) is dict else None,
                     lambda w:word_key(w,g,k,i,mode))
        if len(entries)!=1:
            return None
        ptr,w=entries[0]
        if (w.get('name')!=v[5] or w.get('code')!=v[3] or not endpoint(w.get('meaning'))
                or w.get('language',v[4])!=v[4]):
            return None
        return ptr,w

    def pointers(word):
        links=word.get('aliases')
        return links if (type(links) is list and all(endpoint(p) for p in links)
                         and len(set(links))==len(links)) else []

    def common(k,i,word):
        entries=rows('/commonAliases',raw.get('commonAliases'),
                     lambda v:type(v) is list and len(v)==5 and v[:3]==[k,i,language]
                     and endpoint(v[3]) and endpoint(v[4]) and ('Relation',v[4],1) not in denied)
        matched=[p for p,v in entries if norm(v[3])==token]
        return len(matched)==1 and matched[0] in pointers(word)

    def alias_allowed(i,word,name):
        units=raw.get('units') or {}
        if not historical or ('Relation','rename',1) in denied or units.get('_mappingDenied'):
            tr.skipped['/units/titleProof']='disabled' if not historical else 'not_authorized'
            return False
        aliases=rows('/aliases',raw.get('aliases'),
                     lambda v:type(v) is list and len(v)==5 and v[1]==i and v[2]==language
                     and v[4]=='rename' and endpoint(v[0]) and ('UnitType',v[0],1) not in denied)
        if len(aliases)!=1:
            tr.skipped['/units/titleProof']='alias_not_unique_or_missing'
            return False
        ptr,(old,new,_,alias,_)=aliases[0]
        if ptr not in pointers(word) or not endpoint(alias) or alias==name or norm(alias)!=token:
            tr.skipped['/units/titleProof']='alias_not_matched'
            return False
        oldrows=catalogue('G1','UnitType',old)
        prior=unique_word(oldrows,oldrows[0][1]) if len(oldrows)==1 else None
        if not prior or prior[1]['name']!=alias:
            tr.skipped['/units/titleProof']='source_word_inconsistent'
            return False
        if not verified_rename(units,old,new,alias,name,scan=scan):
            return False
        # 登记的旧称指向实际移交行。行序更动须带同版指针。
        links=pointers(word)
        return ('/units/domains' in links and all(
            any(type(row) is list and row[:2]==[old,new] and '/units/'+key+'/'+str(n) in links
                for n,row in enumerate(units[key])) for key in ('titleProof','edges')))

    candidates=catalogue(build,kind)
    for vp,v in candidates:
        k,i=v[1:3]
        selection=unique_word(candidates,v)
        if not selection:
            tests.append([i,'word_not_unique_or_incomplete_or_outside_mode'])
            continue
        ptr,word=selection
        code,lang,name=v[3:]
        if term is None:
            rank=3
        elif term==code:
            rank=0
        elif language!=lang:
            tests.append([i,'language'])
            continue
        elif token==norm(name):
            rank=1
        elif common(k,i,word) or (build=='G2' and k=='UnitType' and alias_allowed(i,word,name)):
            rank=2
        else:
            tests.append([i,'not_matched'])
            continue
        match=('code','current','alias','registration')[rank]
        item=dict(ref=ref(k,i),word=ptr,vocabulary=vp,match=match)
        hits[(rank,code,k,i)]=(item,word)
        tests.append([i,match])
    result=[hits[key] for key in sorted(hits)]
    tr.end('ok',None,tests=tests,hits=len(result),selected=[item for item,_ in result])
    return result


def search(build, term, kind=None, *, language='zh-CN', historical=True, revoked=(),
           mode='standard', raw=None, scan=None):
    require(term is not None,'term')
    rows=select_words(build,term,kind,language=language,historical=historical,revoked=revoked,
                      mode=mode,raw=origin() if raw is None else raw,scan=scan)
    return [item['ref'] for item,_ in rows]


def selected_word(tr,build,term,member,*,language,revoked,mode,raw,scan):
    rows=select_words(build,term,member['kind'],language=language,historical=True,revoked=revoked,
                      mode=mode,raw=raw,scan=scan)
    matches=[pair for pair in rows if pair[0]['ref']==member]
    if len(matches)!=1:
        return None
    item,word=matches[0]
    ptr=item['word']
    tr.reads[ptr]=dict(file='12A-origin.json',locator=ptr,present=True,value=word)
    return item,word


def definition(build,term,member,*,language='zh-CN',revoked=(),mode='standard',raw=None,scan=None):
    tr=NameTrace(scan,'definition',build=build,term=term,member=member,language=language,mode=mode)
    if type(member) is not dict or not valid(member,member.get('kind')) or member['kind'] not in registry().values():
        return tr.end('invalid_request',None,reason='member')
    require(term is not None,'term')
    choice=selected_word(tr,build,term,member,language=language,revoked=revoked,mode=mode,
                         raw=origin() if raw is None else raw,scan=scan)
    if not choice:
        return tr.end('unavailable',None,reason='not_selected')
    item,word=choice
    if language!='zh-CN':
        facts={key:word[key] for key in ('code','modes')}
        return tr.end('unverified',{'facts':deepcopy(facts),'gap':'language'},reason='language',**item)
    facts={key:word[key] for key in ('code','name','modes','meaning')}
    return tr.end('ok',{'facts':deepcopy(facts)},**item)


def map_setting(setting):
    return (type(setting) is dict and set(setting)=={'mode','players','option'}
            and setting['mode'] in ('standard','custom')
            and type(setting['players']) is int and setting['players']>0
            and (setting['option'] is None or type(setting['option']) is str
                 and setting['option'].strip()==setting['option']!=''))


def map_query(member,setting,*,given='base',raw=None,scan=None,revoked=()):
    if not map_setting(setting) or not valid(member,'Map'):
        return 'invalid_request',None
    if given not in ('base','map_food_missing','authorized_same_proof_restored',
                     'new_authorized_session_same_valid_snapshot'):
        return 'unavailable',None
    raw=origin() if raw is None else raw
    tr=NameTrace(scan,'map_query',member=member,setting=setting)
    choice=selected_word(tr,'G1',None,member,language='zh-CN',revoked=revoked,
                         mode=setting['mode'],raw=raw,scan=scan)
    if not choice:
        return tr.end('unavailable',None,reason='not_selected')
    item,_=choice
    code=member['id']
    record=tr.take(raw.get('maps'),code,'/maps')
    pack=tr.take(raw.get('packs'),code,'/packs')
    if (type(record) is not dict or record.get('build')!='G1' or not endpoint(pack)
            or record.get('pack')!=pack):
        return tr.end('unavailable',None,reason='pack',**item)
    matches=[]
    status,data=map_options(record,setting,given,matches)
    return tr.end(status,data,profiles=['/maps/'+code+'/profiles/'+str(n) for n in matches],
                  simulated=given=='map_food_missing',**item)


def map_options(record,setting,given,matches):
    known=record.get('catalog')
    rows=record.get('profiles',[])
    if (type(known) is not list or type(rows) is not list or
        not all(type(r) is list and len(r)==7 and endpoint(r[0]) for r in rows)
        or not all(endpoint(k) for k in known)):
        return 'unverified',{'gap':'map_catalog'}
    keys=[r[0] for r in rows]
    if len(set(keys))!=len(rows) or len(set(known))!=len(known) or set(keys)-set(known):
        return 'conflict',{'gap':'map_profile'}
    if sorted(keys)!=sorted(known):
        return 'unverified',{'gap':'map_catalog'}
    result=[]
    for n,(key,mode,low,high,option,w,h) in enumerate(rows):
        if mode in ('standard','custom') and mode!=setting['mode']:
            continue
        if endpoint(option) and setting['option'] not in (None,option):
            continue
        if not all(type(i) is int and i>0 for i in [low,high]) or low>high:
            return 'conflict',{'gap':'map_profile'}
        if not low<=setting['players']<=high:
            continue
        if mode!=setting['mode'] or not endpoint(option):
            return 'unverified',{'gap':'map_catalog'}
        matches.append(n)
        if not all(type(i) is int and i>0 for i in [w,h]):
            return 'conflict',{'gap':'map_profile'}
        if any(item['option']==option for item in result):
            return 'conflict',{'gap':'map_profile'}
        row=dict(option=option,width=w,height=h)
        food_map=record.get('foodTotal')
        food=None if given=='map_food_missing' or type(food_map) is not dict else food_map.get(key)
        if food is not None:
            if type(food) is not int or food<0:
                return 'conflict',{'gap':'food'}
            row['food']=dict(value=food,unit='food',step=1)
        result.append(row)
    data={'facts':{'options':sorted(result,key=lambda r:r['option'])}}
    if any('food' not in item for item in result):
        data['gap']='food'
    if not result:
        return 'inapplicable',data
    if len(result)>1:
        return 'choose_identity',data
    return ('unverified' if 'gap' in data else 'ok'),data


# 本题固定原轨和标准演习的合法引用。对照独立登记核实，不能按词面反推。
ROADS={('G1','outer'):'outer1',('G2','outer'):'outer2',
       ('G1','short'):'short1',('G2','short'):'short2'}
PROGRAM='fixed_route_drill'
ROUTE_MAX=(1<<63)-1


def valid_route_value(value):
    """只限固定演习两项正整数原值。其他数量及换算后的毫秒另判。"""
    return type(value) is int and 1<=value<=ROUTE_MAX


def related_rows(tr,raw,key,belongs):
    """记录所查关系行。空查另记查询条件、范围及未命中原因。"""
    rows=raw.get(key)
    root='/'+key
    if type(rows) is not list:
        tr.take(raw,key,root='')
        return []
    selected=[]
    for n,row in enumerate(rows):
        if belongs(row):
            ptr=root+'/'+str(n)
            tr.reads[ptr]=dict(file='12A-origin.json',locator=ptr,present=True,value=deepcopy(row))
            selected.append(row)
    if not selected:
        tr.skipped[root]='no_matching_row'
    return selected


def route_issue(build,road,field,source,status='conflict'):
    return dict(build=build,road=road,field=field,source=source,status=status)


def ordered_issues(issues):
    return sorted(issues,key=lambda i:(i['field'],i['build'],i['source']))


def route_status(issues):
    if any(i['status']=='conflict' for i in issues):
        return 'conflict'
    return 'unverified' if issues else 'ok'


def route_checks(build,road,checks):
    """按实际取到的必要项逐项判。None 或缺字段待补，同名错值和错型均需裁决。"""
    issues=[]
    for field,ptr,value,valid_value in checks:
        if value is None or not valid_value:
            issues.append(route_issue(build,road,field,ptr,'unverified' if value is None else 'conflict'))
    return ordered_issues(issues)


def member(build,road='outer',*,raw=None,scan=None):
    """只核精确登记身份，不查任何距离、速度、配对或中文词条。"""
    tr=NameTrace(scan,'member',build=build,road=road,mode='standard')
    def absent(why):
        issue=route_issue(build,road,'member.registration','/routeMembers','unverified')
        tr.end('unavailable',None,reason=why,issues=[issue])
        return None
    if build not in ('G1','G2') or road not in ('outer','short'):
        return absent('unknown_member')
    raw=origin() if raw is None else raw
    uid=ROADS[build,road]
    expected=dict(build=build,role=road,ref=ref('GameRule',uid),mode='standard',
                  program=PROGRAM,unit=UNIT,locator='/layouts/'+build+'/'+road+'_u')
    def claims_member(row):
        if type(row) is not dict:
            return False
        obj=row.get('ref')
        return ((row.get('build')==build and row.get('role')==road)
                or (type(obj) is dict and obj.get('id')==uid))
    rows=related_rows(tr,raw,'routeMembers',claims_member)
    if not rows:
        if raw.get('routeMembers') is not None and type(raw['routeMembers']) is not list:
            tr.end('conflict',None,reason='registration',
                   issues=[route_issue(build,road,'member.registration','/routeMembers')])
            return None
        return absent('not_registered')
    issues=[]
    if len(rows)!=1 or any(set(row)!=set(expected) for row in rows):
        issues.append(route_issue(build,road,'member.registration','/routeMembers'))
    for ptr,row in zip(tr.reads,rows):
        issues+=route_checks(build,road,[
            ('member.'+k,ptr+'/'+k,row.get(k),row.get(k)==v and
                (k!='ref' or valid(row.get(k),'GameRule'))) for k,v in expected.items()])
    if issues:
        tr.end(route_status(issues),None,reason='registration',issues=ordered_issues(issues))
        return None
    obj=deepcopy(rows[0]['ref'])
    tr.end('ok',None,ref=obj,issues=[])
    return obj


def fixture_item(tr,source,key,root='',fields=None):
    value=tr.take(source,key,root,fields=fields)
    tr.reads[root+'/'+key]['file']='fixture.json'
    return value


def fixture_once(loader):
    """登记通过后才打开同一演习原件。缓存仅限该次调用。"""
    cache=[]
    def take():
        if not cache:
            cache.append(loader(W/'fixture.json'))
        return cache[0]
    return take


def layout(build,road='outer',*,raw=None,scan=None,_fixture=None):
    """只取固定原轨登记指向的布局。缺件向调用者传递已经记录的状态。"""
    if scan is None:
        scan={}
    tr=NameTrace(scan,'layout',build=build,road=road)
    obj=member(build,road,raw=raw,scan=scan)
    if obj is None:
        cause=scan['events'][-1]
        tr.end(cause['status'],None,reason='registration',issues=cause['decision']['issues'])
        raise ValueError(cause['status'])
    f=read(W/'fixture.json') if _fixture is None else _fixture() if callable(_fixture) else _fixture
    # 只在触达处留证。错型容器可能混有其他支路，不复制其内容。
    def observed(ptr,value,present=True):
        reading=dict(file='fixture.json',locator=ptr,present=present)
        if type(value) in (dict,list):
            reading['raw_type']='array' if type(value) is list else 'object'
        else:
            reading['value']=deepcopy(value)
        tr.reads[ptr]=reading
        return value
    paths=['/layouts','/layouts/'+build,'/layouts/'+build+'/'+road+'_u']
    if type(f) is not dict:
        ptr='fixture.json#'
        observed(ptr,f)
        tr.skipped.update({k:'parent_unavailable' for k in ['/unit','/program',*paths]})
        issues=[route_issue(build,road,'layout.structure',ptr,'unverified' if f is None else 'conflict')]
    else:
        unit=observed('/unit',f.get('unit'),'unit' in f)
        program=observed('/program',f.get('program'),'program' in f)
        issues=route_checks(build,road,[
            ('layout.unit','/unit',unit,unit==UNIT),
            ('layout.program','/program',program,program==PROGRAM)])
        parent=f
        for i,ptr in enumerate(paths):
            key=ptr.rsplit('/',1)[1]
            value=parent.get(key)
            if i==len(paths)-1:
                distance=observed(ptr,value,key in parent)
                issues+=route_checks(build,road,[('layout.distance',ptr,distance,valid_route_value(distance))])
            elif type(value) is dict:
                parent=value
            else:
                observed(ptr,value,key in parent)
                issues+=route_checks(build,road,[('layout.structure',ptr,value,False)])
                tr.skipped.update({k:'parent_unavailable' for k in paths[i+1:]})
                break
    if issues:
        status=route_status(issues)
        tr.end(status,None,reason='layout',issues=ordered_issues(issues))
        raise ValueError(status)
    tr.end('ok',None,ref=obj,issues=[])
    return dict(ref=obj,distance=distance,unit=unit)


def route(build,road='outer',*,raw=None,scan=None):
    """依据本路线和已核布局逐字段审查规则。封路等确定排除条件由调用方先判。"""
    if scan is None:
        scan={}
    tr=NameTrace(scan,'route',build=build,road=road)
    snapshot=fixture_once(read)
    start=len(scan['events'])
    try:
        record=layout(build,road,raw=raw,scan=scan,_fixture=snapshot)
    except ValueError as ex:
        tr.skipped['/rules']='layout_not_verified'
        tr.end(str(ex),None,reason='layout',issues=scan['events'][start]['decision']['issues'])
        raise
    constants=dict(preparation_ms=0,rounding='ceil_ms',endpoint='inclusive',
                   party=4,motion='same_speed_clear_outer')
    if road=='short':
        constants['short_only_if_clear']=True
    else:
        tr.skipped['/rules/short_only_if_clear']='other_road'
    fields=sorted([*constants,'speed_u_per_s'])
    rules=fixture_item(tr,snapshot(),'rules',fields=fields)
    if type(rules) is not dict:
        issues=[route_issue(build,road,'rules','/rules','unverified' if rules is None else 'conflict')]
    else:
        checks=[]
        for key in fields:
            value=rules.get(key)
            if key=='speed_u_per_s':
                ok=valid_route_value(value)
            else:
                ok=type(value) is type(constants[key]) and value==constants[key]
            checks.append(('rules.'+key,'/rules/'+key,value,ok))
        issues=route_checks(build,road,checks)
    if issues:
        status=route_status(issues)
        tr.end(status,None,reason='rules',issues=issues)
        raise ValueError(status)
    tr.end('ok',None,ref=record['ref'],issues=[])
    return dict(record,rules=deepcopy(rules))


def pair(left,right,*,proven=True,raw=None,scan=None):
    """先核同组的对应，再按实际构建逐侧核两个原距。拒配不抹掉独立原值。"""
    if scan is None:
        scan={}
    tr=NameTrace(scan,'pair',left=left.get('ref') if type(left) is dict else None,
                 right=right.get('ref') if type(right) is dict else None,proven=proven)
    pair_build='G1+G2'
    by_id={uid:key for key,uid in ROADS.items()}
    role='unknown'
    for obj in (left,right):
        r=obj.get('ref') if type(obj) is dict else None
        if valid(r,'GameRule') and r['id'] in by_id:
            role=by_id[r['id']][1]
            break

    def stop(items,why,unavailable=False):
        status='unavailable' if unavailable else route_status(items)
        tr.end(status,None,reason=why,issues=ordered_issues(items))
        return None

    def mapping(status='conflict'):
        return route_issue(pair_build,role,'pair.mapping','/routePairs',status)

    if proven is not True:
        tr.skipped['/routePairs']='not_proven'
        return stop([mapping('unverified')],'mapping')
    submitted=[]
    invalid=[]
    for side,obj in zip(('left','right'),(left,right)):
        if type(obj) is not dict or set(obj)-{'ref','distance','unit','rules'}:
            invalid.append(route_issue(pair_build,role,'pair.'+side,'/'+side))
            continue
        r=obj.get('ref')
        if not valid(r,'GameRule') or r['revision']!=1 or r['id'] not in by_id:
            invalid.append(route_issue(pair_build,role,'pair.'+side,'/'+side+'/ref'))
            continue
        b,q=by_id[r['id']]
        invalid+=route_checks(b,q,[
            ('layout.unit','/'+side+'/unit',obj.get('unit'),obj.get('unit')==UNIT),
            ('layout.distance','/'+side+'/distance',obj.get('distance'),
             valid_route_value(obj.get('distance')))])
        submitted.append({k:obj.get(k) for k in ('ref','distance','unit')})
    if invalid:
        return stop(invalid,'identity_or_value')
    i,j=[o['ref']['id'] for o in submitted]
    if i==j or by_id[j][1]!=role:
        return stop([mapping()],'endpoints')
    raw=origin() if raw is None else raw
    rows=related_rows(tr,raw,'routePairs',lambda row:
                      type(row) is list and any(value in (i,j) for value in row[:2]))
    if not rows:
        broken=raw.get('routePairs') is not None and type(raw['routePairs']) is not list
        return stop([mapping('conflict' if broken else 'unverified')],'mapping')
    expected=[ROADS['G1',role],ROADS['G2',role],UNIT,PROGRAM,role]
    fields=['left','right','unit','program','role']
    issues=[mapping()] if len(rows)!=1 or any(len(r)!=len(fields) for r in rows) else []
    for ptr,row in zip(tr.reads,rows):
        issues+=route_checks(pair_build,role,[
            ('pair.'+field,ptr+'/'+str(n),row[n] if n<len(row) else None,
             n<len(row) and row[n]==expected[n]) for n,field in enumerate(fields)])
    if issues:
        return stop(issues,'mapping')

    snapshot=fixture_once(read)
    for obj,key in zip(submitted,(i,j)):
        start=len(scan['events'])
        try:
            value=layout(*by_id[key],raw=raw,scan=scan,_fixture=snapshot)
        except ValueError as ex:
            issues+=scan['events'][start]['decision']['issues']
            if str(ex)=='unavailable':
                return stop(issues,'layout',unavailable=True)
            continue
        if obj!=value:
            b,q=by_id[key]
            issues.append(route_issue(b,q,'layout.distance','/layouts/'+b+'/'+q+'_u'))
    if issues:
        return stop(issues,'layout')
    delta=submitted[1]['distance']-submitted[0]['distance']
    tr.end('ok',None,delta=delta,issues=[])
    return delta


def catalog(given, focus=None, *, reverse=False, raw=None, scan=None):
    """测试台按给定环境改原始事实。reverse 只翻输出方向，focus 始终指原两侧。"""
    if given == 'denied_left_catalog':
        return 'unavailable', None
    facts = deepcopy((name_fixture(given) if raw is None else raw)['units'])
    if given == 'right_incomplete':
        facts['expected'][1].append('missing')
    elif given == 'lineage_unproven':
        facts['auditedNoPeer'][1].remove('new')
    else:
        require(given in NAME_CASES or given in ('both_complete_no_predecessor','both_complete_no_successor',
                          'same_lineage_rename','both_complete_codes_new_old_u1'), 'unsupported')
    return diff(facts, focus, reverse=reverse,scan=scan)


def endpoint(e):
    return type(e) is str and bool(e.strip()) and e==e.strip()


def claims(facts, key, groups, *, role=None):
    """按精确 ID 归属证据。端点缺损时仅能以上界估计相关性，不能当作不存在。"""
    all_ids=set().union(*groups)
    rows=facts.get(key)
    if rows is None:
        if key=='edges':
            yield [],all_ids,'scope_unknown'
        return
    if type(rows) is not list:
        yield [],all_ids,'scope_unknown'
        return
    for row in rows:
        if type(row) is not list or len(row)<2:
            yield [],all_ids,'scope_unknown'
            continue
        if (role and key=='edges' and len(row)==3 and endpoint(row[2])
            and row[2] in {'land','sea'} and row[2]!=role):
            continue
        x,y=row[:2]
        if not endpoint(x) or not endpoint(y):
            bound=set()
            for v,ids in zip((x,y),groups):
                bound.update([v] if endpoint(v) else ids)
            yield [],bound,'scope_unknown'
            continue
        if x not in groups[0] or y not in groups[1]:
            yield [],{x,y},'edge_endpoint'
        elif len(row)!=(3 if key=='edges' else 4) or not all(endpoint(s) for s in row[2:]):
            yield [],{x,y},'lineage_unproven'
        else:
            yield row,{x,y},None


def diff(facts, focus=None, *, reverse=False, authorized=True,scan=None):
    """先判授权和全域，再按相关组汇总状态。reverse 只改变展示方向。"""
    if focus is not None:
        if (type(focus) is not dict or set(focus) != {'side','member'} or
            type(focus['side']) is not int or focus['side'] not in (0,1) or
            not valid(focus['member'],'UnitType')):
            return 'invalid_request', None
    if authorized is not True:
        return 'unavailable',None
    tr=NameTrace(scan,'diff',focus=focus,reverse=reverse)
    dirs=tr.take(facts,'released')
    if (type(dirs) is not list or len(dirs)!=2 or
        not all(type(d) is list and all(endpoint(v) for v in d) for d in dirs)):
        return tr.end('unavailable',None,reason='directory')
    if focus is not None:
        m=focus['member']
        if m['revision']!=1 or m['id'] not in dirs[focus['side']]:
            return tr.end('unavailable',None,reason='focus')
    groups=list(map(set,dirs))
    members=set.union(*groups)
    expected=tr.take(facts,'expected') or []
    absent=tr.take(facts,'auditedNoPeer') or []
    def valid_sides(rows):
        return type(rows) is list and len(rows)==2
    complete=[]
    no_peer=[]
    issues=defaultdict(set)
    def mark(ids,reason):
        for i in ids:
            issues[i].add(reason)
    for side,ids in enumerate(groups):
        e=expected[side] if valid_sides(expected) else None
        # 独立清单可证全部业务码均出现。发布表某码重复另作该码的冲突。
        complete.append(type(e) is list and all(endpoint(i) for i in e)
                        and len(set(e))==len(e) and set(e)==ids)
        a=absent[side] if valid_sides(absent) else None
        if type(a) is not list or not all(endpoint(i) for i in a):
            mark(ids,'scope_unknown')
            a=[]
        no_peer.append(set(a))
        mark({i for i in ids if dirs[side].count(i)!=1},'directory_conflict')
    mark(groups[0]&groups[1],'directory_conflict')
    graph,roles=defaultdict(set),defaultdict(set)
    domains=tr.take(facts,'domains') or {}
    if type(domains) is not dict:
        domains={}
    reasons=set()
    proofs=defaultdict(list)
    # 按每个可定位端点单独取证，不要求整行或另一侧已有值。
    labels=defaultdict(dict)
    locations=defaultdict(set)
    for i in sorted(members):
        p='/units/titles/'+i
        q='/units/stats/'+i
        locations[i].update([p,q])
        title=tr.take(facts.get('titles'),i,'/units/titles')
        if endpoint(title):
            labels[i][p]=title
        s=tr.take(facts.get('stats'),i,'/units/stats',
                  fields=('build','revision','mode','age','upgrade','name'))
        if same_profile(i,s) and endpoint(s.get('name')):
            labels[i][q+'/name']=s['name']
        else:
            tr.skipped[q+'/name']='outside_profile_or_missing'
    records={}
    for key in ('edges','titleProof'):
        if facts.get('_mappingDenied'):
            tr.skipped['/units/'+key]='not_authorized'
            records[key]=[]
        else:
            records[key]=tr.take(facts,key)
    proof_data=records['titleProof']
    if type(proof_data) is list:
        for pos,row in enumerate(proof_data):
            if type(row) is not list:
                continue
            ptr='/units/titleProof/'+str(pos)
            known=set()
            for s,i in enumerate(row[:2]):
                if endpoint(i) and i in groups[s]:
                    known.add(i)
                    locations[i].add(ptr)
                    if len(row)>s+2 and endpoint(row[s+2]):
                        labels[i][ptr+'/'+str(s+2)]=row[s+2]
            if any(len(set(labels[i].values()))>1 for i in known):
                mark(known,'lineage_conflict')
    for i in members:
        if len(set(labels[i].values()))>1:
            mark({i},'lineage_conflict')
    inspected=[]
    for key in ('edges','titleProof'):
        for row,bound,problem in claims(records,key,groups):
            if problem:
                mark(bound,problem)
                if focus is None:
                    reasons.add(problem)
                continue
            x,y=row[:2]
            if x in no_peer[0] or y in no_peer[1]:
                mark(bound,'lineage_conflict')
            if key=='titleProof':
                for i in bound:
                    proofs[i].append(row)
                    if len(proofs[i])>1 or (graph[i] and graph[i] != bound-{i}):
                        mark(bound,'lineage_conflict')
                continue
            role=row[2]
            if role in roles[x] or role in roles[y]:
                mark(bound,'lineage_conflict')
            graph[x].add(y)
            graph[y].add(x)
            roles[x].add(role)
            roles[y].add(role)
    seen,out=set(),[]
    sides=groups[::-1] if reverse else groups
    checks=complete[::-1] if reverse else complete
    for start in sorted(members):
        if start in seen:
            continue
        stack,group=[start],set()
        while stack:
            v=stack.pop()
            if v not in group:
                group.add(v)
                stack.extend(graph[v]-group)
        seen.update(group)
        if focus is not None and m['id'] not in group:
            continue
        left,right=[sorted(group.intersection(d)) for d in sides]
        gaps=set().union(*(issues[i] for i in group))
        change='unpaired'
        if left and right:
            if len(left)>1 and len(right)>1:
                gaps.add('lineage_conflict')
            if not all(type(domains.get(v)) is list and all(endpoint(t) for t in domains[v])
                       and len(domains[v])==len(roles[v]) and set(domains[v])==roles[v] for v in group):
                if not gaps or any(i not in no_peer[0] | no_peer[1] for i in group):
                    gaps.add('lineage_unproven')
            elif len(right)>1:
                change='split'
            elif len(left)>1:
                change='merged'
            else:
                a,b=(right[0],left[0]) if reverse else (left[0],right[0])
                ta,tb=(labels[i].get('/units/titles/'+i) for i in (a,b))
                if (domains[a]==domains[b]==['all'] and endpoint(ta) and endpoint(tb)
                    and proofs[a]==proofs[b]==[[a,b,ta,tb]]):
                    change='continued' if ta==tb else 'renamed'
                elif (not gaps or not proofs[a] or not proofs[b] or not endpoint(ta) or not endpoint(tb)):
                    gaps.add('lineage_unproven')
        else:
            side=0 if left else 1
            if not checks[1-side]:
                gaps.add('right_incomplete' if left else 'left_incomplete')
            elif start in no_peer[1-side if reverse else side]:
                change='removed' if left else 'added'
            elif not gaps or start in domains or start in proofs:
                gaps.add('lineage_unproven')
        if gaps:
            change='coverage_unknown' if gaps<={'left_incomplete','right_incomplete'} else 'unpaired'
            reasons.update(gaps)
        inspected.append(dict(members=sorted(group),change=change,reasons=sorted(gaps),
                              locators=sorted(set().union(*(locations[i] for i in group))),
                              names={i:dict(labels[i]) for i in sorted(group)}))
        out.append(dict(left=[ref('UnitType',i) for i in left],
                        right=[ref('UnitType',i) for i in right],change=change))
    if focus is None:
        reasons.update(s+'_incomplete' for s,c in zip(('left','right'),checks) if not c)
    out.sort(key=lambda g: (g['left'] or g['right'])[0]['id'])
    data={'facts':{'changes':out}}
    result=dict(groups=inspected,coverage=complete)
    if reasons:
        gaps=sorted(reasons)
        data['gap']=gaps[0] if len(gaps)==1 else gaps
        return tr.end('conflict' if reasons&{'lineage_conflict','directory_conflict'} else 'unverified',data,**result)
    return tr.end('ok',data,**result)


def parallel_terms(raw=None,*,authorized=True,scan=None):
    """独立数值按精确端点读取；给差值另须核实两端的对应。"""
    if authorized is not True:
        return 'unavailable',None
    raw=origin()['units'] if raw is None else raw
    l,r='u1','u2'
    tr=NameTrace(scan,'parallel_terms',left=ref('UnitType',l),right=ref('UnitType',r),
                 mode='standard',age='early',upgrade=False,field='hp')
    dirs=tr.take(raw,'released')
    if (type(dirs) is not list or len(dirs)!=2 or
        any(type(d) is not list or i not in d for d,i in zip(dirs,[l,r]))):
        return tr.end('unavailable',None,reason='membership')
    stats=raw.get('stats') or {}
    facts,missing,labels={},{},[]
    def qty(x):
        return dict(value=x,unit='hp',step=1)
    for i,key in ((l,'left'),(r,'right')):
        s=tr.take(stats,i,'/units/stats')
        title=tr.take(raw.get('titles'),i,'/units/titles')
        labels.append(title)
        if not same_profile(i,s):
            missing[key]='outside_profile' if s else 'profile_missing'
        else:
            if not endpoint(title) or s.get('name')!=title:
                missing[key+'_name']='absent_or_inconsistent'
            if type(s.get('hp')) is int and s['hp']>0:
                facts[key]=qty(s['hp'])
            else:
                missing[key]='hp_missing'
    if not any(k in ('left_name','right_name') or v in ('profile_missing','outside_profile')
               for k,v in missing.items()):
        facts['names']=labels
    flag=rename_status(raw,l,r,*labels,scan=scan)
    if flag!='ok':
        gap='mapping' if {'left','right'}<=set(facts) else ['mapping','profile']
        return tr.end('conflict' if flag=='conflict' else 'unverified',
                      dict(facts=facts,gap=gap),mapping=flag,missing=missing)
    mapping='continued' if labels[0]==labels[1] else 'renamed'
    if not {'left','right'}<=set(facts):
        return tr.end('unverified',dict(facts=facts,gap='profile'),mapping=mapping,missing=missing)
    delta=qty(facts['right']['value']-facts['left']['value'])
    return tr.end('ok',dict(facts=facts,derived=dict(mapping=mapping,delta=delta),
                            limitations=['no_intermediate_attribution']),
                  mapping=mapping,missing=missing)


def local_delta(facts, source, target, role,*,authorized=True):
    """只能在已核交集相减，不能从子域推定整组身份或全域差。"""
    if authorized is not True or role not in ('land','sea'):
        return None
    dirs=facts.get('released') or []
    absent=facts.get('auditedNoPeer') or []
    if len(dirs)!=2 or len(absent)!=2 or not all(type(d) is list for d in dirs+absent):
        return None
    groups=list(map(set,dirs))
    for n,id_ in enumerate((source,target)):
        roles=(facts.get('domains') or {}).get(id_)
        if (dirs[n].count(id_)!=1 or id_ in groups[1-n] or id_ in absent[n] or
                type(roles) is not list or roles.count(role)!=1):
            return None
    hits=[row for row,bound,_ in claims(facts,'edges',groups,role=role)
          if {source,target}&bound]
    if hits!=[[source,target,role]]:
        return None
    values=origin()['channels']
    if any(role not in values.get(k,{}) for k in (source,target)):
        return None
    return values[target][role]-values[source][role]


def dictionary():
    """独立解析领域卡，双向比对全部专属字段，供后续构造固定引用。"""
    source = (ENT/'02-game.md').read_text(encoding='utf-8')
    fields = {}
    for line in source.splitlines():
        if line.startswith('## '):
            n, k = line.split()[1],line.split()[-1]
            require(KINDS[n] == k, 'kind')
        elif line.startswith('| `'):
            f,t,m,back,note = [x.strip(' `') for x in line.strip('|').split('|')]
            if t.startswith('→'):
                t = 'Ref(' + re.search(r'\[(\w+) ', t)[1] + ')'
            require((n,f) not in fields, 'duplicate field')
            fields[n,f] = [n,k,f,t,m,back,note]
    for p in (W/'fields.csv',HERE/'12A-fields.csv'):
        with p.open(encoding='utf-8', newline='') as stream:
            header,*lines = csv.reader(stream)
        require(all(len(x) == len(header) and all(v.strip() for v in x) for x in lines), 'missing cell')
        require(sorted(x[:7] for x in lines) == sorted(fields.values()), 'field contract')
    require(len(fields)==66 and {n for n,f in fields}==set(KINDS), 'denominator')
    return fields


def signature(cfg, default=None):
    require(type(cfg) is dict and not set(cfg)-{'schema','wood','speed'}, 'unknown setting')
    require(type(cfg.get('schema')) is int and cfg['schema']==1, 'schema')
    speed = cfg.get('speed')
    require(type(speed) is str and re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',speed),'speed')
    integer, _, fraction = speed.partition('.')
    normal = (integer.lstrip('0') or '0') + ('.'+fraction.rstrip('0')).rstrip('.')
    require(normal != '0', 'zero multiplier')
    wood = cfg.get('wood',default)
    require(type(wood) is int and wood>=0, 'wood')
    data = {'schema':1,'speed':normal,'wood':wood}
    return sha(canon(data)), ['/cfg'] + ([] if 'wood' in cfg else ['/defaultWood'])


def fingerprint(material):
    require(all(type(material.get(k)) is str and material[k].strip()
                for k in ('platform','edition','build_code','archive')),'build key')
    return tuple(material[k] for k in ('platform','edition','build_code')) + (sha(material['archive'].encode()),)


def ptr(d,path):
    for part in path[1:].split('/'):
        require((type(d) is dict and part in d) or
                (type(d) is list and part.isdigit() and int(part)<len(d)), 'pointer')
        d = d[int(part)] if isinstance(d,list) else d[part]
    return d


def cards():
    return read(HERE/'12A-cards.json')


def team_cards():
    c=cards()
    c['material']['archive']=c['teamSource']['archive']
    c['local']['N04']['effect']['channel']=c['teamSource']['channel']
    return c


def effect_key(step):
    require(type(step) is dict and step.get('channel') in ('personal','team'),'effect channel')
    expected=dict(op='unlock',selector='self',trigger='effective',field='mark',
                  channel=step['channel'],arg=True,group='mark',repeat='oncePerSource',
                  duration='point',order=['r'],round='none',basis='mechanism')
    require(canon(step)==canon(expected),'unsupported unlock')
    return step['field'],step['channel'],step['group']


def allocated(c,local,mode,sig):
    """从业务键分配教学身份。首件已有保留号，其他键按独立命名空间登记。"""
    base=cards()
    def keys(d,digest):
        material=d['material']
        root=(d['namespace'],fingerprint(material))
        out={n:(root,n,i) for n,i in local.items()}
        out['N03']=root
        out['08']=(root,mode,digest)
        out['09']=(root,sha(material['map'].encode()),local['09'])
        return out
    before=keys(base,signature(base['cfg'],base['defaultWood'])[0])
    now=keys(c,sig)
    return {n:code if now[n]==before[n] else 'new-'+sha(canon(now[n]))
            for n,code in local.items()}


# 有限装包题。一种类型只给一个源身份，19、65 和许可均为预核课堂输入。
def assemble(c, contract, mode='standard', *, parent=None):
    ns = c['namespace']
    source = deepcopy(c['local'])
    mat = c['material']
    require(mode in c['mode'] and mat.get('archive') and mat.get('map'),'source')
    require(set(source) == set(c['expected']) == set(KINDS) and len(c['expected']) == 10,'members')
    sig, cfg_deps = signature(c['cfg'],c.get('defaultWood'))
    require(type(ns) is str and ns.strip() and type(mat['map']) is str,'namespace')
    # 此题只批准一份原始定义。不同效果须另取同域独立版本与证据。
    effect_key(source['N04'].get('effect'))
    source['N03'].update(dict(zip(('platform','edition','build_code','content_hash'),fingerprint(mat))))
    source['09']['pack'] = sha(mat['map'].encode())
    source['08'].update(mode=mode,config=sig)
    ids = {n:r['code'] for n,r in source.items() if 'code' in r}
    ids.update({'N03':'G1','08':mode})
    require(set(ids)==set(KINDS) and all(type(i) is str and i for i in ids.values()),'code')
    names=allocated(c,ids,mode,sig)
    team=mat['archive']==cards()['teamSource']['archive']
    def evidence_ref(local):
        return ref('Evidence',local if names['N03']=='G1' else names['N03']+'/'+local)
    evidence = {'mechanism'}
    if parent is not None:
        # 只有原题的 standard 有一条核准的解释补件。不得夹带未审新料或错父。
        require(canon(c)==canon(cards()), 'unapproved change')
        original = assemble(c,contract,mode)
        require(type(parent) is dict and parent.get('stamp')==original['stamp']
                and parent==original and all(canon(parent[k])==canon(original[k])
                for k in ('refs','definitions','members','bindings')), 'wrong snapshot')
        fix = c['errata']
        require(fix['mode'] == mode and fix['reason'] and type(fix['previous']) is int and
                fix['previous'] == parent['refs']['08']['revision'], 'previous')
        require(parent['definitions']['08']['config'] == sig and
                parent['definitions']['N03'] == source['N03'],'identity changed')
        source['N04']['basis'].append(fix['new_basis'])
        evidence.add('clarification')
    # 先键后修订。只解析已有修订，再将本地引用固化在启用关系内。
    refs, resolved, links, back, provenance = {}, {}, [], defaultdict(list), {}
    for n in ('N03','N06','N07','N04','N05','11','12','10','09','08'):
        row = source[n]
        expected = {key[1] for key in contract if key[0] == n}
        require(set(row)==expected, 'fields')
        for f,value in row.items():
            _,_,_,typ,m,*_ = contract[n,f]
            if '多' in m:
                require(type(value) is list and (m.startswith('0') or value), 'count')
                require(len(set(map(canon,value)))==len(value), 'duplicate')
                values = value
            else:
                require(value is not None or m=='0..1', 'required')
                values = [] if value is None else [value]
            if typ.startswith('Ref('):
                target = typ[4:-1]
                targets = []
                for v in values:
                    if target=='65':
                        require(v in evidence,'basis')
                        targets.append(evidence_ref(v))
                    else:
                        require(target in refs and ids[target]==v, 'dangling or cyclic')
                        targets.append(refs[target])
                row[f] = targets if '多' in m else (targets[0] if targets else None)
            elif typ == '毫秒':
                require(type(value) is int and value >= 0,'ms')
            elif typ in ('键','文本'):
                require(type(value) is str and value.strip(),'key')
            elif typ == '摘要':
                require(type(value) is str and re.fullmatch('[0-9a-f]{64}',value),'digest')
            elif typ == '枚举':
                require(value in ('固定','随机','自定义'),'generator')
            elif typ == '量':
                require(type(value['value']) is int and value['value']>0 and
                        value['unit']==row['unit'],'precision')
            src = ['/local/'+n+'/'+f]
            if (n,f)==('08','config'):
                src=cfg_deps
            elif (n,f)==('08','mode'):
                src=['/mode/'+str(c['mode'].index(mode))]
            elif n=='N03' and f in mat:
                src=['/material/'+f]
            elif (n,f)==('N03','content_hash'):
                src=['/material/archive']
            elif (n,f)==('09','pack'):
                src=['/material/map']
            elif (n,f)==('N04','basis') and parent is not None:
                src.append('/errata/new_basis')
            elif team and n=='N04' and f in ('effect','basis'):
                src.append('/teamSource')
            provenance[n,f]=src
        if parent:
            previous = parent['refs'][n]
            require(previous['id']==names[n],'wrong parent')
            rev = previous['revision'] + int(canon(row)!=canon(parent['definitions'][n]))
        else:
            rev = 1
        refs[n], resolved[n] = ref(KINDS[n],names[n],rev),row
        for f,v in row.items():
            if contract[n,f][3].startswith('Ref(') and v:
                for j,t in enumerate(v if isinstance(v,list) else [v]):
                    back[canon(t)].append([refs[n],f,j])
    for n,path,target in c['bindingKeys']:
        require(ids[target]==ptr(source[n],path), 'local key')
        links.append([refs[n],path,refs[target]])
        back[canon(refs[target])].append([refs[n],path,'binding'])
    discovered = [['N04','/applies/2','N05'],['12','/placement/2','N07']]
    discovered.extend(['09',f'/spawn/resources/{j}/0','N06']
                      for j in range(len(source['09']['spawn']['resources'])))
    r = source['N06']
    for n,f in (('N05','cost'),('11','rules_cost'),('12','cost')):
        for j,v in enumerate(source[n][f]):
            if 'training_ms' in v:
                require(n=='11' and type(v['training_ms']) is int and v['training_ms']>=0,'training')
            else:
                discovered.append([n,f'/{f}/{j}/code','N06'])
                require(v['unit']==r['unit'] and type(v['amount']) is int and v['amount']>=0
                        and v['amount'] % r['precision']['value']==0,'cost')
    require(sorted(discovered)==sorted(c['bindingKeys']),'binding scan')
    require(source['N04']['effect']['basis'] in evidence and
            evidence_ref(source['N04']['effect']['basis']) in source['N04']['basis'],'step')
    require(any(size['mode']==mode for size in source['09']['sizes']),'map mode')
    approved=team_cards() if team else cards()
    require(canon(c['local'])==canon(approved['local']) and
            (not team or c.get('teamSource')==approved['teamSource']),'unregistered material')
    members = [[refs['08'],refs['N03'],refs[n],n] for n in sorted(refs) if n not in ('08','N03')]
    stamp = sha(canon([ns,refs,resolved,members,links,sorted([n,f,v] for (n,f),v in provenance.items())]))
    return dict(refs=refs,definitions=resolved,members=members,bindings=links,
                back=back,sources=provenance,stamp=stamp)


def inventory(expected, records):
    """独立目录试题。records 为 (业务键,已核必需集合,冲突集合) 唯一行。"""
    keys = {k for k,_,_ in records}
    require(len(keys)==len(records),'duplicate business identity')
    if expected is None:
        return None, sorted(keys)
    relevant = [(k,ready & expected[k],conflicts & expected[k])
                for k,ready,conflicts in records if k in expected and (ready|conflicts) & expected[k]]
    return (len(expected),len(relevant),
            sum(expected[k]<=ready and not conflicts for k,ready,conflicts in relevant),
            sum(bool(conflicts) for k,ready,conflicts in relevant)), sorted(keys-set(expected))


def inbound_paths(snapshot, seed):
    """课堂失效预览。只走修订固化的强引用。启用关联命中另退回绑定。"""
    visited, todo, invalid = set(), [seed], set()
    while todo:
        item = todo.pop()
        if canon(item) in visited:
            continue
        visited.add(canon(item))
        for r,path,sub in snapshot['back'].get(canon(item),[]):
            if sub == 'binding':
                invalid.add((r['kind'],path))
            else:
                todo.append(r)
    return {k for k,r in snapshot['refs'].items() if canon(r) in visited}, invalid


def blocked(fn,*a,**kw):
    try:
        fn(*a,**kw)
    except ValueError:
        return
    raise AssertionError('fault passed')


def registry():
    types = {}
    for p in sorted(ENT.glob('[01][0-9]-*.md')):
        for code,k in re.findall(r'^## (\S+).+ · (\w+)$',p.read_text(encoding='utf-8'),re.M):
            assert code not in types and k not in types.values()
            types[code]=k
    assert len(types)==110
    return types


def validate_refs():
    types=registry()
    for kind in types.values():
        if kind not in KINDS.values():
            assert search('G2','斥候',kind)==[]
    def refs(obj):
        if isinstance(obj,dict):
            if 'kind' in obj:
                r=json.loads(canon(obj))
                assert valid(r, obj['kind']) and r['kind'] in types.values() and canon(obj)==canon(r)
                yield r['kind']
            for v in obj.values():
                yield from refs(v)
        elif isinstance(obj,list):
            for v in obj:
                yield from refs(v)
    for p in ('requests','ports'):
        found=list(refs(read(W/(p+'.json'))))
        print(p,'Refs',len(found),'kinds',len(set(found)))
    for kind in ('N03','gamebuild','Ghost'):
        assert kind not in types.values()
        blocked(search,'G1','转运',kind)
    for bad in (True,0,-1,1.0,'1'):
        assert not valid(ref('Technology','goal',bad),'Technology')


def check_fit():
    spec,raw = dictionary(),cards()
    first,event = [assemble(raw,spec,m) for m in raw['mode']]
    second=assemble(raw,spec,parent=first)
    for s in (first,event,second):
        assert len(s['sources'])==66 and len(s['bindings'])==6 and len(s['members'])==8
        for paths in s['sources'].values():
            for path in paths:
                assert ptr(raw,path) is not None or path=='/local/N03/predecessor'
        for n,f in spec:
            row = s['definitions'][n]
            if spec[n,f][3].startswith('Ref(') and row[f]:
                for j,t in enumerate(row[f] if isinstance(row[f],list) else [row[f]]):
                    assert [s['refs'][n],f,j] in s['back'][canon(t)]
        assert s['definitions']['08']['rules']==[s['refs']['N04']]
    assert event['refs']['N04']==first['refs']['N04']==ref('GameRule','r')
    assert second['refs']['N04']==ref('GameRule','r',2)
    changed = {n for n,r in first['refs'].items() if second['refs'][n]!=r}
    assert changed=={'N04','N05','12','10','08'}
    for s in (first,event,second):
        impacted, links = inbound_paths(s,ref('Evidence','mechanism'))
        assert impacted==changed and links=={('GameRule','/applies/2')}
        assert inbound_paths(s,ref('Evidence','clarification'))[0]==(changed if s is second else set())
    assert assemble(raw,spec,'event')==event
    blocked(assemble,raw,spec,parent=second)
    blocked(assemble,raw,spec,'event',parent=first)
    print('装包与影响',sorted(changed),[s['stamp'][:12] for s in (first,event,second)])
    for path,v in (('/material/map','changed'),('/namespace','changed'),
                   ('/local/N05/duration',1),('/cfg/wood',100)):
        c=deepcopy(raw)
        base,key=path.rsplit('/',1)
        (ptr(c,base) if base else c)[key]=v
        blocked(assemble,c,spec,parent=first)
    for altered in ('refs','stamp','definitions'):
        p=deepcopy(first)
        if altered=='stamp':
            p['stamp']='0'*64
        elif altered=='refs':
            p['refs']['09']['revision']=True
        else:
            p['definitions']['N05']['duration']+=1
        blocked(assemble,raw,spec,parent=p)
    assert first==assemble(raw,spec)
    for n,f in spec:
        c=deepcopy(raw)
        p=first['sources'][n,f][0]
        if p.startswith('/mode'):
            c['mode'].remove('standard')
        elif p=='/cfg':
            del c['cfg']['speed']
        else:
            owner,key=p.rsplit('/',1)
            del ptr(c,owner)[key]
        blocked(assemble,c,spec)
    for n,f,bad in [('N05','duration',True),('N05','requires',['A']),('08','rules',['r','r']),
                    ('12','build','G2'),('N04','basis',[]),('N06','precision',dict(value=3,unit='food')),
                    ('09','generator','unknown'),('12','trains',['worker2'])]:
        c=deepcopy(raw)
        c['local'][n][f]=bad
        blocked(assemble,c,spec)
    broken=deepcopy(raw)
    broken['bindingKeys'].pop()
    blocked(assemble,broken,spec)
    print('66 个字段各移除其来源，8 个错值，1 条绑定遗漏，4 个夹带变更，3 个错父均拒')


def check_config():
    data = origin()
    cfg = data['cfg']
    implicit,track = signature(cfg,data['defaultWood'])
    explicit,plain = signature(dict(wood=100,speed='1.5',schema=1))
    assert implicit==explicit==sha(b'{"schema":1,"speed":"1.5","wood":100}')
    zero = signature(dict(cfg,wood=0))[0]
    assert zero!=implicit and track!=plain
    blocked(signature,cfg)
    for bad in (dict(cfg,boost=1),dict(cfg,wood=True),dict(cfg,speed='0'),
                dict(cfg,speed='NaN'),dict(cfg,schema=True)):
        blocked(signature,bad,100)
    blocked(json.loads,'{"wood":0,"wood":100}', object_pairs_hook=unique)
    base = cards()['material']
    assert fingerprint(base) != fingerprint(dict(base,archive='changed'))
    assert fingerprint(base) == fingerprint(dict(base,parser='changed'))
    assert len({sha(x.encode()) for x in data['packs'].values()})==2
    print('木材 缺省=显式100',implicit,'零',zero)
    keys = {'title','effect'}
    universe = {k:keys for k in 'abcd'}
    rows = [('a',keys,set()),('b',{'title'},set()),('c',keys,{'effect'}),('e',keys,set())]
    assert inventory(universe,rows)==((4,3,1,1),['e'])
    assert inventory(universe,[('b',{'outside'},set())])==((4,0,0,0),[])
    assert inventory(universe,[('a',keys,{'outside'})])==((4,1,1,0),[])
    assert inventory(None,rows)==(None,list('abce'))
    blocked(inventory,universe,rows+[rows[0]])
    print('独立四项 应有4 入库3 完整1 冲突1 域外e，撤目录保留清单')


def check_lexicon():
    a,b = ref('Technology','goal'),ref('UnitType','goal')
    assert search('G1','转运') == search('G1','goal') == [a,b]
    assert search('G1','转运','Technology') == [a]
    assert search('G1','转运',revoked=[('Technology','goal',1)]) == [b]
    assert search('G1','转运','Technology') == [a]
    assert search('G1','转接')==search('G2','转运')==search('G1','转运',language='en')==[]
    assert search('G1','海岸') == [ref('Map','coast1'),ref('Map','coast2')]
    assert search('G2','斥候') == [ref('Technology','t1'),ref('UnitType','u2')]
    assert search('G2','斥候',historical=False) == search('G2','斥候',revoked=[
        ('Relation','rename',1)]) == [ref('Technology','t1')]
    assert search('G1','斥候')==[ref('UnitType','u1')]
    print('转运两义，斥候撤旧称仅科技，海岸同码两包')


def check_catalog():
    scanned=[]
    for t in read(W/'ports.json'):
        r=t['request']
        q=r['query']
        if q['mode']=='catalog':
            actual = catalog(t['given'],q['focus'])
            swapped = catalog(t['given'],q['focus'],reverse=True)
            assert swapped[0]==actual[0]
            if actual[1]:
                for row,rev in zip(actual[1]['facts']['changes'],swapped[1]['facts']['changes'],strict=True):
                    assert rev['left']==row['right'] and rev['right']==row['left']
                    assert rev['change']=={'added':'removed','removed':'added'}.get(row['change'],row['change'])
            else:
                assert swapped==('unavailable',None)
        elif q['mode']=='search':
            rows=search(r['scopes'][0]['build']['id'],q['term'],q['type'],language=r['language'])
            actual=('choose_identity' if len(rows)>1 else 'ok',{'facts':{'candidates':rows}})
        else:
            continue
        # 只在计算后核原端口的状态与可见数据，不能从给定应答生成候选。
        expected=t['expect']
        assert canon(actual)==canon((expected['status'],expected.get('data')))
        scanned.append(r['request'])
    assert set(scanned)==set('s1 s2 d1 d2 d3 d4 d5 d6 d7'.split())
    base=origin()['units']
    old={'side':0,'member':ref('UnitType','old')}
    assert diff(base,old)[1]['facts']['changes'][0]['change']=='removed'
    assert diff(base,dict(old,side=True))[0]=='invalid_request'
    assert diff(base,dict(old,side=1))[0]=='unavailable'
    assert diff(base,dict(old,member=ref('UnitType','old',2)))[0]=='unavailable'
    bad=deepcopy(base)
    bad['expected'][1]=None
    assert diff(bad,old)[1]['gap']=='right_incomplete'
    bad=deepcopy(base)
    bad['edges']=[]
    assert [g['change'] for g in diff(bad)[1]['facts']['changes']]==['added','removed','unpaired','unpaired']
    bad=deepcopy(base)
    bad['edges'].append(['old','new','all'])
    assert diff(bad)[0]=='conflict'
    bad=deepcopy(base)
    bad['titles']['u1']=bad['titles']['u2']
    assert diff(bad)[0]=='conflict'
    bad['stats']['u1']['name']=bad['titleProof'][0][2]=bad['titles']['u1']
    assert diff(bad)[1]['facts']['changes'][-1]['change']=='continued'
    raw=origin()
    for key,prior,new,delta in [('split','split','merged',[2,0]),('merge','merged','split',[1,2])]:
        sample=raw[key]
        assert diff(sample)[1]['facts']['changes'][0]['change']==prior
        assert diff(sample,reverse=True)[1]['facts']['changes'][0]['change']==new
        assert [raw['channels'][r][domain]-raw['channels'][l][domain]
                for l,r,domain in sample['edges']]==delta
    print('端口',*scanned,'含目录双向。分拆 陆+2 海0，合并 陆+1 海+2')


def check_route_registration():
    """登记失效与词录失效分别施加，差量和原值按实际所需原件核对。"""
    base=origin()
    left,right,near,far=[layout(*k) for k in ROADS]
    standard=[left,right,near,far]
    for key in ('vocabulary','words','aliases','commonAliases'):
        copy=deepcopy(base)
        del copy[key]
        trace={}
        assert [layout(*k,raw=copy,scan=trace) for k in ROADS]==standard
        assert pair(left,right,raw=copy,scan=trace)==16
        assert all(not any('/'+key in path for path in e['reads']) for e in trace['events'])
    seen=0
    for n,row in enumerate(base['routeMembers']):
        build,road=row['build'],row['role']
        changes=[dict(row,**{k:v}) for k,v in (
            ('mode','custom'),('unit','ms'),('locator','/other'),('program','other'),
            ('ref',ref('GameRule','ghost')),('ref',dict(row['ref'],revision=True)),
            ('ref',dict(row['ref'],revision=1.0)),('ref',dict(row['ref'],kind='Map')))]
        badrows=[[]]+[[wrong] for wrong in changes]+[[row,wrong] for wrong in changes+[row]]
        for items in badrows:
            copy=deepcopy(base)
            copy['routeMembers'][n:n+1]=items
            trace={}
            assert member(build,road,raw=copy,scan=trace) is None
            status='conflict' if items else 'unavailable'
            assert trace['events'][0]['status']==status
            blocked(route,build,road,raw=copy,scan=trace)
            assert not any(r['file']=='fixture.json' for e in trace['events'] for r in e['reads'].values())
            outer=pair(left,right,raw=copy)
            short=pair(near,far,raw=copy)
            assert (outer,short)==((None,0) if road=='outer' else (16,None))
            seen+=1
    counter=0
    for n,row in enumerate(base['routePairs']):
        changes=[row[:j]+[v]+row[j+1:] for j,v in
                 enumerate(('other','else','ms','unapproved','wrong_role'))]
        for items in [[]]+[[wrong] for wrong in changes]+[[row,wrong] for wrong in changes+[row]]:
            copy=deepcopy(base)
            copy['routePairs'][n:n+1]=items
            for reverse in (False,True):
                trace={}
                bad,good=((left,right),(near,far))[::1 if n==0 else -1]
                if reverse:
                    bad,good=bad[::-1],good[::-1]
                assert pair(*bad,raw=copy,scan=trace) is None
                e,=trace['events']
                assert e['status']==('conflict' if items else 'unverified')
                assert pair(*good,raw=copy)==(0 if n==0 else -16 if reverse else 16)
                assert layout('G1',row[4],raw=copy)==standard[2*n]
                counter+=1
    # 仅在内存替换演习原件，缺值和错值分别报告，布局不读耗时规则。
    import types
    sample=read(W/'fixture.json')
    for value,status in [(None,'unverified'),(84.0,'conflict'),(True,'conflict'),(0,'conflict')]:
        changed=deepcopy(sample)
        if value is None:
            del changed['layouts']['G1']['outer_u']
        else:
            changed['layouts']['G1']['outer_u']=value
        trace={}
        blocked(layout,'G1',_fixture=changed,scan=trace)
        assert trace['events'][0]['status']==status
        assert layout('G1','short',_fixture=changed)==near
    altered=deepcopy(sample)
    del altered['rules']
    for fn,args in [(pair,(left,right)),(route,('G1',))]:
        local=types.FunctionType(fn.__code__,dict(fn.__globals__,read=lambda _:altered),argdefs=fn.__defaults__)
        local.__kwdefaults__=fn.__kwdefaults__
        trace={}
        if fn==pair:
            assert local(*args,raw=base,scan=trace)==16
            assert all('/rules' not in e['reads'] for e in trace['events'])
        else:
            blocked(local,*args,raw=base,scan=trace)
            assert trace['events'][0]['status']=='unverified'
    print('独立路线登记',seen,'组，配对缺证或相斥',counter,'组。词录缺失、布局错缺与无规则逐层核对')


def check_route_issues():
    """按题面手列字段和判据。逐项核问题、状态、独立数值、读取范围及恢复。"""
    import types
    from itertools import product
    base=origin()
    source=read(W/'fixture.json')
    trial=deepcopy(source)
    opened=[]
    def load_fixture(path):
        assert path==W/'fixture.json'
        opened.append(path)
        return trial
    def lesson(fn):
        local=types.FunctionType(fn.__code__,dict(fn.__globals__,read=load_fixture),argdefs=fn.__defaults__)
        local.__kwdefaults__=fn.__kwdefaults__
        return local
    ask=lesson(route)
    compare=lesson(pair)
    bad=dict(speed_u_per_s=0,party=3,preparation_ms=True,motion='fast',
             rounding='floor_ms',endpoint='exclusive',short_only_if_clear=False)
    # 每个必要字段分别给原值、撤值或相反原件，覆盖两版两路，查错的同时核字段定位。
    count=0
    for build,road in ROADS:
        fields=sorted(k for k in bad if road=='short' or k!='short_only_if_clear')
        for states in product(range(3),repeat=len(fields)):
            trial=dict(source,rules=source['rules'].copy())
            values=trial['rules']
            if road=='outer':
                values['short_only_if_clear']=None
            expect=[]
            for key,n in zip(fields,states):
                if n==0:
                    continue
                if n==1:
                    del values[key]
                else:
                    values[key]=bad[key]
                expect.append(dict(build=build,road=road,field='rules.'+key,source='/rules/'+key,
                                   status='conflict' if n==2 else 'unverified'))
            status='conflict' if 2 in states else 'unverified' if 1 in states else 'ok'
            scan={}
            opened.clear()
            try:
                course=ask(build,road,raw=base,scan=scan)
            except ValueError as error:
                assert status!='ok' and str(error)==status
            else:
                assert status=='ok' and course['rules']=={k:values[k] for k in fields}
            e,pos,member_read=scan['events']
            assert len(opened)==1 and e['status']==status and e['decision']['issues']==expect
            assert pos['status']==member_read['status']=='ok'
            saved=e['reads']['/rules']
            assert saved['fields']==fields and saved['value']=={k:values[k] for k in fields if k in values}
            count+=1

    for value,want in ((None,'unverified'),(False,'conflict'),([],'conflict'),('bad','conflict')):
        trial=dict(source,rules=value)
        scan={}
        blocked(ask,'G1',raw=base,scan=scan)
        event=scan['events'][0]
        assert event['decision']['issues']==[dict(field='rules',source='/rules',build='G1',
                                                  road='outer',status=want)]
    # 一组多处相反及欠缺。错型归属表、根和两端数值不能因缺件降为单一待核。
    left,right=layout('G1'),layout('G2')
    def details(scan):
        return [(i['build'],i['field'],i['status']) for i in scan['events'][0]['decision']['issues']]
    for root in (False,{'G1':[]}):
        trial=dict(source,layouts=root,unit=None,program='wrong')
        scan={}
        blocked(ask,'G1',raw=base,scan=scan)
        assert details(scan)==[('G1','layout.'+k,s) for k,s in
                [('program','conflict'),('structure','conflict'),('unit','unverified')]]
        assert all('/rules' not in e['reads'] for e in scan['events'])
    trial=deepcopy(source)
    del trial['layouts']['G1']['outer_u']
    trial['layouts']['G2']['outer_u']=False
    for a,b in ((left,right),(right,left)):
        scan={}
        opened.clear()
        assert compare(a,b,raw=base,scan=scan) is None and len(opened)==1
        assert details(scan)==[('G1','layout.distance','unverified'),('G2','layout.distance','conflict')]
    trial=source
    for key in ('routeMembers','routePairs'):
        raw=deepcopy(base)
        for rows in (None,[],False,{}):
            raw[key]=rows
            opened.clear()
            scan={}
            if key=='routeMembers':
                blocked(ask,'G1',raw=raw,scan=scan)
            else:
                assert compare(left,right,raw=raw,scan=scan) is None
            assert not opened
            assert details(scan)[0][2]==('unverified' if rows is None or rows==[] else 'conflict')
    raw=deepcopy(base)
    raw['routePairs'][0][2:]=['ms',None,'wrong']
    scan={}
    assert compare(left,right,raw=raw,scan=scan) is None and not opened
    assert details(scan)==[('G1+G2','pair.'+k,s) for k,s in
        [('program','unverified'),('role','conflict'),('unit','conflict')]]
    for key,field in (('routeMembers','member.locator'),('routePairs','pair.role')):
        for short_row in (False,True):
            raw=deepcopy(base)
            scan={}
            row=raw[key][0]
            if key=='routeMembers':
                if short_row:
                    del row['locator']
                else:
                    row['locator']=None
                assert member('G1',raw=raw,scan=scan) is None
            else:
                if short_row:
                    row.pop()
                else:
                    row[-1]=None
                assert compare(left,right,raw=raw,scan=scan) is None
            event=scan['events'][0]
            assert event['status']==('conflict' if short_row else 'unverified')
            assert any(i['field']==field and i['status']=='unverified' for i in event['decision']['issues'])
    raw=deepcopy(base)
    scan={}
    for value in ('ms',None,'hp'):
        row=raw['routePairs'][0].copy()
        row[2]=value
        raw['routePairs'].append(row)
    assert compare(left,right,raw=raw,scan=scan) is None and not opened
    assert [(i['source'],i['status']) for i in scan['events'][0]['decision']['issues']
            if i['field']=='pair.unit']==[('/routePairs/2/2','conflict'),
                ('/routePairs/3/2','unverified'),('/routePairs/4/2','conflict')]
    assert compare(left,right,raw=base)==16 and len(opened)==1
    assert ask('G1',raw=base)['distance']==84 and len(opened)==2
    print('规则原值、缺件、冲突逐字段组合',count,'组，另核错型目录、双侧独立值、惰性取件和恢复')


def check_route_bounds():
    """仅固定演习。先核是否真的有资格取规则，再核两项原值，耗时交给 B。"""
    import types
    from itertools import product
    raw=origin()
    src=read(W/'fixture.json')
    limit=9223372036854775807
    absent=object()
    values=[absent,None,False,True,'1',0.5,1.0,-1,0,1,2,84,limit-1,limit,limit+1,10**40]
    def install(row,key,value):
        if value is absent:
            del row[key]
        else:
            row[key]=value
    def verdict(v):
        if v is absent or v is None:
            return 'unverified'
        return 'ok' if type(v) is int and v in (1,2,84,limit-1,limit) else 'conflict'
    def local(fn):
        clone=types.FunctionType(fn.__code__,dict(fn.__globals__,read=lambda _:trial),argdefs=fn.__defaults__)
        clone.__kwdefaults__=fn.__kwdefaults__
        return clone
    ask=local(route)
    compare=local(pair)
    seen=allowed=0
    class Unreadable:
        def __deepcopy__(self,memo):
            raise AssertionError('invalid layout cannot start a rule read')
    for (build,road),d,s in product(ROADS,values,values):
        trial=deepcopy(src)
        install(trial['layouts'][build],road+'_u',d)
        install(trial['rules'],'speed_u_per_s',s)
        legal=verdict(d)=='ok'
        expected=verdict(s) if legal else verdict(d)
        if not legal:
            trial['rules']['motion']=Unreadable()
        trace={}
        try:
            item=ask(build,road,raw=raw,scan=trace)
        except ValueError as error:
            assert expected!='ok' and str(error)==expected
        else:
            assert expected=='ok' and item['distance']==d and item['rules']['speed_u_per_s']==s
        event,location,_=trace['events']
        ptr='/layouts/'+build+'/'+road+'_u'
        row=location['reads'][ptr]
        assert row['present']==(d is not absent) and row['value']==(None if d is absent else d)
        assert event['status']==expected and ('/rules' in event['reads'])==legal
        if legal:
            rule=event['reads']['/rules']['value']
            assert ('speed_u_per_s' in rule)==(s is not absent)
            assert rule.get('speed_u_per_s')==(None if s is absent else s)
            allowed+=1
        else:
            assert event['skipped']=={'/rules':'layout_not_verified'}
        diagnosis=event['decision']['issues']
        if expected=='ok':
            assert not diagnosis
        else:
            assert diagnosis==[dict(build=build,road=road,status=expected,
                field='rules.speed_u_per_s' if legal else 'layout.distance',
                source='/rules/speed_u_per_s' if legal else ptr)]
        seen+=1
    levels=0
    for build,road in ROADS:
        paths=['fixture.json#','/layouts','/layouts/'+build,'/layouts/'+build+'/'+road+'_u']
        # 父件不通时，后续各级只能记未查。容器内藏入不可复制项以验实际取用。
        for level,ptr in enumerate(paths):
            cases=[None,False,0,'bad',[Unreadable()]]
            if level:
                cases.append(absent)
            if level==3:
                cases.append({'other':Unreadable()})
            for bad in cases:
                if level:
                    trial=deepcopy(src)
                    trial['rules']=Unreadable()
                    container=(trial,trial['layouts'],trial['layouts'][build])[level-1]
                    install(container,ptr.rsplit('/',1)[1],bad)
                else:
                    trial=bad
                trace={}
                blocked(ask,build,road,raw=raw,scan=trace)
                event,loc,_=trace['events']
                key='layout.distance' if level==3 else 'layout.structure'
                issue=dict(build=build,road=road,field=key,source=ptr,status=verdict(bad))
                assert event['decision']['issues']==loc['decision']['issues']==[issue]
                assert '/rules' not in event['reads'] and event['skipped']['/rules']=='layout_not_verified'
                assert set(loc['reads'])==({ptr,'/unit','/program'} if level else {ptr})
                skipped=paths[level+1:] if level else paths[1:]+['/unit','/program']
                assert loc['skipped']=={p:'parent_unavailable' for p in skipped}
                r=loc['reads'][ptr]
                assert r['present']==(bad is not absent) and r['locator']==ptr
                if type(bad) in (dict,list):
                    assert 'value' not in r and r['raw_type']==('array' if type(bad) is list else 'object')
                else:
                    assert r['value']==(None if bad is absent else bad)
                levels+=1
    print('从演习原件到原格逐层止读',levels,'组，错型容器只核类型')
    trial=deepcopy(src)
    for road in ('outer','short'):
        for d1,d2 in ((1,limit),(limit,1),(limit,limit)):
            for build,d in (('G1',d1),('G2',d2)):
                trial['layouts'][build][road+'_u']=d
            left,right=(layout(b,road,raw=raw,_fixture=trial) for b in ('G1','G2'))
            assert compare(left,right,raw=raw)==d2-d1 and compare(right,left,raw=raw)==d1-d2
            bad=dict(left,distance=limit+1)
            trace={}
            assert compare(bad,right,raw=raw,scan=trace) is None
            assert len(trace['events'])==1 and not trace['events'][0]['reads']
    print('四支原距与速度交叉',seen,'组，进入相依规则',allowed,'组。另验两向极值差与错端值')


def check_routes():
    l,r=route('G1'),route('G2')
    a,b=layout('G1','short'),layout('G2','short')
    assert [l['distance'],r['distance'],a['distance'],b['distance']]==[84,100,36,36]
    assert [pair(l,r),pair(r,l),pair(a,b)]==[16,-16,0]
    assert pair(l,r,proven=False) is None and pair(l,r,proven=1) is None
    assert pair(l,dict(r,rules={'preparation_ms':6001}))==pair(l,layout('G2'))==16
    for bad in (dict(r,ref=ref('GameRule','outer2',2)),dict(r,distance=100.0),dict(r,unit='ms'),
                dict(r,ref=ref('GameRule','outer2',True)),dict(r,distance=84),dict(r,ref=ref('GameRule','ghost'))):
        assert pair(l,bad) is None
    # 临时拦截内部课堂取证，确保无关授权失效时根本不读那一件，退出即还原。
    seen=[]
    def spy(g,q,**sources):
        seen.append((g,q))
        require(q=='short','other branch')
        return layout(g,q,**sources)
    import types
    compare=types.FunctionType(pair.__code__,dict(pair.__globals__,layout=spy))
    compare.__kwdefaults__=pair.__kwdefaults__
    assert compare(a,r) is None and compare(l,r,proven=False) is None and not seen
    assert compare(a,b)==0 and seen==[('G1','short'),('G2','short')]
    print('距离差 +16 -16 0，改准备或去规则 +16，单查近路',seen)


def lineage_page(facts,*,reverse=False,size=1,cursor=None,authorized=True):
    """内部续读票，只演示固定视图分组。真实授权和不透明游标交 F。"""
    if type(size) is not int or not 1<=size<=100:
        return 'invalid_request',None,None
    if authorized is not True:
        return 'unavailable',None,None
    stamp=sha(canon([facts,reverse,size]))
    if cursor is not None:
        if type(cursor) is not tuple or len(cursor)!=2 or cursor[0]!=stamp:
            return 'refresh_scope',None,None
    status,body=diff(facts,reverse=reverse)
    if not body or 'facts' not in body:
        return status,body,None
    after=None if cursor is None else cursor[1]
    groups=body['facts']['changes']
    marks=[sha(canon(x)) for x in groups]
    if cursor is not None and (after not in marks or
            (marks.index(after)+1)%size or marks.index(after)+1==len(marks)):
        return 'refresh_scope',None,None
    start=0 if after is None else marks.index(after)+1
    end=min(start+size,len(groups))
    body['facts']['changes']=groups[start:end]
    return status,body,((stamp,marks[end-1]) if end<len(groups) else None)


def repair_assembly():
    spec=dictionary()
    base=assemble(cards(),spec)
    first=cards()
    for path,change,numbers in [('cfg','wood',{'08'}),('material','archive',set(KINDS)),
                                ('material','map',{'09'}),('material','edition',set(KINDS))]:
        new=deepcopy(first)
        new[path][change]=0 if change=='wood' else 'modified'
        actual=assemble(new,spec)
        assert {n for n in KINDS if actual['refs'][n]!=base['refs'][n]}==numbers
        assert assemble(new,spec)['refs']==actual['refs']
        assert all(actual['definitions'][n]['build']==actual['refs']['N03'] for n in KINDS if n!='N03')
        assert actual['stamp']!=base['stamp']
        blocked(assemble,new,spec,parent=base)
    first['cfg']['wood']=100
    assert assemble(first,spec)['refs']==base['refs'] and assemble(first,spec)['stamp']!=base['stamp']
    for mode in ['standard','event']:
        keys=[]
        for c in (cards(),team_cards()):
            bundle=assemble(c,spec,mode)
            step=bundle['definitions']['N04']['effect']
            keys.append(effect_key(step))
            for key in step:
                wrong=deepcopy(c)
                del wrong['local']['N04']['effect'][key]
                blocked(assemble,wrong,spec,mode)
                blocked(assemble,wrong,spec,mode,parent=bundle)
                blocked(effect_key,wrong['local']['N04']['effect'])
        assert keys==[('mark','personal','mark'),('mark','team','mark')]
    for invalid in [True,None,0,[],{},'','unregistered']:
        c=cards()
        c['local']['N04']['effect']['channel']=invalid
        blocked(assemble,c,spec)
    assert effect_key(assemble(cards(),spec,parent=base)['definitions']['N04']['effect'])==('mark','personal','mark')
    print('独立业务键分配，解锁两模式两通道，12 个效果字段逐撤')


def repair_maps():
    def ask(players=2,mode='standard',option=None,code='coast1',given='base',raw=None):
        return map_query(ref('Map',code),dict(mode=mode,players=players,option=option),given=given,raw=raw)
    # 逐个成员的许可入口。由原题登记的合法格逐项列出，未登记格不能组合。
    cells={('coast1','standard',2):[('small',80,80,100),('wide',96,80,160)],
           ('coast1','standard',3):[('wide',96,80,160)],
           ('coast1','standard',4):[('wide',96,80,160)],
           ('coast1','custom',2):[('c1',72,72,0)],
           ('coast1','custom',4):[('c4',120,96,240)],
           ('coast2','standard',2):[('small',88,88,120)],
           ('coast2','custom',2):[('c2',80,72,140)]}
    checks=0
    for code in ('coast1','coast2'):
        for mode in ('standard','custom'):
            for n in range(1,6):
                for choice in [None,'small','wide','c1','c2','c4','other']:
                    check=[dict(option=o,width=w,height=h,food=dict(value=v,unit='food',step=1))
                           for o,w,h,v in cells.get((code,mode,n),[]) if choice in (None,o)]
                    flag='choose_identity' if len(check)>1 else 'ok' if check else 'inapplicable'
                    expected=flag,{'facts':{'options':check}}
                    assert canon(ask(n,mode,choice,code))==canon(expected)
                    checks+=1
    assert ask(mode='custom',given='map_food_missing')==('unverified',{
        'facts':{'options':[dict(option='c1',width=72,height=72)]},'gap':'food'})
    assert ask(mode='custom',given='map_denied')==('unavailable',None)
    assert ask(mode='custom',given='typo')==('unavailable',None)
    for key in ['authorized_same_proof_restored','new_authorized_session_same_valid_snapshot']:
        assert ask(mode='custom',given=key)==ask(mode='custom')
    assert ask(mode='custom')[1]['facts']['options'][0]['food']['value']==0
    for invalid in [True,2.0,'2',0,-1,None]:
        assert ask(players=invalid)==('invalid_request',None)
    x=origin()
    x['maps']['coast1']['profiles'].pop()
    assert ask(4,'custom',raw=x)==('unverified',{'gap':'map_catalog'})
    assert ask(code='coast2',raw=x)[0]=='ok'
    y=origin()
    y['maps']['coast1']['profiles'][1][4]='small'
    assert ask(raw=y)[0]=='conflict'
    z=origin()
    z['maps']['coast1']['foodTotal'].pop('s')
    assert ask(option='small',raw=z)[0]=='unverified' and ask(option='wide',raw=z)[0]=='ok'
    assert ask(option='small')[0]=='ok'
    # 授权先于材料访问。坏尺寸与明确错开的模式、人数、指定选项独立。
    assert ask(raw={},given='map_denied')==('unavailable',None)
    bad=origin()
    bad['maps']['coast1']['profiles'][0][5]=0
    assert ask(raw=bad)[0]=='conflict'
    for players,mode,option in [(2,'standard','wide'),(3,'standard',None),(2,'custom',None)]:
        assert ask(players,mode,option,raw=bad)==ask(players,mode,option)
    bad['maps']['coast1']['profiles'][0][1]=None
    assert ask(mode='custom',raw=bad)[0]=='unverified'
    print('海岸两包联合筛选',checks,'自定义零、缺录、撤权、重查及独立分支')

    for b,term,types in [('G1','转运',['Technology','UnitType']),('G2','斥候',['Technology','UnitType']),
                         ('G1','弓手',['UnitType']),('G1','箭楼',['BuildingType']),
                         ('G1','外圈',['GameRule']),('G1','海岸',['Map','Map'])]:
        members=search(b,term)
        assert [m['kind'] for m in members]==types
        for m in members:
            status,data=definition(b,term,m)
            assert status=='ok' and 'standard' in data['facts']['modes']
            denied=[(m['kind'],m['id'],1)]
            assert definition(b,term,m,revoked=denied)==('unavailable',None)
            assert definition(b,term,m)==(status,data)
    r=ref('GameRule','outer1')
    assert all(definition('G1',term,r)[0]=='ok' for term in ['outer',' 外路 ','外圈'])
    assert definition('G1','外圈',r,revoked=[('Relation','outerAlias',1)])==('unavailable',None)
    assert definition('G1','外路',r,revoked=[('Relation','outerAlias',1)])[0]=='ok'
    assert definition('G1','外圈',r,mode='custom')==('unavailable',None)
    assert search('G1','外圈',mode='custom')==[]
    assert search('G1','海岸',mode='custom')==search('G1','海岸')
    assert definition('G1','outer',r,language='en')[0]=='unverified'


def repair_rename():
    import types
    raw=origin()
    t,u=ref('Technology','t1'),ref('UnitType','u2')
    assert search('G2','斥候',revoked=[('UnitType','u1',1)])==[t]
    changes=[
        ('conflict',lambda x:x['edges'].extend(x['edges'][:])),
        ('conflict',lambda x:x['titleProof'].extend(x['titleProof'][:])),
        ('conflict',lambda x:x['titleProof'].append(['u1','u2','异名','先遣'])),
        ('conflict',lambda x:x['titleProof'].append(['u1','u2','斥候','异名'])),
        ('unverified',lambda x:x['edges'].clear()),
        ('unverified',lambda x:x['titleProof'].clear()),
        ('unverified',lambda x:x['domains'].clear())]
    for s,i in enumerate(['u1','u2']):
        changes.extend([
            ('unverified',lambda x,s=s,i=i:x['released'][s].remove(i)),
            ('conflict',lambda x,s=s,i=i:x['released'][s].append(i)),
            ('conflict',lambda x,s=s,i=i:x['auditedNoPeer'][s].append(i)),
            ('unverified',lambda x,i=i:x['titles'].pop(i))])
    for expected,alter in changes:
        source=deepcopy(raw)
        x=source['units']
        alter(x)
        for swap in (False,True):
            assert diff(x,reverse=swap)[0]==expected
        status,data=parallel_terms(x)
        assert status in (expected,'unavailable') and 'derived' not in (data or {})
        assert not verified_rename(x,'u1','u2','斥候','先遣')
        scope=dict(search.__globals__,origin=lambda:source)
        for fn in (search,definition):
            local=types.FunctionType(fn.__code__,scope,argdefs=fn.__defaults__)
            local.__kwdefaults__=fn.__kwdefaults__
            scope[fn.__name__]=local
        assert scope['search']('G2','斥候')==[t]
        assert scope['definition']('G2','斥候',u)==('unavailable',None)
        assert scope['definition']('G2','斥候',t)[0]=='ok'
        assert scope['definition']('G2','先遣',u)[0]=='ok'
        assert search('G2','斥候')==[t,u] and definition('G2','斥候',u)[0]=='ok'
    print('更名源件逐撤及冲突',len(changes),'双向，旧称拒读，原词独立，重授可查')


def repair_lineage():
    raw=origin()
    checks=0
    for name in ['split','merge']:
        pure=raw[name]
        for edge in [0,1]:
            a,b,role=pure['edges'][edge]
            peer=pure['edges'][1-edge]
            for removed in ('edge','left domain','right domain','all domains'):
                part=deepcopy(pure)
                if removed=='edge':
                    part['edges'].pop(edge)
                elif removed=='all domains':
                    del part['domains']
                else:
                    part['domains'][a if removed=='left domain' else b].remove(role)
                queries=[None]+[dict(side=s,member=ref('UnitType',i))
                                for s,ids in enumerate(part['released']) for i in ids]
                for focus in queries:
                    for swap in (False,True):
                        flag,data=diff(part,focus,reverse=swap)
                        assert flag=='unverified' and data['gap']=='lineage_unproven'
                        groups=data['facts']['changes']
                        assert groups and all(g['change']=='unpaired' for g in groups)
                        assert diff(pure,focus,reverse=swap)[0]=='ok'
                        checks+=1
                assert local_delta(part,a,b,role) is None
                if removed!='all domains':
                    assert local_delta(part,*peer)==local_delta(pure,*peer)
                # 将另一组真实有据更名与受损组并入一份查询，按组翻页。
                both=deepcopy(raw['units'])
                for key in ['released','expected']:
                    for side in [0,1]:
                        both[key][side].extend(part[key][side])
                both['edges'].extend(part['edges'])
                both['domains'].update(part.get('domains',{}))
                both['titles'].update(part['titles'])
                for swap in (False,True):
                    status,data=diff(both,reverse=swap)
                    assert status=='unverified'
                    paged=[]
                    cursor=None
                    while True:
                        got,page,cursor=lineage_page(both,reverse=swap,cursor=cursor)
                        assert got==status and len(page['facts']['changes'])==1
                        paged.extend(page['facts']['changes'])
                        if cursor is None:
                            break
                        assert lineage_page(pure,reverse=swap,cursor=cursor)[0]=='refresh_scope'
                    assert paged==data['facts']['changes']
                    labels=[item['change'] for item in data['facts']['changes']]
                    assert sorted(set(labels))==['added','removed','renamed','unpaired']
                    assert labels.count('renamed')==1
                    assert diff(both,dict(side=0,member=ref('UnitType','u1')),reverse=swap)[0]=='ok'
    x=raw['units']
    assert parallel_terms()[1]['derived']['delta']==dict(value=5,unit='hp',step=1)
    for key in ('edges','titleProof','domains'):
        changed=deepcopy(x)
        changed[key].clear()
        status,d=parallel_terms(changed)
        assert status=='unverified' and 'derived' not in d
        assert not verified_rename(changed,'u1','u2','斥候','先遣')
    for key,bad in [('mode','custom'),('age','late'),('upgrade',True),('build','G1'),('hp',None)]:
        changed=deepcopy(x)
        changed['stats']['u2'][key]=bad
        status,d=parallel_terms(changed)
        assert status=='unverified' and 'right' not in d['facts'] and 'derived' not in d
    print('拆并移交撤件两向及焦点',checks,'相邻组独立，更名净差 +5 仅限端点')


def check_conflict_scope():
    import types
    seed=origin()
    source=seed['units']
    focus=[dict(side=s,member=ref('UnitType',code))
           for s,ids in enumerate(source['released']) for code in ids]
    checks=0
    def names(row):
        return {r['id'] for r in row['left']+row['right']}
    # 两个确定相互独立的子问题。列出按组预期，不用完整报告生成判据。
    for pair in ('good','no_proof','duplicate','ambiguous'):
        for absent in ('checked','missing_left','contradicted','dangling'):
            raw=deepcopy(seed)
            x=raw['units']
            left=right=target='ok'
            if pair=='no_proof':
                x['titleProof'].clear()
                target='unverified'
            elif pair=='duplicate':
                x['titleProof']*=2
                target='conflict'
            elif pair=='ambiguous':
                x['edges']*=2
                target='conflict'
            if absent=='contradicted':
                x['edges'].append(['old','new','all'])
                left=right='conflict'
            elif absent=='missing_left':
                x['auditedNoPeer'][0].remove('old')
                left='unverified'
            elif absent=='dangling':
                x['edges'].append(['old','not_published','all'])
                left='unverified'
            valid=target=='ok'
            scope=dict(search.__globals__,origin=lambda:raw)
            query=types.FunctionType(search.__code__,scope,argdefs=search.__defaults__)
            query.__kwdefaults__=search.__kwdefaults__
            assert [m['id'] for m in query('G2','斥候')]==(['t1','u2'] if valid else ['t1'])
            assert query('G2','先遣')==[ref('UnitType','u2')]
            assert verified_rename(x,'u1','u2','斥候','先遣')==valid
            status,terms=parallel_terms(x)
            assert status==target
            if valid:
                assert terms['derived']['delta']['value']==5
            else:
                assert 'derived' not in terms and terms['facts']['names']==['斥候','先遣']
            states={'old':left,'new':right,'u1':target,'u2':target}
            whole=max(states.values(),key=('ok','unverified','conflict').index)
            for flip in (False,True):
                status,body=diff(x,reverse=flip)
                assert status==whole
                if 'conflict' in states.values() and 'unverified' in states.values():
                    assert 'lineage_conflict' in body['gap'] and type(body['gap']) is list
                labels={'u1':'renamed','u2':'renamed',
                        'old':'added' if flip else 'removed',
                        'new':'removed' if flip else 'added'}
                groups=body['facts']['changes']
                assert sorted(v for g in groups for v in names(g))==sorted(states)
                for q in focus:
                    v=q['member']['id']
                    flag,item=diff(x,q,reverse=flip)
                    assert flag==states[v]
                    row,=item['facts']['changes']
                    assert row in groups and v in names(row)
                    assert row['change']==(labels[v] if flag=='ok' else 'unpaired')
                    assert q['member'] in row[['left','right'][q['side']^int(flip)]]
                    assert diff(source,q,reverse=flip)[0]=='ok'
                    checks+=1
                for size in (1,2):
                    paged=[]
                    cursor=None
                    while True:
                        flag,item,cursor=lineage_page(x,reverse=flip,size=size,cursor=cursor)
                        assert flag==whole and item.get('gap')==body.get('gap')
                        paged.extend(item['facts']['changes'])
                        if not cursor:
                            break
                        assert lineage_page(x,reverse=not flip,size=size,cursor=cursor)[0]=='refresh_scope'
                        if x!=source:
                            assert lineage_page(source,reverse=flip,size=size,cursor=cursor)[0]=='refresh_scope'
                        assert lineage_page(None,size=size,cursor=cursor,authorized=False)==('unavailable',None,None)
                    assert paged==groups
    assert parallel_terms(source)[1]['derived']['delta']['value']==5
    # 证据归属不清时不能推出无关。两端明确但都不在名册的悬边仍是全册缺口。
    for entry in ([None,'new','all'],['old',None,'all'],[],['u1','new','all']):
        x=deepcopy(source)
        x['edges'].append(entry)
        assert diff(x,focus[1])[0]!='ok' and 'derived' not in parallel_terms(x)[1]
        assert not verified_rename(x,'u1','u2','斥候','先遣')
    x=deepcopy(source)
    x['edges'].append(['absent-left','absent-right','all'])
    assert diff(x)[0]=='unverified' and all(diff(x,q)[0]=='ok' for q in focus)
    assert diff(None,focus[1],authorized=False)==parallel_terms(None,authorized=False)==('unavailable',None)
    assert not verified_rename(None,'u1','u2','斥候','先遣',authorized=False)
    for s,ids in enumerate(source['released']):
        x=deepcopy(source)
        x['released'][s].append(ids[1])
        assert diff(x)[0]=='conflict'
        assert all(diff(x,q)[0]=='ok' for q in (focus[0],focus[2]))
        assert parallel_terms(x)[0]=='conflict'
        x['expected'][s]=None
        assert diff(x,focus[2*(1-s)])[0]=='unverified'
        assert diff(x,focus[2*s])[0]=='ok'
    # 实际互换两册要连同 06 方向、原名凭据与焦点一起交换。
    turned=deepcopy(source)
    for key in ('released','expected','auditedNoPeer'):
        turned[key].reverse()
    turned['edges']=[[r,l,d] for l,r,d in source['edges']]
    turned['titleProof']=[[r,l,b,a] for l,r,a,b in source['titleProof']]
    assert diff(turned)==diff(source,reverse=True)
    for q in focus:
        assert diff(turned,q)[0]=='unavailable'
        assert diff(turned,dict(q,side=1-q['side']))==diff(source,q,reverse=True)
    # 左侧另有一项真正有据的更名，不能替代原指定右端。
    x=deepcopy(source)
    for field in ('released','expected'):
        x[field][1].append('third')
    x['edges'][0][1]=x['titleProof'][0][1]='third'
    x['titles']['third']='先遣'
    x['domains']['third']=['all']
    assert diff(x,focus[1])[0]=='ok' and parallel_terms(x)[0]=='unverified'
    # 海陆各自核实。海用重复不能阻断陆用，范围不明不得给任一差。
    for name in ('split','merge'):
        original=seed[name]
        for i in [0,1]:
            x=deepcopy(original)
            x['edges'].append(x['edges'][i])
            edge=x['edges'][i]
            peer=x['edges'][1-i]
            assert diff(x)[0]=='conflict' and local_delta(x,*edge) is None
            assert local_delta(x,*peer)==local_delta(original,*peer)
            assert local_delta(None,*peer,authorized=False) is None
            x['edges'][-1]=[None,None,edge[2]]
            assert local_delta(x,*edge) is None and local_delta(x,*peer)==local_delta(original,*peer)
            x['edges'][-1]=[None,None,None]
            assert local_delta(x,*edge) is None and local_delta(x,*peer) is None
    print('两组四态交叉，正反点查',checks,'全册与两种分页，未知涉及范围、无权、错对端与局部恢复')


def check_mode_rows():
    """按实际原登记构造相邻行。每格核检索、所选首版、地图取件及各自定位。"""
    base=origin()
    shared=base['words']['G1'][5]
    a,b=ref('Map','coast1'),ref('Map','coast2')
    standard=dict(shared,modes=['standard'],meaning='两种标准尺寸')
    custom=dict(shared,modes=['custom'],meaning='按人数指定自定义尺寸')
    cases=[
        ([shared],0,0),([standard,custom],0,1),([custom,standard],1,0),
        ([standard,standard,custom],None,2),([custom,standard,custom],1,None),
        ([standard,shared],None,1),([custom,shared],1,None),
        ([standard],0,None),([custom],None,0),([],None,None)]
    # 不具本题身份的行不能取代或否认合法行。两种相对行序都试。
    outside=[None,{},[],dict(shared,kind='Technology'),dict(shared,build='G2'),
             {k:v for k,v in shared.items() if k!='revision'}]
    outside.extend(dict(shared,revision=v,meaning='错代') for v in (True,1.0,'1',0,2))
    outside.extend(dict(shared,modes=v) for v in
                   (None,[],True,'standard',{},['standard','standard'],['custom','bad'],['bad'],[{}]))
    for bad in outside:
        cases.extend([([bad,shared],1,1),([shared,bad],0,0),([bad],None,None)])
    # 身份同域而内容欠缺或不一致时，该域无法签唯一可用的释义。
    for bad in [dict(standard,meaning=x) for x in (None,5,[],True,' ')] + [
            dict(standard,code='other'),dict(standard,language='en'),dict(standard,name='错词'),
            {k:v for k,v in standard.items() if k!='meaning'}]:
        cases.extend([([bad,custom],None,1),([standard,custom,bad],None,1)])
    total=0
    for rows,left,right in cases:
        raw=deepcopy(base)
        raw['words']['G1'][5:6]=deepcopy(rows)
        for mode,index,expected in [('standard',left,[0,1]),('custom',right,[2])]:
            scan={}
            ok=index is not None
            assert search('G1','海岸','Map',mode=mode,raw=raw,scan=scan)==([a,b] if ok else [b])
            status,d=definition('G1','coast',a,mode=mode,raw=raw,scan=scan)
            setting=dict(mode=mode,players=2,option=None)
            s,v=map_query(a,setting,raw=raw,scan=scan)
            total+=1
            if not ok:
                assert (status,d,s,v)==('unavailable',None,'unavailable',None)
                continue
            entry=rows[index]
            ptr='/words/G1/'+str(5+index)
            assert (status,d)==('ok',dict(facts={k:entry[k] for k in ('code','name','modes','meaning')}))
            assert s==('ok' if mode=='custom' else 'choose_identity')
            assert len(v['facts']['options'])==len(expected)
            assert len(scan['events'])==5
            for e in scan['events']:
                assert e['reads'][ptr]['value']==entry
                decision=e['decision']
                if e['op']=='search':
                    selected,=[q for q in decision['selected'] if q['ref']==a]
                    assert selected['word']==ptr and selected['vocabulary']=='/vocabulary/5'
                else:
                    assert decision['word']==ptr
                if e['op']=='map_query':
                    assert decision['profiles']==['/maps/coast1/profiles/'+str(n) for n in expected]
    for invalid in [None,True,[],'','unknown']:
        blocked(search,'G1','海岸',mode=invalid)
        blocked(definition,'G1','海岸',a,mode=invalid)
        assert map_query(a,dict(setting,mode=invalid))[0]=='invalid_request'
    for bad in (None,[],['G1'],['G1','Map','coast1'],['G1','Map','coast1','coast','en','海岸']):
        raw=deepcopy(base)
        raw['vocabulary'][5]=bad
        assert search('G1','coast',raw=raw)==[b]
        assert definition('G1','海岸',a,raw=raw)[0]=='unavailable'
        assert map_query(a,setting,raw=raw)[0]=='unavailable'
    raw=deepcopy(base)
    raw['words']['G1'][5]['code']=raw['vocabulary'][5][3]='coast-new'
    assert search('G1','coast',raw=raw)==[b] and search('G1','coast-new',raw=raw)==[a]
    assert map_query(a,setting,raw=raw)[0]=='ok'
    assert map_query(a,setting,raw=raw,revoked=[('Map','coast1',1)])[0]=='unavailable'
    assert definition('G1','coast-new',a,raw=raw,language='en')==(
        'unverified',{'facts':{'code':'coast-new','modes':['standard','custom']},'gap':'language'})
    assert not search('G1','海岸',raw=raw,language='en')
    for build,k,id_,pos,current,other in [
            ('G1','GameRule','outer1',3,'外路','外圈'),('G2','UnitType','u2',3,'先遣','斥候')]:
        for links in (None,'/aliases/0','/commonAliases/0',{},['/aliases/9'],['/aliases/0']):
            raw=deepcopy(base)
            raw['words'][build][pos]['aliases']=links
            assert not search(build,other,k,raw=raw)
            assert definition(build,current,ref(k,id_),raw=raw)[0]=='ok'
    assert origin()==base
    print('逐模式检索、释义和配置',total,'格，另核错型、改码、许可、语言与别名')


def check_name_inputs():
    """先列身份、属性和词条各自的预期，另在未点名的输入上逐侧破坏与恢复。"""
    from itertools import product
    facts=origin()['units']
    ambiguous={'name_'+x for x in ('left right stat stat_right title title_right '
                                    'repeat disagree mixed').split()}
    absent={'name_'+x for x in 'missing mapping_denied homonym unscoped'.split()}
    lexical={'name_alias','name_index','name_word'}
    t,u=ref('Technology','t1'),ref('UnitType','u2')
    for given in sorted(NAME_CASES):
        raw=name_fixture(given)
        x=raw['units']
        expect='conflict' if given in ambiguous else 'unverified' if given in absent else 'ok'
        target='unverified' if given=='name_no_stat' else expect
        current=given in ('name_continued','name_homonym')
        has_unit=current or expect=='ok' and given not in lexical
        trace={}
        flag,answer=parallel_terms(x,scan=trace)
        assert flag==target
        assert answer['facts']['left']['value']==30
        assert ('right' in answer['facts'])==(given not in ('name_no_stat','name_mixed'))
        if given=='name_mixed':
            assert answer['gap']==['mapping','profile']
        if flag=='ok':
            kind='continued' if current else 'renamed'
            assert answer['derived']==dict(mapping=kind,delta=dict(value=5,unit='hp',step=1))
        else:
            assert 'derived' not in answer
        assert [e['op'] for e in trace['events']]==['parallel_terms','diff','diff']
        for ev in trace['events'][1:]:
            p='/units/titleProof'
            if given=='name_mapping_denied':
                assert ev['skipped'][p]=='not_authorized' and p not in ev['reads']
            else:
                assert ev['reads'][p]['value']==x['titleProof']
            assert 'hp' not in ev['reads']['/units/stats/u1']['value']
        for reverse in [False,True]:
            status,body=catalog(given,raw=raw,reverse=reverse)
            assert status==expect
            if given=='name_mixed':
                assert body['gap']==['lineage_conflict','lineage_unproven']
            for side,rows in enumerate(x['released']):
                for i in rows:
                    focus=dict(side=side,member=ref('UnitType',i))
                    needed=expect if i in ('u1','u2') or (given=='name_unscoped' and i=='old') else 'ok'
                    assert diff(x,focus,reverse=reverse)[0]==needed
                    assert diff(x,focus,reverse=reverse,authorized=False)==('unavailable',None)
            chunks=[]
            token=None
            while True:
                mark,item,token=lineage_page(x,size=1,cursor=token,reverse=reverse)
                assert mark==expect
                chunks.extend(item['facts']['changes'])
                if token is None:
                    break
                if x!=facts:
                    assert lineage_page(facts,reverse=reverse,cursor=token)[0]=='refresh_scope'
            assert chunks==body['facts']['changes']
        assert search('G2','斥候',raw=raw)==([t,u] if has_unit else [t])
        assert search('G2','斥候',raw=raw,revoked=[('Relation','rename',1)])==([t,u] if current else [t])
        assert definition('G2','斥候',u,raw=raw)[0]==('ok' if has_unit else 'unavailable')
        assert definition('G2','斥候',dict(u,revision=2),raw=raw)==('unavailable',None)
        assert search('G2','斥候')==[t,u]
    blocked(name_fixture,'name_typo')
    blocked(catalog,'name_typo')
    seen=0
    # 同一侧两件明确相反。撤去第三件、另一侧端点或旁支证据也不能消除已有冲突。
    for side,removed,bad,context in product((0,1),range(3),range(2),
                        ('full','no_id','no_other_name','no_domains','no_edge','no_hp')):
        x=deepcopy(facts)
        i,other=('u1','u2')[::1 if side==0 else -1]
        row=x['titleProof'][0]
        cells=[(row,side+2),(x['titles'],i),(x['stats'][i],'name')]
        table,key=cells.pop(removed)
        if table is row:
            table[key]=None
        else:
            del table[key]
        table,key=cells[bad]
        table[key]='异名'
        if context=='no_id':
            row[1-side]=None
        elif context=='no_other_name':
            row[3-side]=None
        elif context=='no_domains':
            x['domains'].clear()
        elif context=='no_edge':
            x['edges'].clear()
        elif context=='no_hp':
            del x['stats'][other]['hp']
        for reverse in (False,True):
            status,d=diff(x,dict(side=side,member=ref('UnitType',i)),reverse=reverse)
            assert status=='conflict' and 'lineage_conflict' in d['gap']
        status,d=parallel_terms(x)
        assert status=='conflict' and 'derived' not in d
        if context=='no_hp':
            assert d['gap']==['mapping','profile']
        seen+=1
    for pos in (0,1):
        i=('u1','u2')[pos]
        x=deepcopy(facts)
        x['edges'].clear()
        x.pop('titleProof')
        x['stats'][i]['name']='异名'
        assert parallel_terms(x)[0]=='conflict'
        for field,value in [('age','late'),('upgrade',True),('mode','custom'),('build','other'),('revision',2)]:
            y=deepcopy(facts)
            y['stats'][i].update({field:value,'name':'异名'})
            assert diff(y)[0]=='ok' and parallel_terms(y)[0]=='unverified'
    scan={}
    assert parallel_terms(None,authorized=False,scan=scan)==('unavailable',None) and not scan
    q=origin()
    q['units'].pop('titleProof')
    assert not search('G2','斥候','UnitType',raw=q,scan=scan)
    check,=[ev for ev in scan['events'] if ev['op']=='diff' and ev['selector']['focus']['side']==0]
    assert not check['reads']['/units/titleProof']['present']
    print('原名、词条及数差',len(NAME_CASES),'种环境，逐侧两证相斥',seen,'组，另验异域和失权')


if __name__=='__main__':
    validate_refs()
    check_fit()
    check_config()
    check_lexicon()
    check_catalog()
    check_routes()
    check_route_registration()
    check_route_issues()
    check_route_bounds()
    repair_maps()
    repair_lineage()
    repair_rename()
    repair_assembly()
    check_conflict_scope()
    check_name_inputs()
    check_mode_rows()
