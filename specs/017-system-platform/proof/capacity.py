"""017 G1. Offline demand estimates only. No provider, database, clock or network."""
import argparse
import copy
import json
from fractions import Fraction as F
from math import ceil
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[1] / 'examples' / 'loads.json'
SAFE = F(7, 10)
IDS = ['local', '100k', '1m', '10m', 'multi']


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def distinct(pairs):
    require(len({k for k, v in pairs}) == len(pairs), 'duplicate key')
    return dict(pairs)


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=distinct)


def validate(d):
    reference = load(DEFAULT)
    require(set(d) == {'version', 'profiles', 'storage', 'load', 'model', 'rates'}
            and d['version'] == 'G1', 'version or section')
    require([p['id'] for p in d['profiles']] == IDS, 'profile order/identity')
    for name, group in [(k, d[k]) for k in ('storage', 'load', 'model', 'rates')] + [
            ('profile', p) for p in d['profiles']]:
        shape = reference['profiles'][0] if name == 'profile' else reference[name]
        require(set(group) == set(shape), 'field set of ' + name)
        for k, v in group.items():
            if name == 'profile' and k == 'id':
                continue
            if name == 'rates' and v is None:
                continue
            require(type(v) is int and v >= 0, k + ' expects nonnegative integer')
            if name != 'rates' and k not in {
                    'full_games', 'imports_min', 'review_h', 'retry_pct', 'reuse_pct',
                    'unknown_pct', 'cached', 'reasoning', 'archive_pct', 'history_pct',
                    'items_per_import', 'rtt_ms', 'rewrite_mib', 'candidates',
                    'tpm', 'rpm', 'model_slots'}:
                require(v > 0, k + ' must be positive')
    for p in d['profiles']:
        require(p['full_games'] <= p['games'] and p['copies'] in (1, 2, 3), 'retention')
        require(1 <= p['minutes_month'] <= 43200 and p['service_s'] <= 600, 'time')
        if p['id'] == 'local':
            require(p['games'] == 1 and not p['imports_min'] and p['copies'] == 1,
                    'local runs once without replication')
    m = d['model']
    require(m['retry_pct'] + m['unknown_pct'] <= 100 and m['reuse_pct'] <= 100,
            'mutually exclusive packet outcomes')
    require(m['cached'] <= m['input_total'] <= m['input_bound']
            and m['cached'] <= m['cached_bound']
            and m['reasoning'] <= m['output'] <= m['output_bound'], 'token buckets')
    require(d['load']['burst'] >= 1 and d['load']['slot_gib'] >= 2
            and d['storage']['raw_mib'] <= 512 and d['storage']['state_mib'] <= 512,
            'load bounds')


def quote(quantity, rate):
    return 0 if not quantity else None if rate is None else ceil(quantity * rate)


def total(values):
    return None if None in values else sum(values)


def disk_action(percent):
    return 'stop' if percent >= 85 else 'expand' if percent >= 70 else 'observe'


def queue(rate, steady, peak, factor, window, target, one_shot=False):
    # Empty starting queue. Fluid demand includes jobs that would have been refused.
    if one_shot:
        blocked = bool(rate and steady <= 0)
        return dict(demand_s=rate, capacity_s=steady, burst_capacity_s=None,
                    backlog=int(blocked), spare_s=None, clear_s=None if blocked else 0,
                    tail_wait_s=None if blocked else 0, recover=not blocked)
    q = max(0, (rate * factor - peak) * window)
    drain = 0 if not q else q / (steady - rate) if steady > rate else None
    wait = 0 if not q else q / steady if steady else None
    return dict(demand_s=rate, capacity_s=steady, burst_capacity_s=peak, backlog=q,
                spare_s=steady - rate, clear_s=drain, tail_wait_s=wait,
                recover=(not rate or steady > rate) and drain is not None and drain <= target)


def pipeline(upstream, downstream, packets_per_item, w):
    """Piecewise constant rates. A missing stable upstream makes the bound unusable."""
    if upstream['clear_s'] is None or upstream['spare_s'] is None:
        return None
    rate, cap = upstream['demand_s'], downstream['capacity_s']
    if rate and upstream['spare_s'] <= 0:
        return None
    high = min(rate * w['burst'], upstream['burst_capacity_s'])
    q1 = max(0, (high * packets_per_item - cap) * w['burst_s'])
    q2 = max(0, q1 + (upstream['capacity_s'] * packets_per_item - cap) * upstream['clear_s'])
    spare = downstream['spare_s']
    tail = 0 if not q2 else q2 / spare if spare > 0 else None
    end = None if tail is None else upstream['clear_s'] + tail
    return dict(after_burst=q1, peak=max(q1, q2), after_import_clear=q2, extra_s=tail,
                both_clear_s=end, recover=(not downstream['demand_s'] or downstream['demand_s'] < cap)
                and end is not None and end <= w['recover_s'])


def model(d, p, imports, seconds, burst):
    m, r, w = d['model'], d['rates'], d['load']
    items = imports * m['items_per_import']
    hit = items * m['reuse_pct'] // 100
    initial = ceil(F(items - hit, m['pack']))
    retry = initial * m['retry_pct'] // 100
    unresolved = initial * m['unknown_pct'] // 100
    sent = initial + retry
    known = sent - unresolved
    normal = m['input_total'] - m['cached']
    price = (r['fresh_mu_token'], r['cached_mu_token'], r['output_mu_token'])
    unit = total([quote(n, a) for n, a in zip((normal, m['cached'], m['output']), price)])
    bound = total([quote(n, a) for n, a in zip(
        (m['input_bound'], m['cached_bound'], m['output_bound']), price)])
    demand = F(sent, seconds)
    # One whole risk reservation per send in the rolling (t-60, t] window.
    packets_per_window = m['tpm'] // (m['input_bound'] + m['output_bound'])
    limits = {'parallel': F(p['model_slots'], m['remote_s']), 'rpm': F(m['rpm'], 60),
              'tpm': F(packets_per_window, 60)}
    cap = min(limits.values())
    q = queue(demand, cap, cap, burst, w['burst_s'], w['recover_s'], p['id'] == 'local')
    return dict(items=items, reuse=hit, initial=initial, retry=retry, packets=sent,
                tpm_packets_60s=packets_per_window,
                unknown=unresolved, fresh=known * normal, cached=known * m['cached'],
                output=known * m['output'], reasoning_in_output=known * m['reasoning'],
                known_mu=quote(known, unit), held_mu=quote(unresolved, bound),
                route_max_mu=quote(initial * 2, bound), missing_tariff=bool(sent and bound is None),
                bottleneck=[k for k, v in limits.items() if v == cap], fluid=q)


def compute(d, p, all_retry=False):
    w, s, r = d['load'], d['storage'], d['rates']
    local = p['id'] == 'local'
    seconds = p['minutes_month'] * 60
    imports = 1 if local else p['imports_min'] * p['minutes_month']
    rate = F(imports, seconds)
    burst = 1 if local else w['burst']
    copies, service, slots = p['copies'], p['service_s'], p['slots']
    m = model(d, p, imports, seconds, burst)
    if all_retry:
        m['packets'] = m['initial'] * 2
    # One month. The local item is the existing game, not a second retained root.
    extra = 0 if local else imports
    index = F(s['index_kib'], 1024)
    payload = s['raw_mib'] + s['state_mib'] + s['projection_mib']
    base = p['games'] * index + p['full_games'] * payload
    roots = p['full_games'] + extra
    rows = s['objects'] * s['calls_per_object']
    per_value = (s['value_b'] + s['reads_per_value'] * s['read_b']
                 + s['evidence_per_value'] * s['evidence_b'] + s['reverse_b'])
    analysis = F(rows * per_value + s['candidates'] * s['candidate_b'], 2**20)
    data = base + extra * (payload + index) + roots * analysis
    versions = data * F(s['history_pct'], 100) + 2 * roots * s['rewrite_mib']
    attempts = F((imports + m['packets']) * s['attempt_kib'], 1024)
    tabs = p['sessions'] * p['tabs']
    per_packet = F(m['packets'], imports) if imports else F(0)
    tx = w['import_tx'] + per_packet * w['model_tx']
    audit = F(s['audit_kib'], 1024)
    audits = (p['rps'] * w['frames'] * 2 * seconds + tx * imports) * audit
    retained = data + versions + attempts + audits
    pools = {'primary': retained + 1024 * s['wal_gib']}
    if copies >= 2:
        pools['sync'] = pools['primary']
    if copies == 3:
        pools['archive'] = retained * (1 + F(s['archive_pct'], 100))
    # Scratch has one 8 GiB expansion plus one 512 MiB source per background slot.
    scratch = 2 * slots * F(17, 2)
    used = {k: v * 100 / (1024 * p['pool_gib']) for k, v in pools.items()}
    used['scratch'] = scratch * 100 / p['scratch_gib']
    reserve_gib = (sum(pools.values()) / 1024 + scratch) / SAFE
    cold = retained / 4096
    storage = dict(base_mib=base, base_reserved_tib=base * copies / SAFE / 2**20,
                   base_cold_s=base / 4096, growth_mib=extra * (payload + index),
                   analysis_mib=roots * analysis, history_rebuild_mib=versions,
                   attempts_mib=attempts, audit_mib=audits, single_mib=retained,
                   cold_copy_s=cold, remaining_7d_s=604800 - cold,
                   protected_layout=copies == 3, pools_mib=pools, scratch_gib=scratch,
                   required_gib=reserve_gib, use_pct=used,
                   action={k: disk_action(v) for k, v in used.items()})

    worker = {
        'slots': slots, 'cores': p['nodes'] * (p['worker_cores'] // (2 * w['slot_cores'])),
        'ram': p['nodes'] * (p['worker_gib'] // (2 * w['slot_gib'])),
        'scratch': int(p['scratch_gib'] * SAFE / 17)}
    unit_write = payload + index + analysis + audit * tx + (
        1 + per_packet) * F(s['attempt_kib'], 1024)
    # Per import. Remote worker receives original and sends the derived package back.
    wire = ((0 if local else s['raw_mib'] + payload)
            + (copies - 1) * unit_write + per_packet * F(w['model_wire_kib'], 1024))

    def pressure(factor):
        requests = p['rps'] * factor
        frames = requests * w['frames']
        pairs = tabs + frames
        ctl = F(2 * pairs * w['control_kib'], 1024)
        host_cpu = F(requests * w['request_cpu_ms'], 1000) + F(
            pairs * w['control_cpu_us'], 10**6)
        host_ram = w['host_fixed_gib'] + F(tabs * w['tab_kib'], 2**20) + F(
            requests * 5 * w['inflight_mib'], 1024)
        business = F(requests * w['request_kib'], 1024)
        foreground_disk = business + 2 * frames * audit
        foreground_net = business + ctl + (copies - 1) * 2 * frames * audit
        writer_cap = F(10**6, w['writer_us'])
        demand = rate * factor
        writer = 2 * frames + tx * demand
        # Necessary conditions for admitting all foreground demand ahead of intake.
        caps = {'worker': F(min(worker.values()), service),
                'writer': max(0, writer_cap - 2 * frames) / tx,
                'disk': max(0, p['disk_mib_s'] - foreground_disk) / unit_write}
        if wire:
            caps['network'] = max(0, p['network_mib_s'] - foreground_net) / wire
        if host_cpu >= p['host_cores'] or host_ram > p['host_gib']:
            caps['host'] = F(0)
        cap = min(caps.values())
        return dict(import_cap_s=cap, limiting=[k for k, v in caps.items() if v == cap],
                    host_cores=host_cpu, host_gib=host_ram,
                    heartbeat_pairs_s=tabs, check_pairs_s=frames, control_mib_s=ctl,
                    writer_tx_s=writer, writer_pct=100 * writer / writer_cap,
                    disk_mib_s=foreground_disk + demand * unit_write,
                    network_mib_s=foreground_net + demand * wire,
                    writer_overflow_s=max(0, writer - writer_cap))

    normal, peak = pressure(1), pressure(burst)
    slot_cap = F(slots, service)
    q = queue(rate, slot_cap, slot_cap, burst, w['burst_s'], w['recover_s'], local)
    joint = queue(rate, normal['import_cap_s'], peak['import_cap_s'],
                  burst, w['burst_s'], w['recover_s'], local)
    for row in (q, joint):
        row['last_import_s'] = (None if not rate or row['tail_wait_s'] is None
                                or (rate and not row['capacity_s']) else row['tail_wait_s'] + service)
    resources = dict(normal=normal, peak=peak, available_slots=worker,
                     worker_reserved_cores=2 * slots * w['slot_cores'],
                     worker_reserved_gib=2 * slots * w['slot_gib'],
                     clear_frames=tabs * w['clear_scopes'],
                     clear_mib=F(tabs * w['clear_scopes'] * w['control_kib'], 1024),
                     display_path_ms=2 * (w['rtt_ms'] + F(w['writer_us'], 1000)) +
                     w['request_cpu_ms'] + F(w['control_cpu_us'], 1000))

    # Reservation quote. Bill host(s) and worker partition once, including idle time.
    core_h = 720 * (p['host_cores'] * min(2, copies) + p['nodes'] * p['worker_cores'])
    transfer = normal['network_mib_s'] * seconds / 1024
    lines = dict(storage=quote(reserve_gib, r['storage_mu_gib_month']),
                 cpu=quote(core_h, r['cpu_mu_core_h']),
                 transfer=quote(transfer, r['transfer_mu_gib']),
                 review=quote(p['review_h'], r['review_mu_h']))
    if all_retry:
        return total([*lines.values(), m['route_max_mu']])
    known = total([*lines.values(), m['known_mu']])
    cost = dict(base_storage_mu=quote(base * copies / SAFE / 1024, r['storage_mu_gib_month']),
                core_h=core_h, transfer_gib=transfer, lines_mu=lines, known_mu=known,
                final_mu=None if m['unknown'] or m['missing_tariff'] else known,
                known_plus_hold_mu=total([known, m['held_mu']]),
                route_ceiling_mu=compute(d, p, all_retry=True))
    return dict(id=p['id'], imports=imports, storage=storage, resources=resources,
                slots_only=q, combined=joint, model=m, monthly=cost,
                pipeline=pipeline(joint, m['fluid'], per_packet, w))


def checks(d):
    # Judge thresholds without rounding. Reference values are for the shipped G1 input.
    local, small, middle, large, multi = [compute(d, p) for p in d['profiles']]
    l = d['profiles'][3]
    require(local['storage']['base_mib'] == F(2593, 16)
            and not local['storage']['protected_layout'] and local['imports'] == 1
            and local['storage']['growth_mib'] == 0, 'local')
    require([x['monthly']['base_storage_mu'] for x in (local, small, middle, large, multi)]
            == [5, 1356550, 13565500, 135654995, 13565500], 'reserve rounding')
    require(large['storage']['base_cold_s'] == F(1620625000, 4096), 'cold copy')
    require([disk_action(i) for i in (69, 70, 84, 85)] ==
            ['observe', 'expand', 'expand', 'stop'], 'disk boundaries')
    for sec, back, drain, ok in [(30, 160, 600, True), (32, 180, 900, False),
                                  (40, 240, None, False), (60, 320, None, False)]:
        q = compute(d, dict(l, service_s=sec))['slots_only']
        require((q['backlog'], q['clear_s'], q['recover']) == (back, drain, ok), 'slots')
    require(large['combined']['recover'] and large['pipeline']['peak'] == 36
            and large['pipeline']['both_clear_s'] == F(7800, 7)
            and large['model']['fluid']['backlog'] == 78
            and not large['pipeline']['recover'], 'tandem')
    require(multi['resources']['normal']['heartbeat_pairs_s'] == 1000
            and multi['resources']['normal']['writer_pct'] > 100
            and multi['combined']['clear_s'] is None and multi['pipeline'] is None, 'control')
    require(compute(d, dict(l, slots=64))['combined']['capacity_s'] == F(16, 15)
            and compute(d, dict(l, network_mib_s=1))['combined']['capacity_s'] == 0,
            'slot-only or link')
    index = compute(d, dict(l, full_games=0, copies=2))
    require(index['storage']['base_mib'] == 625000 and not index['storage']['protected_layout'],
            'index and recovery')
    m = large['model']
    require(m['known_mu'] == (35640 - 1620) * 300 and m['held_mu'] == 1620 * 400
            and large['monthly']['final_mu'] is None
            and m['route_max_mu'] == 32400 * 2 * 400, 'model and hold')
    for tpm, whole in ((0, 0), (149, 0), (150, 1), (299, 1), (300, 2)):
        test = dict(d, model=dict(d['model'], tpm=tpm))
        a = compute(test, d['profiles'][1])
        require(a['model']['fluid']['capacity_s'] == F(whole, 60)
                and a['pipeline']['recover'] == (whole >= 2), 'whole token reservations')
        b = compute(dict(test, model=dict(test['model'], pack=8)), d['profiles'][1])
        require(b['pipeline']['recover'] == (whole >= 1), 'wider pack')
    for key in ('rpm', 'tpm'):
        zero = dict(d, model=dict(d['model'], **{key: 0}))
        require(not compute(zero, l)['pipeline']['recover'], 'zero send rate')
        bypass = dict(zero, model=dict(zero['model'], reuse_pct=100))
        require(compute(bypass, l)['pipeline']['recover'], 'zero model demand')
    require(not compute(d, dict(l, model_slots=0))['pipeline']['recover'], 'no remote slot')
    case = copy.deepcopy(d)
    case['rates']['fresh_mu_token'] = None
    unknown = compute(case, l)
    require(unknown['model']['missing_tariff'] and unknown['monthly']['known_mu'] is None
            and unknown['monthly']['route_ceiling_mu'] is None, 'unknown is not free')
    case['model']['reuse_pct'] = 100
    reuse = compute(case, l)
    require(reuse['model']['packets'] == 0 and reuse['model']['known_mu'] == 0
            and reuse['monthly']['final_mu'] is not None, 'known no dispatch')
    case['rates']['storage_mu_gib_month'] = 0
    require(compute(case, l)['monthly']['base_storage_mu'] == 0, 'explicit free')
    case['model']['unknown_pct'] = 95
    try:
        validate(case)
    except ValueError:
        pass
    else:
        raise ValueError('retried unknown packet')
    print('PASS G1: five loads, storage, saturation, control, tandem, billing and unknowns')


def render(value):
    if isinstance(value, F):
        return value.numerator if value.denominator == 1 else float(round(value, 6))
    raise TypeError(type(value).__name__)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=DEFAULT)
    parser.add_argument('--profile', choices=IDS)
    parser.add_argument('--set', action='append', default=[], metavar='KEY=VALUE',
                        help='profile field, or section.field. Example: rates.storage_mu_gib_month=null')
    parser.add_argument('--check', action='store_true', help='test unmodified default document')
    args = parser.parse_args()
    try:
        d = load(args.input)
        validate(d)
        if args.check:
            require(args.input == DEFAULT and not args.profile and not args.set, 'check default only')
            checks(d)
            return
        profiles = [p for p in d['profiles'] if args.profile in (None, p['id'])]
        for entry in args.set:
            key, raw = entry.split('=', 1)
            if '.' in key:
                name, key = key.split('.', 1)
                require(name in ('load', 'storage', 'rates', 'model'), 'unknown section')
                group = d[name]
            else:
                require(args.profile and key != 'id', 'select profile before changing it')
                group = profiles[0]
            require(key in group, 'unknown field ' + key)
            group[key] = json.loads(raw)
        validate(d)
        print(json.dumps([compute(d, p) for p in profiles], default=render, indent=2))
    except (KeyError, TypeError, ValueError, OSError) as e:
        parser.error(str(e))


if __name__ == '__main__':
    main()
