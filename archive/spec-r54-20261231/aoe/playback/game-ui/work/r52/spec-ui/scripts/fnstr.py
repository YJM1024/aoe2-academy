#!/usr/bin/env python3
"""Function -> strings (uses fn_strings.pkl from sibling inventory if present, else own from refs)."""
import pickle, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
INV=os.path.join(HERE,'..','..','spec-inventory','data','fn_strings.pkl')
def load():
    return pickle.load(open(INV,'rb'))
if __name__=='__main__':
    d=load()
    print(type(d), len(d))
    k=list(d)[:2]; print(k, [d[x] for x in k])
