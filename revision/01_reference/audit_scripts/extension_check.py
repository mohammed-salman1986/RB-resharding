from hdshard.sim import run,Config
from hdshard.agents import safety
import numpy as np, multiprocessing as mp, json
original=safety.risk_weights
def check(arg):
    seed,name=arg
    safety.risk_weights=original
    a=name
    if name=='binary':
        safety.risk_weights=lambda G,flagged,rho_t: flagged.astype(float)
        a='Trust-Safe-CST-RB+TH'
    c=Config(N=100,D=8,h=20,cycles=45,seed=seed,onoff_period=8)
    rows=run(c,a)['rows']
    return [seed,name,[i['corrupted'] for i in rows],[i['throughput'] for i in rows],[i['moved'] for i in rows]]
if __name__=='__main__':
    with mp.Pool(5) as pool,open('extend.jsonl','w') as file:
        for row in pool.imap_unordered(check,[(i,a) for a in ['Trust-Safe-CST-RB+TH','Trust-Safe-CST+TH','binary','SDE+TH'] for i in range(200,220)]):
            print(json.dumps(row),file=file,flush=True)
