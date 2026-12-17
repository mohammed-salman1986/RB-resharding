from hdshard.sim import run,Config
from hdshard.agents import safety
import numpy as np,multiprocessing as mp,json
original=safety.risk_weights
def check(arg):
    seed,case,kind=arg
    rnd=np.random.default_rng([seed,10101])
    def change(G,flagged,rho_t):
        if kind=='binary':return flagged.astype(float)
        w=original(G,flagged,rho_t)
        w[~flagged]=rnd.permutation(w[~flagged])
        return w
    safety.risk_weights=change
    c=Config(N=100,D=8,h=20,cycles=12,seed=seed,**{'p8':dict(onoff_period=8),'n1':dict(trust_noise=0.1),'p2':dict(onoff_period=2),'n05':dict(trust_noise=0.05)}[case])
    rows=run(c,'Trust-Safe-CST-RB+TH')['rows'][1:]
    return [seed,case,kind,[i['corrupted'] for i in rows],float(np.mean([i['throughput'] for i in rows])),sum(i['triggered'] for i in rows),float(np.mean([i['moved'] for i in rows]))]
if __name__=='__main__':
    with mp.Pool(4) as pool,open('weight.jsonl','w') as file:
        for row in pool.imap_unordered(check,[(i,c,a) for c in ['n1','n05','p2','p8'] for a in ('binary','shuffled') for start in (100,200) for i in range(start,start+20)]):
            print(json.dumps(row),file=file,flush=True)
