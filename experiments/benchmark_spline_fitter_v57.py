"""Invented-only fixed benchmark, retaining all attempts; no market loading."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import hashlib
import json
import time
import tracemalloc
import numpy as np
from src.numerics.forest_weighted_spline_fit_v57 import fit_measure


def fixture(n,state):
    t=np.linspace(-1.7,1.8,n)+.07*np.sin(np.arange(n)*1.3)
    v=.3*t+.6*np.sin(np.arange(n)*2.1)+.13*np.cos(np.arange(n)*.7)
    y=np.zeros((n,2))
    if state in (1,3):y[:,0]=np.exp(t)
    if state in (2,3):y[:,1]=np.exp(v)
    p=np.zeros(4);p[state]=1
    return y,np.full(n,1/n),p


def main():
    destination=Path('results/FOREST_WEIGHTED_SPLINE_V57_SYNTHETIC_FIT_BENCHMARK.json')
    assert not destination.exists()
    cases=[('axis1_80',fixture(80,1)),('axis2_80',fixture(80,2)),('state3_80',fixture(80,3))]
    yy=np.vstack([fixture(144,1)[0],fixture(144,2)[0],fixture(216,3)[0]])
    cases.append(('mixed_504',(yy,np.full(504,1/504),np.array([0,144/504,144/504,216/504]))))
    cases.append(('moving_knot_identity',(np.column_stack([np.exp(np.tile([-1.,1.],40)),np.zeros(80)]),np.full(80,1/80),np.array([0,1,0,0]))))
    cases.append(('state3_80_repeat',fixture(80,3)))
    records=[]
    for name,args in cases:
        tracemalloc.start();start=time.perf_counter()
        result=fit_measure(*args)
        elapsed=time.perf_counter()-start;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        records.append(dict(name=name,status=result.status,donors=len(args[1]),elapsed_seconds=elapsed,peak_bytes=peak,
          input_sha256=[hashlib.sha256(np.ascontiguousarray(a,dtype='<f8').tobytes()).hexdigest() for a in args],
          diagnostics=result.diagnostics,blocks=[{'state':s,'theta':t.tolist(),'means':m.tolist(),'scales':q.tolist()} for s,t,m,q in result.blocks]))
    payload=dict(schema='FOREST_WEIGHTED_SPLINE_V57_SYNTHETIC_FIT_BENCHMARK',synthetic_only=True,historical_inputs_read=0,
      preregistration='9b9b28be93fed7bf8147bc453efb5f6bf6353f69',attempts=records,
      code_sha256=hashlib.sha256(Path('src/numerics/forest_weighted_spline_fit_v57.py').read_bytes()).hexdigest(),
      benchmark_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    with destination.open('x',encoding='utf-8',newline='\n') as stream:json.dump(payload,stream,indent=2);stream.write('\n')
    print(json.dumps([{'name':r['name'],'status':r['status'],'seconds':r['elapsed_seconds'],'peak_bytes':r['peak_bytes'],
      'calls':[a['calls'] for a in r['diagnostics']['attempts']]} for r in records]))


if __name__=='__main__':main()
