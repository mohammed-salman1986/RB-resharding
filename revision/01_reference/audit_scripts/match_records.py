from pathlib import Path
from collections import Counter,defaultdict
import csv, json, math, statistics, hashlib
from itertools import groupby
def sig(orig):
 h=hashlib.sha256()
 for p in sorted([*Path('hdshard').rglob('*.py'),Path('run_experiments.py')]):
  b=p.read_bytes()
  if orig and p.name=='run_experiments.py':b=b[:b.index(b'    if stage == "stage9_confirm"')]+b[b.index(b'    if stage == "sens_dim"'):]
  h.update(str(p).encode());h.update(hashlib.sha256(b).digest())
 return h.hexdigest()
print('prior',sig(True),'current',sig(False))
print('Plan text SHA256', hashlib.sha256(Path('results_v2/confirm_plan.md').read_bytes()).hexdigest())
M={};runs=defaultdict(dict)
for f in ['stage6_final','stage8_sde','stage7_drl','stage7_prior','stage7_smart200','stage9_confirm']:
 for line in open('results_v2/raw/'+f+'.jsonl'):
  r=json.loads(line); c=json.loads(r['cfg']);a=r['agent']; s=c['seed']; rows=r['rows'][1:]
  k=f"{c['N']}/{c['D']}, h={c['h']}"
  for x in ['onoff_period','trust_noise']:
   if c[x]:k+=', '+x+'='+str(c[x])
  tag={'Trust-Safe-CST-RB+TH':'RB','Trust-Safe-CST+TH':'Hybrid','Trust-Safe-CST-RC+TH':'RC'}.get(a,a)
  runs[(s//100,k)][tag,s]=(statistics.mean(t['throughput'] for t in rows),statistics.mean(t['corrupted_frac'] for t in rows))
  if (c['N'],c['D'],c['h'])!=(100,8,20):continue
  setting=('p'+str(c['onoff_period']) if c['onoff_period'] else {0:'b',.05:'n05',.10:'n1'}[c['trust_noise']])
  M[s,setting,a]=rows
if Path('checked.jsonl').exists():
 C=Counter()
 for line in open('checked.jsonl'):
  s,case,n,h,t,tr,m=json.loads(line);r=M[s,case,n]
  C[n]+=1
  assert [i['corrupted'] for i in r]==h and sum(i['triggered'] for i in r)==tr and abs(statistics.mean(i['throughput'] for i in r)-t)<1e-9 and abs(statistics.mean(i['moved'] for i in r)-m)<1e-9
 print('previous matched',C)
def wilcox(ds):
 vals=sorted((abs(d),d>0) for d in ds if abs(d)>1e-12)
 counts=Counter({0:1});w=0;i=0
 while i<len(vals):
  j=i+1
  while j<len(vals) and vals[j][0]-vals[i][0]<1e-12:j+=1
  rank=i+1+j
  for _,positive in vals[i:j]:
   w+=positive*rank
   counts.update({k+rank:v for k,v in counts.items()})
  i=j
 t=max(counts);return sum(n for k,n in counts.items() if abs(2*k-t)>=abs(2*w-t))/2**len(vals)
def holm(d):
 l=sorted(d,key=d.get);val=0;out={}
 for i,k in enumerate(l):
  val=min(1,max(val,(len(l)-i)*d[k]));out[k]=val
 return out
res={};total=0
for g in [1,2]:
 fn='tables_paper'+('' if g==1 else '_confirm')+'.csv'
 for r in csv.DictReader(open('results_v2/tables/'+fn)):
  res[g,r['setting'],r['method']]=r
repro=Counter();diff=Counter();compare=[]
for (g,k),v in runs.items():
 seeds=range(g*100,g*100+20)
 agents=sorted(set(x[0] for x in v)-{'Random'})
 for ix,m in enumerate(['thr','over']):
  vec={a:[v[a,s][ix]/(v['Random',s][0] if ix==0 else 1) for s in seeds] for a in agents}
  ps={a:wilcox([j-z for j,z in zip(vec['RB'],vec[a])]) for a in agents if a!='RB'}
  ph=holm(ps);six=holm({a:p for a,p in ps.items() if (2,k,a) in res})
  for a in agents:
   r=res[g,k,a]
   assert abs(float(r[m])-statistics.mean(vec[a]))<.00005001,(r,m)
   if a=='RB':continue
   total+=1
   assert abs(float(r[m+'_p'])-ph[a])<.000000501,(r,m,ph[a])
   if a in six:
    dv=statistics.mean(vec['RB'])-statistics.mean(vec[a]);flag=(1 if dv>0 else -1) if six[a]<.05 else 0
    repro[g,k,a,m]=flag
    if (ph[a]<.05)!=(six[a]<.05):print('change',g,k,m,a,ph[a],six[a])
    compare.append([g*100,k,a,m,dv,ph[a],six[a]])
print('verified Holm p-values',total)
for m in ['thr','over']:
 print(m,'same verdicts of 54, with matched families',sum(repro[1,k,a,m]==r for (g,k,a,t),r in repro.items() if g==2 and t==m))
with open('../matched_families.csv','w') as f:
 w=csv.writer(f);w.writerow(['seed_start','setting','method','metric','mean_delta_RB_minus_method','p_original_family','p_same_six']);w.writerows(sorted(compare))
