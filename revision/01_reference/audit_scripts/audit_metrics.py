"""Aggregate each seed before inference. Percentile bootstrap resamples whole paired seeds."""
import csv,json,numpy as np
from pathlib import Path
def data(n,c):
    rows=sorted(json.loads(x) for x in Path(n+'.jsonl').read_text().splitlines())
    assert len(rows)==c and len({tuple(x[:(2 if n in ['extend','fresh'] else 3)]) for x in rows})==c
    return rows
def write(n,r):
    with open(n+'.csv','w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerows(r)
def ci(v):
    idx=np.random.default_rng(20261217).integers(0,len(v),size=(20000,len(v)))
    return [round(float(x),4) for x in [v.mean(),*np.quantile(v[idx].mean(1),[.025,.975])]]
def label(a):
    return {'Trust-Safe-CST-RB+TH':'RB','Trust-Safe-CST+TH':'Hybrid'}.get(a,a)
L=data('checked',640)+data('weight',320)
random={(s,c):t for s,c,a,h,t,_,m in L if a=='Random'}
r=[['case','seed_group','method','shard_events','over_pct','runs_with_event','thr_relative','moved_pct']]
for c in ['b','p2','p8','n05','n1']:
 for i in [100,200]:
  for name in ['RB','Hybrid','SDE+TH','binary','shuffled']:
   rows=sorted((s,h,t/random[s,c],m) for s,x,n,h,t,_,m in L if label(n)==name and x==c and i<=s<i+20)
   if not rows:continue
   assert len(rows)==20
   H=np.array([x[1] for x in rows])
   r.append([c,i,name,H.sum(),round(H.mean()*12.5,5),(H.sum(1)>0).sum(),round(np.mean([x[2] for x in rows]),6),round(100*np.mean([x[3] for x in rows]),4)])
write('original_window',r)
r=[['seed_group','method','window','decisions','shard_events','over_pct','runs_with_event','throughput_raw','moved_pct']]
d=[['seed_group','contrast','difference_pp','ci_low','ci_high']]
u=[['seed_group','method','cycle','episode','voting_phase','shard_events','over_pct']]
for file,base in [('extend',200),('fresh',300)]:
 L=data(file,80)
 A={}
 for name in ['RB','Hybrid','binary','SDE+TH']:
    rows=[x for x in L if label(x[1])==name]
    assert len(rows)==20
    H,T,M=(np.array([v[j] for v in rows]) for j in (2,3,4))
    for j in range(45):
        u.append([base,name,j,j+3,'ON' if (j+3)%16<8 else 'OFF',H[:,j].sum(),H[:,j].mean()*12.5])
    for k,j in [('early',np.arange(1,12)),('full',np.arange(13,45)),('ON',np.r_[13:21,29:37]),('OFF',np.r_[21:29,37:45]),('first_ON',np.r_[13,29])]:
        A[name,k]=H[:,j].mean(1)*12.5
        r.append([base,name,k,len(j),H[:,j].sum(),round(A[name,k].mean(),5),(H[:,j].sum(1)>0).sum(),round(T[:,j].mean(),6),round(M[:,j].mean()*100,4)])
 for a,b in [(('RB','full'),('RB','early'))]+[(('RB','full'),(name,'full')) for name in ['Hybrid','binary','SDE+TH']]:
    d.append([base, '/'.join(a)+' minus '+'/'.join(b),*ci(A[a]-A[b])])
write('long_window',r);write('paired_intervals',d);write('by_cycle',u)
for row in d:print(row)
