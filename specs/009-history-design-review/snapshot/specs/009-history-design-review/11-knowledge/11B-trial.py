"""009 r1 T061～065。从独立设问查双向地址，计算本题翻转条件。教学演算。"""
from csv import DictReader
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re

K = Path(__file__).resolve().parent
J = K.parents[2] / 'outputs/design-pilot/kpx-01/11/0002'
W = J / 'out'


def load_questions():
    new = re.findall(r'^\*\*((?:PLY|COA|STU|EDT)\d+)', (K/'11B-needs.md').read_text(), re.M)
    old = re.findall(r'^\| ([PCRE]\d\d) \|', (J/'independent-needs.md').read_text(), re.M)
    assert new == [f'{s}{n}' for s in ('PLY','COA','STU','EDT') for n in range(1,6)]
    assert old == [f'{s}{n:02d}' for s in 'PCRE' for n in range(1,5)]
    section=(W/'catalog.md').read_text().split('## 目录外问题的逐项裁决',1)[1].split('\n## ',1)[0]
    assert old == re.findall(r'^\|([PCRE]\d\d)\|', section, re.M)
    return new + ['old'+key for key in old]


def index():
    forward = {}
    reverse = {}
    allowed = set()
    for f in ('professions.csv','questions.csv'):
        with (W/f).open(encoding='utf-8-sig',newline='') as source:
            allowed.update(r['原地址'] for r in DictReader(source))
    assert len(allowed)==182
    keys=load_questions()
    for row in (K/'11B-trial.md').read_text().splitlines():
        if not row.startswith('|') or row.startswith(('|题号|','|---')):continue
        empty,code,path,answer,end=row.split('|')
        assert not empty and not end and answer and code not in forward
        items=path.split()
        assert set(items)<=allowed and len(items)==len(set(items))
        assert {s[0] for s in items}=={'P','X'}
        forward[code]=items
        for s in items:reverse.setdefault(s,set()).add(code)
    assert list(forward)==keys
    assert {(a,b) for a,s in forward.items() for b in s}=={(b,a) for a,s in reverse.items() for b in s}
    return forward,reverse


routes,inverse=index()


def player():
    # 敌军最快到矿之前全部入堡。仅限已核路线和题设同速。
    last=lambda *arrivals:min(arrivals)-12000-1
    assert last(18000,36000)==5999 < 9000 <= last(36000)==23999
    assert 9000+12000==21000
    # 仅累计已交存且在付款前可用的粮。
    assert [120-60+25*r for r in (5,4)]==[185,160]
    assert 175-(120-60)==115 and 120+25*4>=175
    assert (49000-40000-11000,54000-40000-11000-1)==(-2000,2999)
    assert [14000-r for r in (18000,10000)]==[-4000,4000]
    assert 6000<14000 and 10000+3999<14000 and 10000+4000==14000
    # 前置协议另锁两组，各五题。合格只决定本关，不推断真实稳定性。
    def gate(ops,groups,missed):
        return ops<=4 and len(groups)==2 and min(groups)>=4 and not missed
    assert 6>4 and gate(3,[5,4],0)
    assert not gate(4,[4,3],0) and gate(4,[4,4],0) and not gate(4,[4,4],1)


def coaching():
    last=60000-9000
    assert [last-x for x in (53000,47000,55000)]==[-2000,4000,-4000]
    def diagnosis(first):
        if None in first:return '分诊'
        assert len(first)==3 and set(first)<=set('执辨')
        return '执' if first.count('执')>=2 else '辨'
    assert [diagnosis(g) for g in (list('执执辨'),list('执辨辨'),['执',None,'辨'])]==['执','辨','分诊']
    # COA3 独立判定课堂门槛与排课。例设本人已选练习、先修及负荷核过、各档有题。
    def lesson(wrong, diagnosis, *, permission=True, fair=True, caught=4):
        passed=(caught>=3 and wrong<=1) if fair else None
        if not permission:return passed,None
        if not fair:return passed,'换题'
        # None 表示没有有效诊断。先补诊断，即使本关的独立结论已经成立。
        if diagnosis is None:return passed,'先选后做'
        if passed:return passed,'进阶和复测'
        if caught!=4:return passed,'先选后做'
        return passed,{'辨':'真假空档','选':'放弃追击','执':'取消和撤退','混':'先选后做'}[diagnosis]
    assert lesson(2,None)==(False,'先选后做')
    assert lesson(2,'辨')==(False,'真假空档')
    assert lesson(2,'选')==(False,'放弃追击') and lesson(2,'混')==(False,'先选后做')
    assert lesson(2,'执')==(False,'取消和撤退')
    assert lesson(1,None)==(True,'先选后做')
    assert lesson(1,'执')==(True,'进阶和复测')
    assert lesson(1,'执',caught=2)==(False,'先选后做')
    assert lesson(1,'执',caught=3)==(True,'进阶和复测')
    for wrong in (1,2):
        assert lesson(wrong,None,fair=False)==(None,'换题')
        assert lesson(wrong,None,permission=False)==(wrong==1,None)
    for key in ['X18.d','P16.4','X18.a','X18.b']:
        assert 'COA3' in inverse[key] and key in routes['COA3']
    # 已证从未确认，允许收到后三秒含等。角色顺序为主守、搭档。
    paired=lambda t:(True,None if t is None else 24000>t+3000)
    assert [paired(t) for t in (23000,20000,21000,None)]==[(True,False),(True,True),(True,False),(True,None)]
    # 其余五题四对一错，未污染。按接收方实收，锁答为第14秒，未知或同刻无序暂停。
    def grade(receive,*,order=None):
        if receive is None:return None
        if receive==14000:return {'实收在先':4,'锁定在先':5}.get(order)
        return 4+int(receive>14000)
    assert [grade(14000,order=k) for k in ['实收在先','锁定在先',None]]==[4,5,None]
    assert [grade(v) for v in (12000,13999,14000,14001,15000,None)]==[4,4,None,5,5,None]
    assert [grade(12000+delay) for delay in (0,2000,3000)]==[4,None,5]


def study():
    def result(open_weight):
        return [open_weight*x+(1-open_weight)*y for x,y in
                [(F(18,30),F(2,10)),(F(4,10),F(12,30))]]
    assert [result(F(n,4)) for n in (1,2,3)]==[[F(m,10),F(4,10)] for m in (3,4,5)]
    assert F(20,40)>F(16,40)
    assert [400000-t for t in (405000,395000)]==[-5000,5000]
    assert F(10,20)<F(12,20)<F(13,20)<F(18,20) and F(10,12)>F(12,20)
    # 在两条仿射函数的交点或两端取最大下界，用有理数。
    pay=((60,20),(30,70))
    p=F(pay[1][1]-pay[1][0], (pay[0][0]-pay[1][0])-(pay[0][1]-pay[1][1]))
    hidden=lambda x:min(x*a+(1-x)*b for a,b in zip(*pay))
    observed=lambda x:x*min(pay[0])+(1-x)*min(pay[1])
    assert (p,hidden(p))==(F(1,2),45) and hidden(p)>max(hidden(0),hidden(1))
    assert observed(0)==30 and observed(1)==20
    assert all(hidden(x)<=45 and observed(x)<=30 for x in map(lambda n:F(n,100),range(101)))
    # 已证除观看外隔离。日期相同未给先后，不能作为额外独立根。
    # 以第3日0时为原点，在12时接触。只计封存依据，实战另计，未定序须带未知。
    def independent(seal):
        if seal is None or seal==12:return 2,None
        return 2+int(seal<12),int(seal>12)  # 合格独立根、接触后封存的份数
    def replay(commit,finish):
        if commit is None or finish is None or commit>finish or 12 in (commit,finish):return '待核'
        if commit<12<finish:return '跨界'
        return '接触后' if commit>12 else '接触前'
    assert {'X22.a','X22.c','P13.1'}<=set(routes['STU5'])
    for seal,roots in ((36,(2,1)),(-12,(3,0)),(12,(2,None)),(None,(2,None))):
        for game,tag in [((9,10),'接触前'),((15,16),'接触后'),((10,15),'跨界'),
                         ((12,13),'待核'),((None,None),'待核'),((13,11),'待核')]:
            assert (independent(seal),replay(*game))==(roots,tag)


def editing():
    assert [80000+3000+travel+6000 for travel in (12000,10000)]==[101000,99000]
    assert 100000-80000-12000-6000-1==1999
    assert [len(set([71,71,third])) for third in (71,72)]==[1,2]
    # EDT3 这里只验输出清单，实际的页面和读屏顺序另验。
    essential=('图像','字幕','语音','替代文本','可访问名称','朗读清单','提示')
    extra=('回查','下载')
    public='第90秒，选侦察路线并说明依据'
    seen='第87秒北路见四名敌兵，之后位置未确认'
    later='第97秒北路首次见四名敌兵'
    def review(first,files,*,read=True,blind=True,locked=False,reveal=False,grants=()):
        # 操作均限定本题，返回的是可否交付当前版本。
        if read is not True:return '不可用'
        if first is None:return '缺视野'
        if type(first) is not int or first not in (87000,90000,97000):return '题面错配'
        if first==90000:return '补同刻顺序'
        unlocked=locked is True and reveal is True
        if not unlocked and blind is not True:return '已见另核'
        target={public}
        if first<90000:target.add(seen)
        elif unlocked:target.add(later)
        if not set(essential)<=files.keys():return '缺通道'
        if not set(grants)<=set(extra) or not set(files)<=set(essential)|set(grants):return '越权通道'
        for fields in files.values():
            if set(fields)-target:return '超出可见'
        if any(target-set(fields) for fields in files.values()):return '漏线索'
        return '可用'
    # 只比较这些通道合并后供用户取得的事实集，不要求逐字相同或强迫朗读多次。
    prompt={k:[public] for k in essential}
    prefix={k:[public,seen] for k in essential}
    answer={k:[public,later] for k in essential}
    assert review(None,prompt)=='缺视野' and review(90000,prompt)=='补同刻顺序'
    assert review(97000,prompt)=='可用' and review(87000,prefix)=='可用'
    for k in essential:
        assert review(97000,prompt|{k:[public,later]})=='超出可见'
        for time,base,fact in [(87000,prefix,seen),(97000,answer,later)]:
            assert review(time,base|{k:[public,fact.replace('敌兵','伏兵')]},
                          locked=time>90000,reveal=time>90000)=='超出可见'
        assert review(87000,prefix|{k:[public]})=='漏线索'
        assert review(87000,{m:row for m,row in prefix.items() if m!=k})=='缺通道'
    for k in extra:
        assert review(97000,prompt|{k:[public]})=='越权通道'
        assert review(97000,prompt|{k:[public]},grants=[k])=='可用'
        assert review(97000,prompt|{k:[public,later]},grants=[k])=='超出可见'
    for lock,reveal in product((False,True),repeat=2):
        assert (review(97000,answer,locked=lock,reveal=reveal)=='可用')==(lock and reveal)
        assert review(97000,answer,read=False,locked=lock,reveal=reveal)=='不可用'
    assert review(97000,prompt,blind=False)=='已见另核'
    assert [(True,ms<=15000) for ms in (21000,12000)]==[(True,False),(True,True)]
    def recall(test):
        reads={'讲义':{'归因'},'试卷':{test},'短片':{'时点'}}
        lost={'归因'}
        while (more:={c for c,s in reads.items() if s&lost}-lost):lost.update(more)
        return lost-{'归因'}
    assert 68000>60000 and recall('讲义')=={'讲义','试卷'} and recall('时点')=={'讲义'}


def history():
    # 旧题中的定性判据按表逐项查原文，不以此脚本替代。额外给出三个分母反例。
    assert 9-1==8 and F(9,10)-F(1,10)==F(4,5)
    assert (F(2,6),F(2,6-4))==(F(1,3),F(1,1))
    # 原早退题的分层选择。剔除四场早退败局足以反转方向。
    assert F(6,12)<F(5,8)<F(6,12-4)


def main():
    assert __debug__
    print('新20 旧16 入口',len(inverse),'题目和入口对应',sum(map(len,routes.values())))
    for run in (player,coaching,study,editing,history):
        run()
        print(run.__name__,'边界符合')


if __name__=='__main__':
    main()
