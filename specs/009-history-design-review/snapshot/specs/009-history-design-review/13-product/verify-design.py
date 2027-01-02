"""从正式交接包校验历史义务、验例、证据和三树索引。无外部服务或写入。"""
from pathlib import Path
N=Path(__file__).resolve().parent
import hashlib,sys,re,collections,runpy
M=runpy.run_path(str(N/'13D1-map.py'))
read=M['read']
entries=M['entries']
sha=M['sha']
location=M['location']
hit=M['hit']
columns='义务ID,协作,核心页,设计定位,适用验例,代表树点,证据定位,本次核得,未验与交出'.split(',')
H=read(N/'basis.csv')
parts={r['责任'] for r in H}
pages={x['历史页号'] for x in read(N/'ownership-pages.csv')}
points={x['点编号'] for x in read(N/'ownership.csv')}
cases={x['id']:x for x in read(N/'acceptance.csv')}
def atoms(r,k):
    v=entries(r[k])
    assert len(v)==len(set(v)) and r[k]==(' '.join(v) or '-'),(k,v)
    return v
def review(x,r):
    assert r['义务ID']==x['义务ID']
    assert set(atoms(r,'协作'))<=parts-{x['责任']},r['协作']
    assert set(atoms(r,'核心页'))<=pages,r['核心页']
    assert set(atoms(r,'代表树点'))<=points,r['代表树点']
    codes=set(atoms(r,'适用验例'))
    assert codes<=cases.keys(),codes-cases.keys()
    assert all(v.strip()==v and '\n' not in v for v in r.values())
    for k in ('设计定位','证据定位','本次核得','未验与交出'):
        assert r[k]!='-',k
    for v in atoms(r,'设计定位'):location(v)
    seen=set()
    for v in atoms(r,'证据定位'):
        if re.fullmatch(r'[a-z]+-\d+#\d+',v):
            w,item=hit(v)
            assert item['id'] in codes,(v,item['id'])
            seen.add((w,item["id"]))
        else:location(v)
    for cid in codes:
        if cases[cid]['level']=='操作':
            assert {('390',cid),('1440',cid)}<=seen,(r['义务ID'],cid)

D9='f56094ffa1b5f61cf55ec7a05540754207bf30ca71206a82990237915047dcfc'
def check_source():
    source=read(N/'13D1-base.csv')+read(N/'delivery-base.csv')
    tab={v['包内路径']:v['SHA256'] for v in source}
    assert len(tab)==len(source)==919
    assert hashlib.sha256(''.join(f'{h}  {k}\n' for k,h in sorted(tab.items())).encode()).hexdigest()==D9
    for k,h in tab.items():
        p=(N.parents[2]/k).resolve()
        assert N.parents[2] in p.parents and sha(p)==h,p
    assert all((N/f'13{p}.md').is_file() for p in parts)

# 跨题补充的只是共用判据或输入关系，原点证据严格按分级表。
related={
'AC003':('F54.01 T5.01 F54.03 K5.01','在当时题取可见信号，另改假设。原局与新分支按各自许可回位'),
'AC043':('F24.02.b T5.02.b','期限扣时，不足以反算时只判可证部分。正下界与精确值分开'),
'AC047':('F58.02 T5.02.a','按能否在窗内选择先核资格，算术越域未知和确定不合格分别回查'),
'AC059':('F10.01.e M1.01.i','原树提供对账及未知处理。首次非负与持续非负另按 E3 的观察终点验'),
'AC103':('F74.01 S3.02 F74.02 S3.03','共同焦点、文字可达及缩放约束。五档布局另按 20 页逐一验'),
'AC107':('-','独立结果槽的迟回与重试按公共契约验。未找到能独自表达该组合的末项，见实施说明')
}
def listing(seq):return ' '.join(map(str,seq)) or '-'
def combine(slices):
    assert len(slices)==len(H)==72 and set(slices)=={x['义务ID'] for x in H}
    for i,x in enumerate(H,2):
        r=slices[x['义务ID']]
        review(x,r)
        k=x['责任']
        author=83+['A1','A2','B1','B2','B3','B4','C1','D1'].index(k)*2
        if author>=87:author+=1
        if author>=96:author+=1
        if author>=99:author+=1
        yield {**x,'依据行':str(i),'编写与自查':f'T{author:03} T{author+1:03}',**r}

def case_rows(trace):
    p=read(N/'13D1-points.csv')
    qa=read(N/'13D1-qa-cases.csv')
    obs=read(N/'13C1-index.csv')
    used=set()
    assert len(cases)==110 and len(obs)==249 and len(qa)==36
    assert sum(int(z['逐值核对数']) for z in obs)==30092
    assert {z['验例'] for z in qa}.isdisjoint({z['验例'] for z in obs})
    for i,(k,c) in enumerate(cases.items(),2):
        links=[r['义务ID'] for r in trace if k in entries(r['适用验例'])]
        assert links,k
        direct=[r['点编号'] for r in p if k in entries(r['验例'])]
        evidence=[j for j,z in enumerate(obs,2) if z['验例']==k]
        contract=[j for j,z in enumerate(qa,2) if z['验例']==k]
        if c['level']=='操作':
            assert {'390','1440'}<={obs[j-2]['宽度'] for j in evidence} and not contract
        else:
            assert len(contract)==1 and not evidence
        if not direct:
            add,note=related[k]
            assert set(entries(add))<=points
            used.add(k)
        else:add,note='-','按逐点表各自的可证边界、专属正反验法和责任判定'
        yield {'验例':k,'原题行':str(i),'题':c['family'],'验收方式':c['level'],'使用者':c['role'],
               '义务ID':listing(links),'专题':c['topic'],'涉及页':c['pages'],'操作索引行':listing(evidence),
               '契约验法行':listing(contract),'逐点表列此题':listing(direct),'补充回查':add,'范围说明':note}
    assert used==related.keys()
    assert {r['点编号']:r['交付等级'] for r in p if 'AC015' in entries(r['验例'])}=={
        'F12.04.b':'片段','F77.01':'片段','S5.01':'相关','S5.03':'相关'}

def check():
    check_source()
    frozen=read(N/'trace.csv')
    assert list(combine({x['义务ID']:{k:x[k] for k in columns} for x in frozen}))==frozen
    tab=read(N/'cases.csv')
    assert list(case_rows(frozen))==tab
    forward={(r['义务ID'],c) for r in frozen for c in entries(r['适用验例'])}
    assert len(forward)==485 and forward=={(k,r['验例']) for r in tab for k in entries(r['义务ID'])}
    assert len({r['role'] for r in cases.values()})==6
    assert set(pages)=={v['页'] for v in read(N/'13A1-pages.csv')}
    calls=[(v['页'],cid) for v in read(N/'13A1-pages.csv') for cid in entries(v['用例'])]
    assert len(set(calls))==len(calls)==111
    assert all(page in entries(cases[cid]['pages']) for page,cid in calls)
    assert all(set(entries(c['pages']))<=pages for c in cases.values())
    assert sum(len(entries(c['pages'])) for c in cases.values())==360
    assert {r['义务ID'] for r in frozen if r['适用验例']=='-'}=={'13H066','13H067'}
    assert {r['义务ID'] for r in frozen if r['代表树点']=='-'}=={'13H071','13H072'}
    layers=read(N/'13A1-layers.csv')
    assert len(pages)==len(layers)==24
    assert {x['层'] for x in layers}=={s+str(i) for s in 'MLK' for i in range(8)}
    detail=read(N/'13D1-points.csv')
    assert len(detail)==len(points)==816 and {v['点编号'] for v in detail}==points
    assert all(x['下一步验法']!='-' and x['拒收或回退']!='-' for x in detail)
    assert all(x['交付等级']=='历史' for x in detail if x['页面']=='-')
    assert all(z['验例'] in cases and z['题']==cases[z['验例']]['family']
               and z['所经页']==cases[z['验例']]['pages'] for z in read(N/'13C1-index.csv'))
    for w in ('1440','390'):
        assert {r['页面'] for r in read(N/'13C1-pages.csv') if r['宽度']==w}==pages
    print('同版交接',D9,'义务',len(frozen),'专题',sorted(parts))
    print('操作及契约',len(tab),'页面和公共项',len(pages),'逐点原列与补查分开')
    print(collections.Counter((r['题'],r['验收方式']) for r in tab))
    for term in sys.argv[1:]:
        for v in detail:
            if term==v['点编号']:
                print(term,v['交付等级'],v['设计定位'],v['可证边界'],v['下一步验法'],v['拒收或回退'])
        selected=set()
        for row in frozen:
            if term in [row['义务ID'],*entries(row['代表树点'])]:
                print(row['义务ID'],row['原义务'],row['设计定位'],row['证据定位'],row['本次核得'])
                selected.add(row['义务ID'])
        for t in tab:
            if term not in (t['验例'],t['题'],*entries(t['义务ID']),*entries(t['逐点表列此题']),
                            *entries(t['补充回查']),*entries(t['涉及页'])): continue
            r=cases[t['验例']]
            print('\n',t['验例'],t['题'],t['使用者'],r['action'],r['expect'],r['negative'],r['recovery'])
            print('操作索引行',t['操作索引行'],'契约验法行',t['契约验法行'],'范围',t['范围说明'])
            for row in frozen:
                if row['义务ID'] in entries(t['义务ID']) and row['义务ID'] not in selected:
                    print(row['义务ID'],row['原义务'],row['设计定位'],row['本次核得'])
if __name__=='__main__':check()
