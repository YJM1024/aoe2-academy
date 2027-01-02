"""009 r1 T073、T074 · 受托人离线课堂，全部输入为已曝光材料。只读，不签发。"""
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from itertools import product
import csv
import json
import re
import sys
from pathlib import Path
from runpy import run_path

K = Path(__file__).resolve().parent
D = K.parent
# 只装入 009 内已验的教学程序。切换其版本要按对应包清单重验本题。
SOURCES = {
    '09-ai-review/09C-vectors.json': '58cb198f24911b21d2b177f93da4564d44a53e3d3e817a59885ddcd2349aae45',
    '10-cross-match/10A.py': 'b60fa771a219b18fd1f18bd253710d4743d50b8eff486b68544c4d12e79bce89',
    '11-knowledge/11A1.json': '1fc4ab465406417b16c82fe70a01b9df7ebcea6a9a4a371411e40457838e80e7',
    '10-cross-match/research.py': 'aa2ef15706745e20d395524b59892fef483658a4c6eaf9f85f9e448db1ba5541',
    '12-wiki-data/12D.py': '0cb25bb019fa2690bed51f5341b7adc4464a259d1fb74f5bd822f464915ee35c',
    '11-knowledge/11A2.py': '02b49ae08c98420563689e6a7b109732a25e0959ce764a82ce7956b0bf94327c',
    '11-knowledge/11C3.py': 'b18bff68af0a9a00ea97f9c07462e16de30c374ce8b7a1dfc665b40bb37d907f',
    '11-knowledge/11C1.py': 'ad5cedcd7ca6a2276bb062407abca5a6e3766991815337e196d2ad57a0332dd0',
    '09-ai-review/bridge.json': '3baa8069441e1f3564b52f61fa5b47f70f32f54ea584972dfb1e97e5cea1c16d',
}


def locked(name):
    rel, = [k for k in SOURCES if k.endswith('/' + name)]
    path = D / rel
    if sha256(path.read_bytes()).hexdigest() != SOURCES[rel]:
        raise ValueError(rel)
    return json.loads(path.read_text('utf-8')) if name.endswith('.json') else run_path(str(path))


# 本题只读四份原料和五页交件。先核同版，再按对象、原句、观察席、时钟逐项验。
LOCATION_SOURCES = {
    '09F-input.json': '06fc182eb25e0d3dad441d9e679fed91efe0cd39c74cf61a8e0c3f511d176a3c',
    '09F-claims.csv': 'b7afef46a34b283fb73a64976922cb026d7802f33374276d0778a5ede7974d83',
    'evidence.md': '15c4daa24c6cf376c3b44657a10f6bc75fa0e2c1b8961622f5e4b90c3c1e9f81',
}


def location_input():
    """离线完整复核权。09 的原卡、映射、分句与出站样例只作同根核对。"""
    def read(name):
        path = (D.parents[1] / 'docs/architecture/ai-review' if name == 'evidence.md'
                else D / '09-ai-review') / name
        data = path.read_bytes()
        if sha256(data).hexdigest() != LOCATION_SOURCES[name]:
            raise ValueError(name)
        return data.decode('utf-8')

    return dict(bridge=locked('bridge.json'), basis=json.loads(read('09F-input.json')),
                raw=read('evidence.md').splitlines(),
                rows=list(csv.DictReader(read('09F-claims.csv').splitlines())),
                pages={p.name:p.read_text('utf-8') for p in K.glob('11D1*.md')})


def verify_location(*, bridge, basis, raw, rows, pages):
    """限定 FG-01 的教学样例。显式验句，不做任意自然语言的自动判定。"""
    def need(ok, why):
        if not ok:
            raise ValueError(why)

    def line(atom, scope):
        item = basis['atoms'][atom]
        n = item['line']
        need(item['scope'] == scope and 1 <= n <= len(raw), atom)
        return raw[n - 1]

    def clock(ms):
        need(type(ms) is int and ms >= 0 and ms % 1000 == 0, '游戏毫秒')
        return '%02d:%02d' % divmod(ms // 1000, 60)

    c, p, a = basis['case'], bridge['prior'], bridge['after']
    need(basis['source'] == 'docs/architecture/ai-review/evidence.md'
         and basis['sha256'] == LOCATION_SOURCES['evidence.md']
         and basis['use'] == bridge['scope'] == 'synthetic-only'
         and basis['branch'] == bridge['branch'] == 'observed'
         and basis['clock'] == bridge['clock'] == 'game-ms', '观察域')
    fixture = basis['fixture']
    need(bridge['match'] == fixture['match'] == 'FG-01' and bridge['build'] == fixture['build'] == 'G1'
         and bridge['revisions'] == [fixture[k] for k in ('fact','tactic','definition','report')]
         == ['F1','T1','V1','R1'] and bridge['task_root'] == c['task_root'] == 'FG-01/A/1'
         and bridge['question'] == c['question'] == 'FG-01/A/1/S'
         and bridge['actor'] == c['seat'] == 'A' and c['route'] == p['route'] == 'S'
         and bridge['members'] == c['actors'] == ['a9','a10','a11','a12'], '同版同席同队')
    sources = dict(goal_ms='E06.a', seen_ms='E06.seen', delivered_ms='E06.d', release_ms='E06.c',
                   deadline_ms='E06.a', inclusive='E06.a', travel_ms='E06.b', ordered_ms='E08.order',
                   accepted_ms='E08.accept', started_ms='E08.start', arrived_ms='E08.arrive',
                   breach_ms='E09.breach')
    for key, atom in sources.items():
        layer = p if atom.startswith('E06') else a
        need(type(c[key]) is type(layer[key]) and c[key] == layer[key] and basis['case_sources'][key] == atom, key)
    need((p['goal_ms'], p['seen_ms'], p['delivered_ms'], p['release_ms'])
         == (1488000,1510000,1512000,1512000) and
         bridge['scenario'] == dict(parent='FG-01/F1', branch='simulation', diff=dict(proposed_ms=1522000)),
         '事前与推演')
    place = line('E01.game', 'public')
    need('西坡 W、渡口 F、南外路 S、东门 G、内侧 I。道路 W–F–G 和 W–S–G 分开。' in place, '地名表')
    need(p['inclusive'] is c['inclusive'] is True and p['guaranteed'] is True
         and '24:48 玩家一的训练计划要求西坡四骑整队最晚 26:00 到东门交接，允许等时' in line('E06.a','A')
         and '25:12 路线表给出外路可通且耗时 42 秒' in line('E06.b','A')
         and 'a9–a12 自 24:40 在 W 警戒，至 25:12 无硬性锁定' in line('E06.c','A')
         and '25:10 玩家一的侦察单位' in line('E06.seen','scout')
         and '25:12 该信息送达决策端且仍有效' in line('E06.d','A'), '事前输入')
    need('25:34 到 26:30 玩家二控制 F' in line('E07.block','process')
         and '玩家一的通行确认在 25:36 送达' in line('E07.receipt','process')
         and (a['blocked_ms'], a['confirmed_ms']) == (1534000,1536000), '控制与确认')
    moment, goal, breach = map(clock, (a['arrived_ms'], p['deadline_ms'], a['breach_ms']))
    need(a['coverage_closed_ms'] == [1512000,1540000] and
         a['ordered_ms'] == a['accepted_ms'] == a['started_ms'] == 1540000 and
         '25:40 同序列下令、受理并启动，查询确认近路被封，选择 S。' in line('E08.start','process'),
         '实际启动')
    arrival = re.findall(r'四骑 (\d\d:\d\d) 到 ([A-Z]) (内侧|外侧)，', line('E08.arrive','process'))
    need(arrival == [(moment,'G','内侧')], 'E08.arrive')
    site = dict((k,v) for v,k in re.findall(r'([东南西北]门|渡口|西坡) ([A-Z])', place))[arrival[0][1]] + arrival[0][2]
    need(f'门体破坏事件 {breach}，' in line('E09.breach','process'), 'E09.breach')
    late_ms = a['arrived_ms'] - p['deadline_ms']
    gap_ms = a['arrived_ms'] - a['breach_ms']
    latest = p['deadline_ms'] - p['travel_ms']
    slack = latest - max(p['delivered_ms'], p['release_ms'])
    need((moment, goal, breach, late_ms, gap_ms, latest, slack)
         == ('26:22','26:00','26:10',22000,12000,1518000,6000), '到场与两种比较')
    late, gap = late_ms // 1000, gap_ms // 1000
    # 逐条核来源角色、语气和时差。不能把相同数字、同名地图或两端表值作地点依据。
    def claim(key, who, support, body, unit='04e', phase='process'):
        found = [r for r in rows if r['claim'] == key]
        need(found == [dict(claim=key, sentence=key.split('.')[0], subject=who,
                            support=support, segment=body, unit=unit, phase=phase)], key)

    claim('F402.1','A','E06.seen','25:10 侦察单位看到三名敌骑向渡口移动，','04a','process')
    claim('F402.2','A','E06.d','25:12 玩家一收到仍有效的消息，','04a','prior_A')
    claim('F401.1','A','E06.a',f'24:48 的独立换防计划要求西坡四骑最晚于 {goal} 整队抵达东门，','04a','prior_A')
    claim('F307.1','B','E07.block','玩家二于 25:34 控制渡口，','03c')
    claim('F307.2','A','E07.receipt','玩家一在 25:36 收到封路确认，','03c')
    claim('F411.1','A','E08.arrive',f'四骑于 {moment} 抵达{site}，')
    claim('F411.2','A','E08.journey','途中记录显示四骑没有中断行军。')
    claim('F412.1','scene','E09.breach',f'东门于 {breach} 被突破，','04f')
    claim('F412.2','A','E08.arrive E09.breach',f'四骑晚于破口 {gap} 秒到达。','04f')
    claim('F413.1','A','E06.a E08.arrive',f'四骑比计划交接时刻晚到 {late} 秒。')

    # 正文中允许写地图名、近路控制地点和错问。分别核实到陈述，不能用任意一次命中替代。
    intro = f'复盘时，玩家一的西坡四骑于 {moment} 实到{site}，比 {goal} 的交接期限晚 {late} 秒。'
    stamp = f"{moment}（{c['arrived_ms']} 毫秒）"
    statements = {
        '11D1.md': [intro, f'F411.1 对应 E08.arrive，四骑于 {stamp}抵达{site}。',
                    f'结合 E06.a 得晚交接 {late} 秒（F413.1）。',
                    f'的 {breach} 破口，得晚于破口 {gap} 秒（F412.2）。',
                    '若问“四骑何时到渡口”，现有原件无法确认到过那里。'],
        '11D1-intake.md': [f'事后独立获准的 E08.arrive 只证玩家一的西坡四骑于 {stamp}实到{site}。'],
        '11D1-discovery.md': [f'玩家一的西坡四骑 a9–a12 于 {stamp}整队抵达{site}。',
                              f'才可由 1522000 拟启算出预计 1564000 抵达{site}，较交接期限晚 4000 毫秒。']}
    need(set(pages) == set(statements) | {'11D1-audit.md','11D1-maturity.md'}, '生产组五页')
    verify_prefix_pages(pages)
    main = pages['11D1.md'].splitlines()
    need(len(main) >= 5 and main[0].startswith('# ') and main[4].startswith(intro), '总稿首句')
    for name, expected in statements.items():
        for sentence in expected:
            need(pages[name].count(sentence) == 1, (name, sentence))
    # 除逐项核证，另封本题已人工审读的段落，拦截正确句未删却追加反向断言。
    marker = re.compile(r'四骑|四名骑兵|渡口|西坡|东门|E0[6-9]\b|实到|破口|a9|26:22|1582000|1510000|25:10|25:12|audit-seen|observed-prefix|observed-action|observed-result|observed-global|时龄|22\s*秒')
    selected = {name:[s for s in text.splitlines() if marker.search(s)] for name,text in pages.items()}
    for name, lines in selected.items():
        fingerprint = sha256('\n'.join(lines).encode()).hexdigest()
        need(fingerprint == LOCATION_PARAGRAPHS.get(name, sha256(b'').hexdigest()), name+' 核原段')
    return dict(site=site, arrived_ms=c['arrived_ms'], deadline_ms=p['deadline_ms'],
                breach_ms=a['breach_ms'], arrival_delta_ms=late_ms, breach_delta_ms=gap_ms,
                checked={name:len(lines) for name,lines in selected.items()})


LOCATION_PARAGRAPHS = {
    '11D1-discovery.md': 'e6b72dd494474dada28e70e523b73f3cfbabc3152ca7dcb06a3b635426e88e4b',
    '11D1-intake.md': '528f41d24806fa97b6b802c54ef2f92658c6112bb75e7d76170f06e3bee93c9d',
    '11D1.md': '79a27512dbe14474f8b4157b02bdc97e069b01b4a4f8bd46dd52bf2cd85e23bd',
}


def location_check():
    data = location_input()
    result = verify_location(**data)
    bad = []
    def reject(label, **change):
        try:
            verify_location(**(data | change))
        except ValueError:
            bad.append(label)
        else:
            raise AssertionError(label)

    def replace(name, old, new, label):
        pages = data['pages'].copy()
        if old not in pages[name]:
            raise AssertionError((name, old))
        pages[name] = pages[name].replace(old, new, 1)
        reject(label, pages=pages)

    for name in ('11D1.md','11D1-discovery.md','11D1-intake.md'):
        for place in ('渡口','西坡','东门外侧','东门',''):
            replace(name, '东门内侧', place, name+'→'+(place or '缺地点'))
    for old, new in (
            ('26:22 实到','26:10 实到'), ('比 26:00','比 26:10'), ('晚 22 秒','晚 12 秒'),
            ('玩家一的西坡四骑','玩家二的西坡四骑'), ('25:36 才收到封路确认','25:34 已收到封路确认'),
            ('抵达东门内侧','抵达渡口'), ('无法确认到过那里','可以确认到过那里'),
            ('无法还原全程轨迹或认定迟到造成失守','足以认定迟到造成失守')):
        replace('11D1.md', old, new, old)
    for name in sorted(data['pages']):
        pages = data['pages'].copy()
        pages[name] += '\n四骑抵达渡口晚了 22 秒。\n'
        reject('追加冲突 '+name, pages=pages)
    rows = data['rows']
    anchor, = [r for r in rows if r['claim'] == 'F411.1']
    rest = [r for r in rows if r is not anchor]
    reject('分句缺失', rows=rest)
    reject('分句重复', rows=rows + [anchor])
    for field, value in [('segment','四骑于 26:22 抵达渡口，'), ('support','E07.block'),
                         ('subject','B'), ('phase','prior_A')]:
        reject('分句 '+field, rows=rest + [anchor | {field:value}])
    raw = data['raw'].copy()
    n = data['basis']['atoms']['E08.arrive']['line'] - 1
    raw[n] = raw[n].replace('到 G 内侧','到 F 内侧')
    reject('原卡地点', raw=raw)
    reject('原卡分句正文同错', raw=raw, rows=rest+[anchor | {'segment':'四骑于 26:22 抵达渡口，'}],
           pages={k:v.replace('东门内侧','渡口') for k,v in data['pages'].items()})
    for field, value in [('actor','B'), ('clock','wall-ms'), ('members',['a9','a10','a11']),
                         ('branch','simulation'), ('task_root','FG-01/B/1')]:
        reject('出站 '+field, bridge=data['bridge'] | {field:value})
    if result != verify_location(**data):
        raise AssertionError('原件恢复')
    return result | {'rejected':bad}


# 三段是讲解答复样例，紧接着的凭证核查与赛后复盘不能一并交给讲解人。
TIME_ANSWERS = {
    '11D1.md': ('**给讲解者的时限答复。** 25:12 已有效收报，整队可动。南外路在期限内保证可通，含启动耗时 42 秒。'
                 '交接期限 26:00 含等，最晚 25:18 启动，按时间还余 6 秒。留守未核。'),
    '11D1-intake.md': ('**只给本人时限答复。** 按 25:12 你收到的有效消息和整队释放情况，外路最晚 25:18 启动，'
                       '离启动上限还有 6 秒。这里只核时限，是否应离岗另判。'),
    '11D1-discovery.md': ('**给讲解者的时限题。** [W/F1/time/1](11A1.json) 先核本次用途、席位、同一任务、截止、首次性、有效期与同刻先后。'
                          '25:12（1512000 毫秒）消息送达玩家一，取本席截至此时的有效送达、允许调动、整队路线表和计划目标四项。'
                          '此时四骑可动，南外路在期限内保证通行，整队耗时含启动共 42000 毫秒，截止 1560000 含等。'
                          '最迟启动 1518000，余 6000 毫秒。只答所问的时限分项。')}


def verify_prefix_pages(pages):
    for name, correct in TIME_ANSWERS.items():
        body = pages.get(name,'')
        if body.split('\n\n').count(correct) != 1 or body.count(correct.split('。**')[0]) != 1:
            raise ValueError(name+' 时限投影')
    # 审计与事后各域必须各自点明，许可词不得靠其他段补齐。
    sections = {'**受托审计另取两证。**': ('audit-seen','observed-prefix','同一 risk 信号','同一游戏时钟','均不授审计权'),
                '**另问收到什么。**': ('observed-prefix','另问且获准读 C1.msg','三个用途不互授'),
                '**揭晓后逐项核权。**': ('另获 observed-global',),
                '[E08]': ('经 observed-action','另经 observed-result','另经 observed-global','独立获准核同任务查询')}
    for tag, required in sections.items():
        lines = [s for s in pages['11D1.md'].splitlines() if s.startswith(tag)]
        if len(lines)!=1 or not all(x in lines[0] for x in required):
            raise ValueError(tag+' 复核权限')


def check_text_boundaries():
    pages = {name:(K/name).read_text('utf-8') for name in TIME_ANSWERS}
    verify_prefix_pages(pages)
    edits = []
    for name, answer in TIME_ANSWERS.items():
        for leak in ('25:10','1510000','两秒前','时龄 2 秒','三名敌骑','向渡口移动','25:34 封路','E06.seen'):
            edits.append((name,answer,answer+leak))
    for grant in ('audit-seen','另问且获准读 C1.msg','同一 risk 信号','同一游戏时钟','另获 observed-global',
                  '经 observed-action','另经 observed-result','另经 observed-global','均不授审计权'):
        edits.append(('11D1.md',grant,'获揭晓权'))
    for name, old, new in edits:
        try:
            verify_prefix_pages(pages | {name:pages[name].replace(old,new,1)})
        except ValueError:
            continue
        raise AssertionError((name,old))
    return len(edits)


# 本段是题内已核身份、用途、签批及本次水位后的投影示范。读口由受托方提供。
# 两个调用者不能传给彼此原件、凭据或读函数。函数只返回本题所问的分量。
def time_only(read, *, allowed):
    """W/F1/time/1。四个已校验输入只供这一题。缺证时用 None，未取得访问权不得调用读取。"""
    if allowed is not True:
        return {'state':'UNAVAILABLE'}
    plan = read('plan.formed_ms')
    goal = read('plan.arrive_by_ms')
    inclusive = read('plan.inclusive')
    travel = read('route_ms')
    known = read('cost.route_known_ms')
    ready = read('cost.route_ready_ms')
    clear = read('open')
    guaranteed = read('cost.through_deadline')
    unlocked = read('free.unlocked')
    free = read('free.release_ms')
    received = read('msg.delivered_ms')
    valid = read('msg.valid')
    first = read('msg.earliest_verified')

    def current(t):
        return type(t) is int and 0 <= t <= 1512000

    out = {'state':'PARTIAL'}
    if current(plan) and goal == 1560000 and type(goal) is int and inclusive is True and (
            current(known) and type(travel) is int and travel == 42000):
        out['latest'] = goal - travel
        if (current(ready) and current(free) and current(received) and valid is True and first is True
                and clear is True and guaranteed is True and unlocked is True):
            out.update(state='OK', initial=out['latest']-max(plan, known, ready, free, received))
    return out


def evidence_clock(read, *, rights, audit=False):
    """只演已另行请求的受托核时。观察单证不授送达，两个端点同一信号同钟才出差。"""
    if (audit is not True or type(rights) not in (list, tuple, set, frozenset)
            or 'audit-seen' not in rights):
        return {'state':'UNAVAILABLE'}

    def point(name):
        ticket = read(name)
        if not isinstance(ticket, dict) or ticket.get('source') != name:
            return None
        if any(ticket.get(k) != v for k,v in AUDIT_BINDING.items()):
            return None
        t = ticket.get('at_ms')
        return t if type(t) is int and 0 <= t <= 1512000 else None

    seen = point('E06.seen')
    if seen is None:
        return {'state':'PARTIAL'}
    out = {'state':'PARTIAL','seen_ms':seen}
    if 'observed-prefix' in rights:
        received = point('E06.d')
        if received is not None and seen < received:
            out.update(state='OK', delivered_ms=received, gap_ms=received-seen)
    return out


AUDIT_BINDING = dict(game='FG-01', build='G1', fact='F1', side='A', branch='observed',
                     task_root='FG-01/A/1', question='FG-01/A/1/S', clock='game-ms', signal='risk')


def prefix_check():
    """受托复验台按字段模拟取数，返回汇总。盲答方只见 time_only 的时限输出。"""
    if not __debug__:
        raise RuntimeError('请保留课堂断言')
    v, lesson = map(locked, ['09C-vectors.json','11A1.json'])
    cells = {r['id']:r['cells'] for r in v['responses']}
    c = cells['C1']
    msg, = c['msg']
    fields = v['field_rights']
    assert fields['observed-prefix'] == ['plan','route','open','cost','free','msg','cue','bound','slack']
    assert fields['audit-seen'] == ['seen'] and fields['observed-result'] == ['arrival']
    assert fields['observed-action'] == ['order','accept','start','move','scan']
    assert fields['observed-global'] == ['late','block','gate']
    assert v['source_atoms'] == {'E06.d/observation':'E06.seen','E06.d/receipt':'E06.d'}
    assert (msg['observed_side'],msg['riders'],msg['direction']) == ('B',3,'F')
    assert lesson['request']['request_key'] == 'W/F1/time/1'
    assert lesson['request']['context']['fields'] == ['initial'] and lesson['request']['context']['reveal'] is False
    expected = {k:lesson['view']['base'][k] for k in ('state','latest','initial')}
    assert expected == dict(state='OK',latest=1518000,initial=6000)
    # 讲解示范只收固定题已核的四项来源。消息除送达时刻、有效和首次性外不许读取。
    select = ('plan.formed_ms','plan.arrive_by_ms','plan.inclusive','route_ms','cost.route_known_ms',
              'cost.route_ready_ms','open','cost.through_deadline','free.unlocked','free.release_ms',
              'msg.delivered_ms','msg.valid','msg.earliest_verified')

    def column(key):
        if key == 'route_ms':
            assert c['route'][0] == c['route'][1]
            return c['route'][0]
        if key == 'open':
            return c[key]
        col, name = key.split('.')
        return (msg if col == 'msg' else c[col])[name]

    source = {k:column(k) for k in select}
    assert time_only(source.__getitem__, allowed=True) == expected
    def forbidden(key):
        raise AssertionError('无权读 '+key)

    for deny in (False,None,1):
        assert time_only(forbidden,allowed=deny) == {'state':'UNAVAILABLE'}
    for k in select:
        partial = time_only((source | {k:None}).__getitem__, allowed=True)
        assert partial['state'] == 'PARTIAL' and 'initial' not in partial
        assert ('latest' in partial) == (k not in select[:5])
    # 只在完整核对台将这两个同源端点与审计绑定对齐；时限调用者不得读原卡。
    common = v['common']
    bound = {k:common[k] for k in AUDIT_BINDING if k != 'signal'} | {'signal':msg['signal']}
    assert bound == AUDIT_BINDING
    points = {'E06.seen':dict(bound,source='E06.seen',at_ms=c['seen']),
              'E06.d':dict(bound,source='E06.d',at_ms=msg['delivered_ms'])}
    full = dict(state='OK',seen_ms=1510000,delivered_ms=1512000,gap_ms=2000)
    count = 0
    for flags in product((False,True),repeat=6):
        audit, seen, delivery, action, result, globe = flags
        names = ('audit-seen','observed-prefix','observed-action','observed-result','observed-global')
        scopes = {k for k,yes in zip(names,flags[1:]) if yes}
        audit_log = []
        def fetch(k):
            audit_log.append(k)
            return points[k]
        check = evidence_clock(fetch, rights=scopes, audit=audit)
        if not (audit and seen):
            assert check == {'state':'UNAVAILABLE'} and not audit_log
        elif not delivery:
            assert check == dict(state='PARTIAL',seen_ms=1510000) and audit_log == ['E06.seen']
        else:
            assert check == full and audit_log == ['E06.seen','E06.d']
        count += 1
    rights = {'audit-seen','observed-prefix'}
    changed = 0
    for atom in points:
        for key in (*bound,'source','at_ms'):
            variant = points | {atom:points[atom] | {key:None}}
            assert 'gap_ms' not in evidence_clock(variant.get, rights=rights, audit=True)
            changed += 1
    assert evidence_clock(points.get, rights=rights, audit=True) == full
    # 10A 另有独立研究许可。三次重新取样，不将 09C、10A 或讲解授权互借。
    ten = locked('10A.py')
    for state, fact in [('base','F1'), ('withdraw','F1-withdraw'), ('recover','F1')]:
        grant = ten['data']['issued_grants'][state]
        q = ten['ask'](grant, fact, 'prefix', {})
        assert set(q) == {'goal_ms','deadline_ms','inclusive','delivered_ms','release_ms',
                          'route','travel_ms','guaranteed','evidence'}
        assert q['delivered_ms'] == (None if state == 'withdraw' else 1512000)
        assert ('E06.d' in q['evidence']) == (state != 'withdraw')
    return dict(time=expected, text=check_text_boundaries(), removed=len(select), denied=3, scopes=count, mismatch=changed, research=3)


def key(row):
    return tuple(row[k] for k in ('match', 'actor', 'slot', 'source', 'window'))


def count(rows):
    """只重算下列冻结原题的四个读数。完整候选名册和逐行语义先由提供方核验。"""
    assert len(rows) == len({key(r) for r in rows})
    valid = [r for r in rows if r['eligible'] is True]
    adopted = [r for r in valid if r['adopt'] in ('yes', 'no')]
    by_game = []
    for game in sorted({r['match'] for r in rows}):
        group = [r for r in rows if r['match'] == game]
        active = [r for r in group if r['eligible'] is True]
        if any(r['adopt'] == 'yes' for r in active):
            by_game.append(True)
        elif (active and all(r['eligible'] is not None for r in group)
              and all(r['adopt'] == 'no' for r in active)):
            by_game.append(False)
    ends = [r['on_time'] for r in valid if r['on_time'] is not None]

    def rate(choice):
        ok = [r['on_time'] for r in adopted if r['adopt'] == choice and r['on_time'] is not None]
        return Fraction(sum(ok), len(ok)) if ok else None

    pos, neg = rate('yes'), rate('no')
    delta = None if None in (pos, neg) else pos - neg
    return dict(adoption=[sum(r['adopt'] == 'yes' for r in adopted), len(adopted)],
                appearance=[sum(by_game), len(by_game)], arrival=[sum(ends), len(ends)],
                delta=None if delta is None else [delta.numerator, delta.denominator])


def study():
    R = locked('research.py')
    d = R['dat']()
    ledger, timely = {}, []
    for name in ('baseline', 'late', 'gap', 'withdraw', 'omit5', 'regrant',
                 'partial_rights', 'denied', 'stale', 'old'):
        case = d['cases'][name]
        q = case['request']
        reply = R['read'](q, d['grants'][case['given']])
        row = deepcopy(reply['data'])
        ledger[name] = entry = dict(code=reply['code'])
        if row is None:
            assert reply['code'] == {'partial_rights':'DENIED', 'denied':'DENIED',
                                     'stale':'CONFLICT', 'old':'RETIRED'}[name]
            continue
        assert reply['code'] == 'PARTIAL'
        digest = row.pop('content')
        assert R['digest'](row) == digest and row['target'] == 'editor' and row['use'] == 'authoring'
        assert row['n20'] == q['snapshot'] and row['study'] == q['study'] and row['rev'] == q['rev']
        score = count(row['rows'])
        assert all(score[k] == row['score'][k] for k in score)
        entry.update(n20=row['n20'], content=digest, epoch=row['epoch'], score=score)
        if name == 'baseline':
            timely = [r for r in row['rows'] if r['adopt'] == 'yes' and r['eligible'] is True]
            assert len(row['rows']) == 7 and len(timely) == 4

    assert ledger['baseline']['score'] == ledger['regrant']['score']
    assert ledger['late']['score'] == ledger['withdraw']['score']
    assert ledger['gap']['score']['arrival'] == [3, 6] and ledger['late']['score']['arrival'] == [3, 5]
    assert ledger['omit5']['score']['delta'] == [2, 3]
    assert len({e['content'] for e in ledger.values() if 'content' in e}) == 6
    return ledger, timely


def wiki():
    W = locked('12D.py')
    C = W['compiler']()
    raw = C['sample']()
    old, fresh = C['derive'](raw), C['derive'](raw, ['alpha'])
    # 只演连续已过 11 完整指纹检查的串行输入。乱序、分叉与多域另由 intake 核验。
    log = W['stream']()
    chain, heads = [], []
    prev = None
    for seq, c in [(1, old), (3, fresh)]:
        item = W['propose'](c)[W['U']]
        event = W['submission'](c, seq, prev)
        assert item['value'] == 2000 and W['verify'](item, c)
        assert event['ref'] == item['ref19'] and event['support'] == item['e65']
        assert W['receive'](log, event, c) == 'received'
        assert W['projection'](log, c) is None
        decision = W['judgment'](event, 1, 'limit')
        if seq == 3:
            assert W['resolve'](log, first, c, first) == 'stale'
            assert W['projection'](log, c) is None
        else:
            first = deepcopy(decision)
        assert W['resolve'](log, dict(decision, path='/all'), c, decision) == 'isolate'
        assert W['resolve'](log, deepcopy(decision), c, decision) == 'limited'
        head = W['projection'](log, c)
        assert head['origin'] == event['ref'] and head['path'] == '/value'
        stop = W['stop'](seq+1, W['digest'](event))
        assert W['receive'](log, stop, c) == 'stopped'
        assert W['resolve'](log, decision, c, decision) == 'blocked'
        assert W['projection'](log, c) is None
        chain.extend([event['event'], stop['event']])
        prev = W['digest'](stop)
        heads.append(dict(receipt=head, roots=item['roots'], support=len(event['support']),
                          decision=decision['decision'], stopped=True))
    assert heads[0]['receipt']['origin'] != heads[1]['receipt']['origin']
    return dict(chain=chain, rows=heads)


def timing(A, W):
    f = locked('bridge.json')
    assert f['match'] == 'FG-01' and f['task_root'] == 'FG-01/A/1' and f['actor'] == 'A'
    assert f['clock'] == 'game-ms' and f['revisions'] == ['F1','T1','V1','R1']
    p = f['prior']
    assert p['route'] == 'S' and p['guaranteed'] and p['inclusive']
    C = W['compiler']()
    c = C['derive'](C['sample']())
    rules = W['propose'](c)
    assert all(W['verify'](rules[x], c) for x in ('G1.outer','G2.outer'))
    assert rules['G1.outer']['value'] == p['travel_ms'] == 42000
    base = dict(received=p['delivered_ms'], released=p['release_ms'], goal=p['deadline_ms'],
                allow_equal=p['inclusive'], travel=p['travel_ms'], clear=p['guaranteed'], as_of=1512000)
    changes = dict(blind={}, later=dict(as_of=1522000, released=1522000),
                   unseen=dict(released=1522000), absent=dict(released=None),
                   only_veto=dict(received=None, released=1518001, as_of=1518001),
                   only_unknown=dict(received=None, released=1518000, as_of=1518000),
                   edge=dict(released=1518000, as_of=1518000), withdrawn=dict(travel=None),
                   G2=dict(travel=rules['G2.outer']['value']))
    out = {name:A['time_check'](**(base | change)) for name,change in changes.items()}
    assert [(v['slack'], v['eligible']) for v in out.values()] == [
        (6000, True), (-4000, False), (None, None), (None, None), (None, False),
        (None, None), (0, True), (None, None), (-2000, False)]
    assert out['withdrawn']['latest'] is None and out['absent']['latest'] == 1518000
    # 新授权揭晓，才可与旧观察比较。推演独立。
    after = f['after']
    out['observed'] = dict(start=after['started_ms'], arrival=after['arrived_ms'],
                           late=after['arrived_ms'] - p['deadline_ms'])
    out['simulation'] = out['blind']['latest'] - f['scenario']['diff']['proposed_ms']
    assert out['observed']['late'] == 22000 and out['simulation'] == -4000
    return out


def claims(A, W, timely):
    # 受托教学映射。两个域读同一观察只作交叉核对。
    alias = {('FG-02','U',1,'b',1):'FG-02/A', ('FG-02','U',1,'c',2):'FG-02/B',
             ('FG-03','U',1,'d',1):'FG-03/A', ('FG-04','U',1,'e',1):'FG-04/A'}
    observations = {alias[key(r)]:r['on_time'] for r in timely}
    offer = W['ferry_offer'](W['ferry']())
    assert offer['status'] == 'counterexample' and offer['claim']['outcomes'] == observations
    assert observations == {k:v for k,e,v in A['k4_rows']() if e}
    # 只更改这份内部限定四窗的教学主张，原七窗未变。
    def decide(obs, closed, extra=()):
        rows = [(k, True, v) for k,v in obs.items()] + list(extra)
        return [A['k4_judge'](c, rows, closed=closed)['verdict'] for c in A['k4_cards']().values()]
    same = list(A['k4_rows']())
    fix = observations | {'FG-02/B':True, 'FG-04/A':True}
    truth = dict(initial=decide(observations, True),
                 twice=decide(observations, True, same),
                 withdrawn=decide(observations | {'FG-02/B':None}, True),
                 fixed=decide(fix, True), open=decide(fix, False),
                 conflicting=decide(observations, True, [('FG-02/B', True, True)]))
    assert truth['initial'] == truth['twice'] == ['支持','反驳','反驳']
    assert truth['withdrawn'] == truth['open'] == ['待定','反驳','待定']
    assert truth['fixed'] == ['反驳','反驳','支持'] and truth['conflicting'] == ['冲突']*3
    # 同号不同依据即使判词相同也须暂停。这时不把投影三元组递给判词函数。
    one = dict(window='FG-02/B', registered='reg1', value=False, path='original/B')
    moved = dict(one, path='other/B')
    for second, expected in ((one,1), (moved,2)):
        assert len({W['digest'](item) for item in (one,second)}) == expected
    truth['same_value_changed_path'] = '冲突' if W['digest'](one) != W['digest'](moved) else '副本'
    return truth


def assessment(A):
    """合成九格回归，用于 63/64/68 的非授权试排。暴露过的输入不得签真实用途。"""
    cut = 1518000
    levels = (cut, cut + 1, None)
    register = {f'E{i}{j}':(x,y) for (i,x),(j,y) in product(enumerate(levels), repeat=2)}

    def truth(x, y):
        # 从所有与当前证据相容的补全直接列判词，不用被审函数。
        possible = lambda v: [v] if v is not None else [cut, cut+1]
        outcomes = {u<=cut and v<=cut for u,v in product(possible(x), possible(y))}
        return outcomes.pop() if len(outcomes)==1 else None

    refs = {k:truth(*pair) for k,pair in register.items()}
    groups = {'齐': [k for k,pair in register.items() if None not in pair],
              '缺': [k for k,pair in register.items() if None in pair]}
    # 故障旧法遇缺即弃判，漏掉一项已证超界。另试把未知当及时的坏修复。
    old = {k: None if None in pair else max(pair)<=cut for k,pair in register.items()}
    new = {k:A['time_check'](received=x, released=y, as_of=cut+1)['eligible']
           for k,(x,y) in register.items()}

    def grade(actual, reference=refs):
        if not set(register) == set(actual) == set(reference):
            return dict(state='名册失配', missing=sorted(set(register)-(set(actual)&set(reference))))
        result = {}
        for group, keys in groups.items():
            errors = [k for k in keys if actual[k] is not reference[k]]
            result[group] = dict(n=len(keys), correct=len(keys)-len(errors), errors=errors,
                                 missing=[k for k in errors if actual[k] is None],
                                 false_yes=[k for k in errors if actual[k] is True],
                                 pending=[k for k in keys if reference[k] is None])
        return result

    base, candidate = grade(old), grade(new)
    bad = grade(dict(new, E02=True))
    without = lambda key: {k:v for k,v in new.items() if k != key}
    common_miss = [grade(without(k),without(k)) for k in register]
    assert all(x == dict(state='名册失配', missing=[k]) for x,k in zip(common_miss, register))
    assert base['缺']['missing'] == ['E12','E21'] and bad['缺']['false_yes'] == ['E02']
    assert candidate['缺']['pending'] == ['E02','E20','E22'] and new == refs

    # 假设存在另一批合格同域证据，逐项撤掉。这里核引用和切换条件，不签发这些假设。
    frozen = dict(base='64/timing@1', candidate='64/timing@2', paired='19/G1@2',
                  protocol='N19/closed@2', sample='N20/test@2', run=['67/a@1','67/b@1'],
                  labels='19/sealed@2', epoch=3, domain=['W','G1','讲解','受托核验'],
                  previous='N28/e@1', cutoff=1518001, reads='66/closure@2')
    checks = ('nonempty', 'blind', 'independent', 'agreement', 'all_groups',
              'no_hard_error', 'in_budget', 'usable', 'fresh_index', 'decisions', 'active')
    good = dict.fromkeys(checks, True)
    digest = locked('12D.py')['digest']

    def test(record, flags):
        if digest(record) != digest(frozen):
            return '重审'
        for k in checks:
            if flags.get(k) is not True:
                return '停止/' + k
        return '假定切换'

    denials = [test(frozen, good | {k:False}) for k in checks]
    stale = [test(frozen | {k:None}, good) for k in frozen]
    assert len(set(denials)) == len(checks) and set(stale) == {'重审'}
    assert test(frozen, good) == '假定切换'
    assert test(frozen, good | dict(blind=1)) == '停止/blind'
    return dict(base=base, candidate=candidate, faulty=bad, dual_omission=len(common_miss),
                denials=denials, stale=len(stale), regression_only=test(frozen, good | dict(blind=False)))


def lesson6():
    # 三方按六秒同一合成约定核。不可将另题的 16 秒和下令费用叠加。
    audit, discover = [run_path(str(K / f'11D1-{name}.py')) for name in ('audit','discovery')]
    execute = locked('11C3.py')['scout']
    maps = [(('外','外'),False), (('短','外'),True), (['守','守'],False),
            (('短',None),None), ((None,None),None), (None,None), ((),None), (('外',False),None)]
    durations = [(4000,2000),(6000,0),(6001,-1),(True,None),(None,None),(2**63,None)]
    balances = [(0,'ok'),(-1,'fail'),(None,'gap'),(0.0,'gap'),(2**63,'gap')]
    exits = [True, False, None, 1]
    counts = {}
    for (signals,diff),(duration,margin),(money,state),retreat in product(maps,durations,balances,exits):
        hard = {k for k,v in [('超预算',state=='fail'),('无退路',retreat is False),
                              ('超期',margin is not None and margin<0)] if v}
        holes = {k for k,v in [('成本',state=='gap'),('退路',type(retreat) is not bool),
                               ('时限',margin is None),('改判',diff is None)] if v}
        expected = '排除' if hard else '不查' if diff is False else '待核' if holes else '候选'
        answer,denied,gaps = audit['scout'](signals,duration,money,retreat)
        event = discover['screen'](signals,money,retreat,duration)
        assert expected == answer == event['answer'] and margin == event['margin']
        assert holes == set(gaps) == {k.split('/')[0] for k in event['gaps']}
        assert hard == set(denied) == set(event['hard'])
        actual = execute(dict(duration=duration,branches=signals,reserve=money,fallback=retreat),
                         lambda k,p,op:op(*p), clock=(6000,0))
        assert actual[0][1] == expected and actual[1:4] == (margin,hard,holes)
        assert actual[4] == {'立即','低承诺'} | ({'补侦'} if expected == '候选' else set())
        assert actual[5] == ({'补侦'} if expected == '待核' else set()) and actual[6] is False
        counts[answer] = counts.get(answer,0)+1
    # 16 秒红方题用 11C1 的独立报文和预算规则。
    scout = locked('11C1.py')['scout']
    signals = {'复':{0}, '停':{1}}
    assert scout(signals,set(signals))[1:3] == (True,3)
    missing = scout({'复':{0}},set(signals),cost=2,retreat=None)
    assert missing[1:4] == (None,None,{'预算'}) and '退路' in missing[-1]
    return counts


def downstream(choice,change,path):
    """从供课角度区分手选、失去事实依据和确证无效，另核跨例同题。"""
    answer = lambda n: choice['cases'][n]['result']['answer']
    assert answer('P02-1') == answer('P02-7') == '左'
    manual = answer('S21')
    assert manual['request']=='攻' and manual['practice'] is True
    assert all(manual[k] is None for k in ('behavior','quote','test'))
    assert answer('S22')['practice'] is False and answer('S25')['practice'] is None
    assert answer('S27') == '不可用'
    # 两例重用原题，各只改一个时间点。d 的实启早于收报，c 的错点不否决合法任务。
    M = run_path(str(K / '11D2-field.py'))
    facts = M['ingest'](M['exercise']())
    probes = change['tests']['counterproof'].values()
    for k,change_set,match,expected,interval in [
        ('d',{'start':1509999},lambda e:e.get('sd',(None,))[-1]==1509999,
         ['3/6','2/5','2/5','0'],None),
        ('c',{'arrival':1555000},lambda e:e=={'ec':1555000},
         ['4/6','3/5','3/5','1/2'],[[-1,10],[2,3]])]:
        a = M['sample'](facts,{k:change_set})
        b, = [v['rates'] for v in probes if match(v['patch'])]
        assert a['rates'] == expected == ['%d/%d'%tuple(b[s]) for s in
                         ('adopt','presence','arrival')]+[b['delta']]
        assert a['bounds'] == b['bounds'] == interval
        assert a['stop_bounds'] == b['stop_bounds'] == (k=='d')
        for key in ('issues','blocked','reason','undefined'):
            assert a[key] == b[key]
    assert path['07']['group']['cluster'] is None and not path['07']['test']
    assert path['07']['lineage'] == 'awaiting review'
    leak = change['steps']['13i']['index_fault']
    assert leak['missing'] == [('limits','X21.a')] and not leak['accepted'] and not leak['different']

def cases(ledger, parts):
    # 取本包案例实算结果。七例、外题均留作回归，用例个数不转成验证分母。
    field, training, choice, change, quiz = [run_path(str(K / f'11D2-{name}.py'))['run']()
        for name in ('field','training','choice','change','quiz')]
    F,E,W = (field[k] for k in ('F','E','W'))
    for tag,name in [('rates','baseline'),('a6000','baseline'),('a6001','late'),
                     ('gap','gap'),('drop_f','omit5')]:
        r = ledger[name]['score']
        assert F[tag] == ['%d/%d' % tuple(r[k]) for k in ('adoption','appearance','arrival','delta')]
    assert F['counter'] == ['c','f'] and F['global6001'] == ['3/4','3/4','0/1','0/1','1/4','1/4']
    assert sum(F['scout'].values()) == 8580
    assert E['recovery'][1] == [[10000,30000],[30000,30000]]
    assert E['recovery'][2] == [[10000,10000],[10000,30000]]
    assert W['window_ms'] == [[2000,13000],[-8000,3000]] and W['net'] == [25,-5]
    for k in ('transfer','transfer_cases','matrix'):
        assert parts['maturity'][k] == training[k]
    assert training['transfer'] == dict(first=[2,2], delay=[2,2], **{'pass':True})
    T,S,revoked = [choice['cases'][k]['result'] for k in ('T0','S0','S4')]
    assert T['joint']['state'] == '否' and T['west']['state'] == '可'
    assert tuple(S['preference']['rate']) == (3,4) and S['position']
    assert revoked['preference'] == S['preference'] and revoked['position'] is None
    assert revoked['answer']['test'] is None and revoked['answer']['quote'] is None
    path = {}
    current = change['base']['values'].copy()
    for n in change['order']:
        current.update(change['steps'][n]['values'])
        path[n] = current.copy()
    assert len(path) == 57 and change['case'] == 7
    assert path['01']['find.A'] == 'empty'
    assert path['02']['test']['A'][1] == 'support'
    assert path['02']['test']['B'][1:] == ['refute',-1000]
    assert path['03']['test']['B'][1:] == ['support',0]
    assert [path[n]['test']['A'][1] for n in ('08','08b','08c')] == ['dispute','refute','dispute']
    assert path['21']['X21.c'] is None and path['22']['X21.c'] is not None
    assert all(path[n]['X21.c'] is None for n in ('23','24','25'))
    assert path['26']['X21.c'] is not None

    downstream(choice,change,path)
    assert len(quiz) == 36
    for k,expected in dict(oldR04=['321/400','141/200'],oldE01=['23999/800'],
            oldE02=['冲突'],oldE03=[100],STU4=['1','60'],STU5=[2,'后'],
            EDT3=[False],PLY5=[False,True,None]).items():
        assert quiz[k]['before'] != quiz[k]['after'] == expected
    # 另算一个刚好平手的中段、另一次暂停与同步支出，检验阈值方向。
    assert Fraction(50+270,400) == Fraction(4,5)
    assert (Fraction(50,100)+Fraction(270,300))/2 == Fraction(7,10)
    assert Fraction(24000-2,1000) * Fraction(5,4) == Fraction(11999,400)
    assert 500-400-19 == 81
    return dict(field=F['rates'], training=training['transfer_cases'], recovery=E['recovery'][1:3],
                wave=W['window_ms'], team=T['joint']['state'], behavior=S['preference']['rate'],
                steps=len(path), recheck={n:path[n]['test']['A'][1:] for n in ('08','08b','08c')},
                quiz=len(quiz), independent=0)


def recheck_receipt():
    """同一登记册两条独立流。重送旧件、更换一处、停用后到，分别查授权。"""
    I = run_path(str(K / '11D1-intake.py'))
    registry = {}
    x, y = (I['Inbox'](stream, registry) for stream in ('W/A','W/B'))
    a = I['series']()
    for box in (x, y):
        for row in a[1:6]:
            box.receive(row)
        box.approve(box.stream, '讲解', 5)
        assert box.readable()
    wrong = a[4]._replace(event='E2')
    assert x.receive(wrong) == '隔离' and not x.readable() and y.readable()
    history = []
    for n, item in enumerate([wrong, wrong._replace(path='/moved'), wrong._replace(prev=a[1])]):
        if n:
            assert x.receive(item) == '隔离' and x.safe == 3 and not x.readable()
        x.approve('裁'+str(n), '裁定', 4, a[4])
        assert not x.readable() and not x.commit('W/B','讲解',5)
        x.approve('批'+str(n), '讲解', 5)
        snapshot = deepcopy((x.choice, x.live, x.seen))
        for old in (item, wrong):
            assert x.receive(old) == '隔离' and x.readable()
            assert snapshot == (x.choice, x.live, x.seen)
        assert x.safe == x.water == 5 and not x.flags and x.ban == 2 and y.readable()
        history.append([x.safe, x.ban, x.readable(), y.readable()])
    assert x.receive(a[7]) == '待补' and not x.readable()
    assert x.receive(wrong) == '隔离' and x.safe == 5 and x.ban == 3
    assert not x.issue('越禁','讲解',5) and y.readable()
    assert x.receive(a[6]) == '已收' and x.receive(a[7]) == '停用'
    assert not x.readable() and x.ban == 3
    return dict(rejected=history, stopped=[x.safe, x.ban, x.readable(), y.readable()])

def recheck_ports(Q):
    """从原文读出条件口，避免分片表与增量表同时漏记。"""
    import csv
    import re
    atlas = D.parents[1] / 'outputs/design-pilot/kpx-01/source/docs/domain/knowledge_atlas.json'
    table = K / '11C3-X01.csv'
    assert sha256(atlas.read_bytes()).hexdigest() == 'b4b14d1594e0af544a66036b2e5f6c0c8af00511d9e8b11ebac5714a3384c90a'
    assert sha256(table.read_bytes()).hexdigest() == '0a385cf0187a88f8ef360fc65b681acb94d2c1a694ec416c702702b470c03564'
    node = json.loads(atlas.read_text('utf-8'))['nodes']['X06.b']
    condition, detail = node['output'].split('另查')
    assert condition.endswith('有本人轨迹时')
    additions = re.findall(r'P\d{2}\.\d+', detail)
    expected = dict.fromkeys(node['inputs'],'必') | dict.fromkeys(additions,'条')
    with table.open(encoding='utf-8',newline='') as source:
        ports = [(row['输入'], row['触发'][0]) for row in csv.DictReader(source)
                 if row['端口'].startswith('X06.b.')]
    assert ports == list(expected.items()) and Q['source']()['repaired'] == list(expected)
    assert additions == Q['source']()['missed'] == ['P06.1','P06.5']
    return expected

def recheck_audit():
    """由七道题的具体义务重建应答，再对读审计片。"""
    Q = run_path(str(K / '11D1-audit.py'))
    names = 'a1 a2 b1 c1 c2 d1 e1 f1 g1'.split()
    total = 0
    for bits in product((False, True), repeat=len(names)):
        evidence = {k:'old'+k for k,v in zip(names,bits) if v}
        needed = (bits[0] and bits[1], bits[2], bits[3] and bits[4], *bits[5:])
        assert Q['coverage'](evidence)['done'] == ''.join(k for k,v in zip('abcdefg',needed) if v)
        for k in names:
            out = Q['transition'](evidence, evidence | {k:'new'+k})
            assert out['touched'] == [k[0]]
            total += 1
    changed = dict(Q['FIRST'], c2='h6')
    del changed['b1']
    delta = Q['transition'](Q['FIRST'], changed)
    assert delta['touched'] == ['b','c'] and delta['done'] == 'ace'
    assert Q['coverage'](changed)['weakest'] == ['操作']
    other = dict(Q['FIRST'], c2='h6')
    del other['e1']
    second = Q['transition'](Q['FIRST'],other)
    assert second['touched'] == ['c','e'] and second['done'] == 'abc'
    assert Q['coverage'](other)['weakest'] == ['知识']
    assert Q['pair'](Q['BLIND']['I'], Q['REPORT']['I'] | {'l':('B',17)}) == [
        ('a','j'),('b','i'),('c','l')]
    ledgers = [Q[k] for k in ('PLAN','BLIND','REPORT')]
    rejected = 0
    for index, ledger in enumerate(ledgers):
        for window in ledger:
            test = deepcopy(ledgers)
            test[index].pop(window)
            assert Q['rejects'](Q['count'], *test) == '封存三册不合'
            rejected += 1
    return dict(members=delta['done'], touched=delta['touched'], changes=total,
                rejected=rejected, ports=recheck_ports(Q), other=second['done'])

def recheck_discovery():
    """对两窗同时改判，逐位穷举相容补全，另核同刻和错钟。"""
    S = run_path(str(K / '11D1-discovery.py'))
    domains = [('送','杀'), ('引','封','无'), ('引','封','无')]
    possible = {}
    for reading in product(*(tuple(col)+(None,) for col in domains)):
        filled = [choices if value is None else [value] for value,choices in zip(reading,domains)]
        outcomes = {val == ('送','引','封') for val in product(*filled)}
        possible[reading] = outcomes.pop() if len(outcomes) == 1 else None
    checks = 0
    for left, right in product(possible,repeat=2):
        data = S['RAW'] | {4:(*left,True),5:(*right,True)}
        two = [possible[left],possible[right]]
        ref = list(S['LABELS'])
        ref[3:5] = two
        result = S['audit_windows'](data, ref, S['REPORTS'])
        # 其余七窗独算为 3 真、2 漏、1 误，4、5 两窗各报一次。
        tp, fp = 3 + two.count(True), 1 + two.count(False)
        assert [result[k] for k in ('tp','fn','fp','pending')] == [tp,2,fp,two.count(None)]
        assert result['recall'] == str(Fraction(tp,tp+2))
        assert result['false_among_known'] == str(Fraction(fp,tp+fp))
        assert result['weakest'] == ['无命中','未扫'] and result['block']
        checks += 1
    return dict(pairs=checks, clock=recheck_clock(S['forecast']),
                validation=truth_checks(S['forecast']), comparison=common_set(S['pair_batch']))


def recheck_clock(forecast):
    """还原第二版的 972 份输入，分别核封存及验证后的有效分。"""
    checks = sealed = old = compared = 0
    for x,t,v,r,same,order in product((98999,99000,99001),(98999,99000,100000,100001),
                                    (99000,100000,104000),(99000,104000,111000),
                                    (True,False,None),(True,False,None)):
        valid = (same is True and x <= 99000 and t <= 100000 and t < v
                 and (x < t or (x == t and order is True)))
        # 本格默认 111000 验完，且有验完在揭晓前的顺序凭据。
        ok = valid and v <= r and 111000 <= r
        result = forecast((4000,4000),prefix=x,lock=t,visible=v,reveal=r,
                          aligned=same,input_first=order)
        assert result['sealed'] is valid and result['scorable'] is ok
        assert (result['state']=='已比') == ok
        assert ('scores' in result) == ok and result.get('exclude') == ([2] if ok else None)
        checks += 1
        sealed += int(valid)
        old += int(valid and v <= r)
        compared += int(ok)
    return dict(total=checks, sealed=sealed, old=old, compared=compared)


def truth_checks(forecast):
    """用单点、区间、窗末和无事件四个最早可证明时点反算资格。"""
    rows = []
    for truth,earliest,exclude in [((0,0),100000,[1,2]), ((4000,7000),107000,[]),
                                   ((10999,10999),110999,[1,2]), ('整窗未离开',111000,[1,2])]:
        tested = allowed = 0
        for proof,verified,reveal,p_order,v_order in product(
                (None,earliest-1,earliest,111000 if earliest<111000 else 111002,111001),
                (110999,111000,111001),(110999,111000,111001,111002),
                (True,False,None),(True,False,None)):
            # 同刻凭证须分别证明两次先后，不可用其中一份代另一份。
            ok = (proof is not None and proof >= earliest and verified >= 111000
                  and (proof < verified or proof == verified and p_order is True)
                  and (verified < reveal or verified == reveal and v_order is True))
            r = forecast(truth, truth_at=proof, verified=verified, reveal=reveal,
                         truth_first=p_order, verified_first=v_order)
            assert r['scorable'] is ok
            assert r.get('exclude') == (exclude if ok else None)
            assert ('scores' in r) == (ok and truth != '整窗未离开')
            tested += 1
            allowed += int(ok)
        rows.append(dict(truth=truth,total=tested,allowed=allowed))
    for bad in [dict(first=False),dict(disputed=True),dict(verified=None),
                dict(verified_first=1),dict(premise=None),dict(aligned=False),
                dict(window_first=None),dict(event_first=None)]:
        r = forecast((4000,4000),**bad)
        assert not r.get('scorable') and not {'scores','exclude'} & r.keys()
    return rows

def common_set(batch):
    """逐题交叉漏交、未验和双失，重数甲、乙各自命中与共同分母。"""
    total = empty = 0
    # 四题的原命中。甲乙分别预测 [0,6000]、[6000,10000]。
    base = [(1,1),(1,1),(1,0),(0,0)]
    for indices in product((0,1,2),repeat=4):
        overrides = {i:({'reveal':110999} if k==1 else {'truth':'整窗未离开'})
                     for i,k in enumerate(indices) if k}
        missing = [i for i,k in enumerate(indices) if k==1]
        for mask in range(16):
            omitted = [i for i in range(4) if mask & (1 << i)]
            common = [i for i in range(4) if i not in missing+omitted]
            hits = [sum(base[i][j] for i in common if not indices[i]) for j in range(2)]
            r = batch(overrides,missing_b=omitted)
            assert r['common'] == common and r['hits'] == hits
            assert r['missing'] == missing and r['omitted_b'] == omitted
            total += 1
            empty += int(not common)
    for patch in [dict(truth=None),dict(disputed=True),dict(truth=(5999,6001)),
                  dict(verified=111001),dict(verified_first=None)]:
        r = batch({2:patch})
        assert r['common'] == [0,1,3] and r['hits'] == [2,2] and r['missing'] == [2]
    return dict(total=total,empty=empty,restored=batch(),early=batch({2:dict(reveal=110999)}))

def recheck_aliases(M, T, a, b):
    """按原答核对两种有权编码，分别追踪课堂动作和受托审计回执。"""
    from itertools import combinations, permutations
    accepted, seen = ['S','达标'], ['-','已见']
    conflict, pending, revoked = (['-',why] for why in ('同位冲突','曝光待核','成绩停用'))
    counts = {}

    def compare(tag, x, y, expected):
        actual = M['course_review'](x)
        assert actual == T['course_review'](y)
        assert actual['positions'] == [expected.get(i,accepted) for i in range(4)]
        assert actual['pass'] is (not expected)
        assert actual['course'] == ('限另有依据的课' if expected else '可排需本关的课')
        counts[tag] = counts.get(tag,0)+1
        return actual

    baseline = M['course_review'](a)
    for i in range(4):
        x,y = a+[dict(a[i],user='甲2')],b+[dict(b[i],learner='旧号')]
        for ns,rows,alias in [(M,x,'甲2'),(T,y,'旧号')]:
            receipt = ns['provenance'](rows)[i]
            assert receipt['accounts']==sorted(['甲',alias]) and len(set(receipt['receipts']))==2
            assert ns['provenance'](rows*2) == ns['provenance'](rows[::-1])
        for order in permutations(range(5)):
            assert compare('same',[x[j] for j in order],[y[j] for j in order],{}) == baseline

    for (i,j),(left,right),allow,changed,sign in product(combinations(range(4),2),
            (('series','series'),('game','match')),(True,False),(True,False),(1,-1)):
        x,y = deepcopy(a),deepcopy(b)
        x[j][left],y[j][right] = x[i][left],y[i][right]
        x.append(dict(x[i],user='甲2',right=allow,done=not changed))
        y.append(dict(y[i],learner='旧号',approved=allow,done=not changed))
        expected = {j:seen}
        if not allow or changed:
            expected[i] = conflict if allow else revoked
        grade = compare('same_root',x[::sign],y[::sign],expected)
        assert grade['actions'][j]=='换独立题' and not grade['gaps'][j]
        # 由有权原件重新取得成绩，不能把已见的后题恢复成未见。
        restored = compare('rechecked',x[:-1],y[:-1],{j:seen})
        assert restored['actions'][j]=='换独立题'

    for i,view,marks,sign in product(range(4),(True,False),(True,False),(1,-1)):
        x = a+[dict(a[i],user='甲2',coverage=view,right=marks,done=False)]
        y = b+[dict(b[i],learner='旧号',exposure_ok=view,approved=marks,done=False)]
        expected = {} if view else {j:pending for j in range(i,4)}
        if not marks:
            expected[i] = revoked
        elif view:
            expected[i] = conflict
        compare('permissions',x[::sign],y[::sign],expected)
        for ns,rows in ((M,x),(T,y)):
            proof = ns['provenance'](rows)
            if not view:
                assert proof[i] == dict(accounts=[],receipts=[])
            if not view or not marks:
                alternate = rows[:-1]+[dict(rows[-1],done=True)]
                assert ns['provenance'](alternate)==proof
                assert ns['course_review'](alternate)==ns['course_review'](rows)
            assert ns['course_review'](rows,private=False)=={'status':'不可用'}
            assert ns['course_review'](rows[:-1])==baseline

    # 身份冲突影响后面的覆盖，但不能撤销首位独立展示。
    for old,new in [('乙','乙'),('未登记','未登记'),('甲2','旧号')]:
        x,y = deepcopy(a),deepcopy(b)
        x[-1]['series'],y[-1]['series'] = x[0]['series'],y[0]['series']
        x.append(dict(x[1],user=old,shown=old!='甲2'))
        y.append(dict(y[1],learner=new,shown=new!='旧号'))
        grade = compare('conflicts',x,y,{1:conflict,2:pending,3:seen})
        assert grade['actions'][3]=='换独立题' and grade['gaps'][3]==[2]
    # 学员与评阅者各自换号。重送同票不能计第二人，同一人签两评仍停。
    for i in range(4):
        x,y = deepcopy(a),deepcopy(b)
        for source,person,alias,key,vkey,rubric,voter,second,short in [
                (x,'user','甲2','attempt','exercise','three','乙','丙','乙2'),
                (y,'learner','旧号','key','edition','旧三项','评一','评二','评一副')]:
            row = source[i]
            subject = (row[key],row[vkey],rubric,'申诉1')
            reply = 'subject' if source is x else 'binding'
            row['appeal'] = {reply:subject,'evidence':True,'votes':[(voter,True,True),(second,True,True)]}
            retransmit = deepcopy(row)
            retransmit[person] = alias
            retransmit['appeal']['votes'][0] = (short,True,True)
            source.append(retransmit)
        compare('same_vote',x,y,{})
        x[-1]['appeal']['votes'][1] = ('乙',True,True)
        y[-1]['appeal']['votes'][1] = ('评一',True,True)
        compare('changed_vote',x,y,{i:conflict})
        x[i],y[i] = x.pop(),y.pop()
        compare('unqualified_vote',x,y,{i:['U','申诉待核']})

    return counts


def recheck_transfer():
    """同一教学批次的两种有权编码。逐位核证据、主因、缺口和实际排课结果。"""
    from itertools import permutations
    M = run_path(str(K / '11D1-maturity.py'))
    T = run_path(str(K / '11D2-training.py'))
    production, exercise = M['cohort'](), T['sample']()
    for i,(p,e) in enumerate(zip(production,exercise),1):
        assert p['slot'] == e['slot'] == i
        assert (p['attempt'],e['key']) == (f'a{i}',f'答{i}')
        assert (p['exercise'],e['edition']) == (f'e{i}@1',f'题{i}.1')
        assert p['round'] == e['round'] == f'轮{i}'
        e['time'] = 1000 * p['at']
    passed, failed = ['S','达标'], ['F','未达']
    counts, examples = {}, {}

    def check(kind, a, b, changed, *, sample=None):
        expect = [changed.get(i,passed) for i in range(4)]
        assert M['positions'](a) == T['positions'](b) == expect
        one, two = M['audit'](a), T['audit'](b)
        totals = [[sum(state == key for state,_ in part) for key in 'SFU-']
                  for part in (expect[:2],expect[2:])]
        assert one[0] == list(two[:2]) == totals and one[1] == expect
        x, y = list(M['evaluate'](a)), list(T['evaluate'](b))
        for l,r in zip(x,y):
            assert l[:2] == r[:2] and l[3] == r[3]
            assert (list(l[2]) if l[2] is not None else None) == r[2]
        grade = M['course_review'](a)
        assert grade == T['course_review'](b) and grade['positions'] == expect
        assert grade['pass'] == (expect == [passed]*4)
        assert grade['course'] == ('可排需本关的课' if grade['pass'] else '限另有依据的课')
        assert [grade['first'],grade['delay']] == [[t[0],sum(t[:2])] for t in totals]
        counts[kind] = counts.get(kind,0)+1
        if sample:
            examples[sample] = grade
        return grade

    check('base',production,exercise,{},sample='initial')
    def edited(i, left, right):
        a, b = deepcopy(production), deepcopy(exercise)
        a[i].update(left)
        b[i].update(right)
        return a,b

    wrong = ['-','答卷错绑']
    for i,j in permutations(range(4),2):
        a,b = edited(i,dict(attempt=production[j]['attempt']),dict(key=exercise[j]['key']))
        a[j]['judge'] = b[j]['correct'] = False
        for order in permutations(range(4)):
            label = '抢号' if (i,j,order)==(2,3,(0,1,2,3)) else None
            check('misbound',[a[k] for k in order],[b[k] for k in order],{i:wrong,j:failed},sample=label)
        a[i], b[i] = production[i], exercise[i]
        check('rebound',a,b,{j:failed})
    for i in range(4):
        a,b = edited(i,dict(attempt='异卷'),dict(key='异卷'))
        check('external',a,b,{i:wrong})
        check('duplicate',production+[production[i]],exercise+[exercise[i]],{})
        q,r = dict(production[i],judge=False),dict(exercise[i],correct=False)
        for direction in (1,-1):
            check('conflict',(production+[q])[::direction],(exercise+[r])[::direction],
                  {i:['-','同位冲突']})
        a,b = edited(i,dict(right=False),dict(approved=False))
        check('revoked',a,b,{i:['-','成绩停用']})
        a,b = edited(i,dict(coverage=False),dict(exposure_ok=False))
        check('hidden',a,b,{j:['-','曝光待核'] for j in range(i,4)})
        check('restored',production,exercise,{})
    for i in (1,2):
        a,b = edited(i,dict(coverage=False),dict(exposure_ok=False))
        for rows in (a,b):
            rows[3]['series'] = rows[0]['series']
        seen = ['-','已见']
        out = check('independent',a,b,{j:['-','曝光待核'] for j in range(i,3)} | {3:seen},
                    sample='已见' if i==1 else None)
        assert out['gaps'][3] == [i+1] and out['actions'][3] == '换独立题'
        a[i],b[i] = production[i],exercise[i]
        recovered = check('independent',a,b,{3:seen})
        assert recovered['gaps'][3] == [] and recovered['actions'][3] == '换独立题'
    for i in range(4):
        for lk,rk,lv,rv,no,unknown in [
            ('first','locked_first',False,False,'非首答','首答待核'),
            ('real','live',False,False,'非实操','实操资格待核'),
            ('diff','matched',2,False,'异难','难度待核'),
            ('task','opportunity',False,False,'无机会','机会待核'),
            ('equivalent','equivalent',False,False,'机制不等价','机制待核')]:
            denied = check('qualification',*edited(i,{lk:lv},{rk:rv}),{i:['-',no]})
            missing = check('qualification',*edited(i,{lk:None},{rk:None}),{i:['-',unknown]})
            assert denied['actions'][i] != missing['actions'][i]
        for values in product((True,False,None),repeat=3):
            g,h,j = values
            reasons = ('判断待核','实操待核','恢复待核')
            result = (['U',reasons[values.index(None)]] if None in values else
                      failed if False in values else passed)
            rows = edited(i,dict(judge=g,done=h,recover=j),dict(correct=g,done=h,restored=j))
            check('marks',*rows,{i:result})
        for old in (True,False):
            pending = ['U','申诉待核']
            a,b = edited(i,dict(judge=old,appeal=None),dict(correct=old,appeal=None))
            check('appeal',a,b,{i:pending},sample='申诉' if old and i==3 else None)
            subject = (a[i]['attempt'],a[i]['exercise'],'three','申诉1')
            binding = (b[i]['key'],b[i]['edition'],'旧三项','申诉1')
            for evidence,authorized,vote in product((False,True),repeat=3):
                a[i]['appeal'] = dict(subject=subject,evidence=evidence,
                    votes=[('乙',True,True),('丙',False,True)],arbiter=('丁',vote,authorized))
                b[i]['appeal'] = dict(binding=binding,evidence=evidence,
                    votes=[('评一',True,True),('评二',False,True)],chair=('评三',vote,authorized))
                result = (passed if vote else failed) if evidence and authorized else pending
                check('ruling',a,b,{i:result})
            for token,match in (('subject',a),('binding',b)):
                match[i]['appeal'][token] = (*match[i]['appeal'][token][:3],'申诉0')
            check('stale',a,b,{i:pending})
    for flag in ('private','diagnosis','schedule'):
        x,y = [ns['course_review'](rows,**{flag:False}) for ns,rows in (
            (M,production),(T,exercise))]
        assert x == y
        if flag == 'private':
            assert x == {'status':'不可用'}
        else:
            assert x['course'] == ('补诊' if flag=='diagnosis' else '不可用')
    return dict(counts=counts, examples=examples, aliases=recheck_aliases(M,T,production,exercise))

def recheck_funding():
    """同一笔实付内逐一枚举净实收，共同核甲、乙和团队三条底线。"""
    T = run_path(str(K / '11D2-choice.py'))
    base, graph = T['START']['T']
    graph = graph | {'answer':lambda read:read('rank')}
    counts = {}
    for fee,amount,frozen,floor_a,floor_b,floor_all in product(
            (1,7),(0,3,9,None,10),(0,7),(-10,-9),(0,11),(-3,0,6)):
        option = dict(fee=fee,transfer=(10,amount,7),reserved=frozen,reserved_a=0,
                      personal_floor=floor_a,partner_floor=floor_b,team_floor=floor_all)
        allowed = [v for v in range(11-fee) if amount is None or amount == v]
        possible = {-10>=floor_a and v+7-frozen>=floor_b and v-3-frozen>=floor_all
                    for v in allowed}
        expect = ('冲突' if not possible else '待' if len(possible)>1 else
                  '可' if True in possible else '否')
        result = T['run_graph'](base|option,graph)[0]['result']
        assert result['cooperation']['state'] == expect
        assert ('X11.c' in result['answer']) == (expect == '可')
        counts[expect] = counts.get(expect,0)+1
    return counts

def recheck_research():
    """对照一份未并根的换防见证，分片短码 B 指本例的 A。"""
    S,C = (run_path(str(K / file)) for file in ('11D1-discovery.py','11D2-change.py'))
    src = C['seed'](C['source']()[0]) | {'cut':('A4',[102000])}
    original = C['build'](src)
    counts = {'excluded':0,'pending':0}
    for order,team,cost,open_ in product((99999,100000,100001,105000,105001),
                                         (3,4,5),(0,1),(False,True)):
        blocked = not 100000 < order <= 105000 or team < 4 or cost > 0 or not open_
        item = dict(S['PREFIX'],observer=None,command=order,team=team,cost=cost,open=open_)
        assert S['classify'](item,{}) == ['排除' if blocked else '待核',[]]
        command = (*src['pre.A'][:2],order,team,cost,open_,'A')
        t = C['build'](src|{'pre.A':command,'pov':None})
        key = 'excluded' if blocked else 'pending'
        assert 'A' in t['group'][0][key] and 'A' not in t['test'][0]
        assert 'end.A' not in t['test'][1] and 'scan0' not in t['find.A'][1]
        counts[key] += 1
    for key in range(1,7):
        axis = C['put'](C['put'](src['axis.A'],0,'G2'),key,None)
        t = C['build'](src|{'axis.A':axis})
        assert 'A' in t['group'][0]['excluded'] and 'A' not in t['test'][0]
        assert 'end.A' not in t['test'][1] and t['test'][0]['B'][1]=='refute'
    times = []
    for point,meta,expected in [
            (104999,(),'uncertain'),(105000,(),'uncertain'),
            (105000,(('A','game-ms','after'),),'support'),
            (150000,(),'support'),(150001,(),'refute'),
            (147000,(('B','game-ms','after'),),'uncertain'),
            (147000,(('A','other','after'),),'uncertain')]:
        edit = src | {'end.A':('A@new',point,*meta)}
        changed,_,delta = C['recompute'](src,edit,original)
        assert not delta and C['recompute'](edit,src,changed)[0]==original
        assert changed['group']==original['group'] and changed['test'][0]['A'][1]==expected
        assert changed['test'][0]['B']==original['test'][0]['B']
        times.append(expected)
    # 错形负时间和未知构建不构成已证反例，已证异版仍须排出。
    partial = 0
    for order,build in product((-1,None,100000,105000,105001),('G1','G2',None,'unknown','未知',' ')):
        h = (order in (100000,105001) or build=='G2')
        i = dict(S['PREFIX'],observer=None,command=order,build=build)
        assert S['classify'](i,{}) == ['排除' if h else '待核',[]]
        row = C['put'](src['pre.A'],2,order)
        axis = C['put'](src['axis.A'],0,build)
        t = C['build'](src|{'pre.A':row,'axis.A':axis,'pov':None})
        assert 'A' in t['group'][0]['excluded' if h else 'pending']
        assert 'end.A' not in t['test'][1] and 'scan0' not in t['find.A'][1]
        partial += 1
    return dict(unbound=counts, other_build=6, incomplete=partial, outcomes=times)

def run():
    if not __debug__:
        raise RuntimeError('请保留课堂断言')
    parts = {name:run_path(str(K / f'11D1-{name}.py'))['run']()
             for name in ('intake','discovery','maturity','audit')}
    assert parts['intake']['orders'] == dict(single=600,double=2400,triple=7200)
    assert parts['intake']['G2'] == dict(denied=13,accepted=3,ban=3)
    assert [r['done'] for r in parts['audit']['g3']] == ['abe','abce','bce']
    A,W = map(locked, ['11A2.py','12D.py'])
    ledger, timely = study()
    result = dict(exchange=dict(wiki=wiki(), research=ledger), parts=parts,
                  time=timing(A,W), claims=claims(A,W,timely), assessment=assessment(A),
                  regression=lesson6(), cases=cases(ledger,parts),
                  revision=dict(prefix=prefix_check(), location=location_check(), receipt=recheck_receipt(), discovery=recheck_discovery(),
                                transfer=recheck_transfer(), audit=recheck_audit(),
                                funding=recheck_funding(), research=recheck_research()))
    # 单项上游定位分别回读。只验受托课堂可交叉的字段，不作新的独立见证。
    loc = result['revision']['location']
    f = parts['discovery']['split']['fg01']
    assert parts['intake']['arrival'] == dict(arrival=loc['arrived_ms'], arrival_delta=loc['arrival_delta_ms'],
                                             breach_delta=loc['breach_delta_ms'])
    for key in ('arrival', 'actual', 'breach', 'journey'):
        assert f[key]['site'] == loc['site'] and f[key]['arrived_ms'] == loc['arrived_ms']
    assert f['actual']['arrival_delta_ms'] == result['time']['observed']['late'] == loc['arrival_delta_ms']
    assert f['breach']['breach_delta_ms'] == loc['breach_delta_ms']
    assert f['S']['expected_ms'] is None and f['onward']['S']['expected_ms'] == 1564000
    return json.loads(json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--location'], ['--prefix']):
        raise SystemExit('python3.12 -IBS 11D1.py [--location|--prefix]')
    output = {'--location':location_check, '--prefix':prefix_check}[sys.argv[1]]() if sys.argv[1:] else run()
    print(json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(',',':')))

