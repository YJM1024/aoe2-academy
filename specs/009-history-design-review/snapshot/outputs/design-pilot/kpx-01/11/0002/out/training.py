"""11D 案例2。仅以本地构造值验算设计判据，无用户、实局或服务调用。"""
import csv
from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError((label, actual, expected))
    print(label, actual)


def table(name):
    with (HERE / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def bindings():
    rows = {r['维度']: r for r in table('dimensions.csv')}
    for key in ('k0.domain k0.signal k0.scale k0.trigger k0.cash k0.mapframe k1.subject '
                'k1.opportunities k1.latency k1.steps k1.terminal k1.completion k1.parallel '
                'k1.switch k1.visit k1.recognition k1.notice k1.repair k1.recovery k1.stability '
                'k1.loss k1.load k1.trend k1.novel k1.transfer k2.capacity k2.funding k3.visible '
                'k3.admissible k3.lesson k3.deviation k4.confidence k6.promise k6.joint').split():
        if rows['q.' + key]['主产物'] != key:
            raise ValueError(key)
    links = {r['上游返回路径']: r['输入'] for r in table('dependencies.csv')}
    check('T00 目录与供给', [links['supply.' + c] for c in
                         ('X06.b.4','X06.b.5','X18.d.1','X18.d.4','X18.d.5')],
          ['P06.1','P06.5','X18.c','X18.a','X18.b'])


def diff(a, b):
    return None if None in (a, b) else a - b


def classify(slack, inclusive=False):
    if slack is None:
        return '?'
    return 'S' if (slack >= 0 if inclusive else slack > 0) else 'F'


def lines(camera=True, evidence=True, resume=162000, when=None, alternative=False,
          a_start=140000, resources=True, visible=True, identified=None):
    # 原教学时间以游戏毫秒表示。默认无实际中断起点和无提示辨识答卷。
    hint, order, visit, safe = 144000, 146000, 149000 if camera else None, 152000
    back = 156000 if camera and not alternative else None
    done = resume if evidence else None
    overlap = max(0, min(160000, 155000) - max(a_start, 144000))
    a, b = classify(diff(160000, done)), classify(155000 - safe)
    joint = ('不适用' if resources is False or not overlap else '?' if resources is not True
             else 'F' if 'F' in (a, b)
             else '?' if '?' in (a, b) else 'S')
    repair = diff(done,when)
    return dict(response=order-hint, visit=diff(visit,hint), B=155000-safe,
                back=back, orderA=160000-159000, A=diff(160000,done), a=a, b=b,
                recovery=repair if repair is not None and repair >= 0 else None,
                overlap=overlap, both=joint,
                recognition=identified if camera is True and visible is True
                and type(identified) is bool else None)


def run_lines():
    v = lines()
    check('T01 原题，毫秒', v, dict(response=2000,visit=5000,B=3000,back=156000,
          orderA=1000,A=-2000,a='F',b='S',recovery=None,overlap=11000,both='F',recognition=None))
    for label, actual, names in [
        ('T02 去镜头', lines(camera=False), ['visit','back']),
        ('T03 去续产反馈', lines(evidence=False), ['A','a','both']),
        ('T04 补148秒中断', lines(when=148000), ['recovery'])]:
        changed = {k: actual[k] for k in v if actual[k] != v[k]}
        expected = {'visit':None,'back':None,'A':None,'a':'?','both':'?','recovery':14000}
        check(label, changed, {k:expected[k] for k in names})
        if set(names) != set(changed):
            raise ValueError('未按声明改变')
    remote = lines(alternative=True, resume=159500)
    check('T05 远程、接边、互斥、截止等号',
          (remote['back'],remote['A'],remote['both'],lines(a_start=155000)['both'],
           lines(resources=False)['both'],classify(0),classify(0,True)),
          (None,500,'S','不适用','不适用','F','S'))
    check('T06 另有无提示盲答，去呈现后只证到访',
          [(w['visit'],w['recognition']) for w in
           (lines(identified=True),lines(identified=True,visible=False))],
          [(5000, True),(5000,None)])


def rate(s, f, u):
    n, t = s+f, s+f+u
    return (F(s,n) if n else None, F(n,t) if t else None,
            (F(s,t),F(s+u,t)) if t else None)


def loss(single, dual, matched=True):
    a, b = rate(*single), rate(*dual)
    if matched is not True or a[0] is None or b[0] is None:
        return None
    return (100*(a[0]-b[0]),100*(a[2][0]-b[2][1]),100*(a[2][1]-b[2][0]))


def p90(durations):
    return sorted(durations)[(9*len(durations)+9)//10-1] if durations else None


def trend(device, completeness=True):
    x, y = [2000]*8 + [4000,5000], [3000]*8 + [8000,9000]
    if device != '键鼠甲' or not completeness or min(len(x),len(y)) < 10:
        return None
    return p90(y) - p90(x)


def run_baselines():
    check('T07 各线损失与界，百分点',
          [loss((19,1,0),(15,5,0)), loss((8,2,0),(9,1,0)), loss((9,1,0),(6,0,4))],
          [(20,20,20),(-10,-10,-10),(-10,-10,30)])
    check('T08 同难换基线、难度错配、断轨、零机会',
          [loss((s,10-s,0),(3,7,0),m) for s,m in ((9,True),(1,True),(9,False))]
          + [loss((9,1,0),(0,0,1)),rate(0,0,1)[:2],rate(0,0,0)[:2]],
          [(60,60,60),(-20,-20,-20),None,None,(None,0),(None,None)])
    check('T09 跨日恢复慢端后减前，毫秒', [trend('键鼠甲'),trend('设备乙'),trend('键鼠甲',False)],
          [4000,None,None])


# 小型状态机只验证已授权模拟值和投影字段。真实认证、存储和传输均未执行。
PHASES = ['准备','独答','锁定','揭晓','结束']
ROLES = ['备课','投屏','甲','乙','访客']
CHANNELS = ['题面','请求','缓存','缩略图','提示','导出','分享','书签']
PREFIX = (140000,144000,146000,149000)
HEAD = ('题07',PREFIX,('方案甲','方案乙','其他','保留判断'))


def view(role, phase, channel, current, future, private_owner='甲'):
    if (current is not True or role not in ROLES or role == '访客'
            or phase not in PHASES or channel not in CHANNELS):
        return ()
    if phase=='准备' and role!='备课':
        return ()
    revealed = phase in ('揭晓','结束')
    if channel in ('分享','导出','书签') and not revealed:
        return ()
    allowed = {'prefix': HEAD}
    if role == '备课' and channel=='题面':
        allowed['answer'] = future
    elif revealed and channel in ('题面','分享','导出','书签'):
        allowed['review'] = future
    if revealed and role==private_owner and channel=='题面':
        allowed['private'] = '本人评语'
    return tuple(sorted(allowed.items()))


def run_projection():
    checked = 0
    for role,phase,channel,current in product(ROLES,PHASES,CHANNELS,(False,True)):
        v = dict(view(role,phase,channel,current,'后效甲'))
        if not current or role=='访客':
            check_ok = not v
        else:
            blind = phase in PHASES[:3]
            reveal_ok = not blind or (role=='备课' and channel=='题面')
            check_ok = reveal_ok or v==dict(view(role,phase,channel,current,'后效乙'))
            check_ok &= 'private' not in v or (role=='甲' and not blind and channel=='题面')
            check_ok &= 'answer' not in v or (role=='备课' and channel=='题面')
            check_ok &= 'review' not in v or not blind
        if not check_ok:
            raise ValueError((role,phase,channel,current))
        checked += 1
    check('T10 投影组合数',checked,400)
    check('T11 独答、投屏、本人、同学、旧链接',
          [sorted(dict(view(*args,'后效'))) for args in [
              ('甲','独答','题面',True),('投屏','锁定','题面',True),
              ('甲','揭晓','题面',True),('乙','揭晓','题面',True),
              ('甲','结束','书签',False)]],
          [['prefix'],['prefix'],['prefix','private','review'],['prefix','review'],[]])


class Barrier:
    # 同一空间、题目修订、全局轮号，甲两个账户已获准映射为同一个人。
    def __init__(self):
        self.people = {'一房':{'甲号':'甲'}, '二房':{'甲别号':'甲','乙号':'乙'}}
        self.locked, self.closed, self.revealed = {}, set(), False

    def submit(self, room, account, key, response, current=True):
        person = self.people.get(room,{}).get(account)
        if current is not True or not person:
            return '不可用'
        if person in self.locked:
            return '原回执' if self.locked[person]==(key,response) else '拒覆盖'
        if self.revealed or room in self.closed:
            return '拒迟交'
        self.locked[person]=(key,response)
        return '已锁'

    def reveal(self):
        if self.closed != self.people.keys():
            return '等待其余房间'
        self.revealed=True
        return '统一揭晓'


def run_barrier():
    b = Barrier()
    values = [b.submit('一房','甲号','A','原答'), b.submit('一房','甲号','A','原答'),
              b.submit('二房','甲别号','B','改答'),b.submit('一房','甲号','A','原答',False)]
    b.closed.add('一房')
    values.append(b.reveal())
    b.closed.add('二房')  # 乙到期未交
    values.extend([b.reveal(),b.submit('二房','乙号','C','补交'),len(b.locked)])
    check('T12 同轮跨房与断线重试',values,['已锁','原回执','拒覆盖','不可用','等待其余房间','统一揭晓','拒迟交',1])

def grade(proposal, rubric_known=True):
    # [有据依据、时限可达、库存、替代与退出]。未识别新解先复核。
    if rubric_known is not True:
        return '待复评'
    if any(x is False for x in proposal):
        return '有据否决'
    if len(proposal)!=4 or not all(x is True for x in proposal):
        return '待补证'
    return '通过'


def novel(series, match, roster, exposure, complete=True):
    if complete is not True or not series or not match or not roster:
        return False
    return all(p in exposure and not ({series,match} & exposure[p]) for p in roster)


def c04(visible, cutoff=407, valid_until=None, identification=None, complete=True, opportunity=None):
    # 构造的单一视野渠道，每游戏毫秒完整采样。仅用到截止为止的个人观测。
    # None 缺轨，() 全窗证无。valid_until 是另证的当前情报失效开端，单位游戏秒。
    # identification 仅接收已配对的独立盲答 (可呈现刺激秒, 锁答秒, 是否辨对)。
    end = cutoff * 1000
    first = last = None
    if visible:
        lo = max(400, visible[0]) * 1000
        hi = min(460000, visible[1]*1000, end+1)
        if lo < hi:
            first, last = lo, hi-1
    covered = visible is not None and complete is True
    direct = True if last == end else False if covered else None
    if last is None:
        current = '未见' if covered else '待核'
    elif direct:
        current = '现见'
    elif valid_until is None or not covered:
        current = '时效待核'
    else:
        current = '仍有效' if end < valid_until*1000 else '历史已过期'
    recognized = None
    if first is not None and identification is not None:
        stimulus, locked, right = identification
        if (None not in (stimulus,locked) and first <= stimulus*1000 <= last and stimulus <= locked <= cutoff
                and type(right) is bool):
            recognized = right
    # 揭晓后另证时限可行、净取舍支持和确实未动。只允许按本题预定标准复盘。
    may_score = (current in ('现见','仍有效') and recognized is True
                 and opportunity is not None and len(opportunity)==3
                 and all(x is True for x in opportunity))
    return dict(first=first if covered else None, earliest_proved=first, last=last,
                age=diff(end,last) if covered else None, direct=direct, current=current,
                recognition=recognized, blame='可评错失' if may_score else '不归责')


def remedial(cash, need, baseline, receipt, duty, alternate, impact, visible):
    # C01 首次已具其余前置。C03 的 False 表示有完整渠道证据证明未收到。
    c1 = ('补余额与应付' if None in (cash,need) else
          '先查采集与支付' if cash < need else '核选中和排队反馈')
    c2 = ('补同难基线' if baseline is None else '先练单线躲避' if baseline < F(4,5)
          else '对照双线安置与返回')
    if receipt is True or alternate is True:
        c3 = '核辨认和选兵'
    elif receipt is False and duty is True and alternate is False and impact is True:
        c3 = '练传递'
    else:
        c3 = '补接收与职责证据'
    return c1,c2,c3,c04(visible)


def run_diagnosis():
    a = remedial(50,50,F(9,10),True,True,False,True,(405,410))
    b = remedial(49,50,F(1,10),False,True,False,True,None)
    check('T13 C01至C04 两侧', [x[:3]+(x[3]['current'],x[3]['blame']) for x in (a,b)],
          [('核选中和排队反馈','对照双线安置与返回','核辨认和选兵','现见','不归责'),
           ('先查采集与支付','先练单线躲避','练传递','待核','不归责')])
    check('T14 C03 只有发送、独立视野、职责不明、变更无影响',
          [remedial(50,50,None,*x,None)[2] for x in [
              (None,True,False,True),(False,True,True,True),
              (False,False,False,True),(False,True,False,False)]],
          ['补接收与职责证据','核辨认和选兵','补接收与职责证据','补接收与职责证据'])
    good = [True]*4
    first = [True,False,True,True]
    check('T15 首答、新解、两名复评、纠偏不改初分',
          [grade(first),grade(good,False),grade(good),grade(good),grade(first),grade([True,None,True,True])],
          ['有据否决','待复评','通过','通过','有据否决','待补证'])
    people = ['甲','乙']
    seen = {'甲':{'原局1','系列1'},'乙':{'系列2'}}
    check('T16 曝光筛查', [novel(s,m,people,seen,c) for s,m,c in [
          ('系列3','原局3',True),('系列3','原局1',True),('系列1','原局4',True),
          ('系列2','原局5',True),('系列3','原局3',False)]],
          [True,False,False,False,False])


def next_task(goal, stable, limit, choices, pending):
    if limit<1:
        return ['停止'],pending
    if goal not in ('判断','恢复'):
        return ['重核目标'],pending
    kind = ('判断' if goal=='判断' else '接力' if stable is True and limit>=2 else '单线')
    pool = [x for x in choices if x['task']==kind and x['load']<=limit and x['allowed'] is True]
    if not pool:
        return ['缺合规题'],pending
    choice = min(pool,key=lambda x:(-len(x['splits']),x['load'],x['id']))
    return [choice['id']]*(2 if kind=='单线' and limit==1 and stable is True else 1),pending


def run_profile():
    # 合成首答，仅末题进入九成箱，缺信心不影响判分分母。
    marked = [(1,None),(1,None),(1,None),(0,F(9,10))]
    calibrated = [(s,c) for s,c in marked if c is not None and F(9,10)<=c<=1]
    bias = sum(c-s for s,c in calibrated)/len(calibrated)
    actual = (rate(sum(s for s,_ in marked),1,0)[0],rate(1,1,0)[0],
              (len(calibrated),bias),rate(0,0,0)[0])
    check('T17 甲四轨',actual,(F(3,4),F(1,2),(1,F(9,10)),None))
    choices = [dict(id=i,task=t,load=k,splits=set(s),allowed=True)
               for i,t,k,s in [('反证','判断',1,'AB'),('回忆','判断',1,'A'),
                               ('返回','单线',1,'B'),('双线','接力',2,'BC')]]
    pending = ('判断补练','恢复待验','异局缺题')
    snapshot = (marked,choices,pending)
    before = deepcopy(snapshot)
    inputs = [('判断',False,2),('恢复',False,2),('恢复',True,2),('恢复',True,1)]
    rows = [next_task(*x,choices,pending) for x in inputs]
    check('T18 原目标、改目标、增能力、降上限',[r[0] for r in rows],
          [['反证'],['返回'],['双线'],['返回','返回']])
    check('T19 分派不丢项、原题库不变、无材料、停止',
          (all(r[1]==pending for r in rows),snapshot==before,
           next_task('恢复',False,1,choices[-1:],pending)[0],
           next_task('恢复',False,0,choices,pending)[0]),(True,True,['缺合规题'],['停止']))


# 只演算甲、双线恢复、甲期这份预分派。slot 是冻结的分派位置，order 是实际开题顺序。
TARGET = ('甲','双线恢复','甲期')
PLAN = {1:'首测', 2:'首测', 3:'延迟', 4:'延迟'}


def sample():
    # 每行并排放两种独立许可的模拟回执。已核别名和同源关系，series/match 是根键。
    return [dict(slot=i,order=i,attempt_key='答'+str(i),learner='甲',period='甲期',
                 phase=PLAN[i],day=0 if i<=2 else 9,skill='双线恢复',
                 series='组'+str(i-1),match='图'+str(i-1),known=True,exposure_ok=True,
                 shown=True,approved=True,mode='未见迁移',locked_first=True,live=True,
                 opportunity=True,hint=False,matched=True,equivalent=True,absent=False,
                 feedback=True,correct=True,done=True,restored=True) for i in PLAN]


def exposure_check(rows, learner):
    # 先仅从有权的曝光回执查本人所有展示。任何成绩筛选都不能移除已经发生的接触。
    # 此小例先查入轮前曝光，再与本轮一切更早的展示求交。无合法次序的项可能在前。
    seen = {'练习系列'}
    result = []
    for row in rows:
        if row.get('learner') != learner or row.get('exposure_ok') is not True:
            result.append('曝光待核')
            continue
        series, match = row.get('series'), row.get('match')
        if not series or not match or row.get('shown') is not True:
            result.append('未展示' if row.get('shown') is False else '曝光待核')
            continue
        earlier_missing = any(not any(p.get('slot')==s for p in rows)
                              for s in PLAN if type(row.get('slot')) is int and s<row['slot'])
        unknown = row.get('known') is not True or earlier_missing
        same_series, same_match = series in seen, match in seen
        for prior in rows:
            if prior is row:
                continue
            a, b = prior.get('order'), row.get('order')
            if type(a) is int and type(b) is int and a>0 and b>0 and a>b:
                continue
            # learner、order 为独立获准的分派索引。身份不清不能推定为他人。
            if prior.get('learner') and prior['learner'] != learner:
                continue
            if prior.get('exposure_ok') is not True:
                unknown = True
                continue
            if prior.get('shown') is False:
                continue
            if (not prior.get('learner') or prior.get('shown') is not True
                    or not prior.get('series') or not prior.get('match')):
                unknown = True
                continue
            same_series |= series == prior['series']
            same_match |= match == prior['match']
        result.append('重复' if same_match else '已见' if same_series else
                      '曝光待核' if unknown else None)
    return result


def final_mark(row):
    # 只接受本题同版、已核有效的原判布尔值。申诉存在时，相同原答只取有效裁决。
    correct = row.get('correct')
    if 'appeal' in row:
        case = row['appeal']
        if not case or case.get('attempt') != row.get('attempt_key'):
            return 'U','待复评'
        _, verdict = review(correct,case.get('evidence'),case.get('votes'),case.get('chair'),row.get('learner'))
        if verdict not in ('通过','退回'):
            return 'U',verdict
        correct = verdict == '通过'
    if type(correct) is not bool:
        return 'U',correct if correct in ('待裁决','待复评','待补证') else '判分待核'
    if row.get('feedback') is not True:
        return 'U','反馈未判'
    ends = (row.get('done'),row.get('restored'))
    if not all(type(v) is bool for v in ends):
        return 'U','执行或恢复待核'
    return ('S' if correct and all(ends) else 'F'),None


def audit_transfer(probes):
    # 回执乱序按已核开题序处理。同一回执重传合并；同位异文或同号异用挂起。
    rows = []
    index = {'slot','learner','order','approved','exposure_ok'}
    exposure = {'series','match','shown','known'}
    for source in probes:
        # 先裁剪授权，分派索引本例始终合法可读。回执按值及类型比较，1 不能顶替 True。
        row = {k:source[k] for k in source if k in index or
               (source.get('exposure_ok' if k in exposure else 'approved') is True)}
        if not any(row==p and all(type(row[k]) is type(p[k]) for k in row) for p in rows):
            rows.append(row)
    def valid_number(x):
        return type(x) in (int, F)
    def ordered(row):
        return type(row.get('order')) is int and row['order']>0
    rows.sort(key=lambda r:r['order'] if ordered(r) else 0)
    slots = Counter(x.get('slot') for x in rows)
    orders = Counter(x.get('order') for x in rows)
    attempts = Counter(x.get('attempt_key') for x in rows if x.get('approved') is True)
    novel_flags = exposure_check(rows,TARGET[0])
    details = []
    for i,x in enumerate(rows):
        slot = x.get('slot')
        phase = PLAN.get(slot) if type(slot) is int else None
        reason = None
        if x.get('approved') is not True:
            reason = '撤权' if x.get('approved') is False else '成绩授权待核'
        elif not phase or slots[slot]!=1:
            reason = '分派缺据或冲突'
        elif not x.get('attempt_key') or attempts[x['attempt_key']]!=1:
            reason = '作答身份待核'
        elif not ordered(x) or orders[x['order']]!=1:
            reason = '次序待核'
        elif x.get('learner')!=TARGET[0]:
            reason = '主体不符或待核'
        elif x.get('skill')!=TARGET[1]:
            reason = '技能不符或待核'
        elif x.get('period')!=TARGET[2]:
            reason = '周期不符或待核'
        elif x.get('phase')!=phase:
            reason = '批次不符'
        elif novel_flags[i]:
            reason = novel_flags[i]
        else:
            day = x.get('day')
            in_window = valid_number(day) and (0<=day<1 if phase=='首测' else 7<=day<=14)
            # 预排顺序须与真实序及相对培训结束的时距相容，不能仅依行序或自报批次。
            reversed_order = any(ordered(p) and type(p.get('slot')) is int
                and p['slot'] in PLAN and p['slot']<slot and
                (p['order']>x['order'] or (p.get('approved') is True
                 and valid_number(p.get('day')) and valid_number(day) and p['day']>day))
                for p in rows)
            if not in_window:
                reason = '时距不符'
            elif reversed_order:
                reason = '次序矛盾'
            elif x.get('mode')!='未见迁移':
                reason = '非迁移首试'
            else:
                rules = [('absent',False,'失访'),('locked_first',True,'未证先答后揭'),
                         ('live',True,'非实操新局'),('opportunity',True,'无机会'),
                         ('hint',False,'辅助'),('matched',True,'难度或设备异组'),
                         ('equivalent',True,'换图目标不等价')]
                for key, expected, label in rules:
                    if x.get(key) is not expected:
                        reason = label if type(x.get(key)) is bool else {
                            'opportunity':'机会','absent':'出席','locked_first':'提交屏障',
                            'live':'实操来源','hint':'提示','matched':'难度或设备',
                            'equivalent':'换图等价性'}[key]+'待核'
                        break
        status,why = ('-',reason) if reason else final_mark(x)
        details.append((slot,phase,status,why))
    for slot,phase in PLAN.items():
        if not slots[slot]:
            details.append((slot,phase,'-','分派缺回执'))
    return details


def assess(probes):
    details = audit_transfer(probes)
    summary = {}
    for phase in ('首测','延迟'):
        n = Counter(s for _,p,s,_ in details if p==phase)
        summary[phase] = [n['S'],n['S']+n['F']]
    gaps = [why for _,_,_,why in details if why]
    return summary,gaps,not gaps and all(v==[2,2] for v in summary.values())


def run_transfer():
    probes = sample()
    check('T20 假设全部合格的延迟流程',assess(probes),
          ({'首测':[2,2],'延迟':[2,2]},[],True))
    bad = [dict(series='组0'), dict(match='图0'),dict(known=False),dict(opportunity=False),
           dict(hint=True),dict(matched=False),dict(equivalent=False),dict(absent=True),
           dict(day=6),dict(feedback=False),dict(approved=False)]
    outcomes = [assess(probes[:-1]+[dict(probes[-1],**variant)]) for variant in bad]
    check('T21 逐一替换末次复测',
          [x[1][0] for x in outcomes],
          ['已见','重复','曝光待核','无机会','辅助','难度或设备异组',
           '换图目标不等价','失访','时距不符','反馈未判','撤权'])
    check('T22 排除后分母及已证恢复失败',
          (all(x[0]['延迟']==[1,1] and not x[2] for x in outcomes),
           assess(probes[:-1]+[dict(probes[-1],restored=False)])),
          (True,({'首测':[2,2],'延迟':[1,2]},[],False)))
    check('T23 固定其他条件仅翻转末题可用标志',
          [assess(probes[:-1]+[dict(probes[-1],approved=x)])[2] for x in (False,True)],
          [False,True])



def recalc(state, old=None, changed=()):
    # 小型依赖表，依次执行。没有读取某一轨，不得用该轨解释行为。
    rules = [
        ('visit', ('camera', 'hint'), lambda c,h:diff(c,h)),
        ('recognition', ('screen','blind','visit'), lambda v,b,t:b
         if v is True and type(b) is bool and t is not None else None),
        ('response', ('cmd','hint'), diff),
        ('A', ('deadline','feedback'),diff),
        ('a', ('A',),classify),
        ('b', ('safe',),lambda t: classify(diff(155000,t))),
        ('both', ('a','b'),lambda a,b:'F' if 'F' in (a,b) else '?' if '?' in (a,b) else 'S'),
        ('return_practice', ('a',), lambda a: {'S':'按时','F':'练返回','?':'先补反馈'}[a]),
    ]
    memo = dict(old or {})
    dirty = set(changed)
    for key, dependencies, method in rules:
        if old is None or dirty.intersection(dependencies):
            memo[key] = method(*(state[k] if k in state else memo[k] for k in dependencies))
            dirty.add(key)
    return memo, sorted(dirty.intersection(memo))


def review(initial, new_evidence, reviewers, chair=None, learner='甲'):
    # 冻结的模拟主体索引，查不到或未获本轮资格不能表决。真实人员映射与任职关系需回查。
    people={'甲':'u','甲别名':'u','评甲':'a','评乙':'b','评丙':'c','丙别名':'c','甲评别名':'a'}
    learner_id=people.get(learner)
    def actor(name):
        uid=people.get(name) if isinstance(name,str) else None
        return uid if learner_id and uid in ('a','b','c') and uid!=learner_id else None
    allowed = ('通过','退回')
    if (not new_evidence or not isinstance(reviewers,dict) or len(reviewers)!=2
            or not all(actor(n) for n in reviewers) or len({actor(n) for n in reviewers})!=2
            or any(v not in allowed for v in reviewers.values())):
        return initial, '待复评'
    if len(set(reviewers.values()))==1:
        return initial, next(iter(reviewers.values()))
    if (not isinstance(chair,tuple) or len(chair)!=2 or not chair[0]
            or not actor(chair[0]) or actor(chair[0]) in {actor(n) for n in reviewers} or chair[1] not in allowed):
        return initial, '待裁决'
    return initial, chair[1]


def changes():
    state = dict(camera=149000,hint=144000,screen=True,blind=True,cmd=146000,
                 deadline=160000,feedback=162000,safe=152000)
    original, _ = recalc(state)
    for idx, patch, expected in [
        ('T24',dict(camera=None),['recognition','visit']),
        ('T25',dict(feedback=None),['A','a','both','return_practice']),
        ('T26',dict(deadline=163000),['A','a','both','return_practice'])]:
        new = {**state, **patch}
        partial, fields = recalc(new,original,patch)
        full, _ = recalc(new)
        check(idx+' 受影响字段与全量一致', (fields,partial==full), (expected,True))
        if any(partial[k]==original[k] for k in expected):
            raise ValueError('测试应翻转指定值')
    def readable(token, current, valid, replayed, approved):
        return token == current and valid and replayed and approved
    check('T27 旧代、未复验、未启用、新发布',
          [readable(*x) for x in [(1,2,True,True,True),(2,2,True,False,False),
                                   (2,2,True,True,False),(2,2,True,True,True)]],
          [False,False,False,True])
    opinions={'评甲':'通过','评乙':'退回'}
    check('T28 两评冲突，独立裁决后保留原答',
          [review('原锁答','新证',opinions,v) for v in (None,('评丙','通过'))],
          [('原锁答','待裁决'),('原锁答','通过')])



def rerank():
    old = dict(source='原局甲摘要',build='旧构建',observer='甲',cutoff=(149000,2),
               facts=PREFIX,solutions=('返镜','远程'),rubric='R1',hints=())
    before = deepcopy(old)
    bank = [dict(id='练习'+str(i),task='判断',load=1,splits={'观察','解释'},
                 allowed=True,after=y) for i,y in enumerate(['失败','成功'])]
    def select(records):
        allowed_columns = ('id','task','load','splits','allowed')
        public = [{k:r[k] for k in allowed_columns} for r in records]
        return next_task('判断',False,2,public,('判断','恢复','异局'))
    first = select(bank)
    bank[0]['after'], bank[1]['after'] = bank[1]['after'], bank[0]['after']
    check('T29 仅改后效、反转输入顺序、历史一致',
          (first[0],first==select(bank),first==select(bank[::-1]),old==before),
          (['练习0'],True,True,True))
    altered = [dict(old,**{k:None}) for k in old]
    check('T30 逐字段篡改历史题检测数',
          sum(any(x[k]!=before[k] for k in before) for x in altered),8)


def run_revisions():
    window = (405,406)
    historical = remedial(50,50,None,None,None,None,None,window)[3]
    check('T31 C04 已见后丢失，不以截止瞬间覆盖历史', historical,
          dict(first=405000,earliest_proved=405000,last=405999,age=1001,
               direct=False,current='时效待核',recognition=None,blame='不归责'))
    signals = [c04(window,valid_until=x) for x in (407,408)]
    signals += [c04(x) for x in ((),None,(407,408),(408,409))]
    signals += [c04(window,complete=False)]
    check('T32 到期、有效、未见、缺轨、同刻、事后、前段缺口',
          [(x['first'],x['earliest_proved'],x['current']) for x in signals],
          [(405000,405000,'历史已过期'),(405000,405000,'仍有效'),(None,None,'未见'),
           (None,None,'待核'),(407000,407000,'现见'),(None,None,'未见'),(None,405000,'时效待核')])
    answers = [c04(window,identification=v) for v in
               ((405,406,True),(405,406,False),(406,407,True),(405,408,True),None)]
    check('T33 盲答命中、漏辨、刺激越窗、迟答、缺答均不归责',
          ([x['recognition'] for x in answers],all(x['blame']=='不归责' for x in answers)),
          ([True,False,None,None,None],True))
    check('T33b 另证可行、取舍、未动后可评。过期、缺取舍、缺辨认各退回',
          [c04(window,valid_until=t,identification=(405,406,r),
               opportunity=(True,net,True))['blame'] for t,net,r in
           ((408,True,True),(407,True,True),(408,None,True),(408,True,None))],
          ['可评错失','不归责','不归责','不归责'])

    def variant(index=-1,**changes):
        probes = sample()
        probes[index].update(changes)
        return probes
    def tail(rows):
        summary,gaps,ok = assess(rows)
        return summary['延迟'],gaps,ok
    mismatches = [dict(learner='乙'),dict(skill='双线识别'),dict(period='乙期'),
                  dict(phase='首测'),dict(mode='复习'),dict(live=False),dict(locked_first=False)]
    check('T34 只改末题的主体、技能、周期、批次、模式、实操或提交屏障',
          [tail(variant(**p)) for p in mismatches],
          [([1,1],[reason],False) for reason in ('主体不符或待核','技能不符或待核',
           '周期不符或待核','批次不符','非迁移首试','非实操新局','未证先答后揭')])
    check('T35 首测与延迟实际时距边界',
          [assess(variant(i,day=d))[2] for i,d in [(0,-1),(1,F(1,2)),(1,1),
           (0,10),(2,F(699,100)),(2,7),(3,14),(3,F(1401,100))]],
          [False,True,False,False,False,True,True,False])
    p = sample()
    swapped = variant(order=3)
    swapped[2]['order']=4
    check('T36 乱序送达、重放、实际次序倒置、时距倒置、同号、同位异文、缺回执',
          [assess(x)[2] for x in (p[::-1],p+[p[-1]],swapped,variant(day=8),
           variant(attempt_key='答3'),p+[dict(p[-1],correct=False)],p[:-1])],
          [True,True,False,False,False,False,False])
    votes = {'评甲':'通过','评乙':'退回'}
    dispute = review('原锁答','新证',votes)[1]
    check('T37 待裁决、空判、任意真值、未核执行与恢复均不入已判分母',
          [tail(variant(**v)) for v in (dict(correct=dispute),dict(correct=None),dict(correct=1),
           dict(done=None),dict(restored=None))],
          [([1,1],[r],False) for r in ('待裁决','判分待核','判分待核','执行或恢复待核','执行或恢复待核')])
    case = dict(attempt='答4',evidence='有权同版证据',votes=votes)
    appeals = [dict(case,chair=x) for x in (None,('评甲','通过'),('评丙','通过'),('评丙','退回'))]
    appeals += [dict(case,attempt='答3'),dict(case,votes={'评甲':'通过','评乙':'待复评'}),
                dict(case,votes={'评甲':'通过','评乙':'通过'})]
    check('T38 申诉触发重计，冲突、自裁、通过、退回、错答卷、缺有效票、同意',
          [tail(variant(correct=False,appeal=x)) for x in appeals],
          [([1,1],['待裁决'],False)]*2 + [([2,2],[],True),([1,2],[],False)] +
          [([1,1],['待复评'],False)]*2 + [([2,2],[],True)])
    denials = [dict(case,chair=(n,'通过')) for n in ('甲','甲别名','甲评别名','无登记')]
    denials += [dict(case,votes={n:'通过','评甲':'通过'}) for n in ('甲','甲别名','甲评别名','无登记')]
    check('T38b 同人、自裁、别名重复和未授权评阅不计分',
          [tail(variant(correct=False,appeal=x)) for x in denials],
          [([1,1],['待裁决'],False)]*4 + [([1,1],['待复评'],False)]*4)
    assert review(False,True,{'评甲':'通过','评乙':'通过'},learner='评甲')[1]=='待复评'
    assert review(False,True,votes,('评丙','通过'),learner='丙别名')[1]=='待裁决'
    prior = variant(series='组0')
    withdrawn = deepcopy(prior)
    withdrawn[0] = {k:prior[0][k] for k in ('learner','slot','order','exposure_ok','series','match','shown')}
    withdrawn[0]['approved']=False
    check('T39 已展示的同系列首测仅撤成绩权，曝光不消失',
          [assess(x) for x in (prior,withdrawn)],
          [({'首测':[2,2],'延迟':[1,1]},['已见'],False),
           ({'首测':[1,1],'延迟':[1,1]},['撤权','已见'],False)])
    unavailable = deepcopy(withdrawn)
    unavailable[0]=dict(slot=1,order=1,learner='甲',approved=False,exposure_ok=False)
    check('T40 再撤独立曝光许可，后续待核。只撤末题不改先前资格',
          [assess(x) for x in (unavailable,variant(exposure_ok=False))],
          [({'首测':[0,0],'延迟':[0,0]},['撤权']+['曝光待核']*3,False),
           ({'首测':[2,2],'延迟':[1,1]},['曝光待核'],False)])
    check('T41 同人异技能、异期、提示也留曝光，已证他人或未展示不污染本人',
          [assess([dict(prior[0],**patch)]+prior[1:])[0]['延迟'] for patch in (
           dict(skill='双线识别'),dict(period='乙期'),dict(hint=True),dict(learner='乙'),dict(shown=False))],
          [[1,1]]*3+[[2,2]]*2)
    fields = tuple(p[-1])
    nulls = [variant(**{k:None}) for k in fields]
    missing = [p[:-1]+[{k:v for k,v in p[-1].items() if k!=key}] for key in fields]
    check('T42 逐一缺值、缺键时拒晋级数',
          (sum(not assess(x)[2] for x in nulls),sum(not assess(x)[2] for x in missing)),(26,26))
    check('T43 无机会、资格未核、适格未判、已证失败和成功分列',
          [audit_transfer(variant(**patch))[-1][2:] for patch in (
           dict(opportunity=False),dict(opportunity=None),dict(feedback=False),
           dict(restored=False),dict(restored=True))],
          [('-','无机会'),('-','机会待核'),('U','反馈未判'),('F',None),('S',None)])
    check('T44 未证资源、逆序中断、未知判据、权限待核、只读原答不改',
          (lines(resources=None)['both'],lines(when=163000)['recovery'],
           grade([True,True,True,'待裁决']),view('甲','揭晓','题面','待核','后效'),p==sample()),
          ('?',None,'待补证',(),True))


if __name__ == '__main__':
    print('仅合成设计验算，不含真人成绩、产品联机测试或真实权限校验。')
    bindings()
    run_lines()
    run_baselines()
    run_projection()
    run_barrier()
    run_diagnosis()
    run_profile()
    run_transfer()
    changes()
    rerank()
    run_revisions()
