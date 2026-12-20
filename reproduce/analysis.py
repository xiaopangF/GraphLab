"""Run with Python 3.12 and NumPy 2.3.5. No network needed."""
from pathlib import Path
import csv,numpy as np
root=Path(__file__).resolve().parent
with (root/'study.csv').open() as f: rows=list(csv.DictReader(f))
assert len(rows)==len({(x['graph'],x['order'],x['mode'],x['yes']) for x in rows})==1200
graphs=sorted({(r['family'],r['graph']) for r in rows})
assert len(graphs)==30 and len({g[0] for g in graphs})==3
modes=['max','measure','clique','both']
rng=np.random.default_rng(20261220)
idx=np.concatenate([rng.integers(i,i+10,(10000,10)) for i in (0,10,20)],axis=1)
with (root/'paired_results.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['metric','mode','total','reduction_pct','lo_pct','hi_pct','wins','ties','losses'])
 for metric in ['nodes','us']:
  a=np.zeros((30,4,5,2))
  for r in rows:
   a[graphs.index((r['family'],r['graph'])),modes.index(r['mode']),int(r['order']),int(r['yes'])]=float(r[metric])
  v=a.sum(axis=(2,3))
  boot=v[idx].sum(axis=1)
  low,high=np.percentile(100*(1-boot/boot[:,0,None]),[2.5,97.5],axis=0)
  for j,mode in enumerate(modes):
   diff=v[:,0]-v[:,j]
   w.writerow([metric,mode,round(v[:,j].sum(),3),round(100*(1-v[:,j].sum()/v[:,0].sum()),4),round(low[j],4),round(high[j],4),sum(diff>0),sum(diff==0),sum(diff<0)])
  if metric=='nodes':
   c=a.sum(axis=3)
   print('R medians:',np.median(c.max(axis=2)/c.min(axis=2),axis=0))
   print('WS_306:',c[graphs.index(('WS','WS_306'))])
print((root/'paired_results.csv').read_text())
