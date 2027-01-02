"""Only recompute fixed design fixtures. No product imports, network, accounts or writes."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product, permutations, combinations
from pathlib import Path
from statistics import stdev, mean
import csv
import json

HERE = Path(__file__).resolve().parent
V = json.loads((HERE / 'scenarios.json').read_text())
assert V['kind'] == 'synthetic-design-only'
def rows(file):
    with (HERE / file).open() as f:
        return list(csv.DictReader(f))

def expect(key, got, wanted):
    if got != wanted:
        raise ValueError((key, got, wanted))
    print(key, str(got))

def counts(d):
    # Single eligible slot per game in this fixture. Keep all windows for presence.
    by_game = defaultdict(list)
    for match, _, choice, _ in d:
        by_game[match].append(choice)
    eligible = present = chosen = known = 0
    ratios = []
    for choices in by_game.values():
        yes, no = choices.count('yes'), choices.count('no')
        if yes or no == len(choices):
            eligible += 1
            present += bool(yes)
        if yes + no:
            chosen += yes
            known += yes + no
            ratios.append(Q(yes,yes + no))
    return (chosen,known,present,eligible,sum(ratios)/len(ratios) if ratios else None)

def contrast(d):
    pct = []
    for c in ('yes','no'):
        g = [end <= 0 for _,_,choice,end in d if choice==c and end is not None]
        if not g:
            return None
        pct.append(Q(sum(g),len(g)))
    return pct[0]-pct[1]

data = rows('intake.csv')
schedule = {'ladder/%02d'%i for i in range(1,10)}
expect('A01 schedule', (len(data),len({i['source_key'] for i in data}),{i['source_key'] for i in data} == schedule),(10,9,True))
expect('A02 two views',len({i['context'] for i in data if i['source_key']=='ladder/01'}),1)
def classify(i):
    if i['build']!='G1': return 'build'
    if i['goal']!='yes': return 'pending'
    return 'late' if int(i['ready_offset_s']) + int(i['travel_s'])>0 else 'in'
elig = {i['source_key']:classify(i) for i in data}
expect('A03 intake',[list(elig.values()).count(k) for k in ['in','build','pending','late']],[6,1,1,1])
visible=sorted(schedule-{'ladder/05'})
expect('A04 re-page',[len(visible[i:i+4]) for i in range(0,len(visible),4)],[4,4])
roster=V['roster']
expect('A05 same slot',[i[3] for i in roster if i[:3]==['E','R','blue'] and i[4:7]==['U','B','high']],[2,3])
def adjacent(s):
    return sorted((x,x+1) for x in s if x+1 in s)
expect('A06 gap',(adjacent({1,3}),adjacent({1,2,3})),([],[(1,2),(2,3)]))

# Times in the csv are exact integer game seconds. No conversion by frame count.
raw=rows('signals.csv')
def opportunity(i):
    r=max(int(i['free']),int(i['receipt']))
    t=int(i['travel'])
    last=int(i['deadline'])-t
    if r>last or i['path']!='open': return None
    if i['route']=='outer' and i['start'] and r<=int(i['start'])<=last:
        decision='yes'
    elif i['order_covered']=='full': decision='no'
    else: decision='unknown'
    return (i['match'],{'1':'A','2':'B'}[i['window']],decision,
            int(i['arrival'])-int(i['deadline']) if i['arrival'] else None)
records=[opportunity(i) for i in raw]
original=rows('opportunities.csv')
expect('B01 source matches',{r[0] for r in records}=={'FG-'+k[-2:] for k,s in elig.items() if s=='in'},True)
expect('B02 reconstruct',records,[(a['match'],a['opportunity'],a['adopt'],int(a['arrive_rel_s']) if a['arrive_rel_s'] else None) for a in original])
expect('B03 slack',[int(i['deadline'])-max(int(i['receipt']),int(i['free']))-int(i['travel']) for i in raw],[6,13,4,8,18,7,5])
expect('B04 no response',[opportunity(dict(raw[0],orders='',start='',route='unknown',order_covered=o))[2] for o in ('full','gap')],['no','unknown'])
f=V['ferry']
expect('B05 start vs eligibility',[(f['D']-f['route']-a,f['D']-f['route']-b) for a,b in f['branches']],[(6000,-4000),(-4000,-4000)])
expect('B06 two anchors',[f['observed'][2]-t for t in (f['D'],f['observed'][1])],[22000,12000])
expect('B07 execution',sum(i['route']=='outer' and bool(i['start']) for i in raw),5)

expect('C01 adoption',counts(records),(4,6,3,5,Q(3,5)))
expect('C02 arrival',(sum(t is not None and t<=0 for *_,t in records),sum(t is not None for *_,t in records)),(3,6))
expect('C03 equal games',counts([opportunity(dict(i,route='short') if i['source']=='c' else i) for i in raw]),(3,6,3,5,Q(1,2)))
expect('C04 known',contrast(records),Q(1,6))
complete=[]
for late,adopt in product([1,0],['yes','no']):
    x=[(m,w,adopt if c=='unknown' else c,late if t is None else t) for m,w,c,t in records]
    complete.append(contrast(x))
expect('C05 missingness',complete,[Q(-1,10),Q(1,6),Q(1,10),Q(5,12)])
expect('C06 empty',(counts([]),contrast([])),((0,0,0,0,None),None))
def missing_second(first):
    return counts([opportunity(dict(i,route=first) if i['source']=='b' else
                   dict(i,route='unknown',orders='',start='',order_covered='gap')
                   if i['source']=='c' else i) for i in raw])
expect('C06b no and unknown',missing_second('short'),(2,5,2,4,Q(2,5)))
expect('C06c yes and unknown',missing_second('outer'),(3,5,3,5,Q(3,5)))
for key,m,den in [('C06d','FG-01',4),('C06e','FG-03',5)]:
    expect(key+' extra gap '+m,counts(records+[(m,'B','unknown',None)]),(4,6,3,den,Q(3,5)))

# Exact oracle: presence is decidable iff every allowed completion agrees.
checked=0
for n in range(1,5):
    for choices in product(('yes','no','unknown'),repeat=n):
        outcomes={any(combo) for combo in product(*[(False,True) if c=='unknown' else (c=='yes',) for c in choices])}
        got=counts([('G',k,c,None) for k,c in enumerate(choices)])
        assert got[2:4]==(int(outcomes=={True}),int(len(outcomes)==1)),choices
        checked+=1
expect('C06f all one-game completions',checked,120)
d=rows('cross.csv')
expect('C07 sample roots',len({r['match'] for r in d}),200)
def rate(terrain,arm):
    v=[int(i['on_time']) for i in d if (not terrain or i['terrain']==terrain) and i['arm']==arm]
    if terrain:expect('C08 '+terrain+' '+arm,[sum(v),len(v)],V['rates'][terrain][arm])
    return Q(sum(v),len(v))
diff=[rate(t,'X')-rate(t,'Y') for t in ('open','closed','')]
expect('C09 composition',diff+[sum(diff[:2])/2],[Q(1,10),Q(1,10),Q(-22,100),Q(1,10)])
expect('C10 z',(mean(V['reference'])-15)/stdev(V['reference']),.5)
skew = V['reference_skewed']
expect('C10b asymmetric mean', mean(skew), 30)
# Two independent series, each with one success and one failure arm. 
groups=[[(1,1),(0,1)],[(0,1),(1,1)]]
draws=[Q(sum(groups[g][0][0]-groups[g][1][0] for g in pair),2) for pair in product([0,1],repeat=2)]
expect('C11 grouped resampling',draws,[1,0,0,-1])
expect('D01 actual investment',[b-a for a,b in [(60,140),(140,100)]],[80,-40])

def edit(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        m=[i]
        for j,y in enumerate(b,1):
            m.append(min(m[-1]+1,d[j]+1,d[j-1]+(x!=y)))
        d=m
    return Q(d[-1],max(len(a),len(b)))

x=['receive','start','deliver','arrive']
y=['receive','start','blocked','withdraw']
expect('E01 future guard',[edit(x[:n],y[:n])*Q(2,5) for n in (2,4)],[0,Q(1,5)])
def ticks(name):
    activity=V['activity']
    return {t for l,h in activity[name] for t in range(l,h)} & set(range(*activity['common']))
expect('F01 overlap',[len(ticks('a')),len(ticks('b')),len(ticks('a')&ticks('b')),len(ticks('a')&ticks('replacement'))],[40,25,10,0])
p=V['pressure']
expect('F02 time',[(l-p['arrive'][1],h-p['arrive'][0]) for l,h in p['recover']],[(2,13),(-8,3)])
expect('F03 net',[a-sum(b) for a,*b in p['net']],[25,-5])
expect('F04 relay',[0<=t-40<=5 and used for t,used in [(43,True),(43,False),(46,True)]],[True,False,False])

def fraction(r):
    x=set(r['eligible'])
    return Q(len(x & set(r['inside'])),len(x)) if x else None
g=V['near']
curve=[fraction(r) for r in V['garrison']]
expect('G01 curve',curve,[Q(1,4),Q(1,2),Q(2,5),0])
expect('G02 absent',fraction(dict(V['garrison'][1],eligible=[])),None)
phase=abs(Q(*g['phases'][0])-Q(*g['phases'][1]))
coords=[(Q(x,w),Q(y,h)) for x,y,w,h in g['xy']]
squared=sum((i-j)**2 for i,j in zip(*coords))/2
expect('G03 normalized square',squared,Q(1,25))
components=[edit(*g['orders']),phase,Q(1,5),sum(abs(i-Q(j)) for i,j in zip(curve,g['other']))/4]
dist=sum(Q(w)*i for w,i in zip(g['weights'],components))
expect('G04 boundary',(components,dist,dist<=Q(g['tau'])),([Q(1,4),Q(1,10),Q(1,5),Q(1,10)],Q(9,50),True))
def group(ids,edges):
    groups=sorted(ids)
    if any(x+y not in edges for x,y in combinations(groups,2)):return 'pending'
    while len(groups)>1:
        d,a,b=min((max(Q(edges[''.join(sorted([x,y]))]) for x in a for y in b),a,b) for a,b in combinations(groups,2))
        if d>Q(g['tau']):break
        groups=sorted([v for v in groups if v not in (a,b)]+[''.join(sorted(a+b))])
    return groups
expect('G05 bridge',sum(group(s,g['bridge'])==['AB','C'] for s in permutations('ABC')),6)
expect('G06 missing edge',group('ABC',{'AC':'.26','BC':'.14'}),'pending')
expect('G07 ambiguous first',[group('ABC',dict(g['bridge'],AB=d)) for d in ['.11','.15']],[['AB','C'],['A','BC']])
tp,fn,unknown=[sum(Q(row[0],row[1])*row[i] for row in V['audit']) for i in (2,3,4)]
expect('H01 weighted miss',[tp,fn,unknown,fn/(tp+fn)],[18,22,10,Q(11,20)])
expect('H02 independent opportunities',[Q(10,100),Q(10,10+20)],[Q(1,10),Q(1,3)])
expect('I01 pre-read',len({'A','B','C'}&set(['A','A','B'])),2)
a,b=[V['gates'][i] for i in ('old','new')]
expect('J01 reject more errors',(Q(b[0],b[2])>Q(a[0],a[2]),Q(b[1],sum(b[:2]))>Q(a[1],sum(a[:2]))),(True,True))

# Independent fixture calculations: recompute from all signals vs patch keyed prior snapshot.
def snapshot(rows):
    return {(i[0],i[1]):i for i in rows if i}
def output(state):
    s=sorted(state.values())
    return (s,counts(s),contrast(s),[i[:2] for i in s if i[2]=='no' and i[3] is not None and i[3]<=0])
base=snapshot(records)
for name,m,delta in [('K01 late','FG-01',Q(-1,3)),('K02 revoked','FG-05',Q(2,3))]:
    full=snapshot([opportunity(dict(i,receipt='1522') if m=='FG-01' and i['match']==m else i) for i in raw if m!='FG-05' or i['match']!=m])
    partial=base.copy()
    partial.pop((m,'A'))
    expect(name,(output(full)==output(partial),counts(list(full.values()))[:4],output(full)[2]),(True,(4,5,3,4),delta))
    if m=='FG-05':
        revoked=output(full)
        for _ in range(2):partial[(m,'A')]=opportunity(raw[5])
        expect('K03 allowed restoration',output(partial)==output(base),True)
    else: late=output(full)
expect('K04 same counts distinct evidence',late[0]!=revoked[0] and late[3]!=revoked[3],True)
expect('K05 negative query',[k for k,t,hit in V['scan'] if 100<=t<104 and hit],['c'])
expect('K05b next window',[k for k,t,hit in V['scan'] if 104<=t<108 and hit],['d'])
def switch(approved,same,lease,auth,prior):
    return approved and same and lease and auth and prior
expect('K06 switch guard',sum(switch(*x) for x in product([False,True],repeat=5)),1)
b=V['meter']
cost=[b['local']+sum(sum(q*p for q,p in zip(r,b['rates'])) for r in b[k]) for k in ['standard','lean']]
expect('L01 cost',(cost,[x<=b['cap'] for x in cost]),([550,260],[False,True]))
expect('L02 reserve',100-70-25>=6,False)
print("Design fixtures only. No service, replay engine, model or production data.")
