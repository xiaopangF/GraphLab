"""Recompute report tables from benchmark rows."""
import csv
from pathlib import Path
with (Path(__file__).resolve().parent/'results/runs.csv').open() as f:
    rows=list(csv.DictReader(f))
for mode in ('max','look','tie','lp','single','raw','pack','pair'):
    vc=mode in ('max','look','tie','lp')
    group=[r for r in rows if r['mode']==mode and
           (not vc or (r['rules']=='7' and int(r['graph'][-3:])>=201))]
    assert len(group)==(60 if vc else 120)
    print(mode,{key:round(sum(float(r[key]) for r in group),3)
                for key in ('nodes','probes','us')})
