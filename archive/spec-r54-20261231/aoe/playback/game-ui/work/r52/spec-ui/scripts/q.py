import pickle, os, sys
_here=os.path.dirname(os.path.abspath(__file__))
REFS=pickle.load(open(os.path.join(_here,'refs.pkl'),'rb'))
CG=pickle.load(open(os.path.join(_here,'callgraph.pkl'),'rb'))
def refs(a):
    return REFS.get(a,[])
def callers(a):
    return CG.get(a,[])
def ctargets(lo,hi):
    return sorted((t,v) for t,v in CG.items() if lo<=t<hi)
