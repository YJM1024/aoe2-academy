"""Offline sampling loss + token counts. No LLM. See SYSTEM.md for definitions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from statistics import median
from collections import Counter
import json
import sys
import duckdb
from tactic_tokens import measure, tokens, choose, sample_archive
from forty_minute_probe import minute_digest


def examine(folder, horizon):
    """Contiguous observed runs of pop >= current cap in the 1s source."""
    with duckdb.connect() as db:
        for name in ('world', 'players'):
            db.read_parquet(str(folder / f'{name}.parquet')).create_view(name)
        rows = db.execute('''
          select p.id, w.time, p.population, p.maxPop
          from players p join world w using("sage:windowId")
          where p.id in (1,2) and w.time >= 0 and w.time < ?
          order by p.id,w.time
        ''', [horizon * 60000]).fetchall()
    counts, stamps, lines = Counter(), {}, []
    for p in (1, 2):
        snapshots = [(t, x, cap) for actor, t, x, cap in rows if actor == p]
        spans = []
        assert snapshots and len(set(r[0] for r in snapshots)) == len(snapshots)
        prev = None
        active = False
        for t, x, cap in snapshots:
            if prev is not None and t - prev > 1500:
                active = False
                counts['gap_gt1500ms'] += 1
            prev = t
            if x is None or cap is None or cap <= 0:
                counts['invalid'] += 1
                active = False
                continue
            if x >= cap:
                if not active:
                    spans.append([])
                spans[-1].append(t)
                active = True
            else:
                active = False
        counts['frames'] += len(snapshots)
        counts['runs'] += len(spans)
        counts['one_frame'] += sum(len(s)==1 for s in spans)
        counts['multi_frame'] += sum(len(s)>1 for s in spans)
        for step in (5, 10, 60):
            # Keep the last observed frame in each non-empty bin, including a partial last bin.
            stamps[step] = set({t//(1000*step): t for t, _, _ in snapshots}.values())
            for s in spans:
                if stamps[step].isdisjoint(s):
                    counts[f'missed_{step}s'] += 1
                    counts[f'multi_missed_{step}s'] += int(len(s)>1)
        for s in spans:
            lines.append(f'cap P{p} {s[0]} {s[-1]} {len(s)}')
    return dict(counts), '\n'.join(lines)


def probe(index, source):
    data = []
    for minutes, game in choose(index):
        name = game['gameName']
        f = sample_archive(source, name)
        for m in ([minutes] if minutes==30 else [40,60]):
            views = []
            with TemporaryDirectory() as tmp, ZipFile(f) as z:
                for table in ('world.parquet','players.parquet'):
                    (Path(tmp)/table).write_bytes(z.read(table))
                counts, idx = examine(Path(tmp),m)
            result = measure(f,game,m,on_tracks=lambda t: views.append(minute_digest(t)))
            data.append(dict(match=name[:5],minutes=m,sha256=result['source_sha256'],
                             compact=result['compact_tokens'], minute=tokens(views[0]),
                             indexed=tokens(views[0] + idx), **counts))
    summary = {}
    for m in (30,40,60):
        group = [x for x in data if x['minutes']==m]
        summary[m] = {k:median(x[k] for x in group) for k in ('compact','minute','indexed')}
    unique = [r for r in data if r['minutes']!=40]
    totals = {k:sum(x.get(k,0) for x in unique) for k in
              ['runs','frames','one_frame','multi_frame','invalid','gap_gt1500ms']+
              [f'{s}missed_{d}s' for d in (5,10,60) for s in ('','multi_')]}
    return dict(medians=summary, unique_six=totals, measured=data)


if __name__=='__main__':
    print(json.dumps(probe(*map(Path,sys.argv[1:])),indent=2))
