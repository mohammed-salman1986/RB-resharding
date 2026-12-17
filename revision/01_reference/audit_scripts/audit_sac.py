from hdshard import sim
from hdshard.config import Config
import json,csv
from multiprocessing import Pool
import numpy as np
def replay(job):
 s,method=job
 c=Config(N=100,D=8,h=20,seed=s,cycles=12)
 old=sim.evaluate;factory=sim.AGENTS[method]; st={};out=[]
 def fac(c,rng):
  a=factory(c,rng); fun=a.reshard
  def step(obs):
   st['flags']=(obs.G<c.rho_t)
   return fun(obs)
  a.reshard=step
  return a
 def ev(c,net,al,phi):
  flags=st['flags']; d=net.dishonest
  sizes=np.bincount(al,minlength=8); f=(sizes-1)//3
  A=np.bincount(al[d],minlength=8); H=np.bincount(al[flags],minlength=8); TP=np.bincount(al[d & flags],minlength=8)
  over=A>f
  out.append([int(x) for x in (max(A),sum(over),sum(over & (H>f)),sum(over & (TP>f)), sum(over & (TP==A)),sum(over & (TP>0)),sum(over & (TP<A)))])
  return old(c,net,al,phi)
 sim.AGENTS[method]=fac;sim.evaluate=ev
 try: r=sim.run(c,method)
 finally: sim.AGENTS[method]=factory;sim.evaluate=old
 return method,s,out,np.mean([x['throughput'] for x in r['rows'][1:]])
if __name__=='__main__':
 with Pool(3) as p,open('../sac.csv','w') as o:
  w=csv.writer(o); w.writerow(['agent','seed','cycle','max_attackers','over','suspects_over_f','true_positives_over_f','all_attackers_flagged','any_attackers_flagged','any_missed'])
  for method,s,rows,thr in p.imap_unordered(replay,[(s,a) for a in ['Trust-Safe-CST-RB+TH','Trust-based','HD-Shard+TH'] for s in range(10)]):
   for i,row in enumerate(rows):w.writerow([method,s,i,*row])
   print(method,s,thr,flush=True)
