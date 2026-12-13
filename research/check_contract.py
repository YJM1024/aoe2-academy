"""Smoke-test dimensions, visibility cutoff and negative-evidence invalidation. No network."""
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parent


def catalogue():
    result = {}
    for row in (ROOT.parent/'DIMENSIONS.md').read_text().splitlines():
        m = re.match(r'^\| ([MTK][0-5]) (.+?) \| (.+?) \| (.+?) \| (.+?) \|$', row)
        if not m:
            continue
        layer, label, names, extra, gate = m.groups()
        if layer in result:
            raise ValueError(layer)
        result[layer] = dict(label=label,core={f'{layer}.{i:02}': x for i,x in
                            enumerate(names.split('、'),1)},conditional=extra,gate=gate)
    return result


def check():
    spec = catalogue()
    assert list(spec)==[a+str(i) for a in 'MTK' for i in range(6)]
    counts={k:len(v['core']) for k,v in spec.items()}
    assert list(counts.values())==[8,8,7,8,9,9,6,14,14,10,10,12,9,12,10,10,9,11]
    assert spec['T1']['core']['T1.07']=='实际选择'
    db=sqlite3.connect(':memory:')
    q=db.execute
    db.executescript((ROOT/'analysis_schema.sql').read_text())
    rows=[(k,layer,label,'1.0') for layer,v in spec.items() for k,label in v['core'].items()]
    db.executemany('INSERT INTO dimension VALUES (?,?,?,?)', rows)
    q("INSERT INTO game(game_id,scope,build,rules_hash) VALUES('demo','private','test','toy')")
    q("INSERT INTO material VALUES('demo','obs','test','demo','identity','observer','v1')")
    def fact(fid,track,t):
        q("INSERT INTO fact VALUES(?,'demo','obs',?,'P2','e',?,1,?,'{}',?)",(fid,track,t,track,fid))
    fact('mine','jobs',768000)
    q("INSERT INTO visibility VALUES('mine','red',772000,NULL)")
    def get(pov,t):
        return q('''SELECT fid FROM visible WHERE game_id='demo' AND pov=?
                 AND t_ms<=? AND known_ms<=? AND (until_ms IS NULL OR until_ms>?)''',
                 (pov,t,t,t)).fetchall()
    assert not get('red',760000) and not get('red',768000)
    assert get('red',772000)==[('mine',)] and not get('other',800000)
    for rev,layer in [('negative','M4'),('decision','T1'),('rule','K1'),('other','T1')]:
        q('''INSERT INTO node(rev,stable_id,version,layer,game_id,scope,body_json,maturity,depth)
             VALUES (?,?,1,?,'demo','private','{}','hypothesis',1)''',(rev,rev,layer))
    q("INSERT INTO depends VALUES('negative','decision'),('decision','rule')")
    q("INSERT INTO window_read VALUES('negative','demo','range','P2',0,780000,'v1')")
    q("INSERT INTO window_read VALUES('other','demo','range','P1',0,780000,'v1')")
    # No positive fact exists in the negative query. Later correction at an older game time.
    q("INSERT INTO node_check VALUES('negative','M4.08','done','absent',NULL,'window-read-1')")
    fact('late','range',750000)
    def invalid(t):
        return sorted(r[0] for r in q('''WITH RECURSIVE affected(x) AS (
           SELECT rev FROM window_read WHERE game_id='demo' AND track='range'
                  AND actor IN ('*','P2') AND start_ms<=? AND end_ms>?
           UNION SELECT parent FROM depends JOIN affected ON child=x)
           SELECT x FROM affected''',(t,t)))
    assert invalid(750000)==['decision','negative','rule'] and not invalid(780000)
    assert q("SELECT count(*) FROM missing_checks WHERE rev='negative'").fetchone()==(8,)
    for bad in [('unknown',None,None),('absent',None,None),('na','',None)]:
        try:
            q("INSERT INTO node_check VALUES('decision','T1.07','done',?,?,?)",bad)
        except sqlite3.IntegrityError:
            continue
        raise AssertionError('invalid decision accepted')
    print(json.dumps(dict(counts=counts,total=len(rows),visibility='pass',affected=invalid(750000),
                     invalid_verdict_rejections=3,missing_checks_detected=8),ensure_ascii=False))
    db.close()
    return spec


if __name__=='__main__':
    import sys
    spec=check()
    if '--export' in sys.argv:
        (ROOT/'dimensions.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
