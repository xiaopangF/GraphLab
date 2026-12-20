import json,subprocess,sys,csv,itertools
from pathlib import Path
from functools import lru_cache
base=Path(__file__).resolve().parents[1]
exe=base/('graph.exe' if sys.platform=='win32' else 'graph')
rows=[]
def test(name,n,E,opt,modes):
    data=f'{n} {len(E)}\n'+''.join(f'{i} {j}\n' for i,j in sorted(E))
    if name!='karate': (base/'graphs'/(name+'.txt')).write_text(data)
    for mode in modes.split():
        for k in (opt-1,opt):
            r=json.loads(subprocess.run([str(exe),mode,str(k),'7','5'],text=True,input=data,
                         check=True,capture_output=True,timeout=10).stdout)
            assert r['yes']==(k==opt)
            if r['yes']:
                S=set(r['vertices'])
                assert len(S)==opt and S<=set(range(1,n+1))
                if mode=='pair':
                    for t in itertools.combinations(sorted(set(range(1,n+1))-S),3):
                        assert sum(e in E for e in itertools.combinations(t,2))!=2
                else: assert all(S.intersection(e) for e in E)
            rows.append(dict(graph=name,n=n,m=len(E),mode=mode,opt=opt,**r))
test('cycle127',127,{(i,i+1) for i in range(1,127)}|{(1,127)},64,'max lp')
test('K48_80',128,{(i,j) for i in range(1,49) for j in range(49,129)},48,'max lp')
test('paths42',128,{(i,i+1) for i in range(1,126) if i%3},42,'pair max')
test('cross',128,{(1,64),(64,65),(65,128),(1,128)},2,'max lp pair')
E={tuple(map(int,x.split())) for x in (base/'graphs/karate.txt').read_text().splitlines()[1:]}
assert len(E)==78
@lru_cache(None)
def dp(edges):
    if not edges: return 0
    return 1+min(dp(tuple(e for e in edges if v not in e)) for v in edges[0])
test('karate',34,E,dp(tuple(sorted(E))),'max tie lp look')
with (base/'results/scale.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
print('PASS',len(rows),'structured/real checks')
