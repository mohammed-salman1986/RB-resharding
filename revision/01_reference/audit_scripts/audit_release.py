import sys,json,hashlib,collections,csv,itertools,math
from pathlib import Path
from multiprocessing import Pool
import numpy as np
from hdshard import sim
from hdshard.config import Config
from hdshard.agents import safety
from run_experiments import jobs_for,key
from hdshard.version import code_sha256
from resultsio import METRICS
def replay(r):
    cfg=Config(**r['kw']); agent=r['agent']
    old=sim.evaluate; new=sim.AGENTS[agent]
    state={}; details=[]
    def factory(c,rng):
        a=new(c,rng); run=a.reshard
        def step(obs):
            state['s']=obs.G<cfg.rho_t
            state['source']=obs.alloc.copy()
            x=run(obs);state['log']=a.log[-1];return x
        a.reshard=step
        return a
    def collect(c,net,alloc,phi):
        s=state['s']; oldx=state['source'];log=state['log']
        bc=lambda x,mask:np.bincount(x[mask],minlength=cfg.D)
        d=net.dishonest; sizes=np.bincount(alloc,minlength=cfg.D);f=(sizes-1)//3
        assert np.array_equal(sizes,np.bincount(oldx,minlength=cfg.D))
        m=int(s.sum()<=(f-1).sum());cap=f-m
        H=bc(alloc,s); A=bc(alloc,d); FP=bc(alloc,s & ~d); FN=bc(alloc,d & ~s)
        before=np.maximum(bc(oldx,s)-cap,0).sum();after=np.maximum(H-cap,0).sum()
        floor=max(0,s.sum()-cap.sum())
        assert (H-FP+FN==A).all() and after==floor and log['repair_swaps']==before-floor and m==log['m'] and bool(log['feasible'])==(floor==0)
        test=(H==f)&(FN>=1)&(m==0)
        details.append([int(m),int(floor>0),int((A>f).sum()),int(test.sum()),int((test & (A<=f)).sum()),int((H>f).sum())])
        return old(c,net,alloc,phi)
    sim.AGENTS[agent]=factory;sim.evaluate=collect
    try: rows=sim.run(cfg,agent)['rows']
    finally: sim.AGENTS[agent]=new;sim.evaluate=old
    cols=sorted(set(rows[0])-{'train_cpu_s','train_s','infer_s'})
    errors=[(i,k) for i,(x,y) in enumerate(zip(rows,r['rows'])) for k in cols if abs(float(x[k])-float(y[k]))>1e-9]
    return [r['kw'],errors,details,cols]
if __name__=='__main__':
    jobs=[];seen=set();skip=collections.Counter(); tot=collections.Counter();ST=Path('results_v2/raw')
    for path in sorted(ST.glob('*.jsonl')):
        stage=path.stem
        expected={key(st,kw,a) for st,kw,a,_ in jobs_for(stage)}
        for l in open(path):
            r=json.loads(l);a=r['agent']; kw=r['kw'];k=key(stage,kw,a)
            assert r['status']=='ok' and r['stage']==stage and r['key']==k and k in expected and k not in seen and r['code_version']=='v2-audited'
            expected.remove(k);seen.add(k)
            assert json.loads(r['cfg'])==json.loads(Config(**kw).to_json())
            assert [x['cycle'] for x in r['rows']]==list(range(12))
            for x in r['rows']:assert all(math.isfinite(float(x[m])) for m in METRICS)
            if a=='Trust-Safe-CST-RB+TH':jobs.append(r)
            for x in r['rows'][1:]:
                tot[stage,a]+=1
                if not x['triggered']:skip[stage,a]+=1
        assert not expected
    print('OK',len(seen),len(jobs),len(seen)*12,code_sha256(),flush=True)
    with open('../trigger.csv','w') as f:
        w=csv.writer(f);w.writerow(['stage','method','eval_cycles','not_triggered','triggered'])
        for k,v in sorted(tot.items()):w.writerow([*k,v,skip[k],v-skip[k]])
    with Pool(5) as p,open('../rb_replay.jsonl','w') as f:
        for z in p.imap_unordered(replay,jobs):print(json.dumps(z),file=f,flush=True)
