"""Integer certificate. No reliance on floating point for the claimed bound."""
from pathlib import Path
from itertools import combinations_with_replacement
from fractions import Fraction
import csv,re
base=Path(__file__).resolve().parent
src=(base/'src/measure.inc').read_text()
w=list(map(int,re.search(r'weight\[\]=\{([0-9,]+)\}',src)[1].split(',')))
q=Fraction(re.search(r'p\[i-1\]/([0-9.]+)',src)[1])
assert w[:2]==[0,0] and sorted(w)==w and w[-1]==100 and len(w)==5
assert 1<q and q**100<Fraction(1291,1000)
W=lambda d:w[min(d,4)]
rows=[]
for d in (3,4,5):
    for ns in combinations_with_replacement(range(2,d+1),d):
        a=W(d)+sum(W(i)-W(i-1) for i in ns)
        b=W(d)+sum(W(i) for i in ns)
        score=q**(-a)+q**(-b)
        assert score<=1,(d,ns,a,b)
        rows.append((d,' '.join(map(str,ns)),a,b,float(score)))
with (base/'results/certificate.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow(['degree','neighbor_degrees','A100','B100','score'])
    writer.writerows(rows)
print('PASS',len(rows),'profiles; q^100 =',float(q**100),'worst:',max(rows,key=lambda r:r[-1]))
