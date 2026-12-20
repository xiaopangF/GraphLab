"""Check the saved benchmark independently, without invoking the C++ solvers."""
from pathlib import Path
import csv,itertools,json
from functools import lru_cache
root=Path(__file__).resolve().parents[1]

@lru_cache(None)
def oracle(name):
    with (root/'graphs'/(name+'.txt')).open() as f:
        n,m=map(int,next(f).split())
        edges={tuple(map(int,line.split())) for line in f}
    assert len(edges)==m
    vertices=set(range(1,n+1))
    if name.startswith('VC'):
        # Enumerate all independent sets by increasing vertex index.
        def alpha(pool):
            best=0
            while pool:
                v=min(pool)
                pool.remove(v)
                rest={w for w in pool if (v,w) not in edges}
                best=max(best,1+alpha(rest))
            return best
        opt=n-alpha(vertices.copy())
        conflicts=edges
    else:
        conflicts=[t for t in itertools.combinations(sorted(vertices),3)
                   if sum(e in edges for e in itertools.combinations(t,2))==2]
        opt=next(k for k in range(n+1) if any(
            all(not set(d).isdisjoint(t) for t in conflicts)
            for d in itertools.combinations(vertices,k)))
    return opt,vertices,conflicts

with (root/'results/runs.csv').open() as f:
    rows=list(csv.DictReader(f))
assert len(rows)==2040
for row in rows:
    opt,V,F=oracle(row['graph'])
    k=int(row['k'])
    assert int(row['opt'])==opt and int(row['yes'])==(opt<=k)
    if opt<=k:
        S=set(json.loads(row['vertices']))
        assert S<=V and len(S)==opt and all(not S.isdisjoint(t) for t in F)
assert oracle.cache_info().currsize==120
print('PASS: 120 optima, 2040 benchmark records')
