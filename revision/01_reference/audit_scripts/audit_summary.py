import json,csv,collections
from pathlib import Path
L=[json.loads(l) for l in open('../rb_replay.jsonl')]
print('records',len(L),'unequal runs',sum(bool(x[1]) for x in L),'mismatches',sum(len(x[1]) for x in L),'metrics',len(L[0][3]))
for g in [100,200]:
 for k in ('all','sigma=0.10','on-off8','30%'):
  rows=[z for q,e,r,c in L if g<=q['seed']<g+20 and {'all':True,'sigma=0.10':q.get('trust_noise')==.1,'on-off8':q.get('onoff_period')==8,'30%':q['h']==30}[k] for z in r[1:]]
  print(g,k,len(rows),'m1 infeas over condition counterexamples est_over',list(map(sum,zip(*rows))))
rows=list(csv.DictReader(open('../sac.csv')))
for name in set(x['agent'] for x in rows):
 s=[x for x in rows if x['agent']==name and int(x['cycle'])>0]
 ids=sorted(set(x['seed'] for x in s if int(x['max_attackers'])>=10))
 print(name,'N',len(s),'sac. seeds',ids)
 for sub in [s,[x for x in s if x['seed'] in ids],[x for x in s if int(x['max_attackers'])>=10]]:
  if sub:print(len(sub),[sum(int(x[k]) for x in sub) for k in list(rows[0])[4:]])
 if name=='HD-Shard+TH':
  for seed in ids:print(seed,[x['max_attackers'] for x in rows if x['agent']==name and x['seed']==seed])
S=[z for q,e,r,c in L if 200<=q['seed']<220 and q.get('trust_noise')==.10 for z in r[1:] if z[1]==0]
print("Feasible confirmation cycles at sigma=.10, instances satisfying the proposed condition, counterexamples",len(S),sum(z[3] for z in S), sum(z[4] for z in S))
print("All RB cycles, infeasible cycles",sum(len(r) for q,e,r,c in L),sum(z[1] for q,e,r,c in L for z in r))
