"""纸面判例的离线重算。每例固定一域，两流分离，只检查文中选定的条件，省略持久化、并发和真实许可。"""
from fractions import Fraction as Q
from collections import Counter
import csv
with open("dimensions.csv",encoding="utf-8") as f:
    keys={r["维度"] for r in csv.DictReader(f)}
assert {"q."+k for k in "k0.base k0.rule k0.compute k0.debit k0.sense k4.contrast k4.weakest k4.partition".split()}<=keys
# 一条提议。摘号代替实际摘要。模拟调用均已经认证。合法停用先于缺序处理生效。
class Flow:
    def __init__(self,stream,register):
        self.stream=stream
        self.issued=register # 模拟同一签发机关。每个编号只能出具一次
        self.resolved={}
        self.water=self.ban=0
        self.received={}  # 已连续核对的记录。冲突不销毁历史
        self.proposals={} # 跳序也按序号保留每个已鉴别版本
        self.flagged=set()
        self.chosen={}
        self.applied=set() # 已登记的批准号，失效后不能原号复用
        self.clearance={} # 对该件及其前序复核的处置，按版本线单独作废

    def receive(self,seq,body,prior,stop=0):
        if stop:self.ban=max(stop,self.ban)
        record=(body,prior,stop)
        known=self.proposals.setdefault(seq,set())
        if record not in known and known:
            self.flagged.add(seq)
            self.chosen.pop(seq,None)
            for n in list(self.clearance):
                if n[0]>=seq:self.clearance.pop(n)
        known.add(record)
        if seq in self.flagged or self.chosen.get(seq,record)!=record:return "隔离"
        if self.flagged and seq>min(self.flagged):return "前序隔离"
        if seq in self.received:
            assert self.received[seq]==record
            return "重复受限" if self.ban else "已收"
        if seq!=self.water+1:return "待补"
        if prior!=(self.received[self.water][0] if self.water else None):
            self.flagged.add(seq)
            return "前序错"
        self.received[seq]=record
        self.water=seq
        return "停用" if stop else "已收"
    def bind(self,action,seq,record):
        # 绑定不可变前缀、每个分叉的全部候选、历史处置代次。真实服务按审议时的固定版本核对。
        history=tuple((k,self.received.get(k),frozenset(self.proposals[k]),
                       self.resolved.get(k),k in self.flagged)
                      for k in sorted(self.proposals) if k<=seq)
        return (self.stream,action,seq,record,self.ban,history,"R@2","G1",3,
                self.clearance.get((seq,action)))
    def issue(self,name,action,seq,record=None):
        # 模拟独立签发机构登记，收件方不能自行构造决定。每次调用相当于新增一项外部受信决定。
        if not name or name in self.issued:return None
        if action=="裁定":
            if (not self.flagged or seq!=min(self.flagged) or seq>self.water+1
                or record not in self.proposals[seq]):return None
        elif action in ("讲解","分析"):
            if (seq!=5 or seq not in self.received or record is not None
                or any(f<=seq for f in self.flagged) or self.ban>=3):return None
        else:return None
        self.issued[name]=self.bind(action,seq,record)
        return name
    def current(self,name,action,seq,record=None):
        return (isinstance(name,str) and name not in self.applied
                and self.issued.get(name)==self.bind(action,seq,record))
    def adjudicate(self,seq,record,proof):
        if not self.current(proof,"裁定",seq,record):return False
        if not self.flagged or seq!=min(self.flagged) or seq>self.water+1:return False
        if record[1]!=(self.received[seq-1][0] if seq>1 else None):return False
        if self.received.get(seq,record)!=record:return False
        self.chosen[seq]=record
        self.resolved[seq]=proof
        self.flagged.remove(seq)
        self.applied.add(proof)
        return True
    def renew(self,seq,proof,use="讲解"):
        if use not in ("讲解","分析") or not self.current(proof,use,seq):return False
        if seq not in self.received or any(f<=seq for f in self.flagged):return False
        self.applied.add(proof)
        self.clearance[seq,use]=proof
        return True

    # 不同于收件，下面是独立、已锁定的同版审批与当前授权、证据组交集算例。
    def allowed(self,subject="R@2",version="G1",actor="review",use="讲解",eval_ok=False,
                sig=3,now=20,seen=("primary","scope"),source=5,activated=True,rights=True):
        # R@2 以第5件独立补证并重审，教学例的限域为 [10,30)，只核内容
        if any(f<=source for f in self.flagged) or (source,use) not in self.clearance or source!=5 or sig!=3 or sig<=self.ban or not rights:return False
        if subject!="R@2" or version!="G1" or actor=="author" or not (10<=now<30) or not activated:return False
        groups=[{"primary","scope"},{"replacement","scope","equivalence"}]
        if not any(g<=set(seen) for g in groups):return False
        return use=="讲解" or (use=="分析" and eval_ok)
register={}
stream=Flow("W/A",register)
receive,adjudicate,renew,allowed=stream.receive,stream.adjudicate,stream.renew,stream.allowed
events=[(1,"h1",None),(1,"h1",None),(3,"h3","h2",2),(1,"h1",None),(2,"h2","h1"),
        (3,"other","h2",2)]
states=[receive(*e) for e in events]
assert states==["已收","已收","待补","重复受限","已收","隔离"]
assert stream.water==2 and stream.ban==2 and stream.flagged=={3}
def decide(n,record,name):
    proof=stream.issue(name,"裁定",n,record)
    assert proof and adjudicate(n,record,proof)
decide(3,("h3","h2",2),"Q3")
assert receive(3,"h3","h2",2)=="停用" and receive(3,"h3","h2",2)=="重复受限"
assert receive(4,"h4","h0")=="前序错"
assert receive(4,"h4","h3")=="隔离"
decide(4,("h4","h3",0),"Q4")
assert receive(4,"h4","h3")=="已收"
assert receive(4,"fork","h3")=="隔离"
print("G1",states,"连续水位",stream.water,"禁至",stream.ban,"隔离",sorted(stream.flagged))
assert not allowed()
assert receive(5,"h5","h4")=="前序隔离"
assert stream.received[4][0]=="h4"
decide(4,("h4","h3",0),"Q4.2")
assert receive(5,"h5","h4")=="已收" # 明确裁决已隔离的异摘要，取受信 h4 作前序
assert not allowed()
assert renew(5,stream.issue("R@2/N27/1","讲解",5))
assert not allowed(use="分析",eval_ok=True)
assert renew(5,stream.issue("analysis-1","分析",5),"分析")
assert allowed() and allowed(seen=("replacement","scope","equivalence")) and allowed(use="分析",eval_ok=True)
for kwargs in [dict(subject="R@1"),dict(version="G2"),dict(actor="author"),dict(use="分析"),dict(use="出题",eval_ok=True),
               dict(sig=2),dict(now=30),dict(now=9),dict(seen=("primary","replacement")),dict(seen=("replacement","scope")),
               dict(source=4),dict(activated=False),dict(rights=False)]:
    assert not allowed(**kwargs),kwargs
# 用同一组定义在另一独立流重放，确保没有共享状态
other=Flow("W/B",register)
for i in range(1,6):
    assert other.receive(i,"b"+str(i),("b"+str(i-1)) if i>1 else None)=="已收"
assert other.renew(5,other.issue("independent","讲解",5))
assert receive(4,"fork2","h3")=="隔离"
assert not allowed() and other.allowed()
assert receive(6,"h6","h5")=="前序隔离" and stream.water==5
assert receive(5,"h5","h4")=="前序隔离"
r4=("h4","h3",0)
assert not adjudicate(4,r4,"Q4.2") and not renew(5,"Q4.2")
assert not renew(5,"independent") and not renew(5,"not-issued")
assert receive(6,"h6","h5")=="前序隔离"
ahead=stream.issue("before","裁定",4,r4)
assert receive(4,"fork3","h3")=="隔离"
assert not adjudicate(4,r4,ahead)
decide(4,r4,"Q4.3")
assert not renew(5,"Q4.3") and not renew(5,"independent")
assert not stream.issue("Q4.3","讲解",5)
assert not allowed()
assert not renew(5,"R@2/N27/1") and not allowed()
new=stream.issue("R@2/N27/2","讲解",5)
assert not renew(5,new,"分析") and not renew(4,new)
assert renew(5,new) and not allowed(use="分析",eval_ok=True)
assert not renew(5,new) and allowed()
print("G1c 旧争议、待发决定与跨流、跨动作、跨用途、跨对象回执均不能重开")
assert allowed() and receive(4,"fork2","h3")=="隔离" and allowed()
assert receive(7,"h7","h6",3)=="待补" and not allowed()
assert receive(6,"h6","h5")=="已收" and receive(7,"h7","h6",3)=="停用"
assert not allowed() and other.allowed()
print("G1b 迟到异摘要阻断读取与续收，回源后仍待重批，无关流维持可读")
print("G2 原证或完整等价组、用途及13种拒绝已核。迟到补证不可越过新禁止线",stream.ban)
# 一次条件翻转。每次都是独立假设，不表示产品值。
def mid(newmid):
    old=[(50,100),(90,100)]
    new=[(newmid,100),(270,300)]
    def rates(x):
        return Q(sum(a for a,b in x),sum(b for a,b in x)),sum(Q(a,b) for a,b in x)/2
    return rates(old),rates(new),Q(newmid-50,100)
assert mid(60)==((Q(7,10),Q(7,10)),(Q(33,40),Q(3,4)),Q(1,10))
assert mid(40)==((Q(7,10),Q(7,10)),(Q(31,40),Q(13,20)),Q(-1,10))
print("R04 汇总/共同权重，中段差",mid(60),mid(40))
def work(team,span=24,pause=0):
    if team is None or pause is None:return "待补"
    return "吻合" if (span-pause)*(Q(5,4) if team else 1)==30 else "未解释"
assert [work(False),work(True),work(None),work(True,pause=1)]==["未解释","吻合","待补","未解释"]
def sense(queue,synced=True):
    words={"手推炮","风琴炮"}
    return sorted(words&{queue} if synced and queue else words)
assert sense("手推炮")==["手推炮"] and sense("风琴炮")==["风琴炮"] and len(sense("风琴炮",False))==2 and not sense("冲车")
def paid(end,other=0):
    return 500+other-end if other is not None else None
assert [paid(400),paid(420),paid(400,-20),paid(400,None)]==[100,80,80,None]
print("E01",work(False),work(True),"E02",sense("风琴炮"),sense(None),"E03",[paid(400),paid(420),paid(400,-20),paid(400,None)])
# 已冻结的可见分母。每行(题、组、必需子答集合)，另有重复入口
questions=[("a","操作","12"),("b","操作","1"),("c","协同","12"),("d","协同","1"),
           ("e","知识","1"),("f","操作","1"),("g","知识","1"),("a","操作","12")]
assert len({k for k,g,parts in questions})==len(set(questions))
def coverage(answers):
    need,done=Counter(),Counter()
    for k,g,parts in sorted(set(questions)):
        need[g]+=1
        if set(parts)<=set(answers.get(k,"")):done[g]+=1
    by={g:Q(done[g],n) for g,n in need.items()}
    return Q(sum(done.values()),sum(need.values())),by,sorted(g for g in by if by[g]==min(by.values()))
approved={"a":"12","b":"1","c":"1","e":"1"}
before=coverage(approved)
after=coverage(dict(approved,c="12"))
assert before==(Q(3,7),{"操作":Q(2,3),"协同":0,"知识":Q(1,2)},["协同"])
assert after[0]==Q(4,7) and after[2]==["协同","知识"]
print("G3 唯一题",before,after,"海战无分母，整体加权结论暂停")

# 预报驻留结束的事前硬约束，区间端点均含。材料缺段或预测迟交不评分。
def check(interval,truth,locked=99,revealed=111):
    if truth is None or locked>100 or locked>=revealed:return "未验"
    l,u=interval
    a,b=truth
    low=max(l-b,0,a-u)
    high=max(l-a,0,b-u)
    return ("相容" if high==0 else "失配" if low>0 else "待核",low,high,u-l)
assert check((2,5),(4,4))==("相容",0,0,3)
assert check((6,9),(4,4))==("失配",2,2,3)
assert check((2,5),(4,7))==("待核",0,2,3)
assert check((6,9),(4,7))==("待核",0,2,3)
assert check((2,5),None)==check((2,5),(4,4),101)=="未验"
print("G4",[(check((2,5),t),check((6,9),t)) for t in ((4,4),(4,7),None)])


# G5 经验主张的证据轴。根的断言结果为支持、同域相反或缺测。
# qualified 代表对当前去重后全集的独立有效判断，禁止传旧范围的判断。
def assessment(rows,qualified=False,teachable=False,transfer=False,deny=False,
               dispute=False,expired=False,universal=True,learner=(1,2),minimum=2,universe=None):
    roots={}
    for root,bit in rows:
        if universe is not None and root not in universe:continue # 旧域舍弃，外层另记未配对
        roots.setdefault(root,set()).add(bit)
    yes=no=0
    for bits in roots.values():
        known=bits-{None}
        if len(known)>1:dispute=True
        elif known=={True}:yes+=1
        elif known=={False}:no+=1
    refused=universal and no>0
    level="重复观察" if yes>=2 else "假设"
    if not roots or refused:level="待解"
    # 本例的全称仅指有限原域，两根均须有效全查。开放域或漏核不得升级。
    exhaustive=universe is not None and set(roots)==set(universe) and yes==len(roots)
    if qualified and (not universal or exhaustive) and not (refused or dispute or expired) and yes>=max(2,minimum):
        level="有条件支持"
        if teachable:level="已迁移" if transfer else "可教学"
    may_explain=not (deny or dispute or expired or refused) and level in ("有条件支持","可教学","已迁移")
    return level,yes,no,dispute,expired,refused,may_explain,learner


obs=[("a",True),("b",True)]
def audited(*args,**kwargs):
    return assessment(*args,universe=("a","b"),**kwargs)
assert assessment(obs,True,True,True)[0]=="重复观察"
assert assessment(obs,True,True,True,universe=("a","b","c"))[0]=="重复观察"
e=audited(obs,True,True,True)
assert e==("已迁移",2,0,False,False,False,True,(1,2))
assert audited(obs,True,True,True,deny=True)==e[:6]+(False,(1,2))
assert audited(obs,True,True,True,learner=(0,2))==e[:7]+((0,2),)
assert audited(obs,True,True,False)[0]=="可教学"
assert audited(obs,True,False,True)[0]=="有条件支持"
assert assessment(obs)[0]=="重复观察"
assert assessment([obs[0]]*2)[0:2]==("假设",1)
assert audited(obs+[("c",False)],True,True,True)==e
assert assessment(obs+[("c",False)],universe=("a","b","c"))[:7]==("待解",2,1,False,False,True,False)
assert assessment(obs+[("a",False)])[:7]==("假设",1,0,True,False,False,False)
assert audited(obs,True,True,True,expired=True)[4:7]==(True,False,False)
assert not assessment(obs+[("c",False)],universal=False)[5]
print("G5 成熟度、去重、冲突、过期、否决、许可、个人表现分验",e)

