"""Use only public directory metadata, not 1,000 recordings. Optional local JSON files in URL order."""
from pathlib import Path
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from statistics import median, mean, quantiles
from urllib.request import urlopen

ROOT = 'https://huggingface.co/api/datasets/Siewart/sage/tree/main/'
URLS = [ROOT + route for route in ('sample-unzipped?recursive=true&limit=1000',
                                  'may2026/aoe2rec?limit=1000', 'may2026/caderec?limit=1000')]


def describe(data):
    mib = [x / 2**20 for x in data]
    return {'files': len(data), 'total_bytes': sum(data), 'mean_mib': mean(mib),
            'median_mib': median(mib), 'p95_mib_inclusive': quantiles(mib, n=100, method='inclusive')[94],
            'max_mib': max(mib)}


def pair_index(records, suffix):
    files = [r for r in records if r['type']=='file' and r['path'].endswith(suffix)]
    idx = {Path(f['path']).stem: f['size'] for f in files}
    if len(idx) != len(files):
        raise ValueError('ambiguous file stem')
    return idx


def run(dirs):
    sample, raw, ca = dirs
    sizes = defaultdict(int)
    for x in sample:
        if x['type'] != 'file':
            continue
        path = Path(x['path'])
        key = (path.parts[2] + 'ms_' if path.parts[1]=='export' else '') + path.suffix[1:]
        sizes[key] += x['size']
    a, b = pair_index(raw,'.aoe2record'), pair_index(ca,'.caderec')
    if not a or a.keys() != b.keys():
        raise ValueError('pages have different matches')
    audit = json.dumps(sorted((k,a[k],b[k]) for k in a),separators=(',',':')).encode()
    return {'sources': URLS, 'sample_bytes': dict(sizes),'paired_name_size_sha256': sha256(audit).hexdigest(),
            'aoe2record': describe(a.values()), 'caderec': describe(b.values()),
            'ratio_of_totals': sum(b.values())/sum(a.values()),
            'projected_caderec_tib_per_10000_at_mean': mean(b.values())*10000/2**40}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', nargs='*', type=Path)
    args = parser.parse_args()
    if args.pages and len(args.pages)!=3:
        parser.error('please supply three saved JSON pages or no arguments')
    pages = ([json.loads(p.read_bytes()) for p in args.pages] if args.pages else
             [json.load(urlopen(url, timeout=40)) for url in URLS])
    print(json.dumps(run(pages),indent=2))
