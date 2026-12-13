"""Quantify a proposed first-pass evidence digest, not a production tactic detector.
Run with the same two arguments and dependencies as tactic_tokens.py.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from tactic_tokens import choose, measure, tokens, sample_archive


def items(counts):
    return ' '.join(f'{key}={n}' for key, n in sorted(counts.items()))


def minute_digest(tracks):
    """Reference finer events in storage by game/minute/type; retain originals separately."""
    minutes = defaultdict(list)
    for section in tracks.values():
        for t, key, payload in section:
            minutes[t // 60].append((t, key, payload.split()))
    lines = []
    for minute, rows in sorted(minutes.items()):
        lines.append(f'@{minute}')
        grouped = defaultdict(Counter)
        eco, last = {}, {}
        for t, key, x in sorted(rows):
            p = x[0]
            if key == 'S':
                eco[p] = x[1:]
            elif key in ('U','W'):
                if last.get((key,p)) != t:
                    grouped[key+p].clear()
                    last[key,p] = t
                grouped[key+p][x[2]] += int(x[3])
            elif key == 'F':
                # Keep interaction zone, participants, hit/death and garrison event counts.
                for action, n in zip(('h','d','g','u'),x[3:]):
                    if int(n):
                        grouped['F'+p+'>'+x[1]][x[2]+action] += int(n)
            elif key == 'B':
                grouped['B'+p+x[5]][x[2]] += 1
            elif key == 'N':
                grouped['N'+p][x[1]] += int(x[2])
            elif key == 'C':
                for c in x[1:]:
                    kind,n = c.rsplit('=',1)
                    grouped['C'+p][kind] += int(n)
            elif key in ('T','M'):
                lines.append(f'{t} {key} '+ ' '.join(x))
            else:
                raise ValueError(key)
        for p,v in sorted(eco.items()):
            lines.append(f'S{p} '+' '.join(v))
        for name,counts in sorted(grouped.items()):
            if counts:
                lines.append(name+' '+items(counts))
    return '\n'.join(lines)+'\n'


def probe(index, folder):
    results = []
    for m, game in choose(index):
        if m != 60:
            continue
        name = game['gameName']
        path = sample_archive(folder, name)
        held = []
        result = measure(path,game,40,on_tracks=lambda tracks: held.append(minute_digest(tracks)))
        digest, = held
        assert digest.count('@') == 40
        results.append(dict(match=name, minutes=40, source_sha256=result['source_sha256'],
                            compact_tokens=result['compact_tokens'], digest_tokens=tokens(digest),
                            first_minute=digest.split('@1\n')[0]))
    return results


if __name__=='__main__':
    print(json.dumps(probe(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
