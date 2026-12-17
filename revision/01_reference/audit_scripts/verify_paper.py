from hdshard.sim import run,Config
from hdshard.env import Network
import numpy as np, multiprocessing as mp, json,sys
def f(arg):
    seed,case,name=arg
    config=Config(N=100,D=8,h=20,cycles=12,seed=seed,**{'p8':dict(onoff_period=8),'n1':dict(trust_noise=0.1),'b':{},'p2':dict(onoff_period=2),'n05':dict(trust_noise=0.05)}[case])
    r=run(config,name)['rows'][1:]
    return [seed,case,name,[i['corrupted'] for i in r],float(np.mean([i['throughput'] for i in r])),sum(i['triggered'] for i in r),float(np.mean([i['moved'] for i in r]))]
if __name__=='__main__':
    with mp.Pool(5) as pool,open('checked.jsonl','w') as file:
        for row in pool.imap_unordered(f,[(s,c,a) for c in ['p8','n1','b','p2','n05'] for start in [100,200] for s in range(start,start+20) for a in ['Trust-Safe-CST-RB+TH','Trust-Safe-CST+TH','Random']+(['SDE+TH'] if c=='n1' else [])]):
            print(json.dumps(row),file=file,flush=True)
