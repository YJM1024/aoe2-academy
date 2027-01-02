"""教学报文，从题内依据重组四类投影，按顺序比较授权变化与实际可读内容。
入参为已解码的请求、服务注入的已核授权、源目录的完整基准和当前有效的订正版号。
本脚本只演算教学样本的投影，不能作生产网关或实际身份凭证。"""
from pathlib import Path
from copy import deepcopy
import json
p=Path(__file__).resolve().parent
def read(f):return json.loads((p/f).read_text())
PARTS={
    'action':(('ordered_ms','accepted_ms','started_ms','coverage_closed_ms'),
              ('E08.query','E08.order','E08.accept','E08.start')),
    'result':(('arrived_ms',),('E08.arrive',)),
    'global':(('blocked_ms','confirmed_ms','breach_ms'),('E07.block','E07.receipt','E09.breach'))}
def transfer(auth,body,fact,latest,seen):
    raw=body if type(body) is dict else {}
    tag=raw.get('key')
    valid_string=lambda v:type(v) is str and bool(v.strip())
    def error(code):return {'key':tag if valid_string(tag) else None,'code':code}
    if (auth.get('tenant'),auth.get('subject'),auth.get('purpose'))!=('demo','research-service','study') or type(auth.get('epoch')) is not int or auth['epoch']<1:return error('DENIED')
    if not auth.get('scope') or ('use' in raw and raw['use']!=auth['purpose']):return error('DENIED')
    part=raw.get('part')
    if part in ('prefix',*PARTS) and 'observed-'+part not in auth['scope']:return error('DENIED')
    required=set('key wire study actor match task_root question build fact branch part use source window'.split())
    if (set(raw)!=required or not all(valid_string(raw[k]) for k in required-{'window'})
            or type(raw['window']) is not int or raw['window']<=0
            or part not in ('prefix',*PARTS) or raw['wire']!='09-transfer/1'
            or raw['branch']!='observed' or raw['study']!='R-FERRY'):
        return error('BAD_REQUEST')
    key=(auth['tenant'],body['study'],auth['subject'],auth['epoch'],body['key'])
    if key in seen and seen[key]!=body:return error('KEY_CONFLICT')
    if (body['actor'],body['match'],body['task_root'],body['question'],body['source'],body['window'])!=(fact['actor'],fact['match'],fact['task_root'],fact['question'],'a',1):
        return error('AMBIGUOUS')
    if latest not in ('F1','F1-withdraw') or body['fact']!=latest or body['build']!=fact['build'] or fact['revisions'][0]!='F1' or fact['scope']!='synthetic-only' or fact['branch']!='observed':return error('VERSION_CONFLICT')
    row={k:deepcopy(fact[k]) for k in ['task_root','question','members','clock']}
    row['subject']=body['actor']
    gaps=[]
    if part=='prefix':
        keep=('goal_ms','deadline_ms','inclusive','delivered_ms','release_ms','route','travel_ms','guaranteed')
        group='prior'
        atoms=['E06.a','E06.b','E06.c','E06.d']
    else:
        keep,atoms=PARTS[part]
        group='after'
        atoms=list(atoms)
    # 本演算器仅接受题内登记过的单一基准及指定的派生订正。
    # 不允许把审计字段、额外证据或未经核定的新值混入受限响应。
    baseline=read('bridge.json')
    shared=('scope','branch','clock','match','build','actor','revisions','task_root','question','members')
    if any(fact.get(k)!=baseline[k] for k in shared) or any(type(fact[group].get(k)) is not type(baseline[group][k]) or fact[group].get(k)!=baseline[group][k] for k in keep):
        return error('VERSION_CONFLICT')
    row[group]={k:deepcopy(fact[group][k]) for k in keep}
    row[group]['evidence']=atoms
    if latest=='F1-withdraw' and part=='prefix':
        row[group]['delivered_ms']=None
        atoms.remove('E06.d')
        gaps=['earliest_delivery']
    seen[key]=dict(body)
    return dict(code='PARTIAL' if gaps else 'OK',key=body['key'],epoch=auth['epoch'],
                edition=body['match']+'/'+latest,part=part,row=row,gaps=gaps)
def main():
    f=read('bridge.json');d=read('outbound.json'); seen={}
    latest='F1'
    for s,delta,code in d['cases']:
        b=dict(d['request'],**delta)
        if b['key']=='q7': latest='F1-withdraw'
        got=transfer(d['sessions'][s],b,f,latest,seen)
        assert got['code']==code
        if b['part']=='prefix':assert not any(x in json.dumps(got) for x in ('seen_ms','1510000','confirmed_ms','started_ms','arrived_ms','breach_ms'))
        if code=='OK':
            expect=dict(d['response' if b['part']=='prefix' else b['part']],edition=b['match']+'/'+latest,epoch=d['sessions'][s]['epoch'],key=b['key'])
            assert got==expect
        elif code=='PARTIAL':
            assert got['edition']=='FG-01/F1-withdraw' and got['gaps']==['earliest_delivery']
            assert got['row']['prior']['delivered_ms'] is None and 'E06.d' not in got['row']['prior']['evidence']
        else:assert got==dict(code=code,key=b['key'])
        print(s,b['key'],b['part'],code)
    assert len(seen)==9
    for s in ('s1','s3'):
        assert transfer(d['sessions'][s],d['request'],f,latest,seen)['code']=='VERSION_CONFLICT'
    assert len(seen)==9
    print('stale replay after withdrawal refused')
    from itertools import combinations
    for size in range(5):
        for scopes in combinations(d['sessions']['s1']['scope'],size):
            auth=dict(d['sessions']['s1'],scope=list(scopes))
            for part in ('prefix',*PARTS):
                got=transfer(auth,dict(d['request'],part=part),f,'F1',{})
                if 'observed-'+part not in scopes:
                    assert got==dict(code='DENIED',key='q1')
                else:
                    expected=d['response' if part=='prefix' else part]
                    assert got==dict(expected,key='q1')
    print('16 permission sets x 4 parts OK')
    bad=[dict(d['request'],**{k:v}) for k,v in [('wire','wrong'),('extra',3),('window',True),('window',1.0),('window',0),('key',''),('key',[]),('part','other')]]
    bad.extend({k:v for k,v in d['request'].items() if k!=missing} for missing in d['request'])
    for body in bad:
        test={}
        out=transfer(d['sessions']['s1'],body,f,'F1',test)
        assert out['code']=='BAD_REQUEST' and set(out)=={'key','code'} and not test
    print(len(bad),'malformed envelopes refused')
    for field in ('subject','tenant','purpose','epoch'):
        auth=dict(d['sessions']['s1'],**{field:'wrong'})
        assert transfer(auth,d['request'],f,'F1',{})==dict(code='DENIED',key='q1')
    for field in ('branch','clock','scope'):
        assert transfer(d['sessions']['s1'],d['request'],dict(f,**{field:'wrong'}),'F1',{})['code']=='VERSION_CONFLICT'
    hidden=deepcopy(f)
    hidden['prior']['extra']='outcome'
    assert transfer(d['sessions']['s1'],d['request'],hidden,'F1',{})==d['response']
    print('4 authority, 3 source, 1 extra-field test OK')
if __name__=='__main__':main()
