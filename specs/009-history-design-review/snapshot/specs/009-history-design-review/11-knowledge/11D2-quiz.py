"""009 r1 T075、T076 第三版。课堂题，整数游戏毫秒。仅供同版复核人。"""
import json
from fractions import Fraction as Q
from pathlib import Path
from hashlib import sha256
import re

K = Path(__file__).resolve().parent
J = K.parents[2] / 'outputs/design-pilot/kpx-01/11/0002'
LOCK = {
    K/'11B-trial.md':'a5396ca0280e0f2daa8f6539fc0f2c145288e96ff1065b32f381b560f8bde1fb',
    K/'11B-needs.md':'512dcd49320c7275cf85da5d87b091fe95dd36fbcb85a8c6b6b5f7e173f86ab6',
    J/'independent-needs.md':'3241441a2494e80e8a1b4c5664b154e48e8242d2cc307915ce8edecbcd3a72d7',
    J/'out/catalog.md':'1ed33016c44b428672100bd9191f24286e0b05f8843e9728b4758fb45a1ffe07',
    J/'out/evidence.md':'ca37506f1029328c87a9e8bab4441699f20a6b863344b68632e199f5da34968a'
}


def material():
    texts = {}
    for p, digest in LOCK.items():
        data = p.read_bytes()
        assert sha256(data).hexdigest() == digest, p.name
        texts[p.name] = data.decode()
    old = re.findall(r'^\| ([PCRE]\d\d) \|', texts['independent-needs.md'], re.M)
    new = re.findall(r'^\*\*((?:PLY|COA|STU|EDT)\d+)', texts['11B-needs.md'], re.M)
    assert old == [s+f'{n:02d}' for s in 'PCRE' for n in range(1,5)]
    assert new == [s+str(n) for s in ('PLY','COA','STU','EDT') for n in range(1,6)]
    assert old == re.findall(r'^\|([PCRE]\d\d)\|',texts['catalog.md'].split('## 目录外问题的逐项裁决')[1],re.M)
    keys = new + ['old'+q for q in old]
    def table(body, n):
        result = {}
        for line in body.splitlines():
            row = line.strip('|').split('|')
            if row[0] in keys:
                assert line.startswith('|') and len(row)==n and row[0] not in result and all(row)
                result[row[0]] = row[1:]
        assert set(result)==set(keys)
        return result
    return table(texts['11B-trial.md'],3), table((K/'11D2.md').read_text(encoding='utf8'),5)


def practice(miss):
    # 末次已超时，仍要独立核漏撤。五次一组。
    def gate(ops, counts, missed):
        return ops<=4 and min(counts)>=4 and not missed
    team = gate(4,[4,4],miss)
    all_out = gate(3,[5,4],False)
    return [team,all_out,20 if team and all_out else None]


def strategy(second_late, observed=False):
    matrix = [(60,20),(30,70)]
    cols = [0] if second_late else [0,1]
    def value(p):
        if observed:
            return sum(w*min(row[i] for i in cols) for row,w in zip(matrix,(p,1-p)))
        return min(matrix[0][i]*p+matrix[1][i]*(1-p) for i in cols)
    points = [Q(0),Q(1)]
    if not observed and len(cols)==2:
        (a,b),(c,d) = matrix
        cross = Q(d-c,a-c-b+d)
        if 0<cross<1:
            points.append(cross)
    p = max(points,key=value)
    return [str(p),str(value(p))]


def blind(first, has_count=True, order=None):
    # 题中视觉及启用的其余通道传递相同、已核的本人观察，仅读屏数量字段变化。
    if type(first) is not int or first<0:
        return [False,'核本人首见与时钟']
    if first==90000 and order not in ('见','停'):
        return [False,'核同刻先后']
    prompt = '第 90 秒。请选择接下来要侦察的路线，并说明依据。'
    if first>90000 or (first==90000 and order=='停'):
        return [True,prompt]
    seconds,ms = divmod(first,1000)
    shown = f'{seconds}.{ms:03}' if ms else str(seconds)
    expected = prompt + f'第 {shown} 秒，己方在北路看见四名敌兵。之后位置未确认。'
    spoken = expected if has_count is True else expected.replace('四名','')
    return [expected==spoken, spoken if expected==spoken else '改用其他合规题']


def payment(end, other):
    return 500+other-end if other is not None else None


def strata(mid):
    return [str(Q(mid+270,400)),str((Q(mid,100)+Q(270,300))/2)]


def sense(queue, linked):
    kinds = {'手推炮','风琴炮'}
    return sorted(kinds.intersection({queue}) if linked else kinds)

def six_positions(correct, leaked, received, first=None):
    """只核第 4 位提示和后题泄露，锁定的六个不同分派已另核其余条件。"""
    roster = set(range(1,7))
    assert all(type(i) is int for i in correct|leaked)
    assert correct<=roster and leaked<={5,6}
    assert received is None or type(received) is int and received>=0
    assisted,pending = set(leaked),set()
    if received is None or (received==14000 and first not in ('收','锁')):
        pending.add(4)
    elif received<14000 or (received==14000 and first=='收'):
        assisted.add(4)
    valid = roster-assisted-pending
    right = len(correct & valid)
    return dict(right=right,valid=sorted(valid),assigned=6,replace=sorted(assisted),
                pending=sorted(pending),release=valid==roster and right>=5)


def rescue(garrison, wait):
    """两翼均可单救，先比较可免死伤，再比较停工人毫秒。"""
    # 左驻扎未定时两种路径都要保留。右时长未知时以分界点划分非负整数值。
    assert garrison is None or type(garrison) is bool
    assert wait is None or (type(wait) is int and wait>=0)
    left = {(0,20000),(3,0)} if garrison is None else {(0,20000) if garrison else (3,0)}
    right = {(0,4*t) for t in ((4999,5000,5001) if wait is None else (wait,))}
    possible = sorted({'左' if a>b else '右' if b>a else '并列' for a in left for b in right})
    return dict(pick=possible[0] if len(possible)==1 else '待核',possible=possible,
                missing=[k for k,v in (('驻扎',garrison),('停工',wait)) if v is None])


def extra():
    """复审加题。分卷核位置，不能凭相同总分相互填题。"""
    first = set(range(1,7))-{3}
    second = set(range(1,7))-{6}
    hints = [six_positions(sheet, {5,6}, t) for sheet in (first,second) for t in (15000,12000)]
    assert [(r['right'],len(r['valid']),len(r['replace'])) for r in hints]==[
        (3,4,2),(2,3,3),(4,4,2),(3,3,3)]
    assert not any(r['release'] for r in hints)
    assert not six_positions(first,{5},15000)['release']
    assert not six_positions(second,{6},15000)['release']
    assert six_positions(second,set(),15000)['release']
    wings = [rescue(g,t) for g,t in [(True,5000),(False,None),(None,4000),(None,5000),(None,6000)]]
    assert [w['pick'] for w in wings]==['并列','左','左','待核','待核']
    assert wings[1]['missing']==['停工'] and wings[2]['missing']==['驻扎']
    third = set(range(1,7))-{5}
    ties = [six_positions(third,{5},14000,k) for k in ('锁','收',None)]
    assert [(r['right'],len(r['valid']),r['replace'],r['pending']) for r in ties]==[
        (5,5,[5],[]),(4,4,[4,5],[]),(4,4,[5],[4])]
    assert not any(r['release'] for r in ties)
    tails = [rescue(False,1000000),rescue(None,None)]
    assert tails[0]['pick']=='左' and set(tails[1]['possible'])=={'左','右','并列'}
    scripts = [blind(89999),blind(90000,order='见'),blind(90000,order='停'),
               blind(90000),blind(90001),blind(None),blind(90000,False,'见')]
    assert [v[0] for v in scripts]==[True,True,True,False,True,False,False]
    assert '89.999' in scripts[0][1] and '四名' in scripts[1][1]
    assert scripts[2]==scripts[4]==blind(97000)
    return {'COA5':hints+ties,'oldP02':wings+tails,'EDT3':scripts}


def pair_cases():
    # 每行是案例号、唯一变参前后值、正向演算、两组手算期望。
    def coast(x):
        stop = 40000+x+1000+10000
        return [stop,stop<54000]
    def training(x):
        first = ['执行', '执行' if x else None, '辨别']
        return [first.count('执行'),first.count('辨别')]
    def lesson(diag):
        passed = 4>=3 and 1<=1
        return [passed, '进阶练习' if diag and passed else '先补诊断']
    def hint(leak,received=15000,first=None):
        r = six_positions({1,2,3,4,5}, {5} if leak else set(),received,first)
        if r["pending"]:
            return ['先核实',6]
        return [r["right"],len(r["valid"]),6,r["release"]]
    def blocked(mask):
        # 第一条受阻结果遮盖后不读取，其他七项是两胜五负
        outcomes = [None if mask else 1,1,1,0,0,0,0,0]
        known = 10+sum(v for v in outcomes if v is not None)
        return [known,known+outcomes.count(None),12+len(outcomes)]
    def exposure(seq):
        # 仅有原稿和一场验证局，该局不额外证明独立形成
        roots = sum(seal<view for seal,view in [(1,5),(2,5),(4,3)])
        orders = [seq,1,1]
        return [roots,'未知' if seq is None else '后' if min(orders)>0 else '跨界']
    def prior(age):
        margin = 11000-age-9000
        return [margin,margin>0]
    def grade(end):
        segments = [(0,10000),(5000,end)]
        union = len(set().union(*(range(i,j) for i,j in segments)))
        return [union,True,union<=15000]
    def correct(use):
        cause = 68000 <= 60000
        reads = {'讲义':{'动机'}, '短片':{'时刻'}, '测验':{'时刻'}|({'动机'} if use else set())}
        return [cause or '动机' not in r for r in reads.values()]
    def shooter(x):
        damage = lambda bonus:(8+bonus-3)*3//2
        return [damage(x),damage(0),damage(x)-damage(0)]
    def turns(known):
        possible = {2} if known else {2,3}
        return [2,[f'2/{i}' for i in sorted(possible)]]
    def link(valid):
        chain = {'风琴炮'} if valid else set()
        return sorted(set(sense('风琴炮',True)) & chain) or ['冲突']
    return {
        'PLY1':([1],5999,6000,lambda x:[18000-x-12000,x+12000<18000],[1,True],[0,False]),
        'PLY2':([3],1,0,lambda x:[120-60+114+x,175-(120-60+114+x)],[175,0],[174,1]),
        'PLY3':([1,2],2999,3000,coast,[53999,True],[54000,False]),
        'PLY4':([5],3999,4000,lambda x:[14000-10000-x, '可接' if x<4000 else '核序'],
                [1,'可接'],[0,'核序']),
        'PLY5':([2,6],False,True,practice,[True,True,20],[False,True,None]),
        'COA1':([1,2],4000,4001,lambda x:[60000-47000-9000-x],[0],[-1]),
        'COA2':([2],True,False,training,[2,1],[1,1]),
        'COA3':([2],True,False,lesson,[True,'进阶练习'],[True,'先补诊断']),
        'COA4':([5],20999,21001,lambda x:[x+3000,1+int(x+3000<24000)],[23999,2],[24001,1]),
        'COA5':([2],False,True,hint,[5,6,6,True],[4,5,6,False]),
        'STU1':([7],50,51,lambda x:[str(Q(60*x+20*(100-x),100)),40],['40',40],['202/5',40]),
        'STU2':([3],5000,5001,lambda x:[400000-395000-x],[0],[-1]),
        'STU3':([7],False,True,blocked,[13,13,20],[12,13,20]),
        'STU4':([3,4],False,True,strategy,['1/2','45'],['1','60']),
        'STU5':([7],-1,1,exposure,[2,'跨界'],[2,'后']),
        'EDT1':([1],1999,2000,lambda x:[80000+x+12000+6000],[99999],[100000]),
        'EDT2':([7],72,None,lambda x:[len({71,71,x}-{None})],[2],[1]),
        'EDT3':([2],True,False,lambda x:[blind(87000,x)[0]],[True],[False]),
        'EDT4':([3],15000,15001,grade,[15000,True,True],[15001,True,False]),
        'EDT5':([7],False,True,correct,[False,True,True],[False,True,False]),
        'oldP01':([1],1999,2000,prior,[1,True],[0,False]),
        'oldP02':([5],4999,5001,lambda x:[4*x,rescue(True,x)['pick']],
                  [19996,'左'],[20004,'右']),
        'oldP03':([3],39,41,lambda x:[min(120,100)-60-x],[1],[-1]),
        'oldP04':([5],8999,9000,lambda x:[x<9000 and 80000>9000+60000],[True],[False]),
        'oldC01':([2,3],0,1,lambda x:[max(x,0)<=0],[True],[False]),
        'oldC02':([2],True,False,lambda x:[(9-3)*10 if x else None],[60],[None]),
        'oldC03':([2,5],-3000,1,lambda x:['选兵' if x<0 else '报点'],['选兵'],['报点']),
        'oldC04':([2],1001,1000,lambda x:[405000,407000-(406000-1)<=x],[405000,True],[405000,False]),
        'oldR01':([7],2,1,shooter,[10,7,3],[9,7,2]),
        'oldR02':([3,7],1,2,lambda x:[6,8+x,4-x,Q(6,8+x)>Q(5,8)],[6,9,3,True],[6,10,2,False]),
        'oldR03':([6],True,False,turns,[2,['2/2']],[2,['2/2','2/3']]),
        'oldR04':([7],49,51,strata,['319/400','139/200'],['321/400','141/200']),
        'oldE01':([3,7],0,1,lambda x:[str(Q(24000-x,1000)*Q(5,4))],['30'],['23999/800']),
        'oldE02':([7],True,False,link,['风琴炮'],['冲突']),
        'oldE03':([3,7],0,20,lambda x:[payment(420,x)],[80],[100]),
        'oldE04':([6],True,False,lambda x:[bool(x),2,'意图未证'],[True,2,'意图未证'],[False,2,'意图未证'])
    }


def old_governance():
    # 与本轮变参分开回算原 R04 与 E01～03，不导入历史程序。
    base = [str(Q(50+90,200)),str((Q(50,100)+Q(90,100))/2)]
    original = {
        'oldR04':[base,strata(60),strata(40)],
        'oldE01':[str(Q(24)-30),str(Q(24)*Q(5,4)-30),str(Q(23)*Q(5,4)-30)],
        'oldE02':[sense('手推炮',True),sense('风琴炮',True),sense('风琴炮',False),sense('冲车',True)],
        'oldE03':[payment(400,0),payment(420,0),payment(400,-20),payment(400,None),payment(410,-10)]
    }
    assert original == {
        'oldR04':[['7/10','7/10'],['33/40','3/4'],['31/40','13/20']],
        'oldE01':['-6','0','-5/4'],
        'oldE02':[['手推炮'],['风琴炮'],['手推炮','风琴炮'],[]],
        'oldE03':[100,80,80,None,80]
    }
    return original


def replay(q, evaluate, old, new, before, after):
    """每一对课堂快照独立重放。u 是另有授权的无关时限题。"""
    state = {'grant':1,'rule':'D2.1','input':(old,'根a'),'window':None,
             'peerGrant':1,'peer':24000}
    def calculate(name, snap):
        reads = {}
        def get(k):
            reads[k] = snap[k]
            return reads[k]
        if name == 'u':
            out = get('peer')-3000 if get('peerGrant') else 'UNAVAILABLE'
        elif not get('grant'):
            out = 'UNAVAILABLE'
        elif get('rule')!='D2.1':
            out = '错版'
        else:
            pair = get('window') or get('input')
            out = '待补证' if pair is None else evaluate(pair[0])
        return out,reads
    def whole(snap):
        return {n:calculate(n,snap) for n in [q,'u']}
    prev = whole(state)
    result = []
    def step(label, changes, expect, changed, keys):
        nonlocal prev
        state.update(changes)
        dirty = [name for name,(_,reads) in prev.items() if any(state[k]!=v for k,v in reads.items())]
        local = {n:calculate(n,state) if n in dirty else row for n,row in prev.items()}
        assert local == whole(state) and local['u']==prev['u']
        out, reads = local[q]
        assert set(reads)==set(keys.split()) and out==expect and dirty==([q] if changed else []), (q,label)
        result.append(dict(step=label,changed=dirty,read=list(reads),
                           empty=[k for k,v in reads.items() if v is None],value=out))
        prev = local
    all_keys = 'grant rule window input'
    step('空查',{},before,False,all_keys)
    step('新命中',{'window':(new,'勘误1')},after,True,'grant rule window')
    step('未读换源',{'input':(old,'根b')},after,False,'grant rule window')
    step('同值换源',{'window':(new,'勘误2')},after,True,'grant rule window')
    step('旧读撤权',{'grant':0},'UNAVAILABLE',True,'grant')
    step('封闭中改版',{'rule':'D2.0'},'UNAVAILABLE',False,'grant')
    step('复权仍错版',{'grant':2},'错版',True,'grant rule')
    step('重验缺依据',{'rule':'D2.1','window':None,'input':None},'待补证',True,all_keys)
    step('获批重建',{'input':(new,'新1')},after,True,all_keys)
    return result


def run():
    routes,rows = material()
    cases = pair_cases()
    assert set(cases)==set(routes)==set(rows)
    assert strategy(False,True)==['0','30']
    assert '四名' in blind(87000)[1] and '四名' not in blind(97000)[1]
    hint = cases['COA5'][3]
    assert hint(False,13999)==hint(False,14000,'收')==[4,5,6,False]
    assert hint(False,14000,'锁')==[5,6,6,True]
    assert hint(False,14000)==hint(False,None)==['先核实',6]
    assert cases['STU5'][3](None)==[2,'未知']
    governance = old_governance()
    records = {}
    for q,(case,old,new,evaluate,start,end) in cases.items():
        evidence,delta,refuse,restore = rows[q]
        before,after = evaluate(old),evaluate(new)
        assert (before,after)==(start,end) and before!=after, q
        records[q] = dict(case=case,inputs=[old,new],before=before,after=after,
                          evidence=evidence,delta=delta,refuse=refuse,restore=restore,
                          routes=routes[q][0].split(),ruling=routes[q][1],
                          replay=replay(q,evaluate,old,new,start,end))
        if q in governance:
            records[q]['original'] = governance[q]
    for q,variants in extra().items():
        records[q]['review_cases'] = variants
    return records


if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,allow_nan=False))
