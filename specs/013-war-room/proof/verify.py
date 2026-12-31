"""013 资料与同版校验。Python 3，无需第三方包。不执行网页、验收意见或生产服务。"""
import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root.parents[1]
plan = 'flow-contract.json'
scope = ['spec.md', 'plan.md', plan]
counts = [0, 12, 21, 30, 38, 51]
names = 'core event profile planning simulate team evaluation integration'.split()


def read(name):
    return (root / name).read_text(encoding='utf-8')


def require(test, what):
    if not test:
        raise ValueError(what)


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), '契约有重复字段')
    return dict(pairs)


def contract(raw):
    c = json.loads(raw, object_pairs_hook=unique)
    require(c['speckit']['dir'] == 'specs/013-war-room', '功能目录')
    require([x['stage'] for x in c['checks']] == list(range(1, 7)), '复审顺序')
    require([x['id'] for x in c['checks']] == ['R'+str(i) for i in range(1,7)], '判据号')
    require(len(c['stages']) == 6 and all(x['standard'] for x in c['checks']), '复审条件')
    files = [Path(x).relative_to('specs/013-war-room').as_posix() for x in c['artifacts']]
    require(len(files) == len(set(files)) == 59, '交付物数量或重名')
    require(not any('..' in Path(x).parts for x in files), '范围外的交付物')
    return c, files


def fingerprint(paths):
    h = hashlib.sha256()
    for name in sorted(paths):
        path = root / name
        require(path.is_file() and path.stat().st_size and path.resolve() == path, name)
        h.update((name+' '+hashlib.sha256(path.read_bytes()).hexdigest()+'\n').encode())
    return h.hexdigest()


def validate_trace(raw, files, tasks):
    rows = list(csv.DictReader(io.StringIO(raw)))
    require(len(rows) == 28 and all(len(r) == 34 and None not in r and all(r.values()) for r in rows), '追溯行列')
    old = {r['原分派']:r for r in rows if r['类别']=='历史'}
    new = {r['条目']:r for r in rows if r['类别']=='需求'}
    original = list(csv.reader(io.StringIO(read('../../archive/decisions/baseline/assignments.csv'))))
    records = {x[0]:x for x in original if x[1] == 'V4.0'}
    fr = dict(re.findall(r'^\|(FR-\d{3})\|([^|\n]+)\|', read('spec.md'), re.M))
    require(len(old) == 15 and set(records) == set(old), '原表范围')
    require(len(fr)==13 and set(fr)==set(new), '需求范围')
    for key,r in old.items():
        src=records[key]
        for field, i in [('原主责',2),('原入口',3),('依赖',4),('原文',5),('原拒收',6),('原验证状态',7)]:
            require(r[field] == (src[i].replace(' ','|') if i==4 else src[i]), key+field)
    for key,r in new.items():
        require(r['原文']==fr[key] and r['需求']==key, key+' 缺少原文')
    edges={(k,x) for k,r in old.items() for x in r['需求'].split('|')}
    require(edges == {(x,k) for k,r in new.items() for x in r['原分派'].split('|')} and len(edges)==70, '追溯非双向')
    def items(key):
        return {x for r in rows for x in r[key].split('|')}
    for k,exp in [('故事',5),('判据',5),('专题',8),('对象字段',15),('功能',56),('技术',70),
                  ('实体',45),('原树直连',116),('原主对象',126)]:
        require(len(items(k))==exp, k+' 分母')
    for field in items('对象字段'):
        require(field in read('data-model.md') and field in read('tasks.md'),field)
    require(items('任务')==set(tasks), '追溯到任务')
    require(items('故事')==set(re.findall(r'^### (US\d+) ',read('spec.md'),re.M)), '故事覆盖')
    require(items('判据')==set(re.findall(r'SC-\d{3}',read('spec.md'))), '成功条件')
    require(items('专题')==set('17'+x for x in 'ABCDEFGH'), '专题覆盖')
    require(items('设计交付')|items('结论入口')==set(files), '证据路径')
    q={f'{p}{i:02}' for p,n in [('A',8),('X',9),('P',12)] for i in range(1,n+1)}
    q.update(f'M{i}{j}' for i in range(1,5) for j in range(1,5))
    require(items('验收')==q and all(x in read('proof/preflight.md') for x in q), '前置题')
    for pointer in items('来源')|items('三树依据'):
        file,_,loc = pointer.partition('#')
        p=(root/file).resolve()
        require(base in p.parents and p.is_file(),pointer)
        if re.fullmatch(r'L\d+',loc):
            require(0<int(loc[1:])<=len(read(file).splitlines()),pointer)
    return rows


def bad_controls(rows, files, tasks):
    # Change one unit at a time in memory. No writes to source.
    def changed(i,key,replace):
        s=io.StringIO()
        out=csv.DictWriter(s,fieldnames=rows[0].keys())
        out.writeheader()
        for j,r in enumerate(rows):
            out.writerow(dict(r,**{key:replace(r[key])}) if i==j else r)
        return s.getvalue()
    count=0
    for i in range(len(rows)):
        for k,f in [('原文',lambda x:x+'!'),('需求' if i<15 else '原分派',lambda x:x+'|错配'),
                    ('结论入口',lambda x:x+'|ghost.md'),('任务',lambda x:x+'|T999')]:
            try:
                validate_trace(changed(i,k,f),files,tasks)
            except ValueError:
                count+=1
            else:
                raise ValueError(f'漏检 {i} {k}')
    validate_trace(read('trace.csv'),files,tasks)
    return count


def local_links(paths, allowed):
    missing=set()
    for name in paths:
        if not name.endswith('.md'):
            continue
        page = re.sub(r'~~~.*?~~~|```.*?```', '', read(name), flags=re.S)
        for link in re.findall(r'\]\(([^)\s]+)\)',page):
            dest=link.split('#')[0]
            if not dest or '://' in dest or dest.startswith('mailto:'):
                continue
            p=((root/name).parent/dest).resolve()
            if base not in p.parents or (not p.exists() and p not in allowed):
                missing.add((name,dest))
    require(not missing, '本地链接 '+str(sorted(missing)))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--complete',action='store_true',help='另查正式复审记录')
    parser.add_argument('--base',action='store_true',help='仅核到第四批')
    parser.add_argument('--run',action='store_true',help='顺序重跑 Node 断言，不启动浏览器')
    opts=parser.parse_args()
    require(not(opts.base and opts.complete), '模式冲突')
    c,all_files=contract(read(plan))
    tasks=c['speckit']['tasks']
    require(tasks==[f'T{i:03}' for i in range(1,24)],'任务序号')
    marks=re.findall(r'^- \[([xX ])\] (T\d{3}) ',read('tasks.md'),re.M)
    require([v for _,v in marks]==tasks, '任务与契约不一致')
    n=4 if opts.base else 5
    paths=scope+all_files[:counts[n]]
    v=fingerprint(paths)
    rows=validate_trace(read('trace.csv'),all_files,tasks)
    print('追溯 28 行 70 对 45 题，单改检出',bad_controls(rows,all_files,tasks))
    local_links(paths,{root/p for p in all_files[counts[n]:]} if not opts.complete else set())
    for i in range(1, 6 if opts.complete else 5):
        doc=read('reviews/b'+str(i)+'.md')
        stamps=re.findall(r'(?m)^`([0-9a-f]{64})`$',doc)
        require(stamps and stamps[0]==fingerprint(scope+all_files[:counts[i]]),'批次版本 '+str(i))
    if opts.run:
        for mod in names[:7 if opts.base else 8]:
            result=subprocess.run(['node','proof/'+mod+'.js'],cwd=root,check=True,text=True,stdout=subprocess.PIPE)
            print(mod, result.stdout.strip().splitlines()[-1])
    if opts.complete:
        require(all(m.lower()=='x' for m,_ in marks),'有未完成任务')
        fingerprint(all_files)
        local_links(all_files[counts[n]:], set())
        for key in ['takeover','global','b6']:
            require(v in read('reviews/'+key+'.md'),key+' 未核完整候选')
        print('R6 任务与证据路径闭合。裁决以独立回执为准。')
    require(v==fingerprint(paths),'校验期间文件改变')
    print('R'+str(n),len(paths),v)


if __name__ == '__main__':
    main()
