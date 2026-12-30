import os,re,collections,json
D="banks_xml"
objc=collections.Counter(); per=collections.defaultdict(dict)
for fn in sorted(os.listdir(D)):
    p=os.path.join(D,fn)
    # stream scan names, count object names cheaply
    txt=open(p,encoding="utf-8",errors="replace").read()
    names=re.findall(r'<object name="([A-Za-z0-9_]+)"',txt)
    for n in names: objc[n]+=1
    bank=fn.replace(".xml","")
    d=collections.Counter(names)
    per[bank]=dict(d)
    # bank id from BankHeader fields
json.dump(per,open("results/bank-object-counts.json","w"),indent=0,sort_keys=True)
for k,v in objc.most_common(60): print(k,v)
