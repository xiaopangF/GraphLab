"""Fixed paired instances, independent witness checks, CSV and SVG output."""
import subprocess, json, random, csv, statistics, platform, itertools, sys
from pathlib import Path
from collections import defaultdict
base=Path(__file__).resolve().parent
exe=base/('graph.exe' if sys.platform=='win32' else 'graph')
out=base/'results'
out.mkdir(exist_ok=True)
(base/'graphs').mkdir(exist_ok=True)
def generate(kind,n,seed):
    r=random.Random(seed)
    E=set()
    def add(i,j):
        E.add(tuple(sorted((i,j))))
    if kind=='ER':
        for i,j in itertools.combinations(range(n),2):
            if r.random()<4/(n-1): add(i,j)
    elif kind=='BA':
        add(0,1)
        pool=[0,1]
        for i in range(2,n):
            a=b=r.choice(pool)
            while b==a: b=r.choice(pool)
            add(i,a); add(i,b)
            pool.extend([i,a,i,b])
    elif kind=='WS':
        for d in (1,2):
            for i in range(n): add(i,(i+d)%n)
        for d in (1,2):
            for i in range(n):
                if r.random()<0.25:
                    opts=[j for j in range(n) if i!=j and tuple(sorted((i,j))) not in E]
                    if opts:
                        E.remove(tuple(sorted((i,(i+d)%n))))
                        add(i,r.choice(opts))
    return E

def instance(task,kind,n,seed,configs):
    E=generate(kind,n,seed)
    name=f'{task}_{kind}_{seed}'
    data=f'{n} {len(E)}\n'+''.join(f'{i+1} {j+1}\n' for i,j in sorted(E))
    (base/'graphs'/(name+'.txt')).write_text(data)
    def call(mode,k,r,reps):
        res=json.loads(subprocess.run([str(exe),mode,str(k),str(r),str(reps)],input=data,
            text=True,capture_output=True,check=True,timeout=15).stdout)
        if res['yes']:
            S={v-1 for v in res['vertices']}
            assert len(S)<=res['k'] and S<=set(range(n))
            if task=='VC': assert all(i in S or j in S for i,j in E)
            else:
                for triple in itertools.combinations(sorted(set(range(n))-S),3):
                    assert sum(e in E for e in itertools.combinations(triple,2))!=2
        return res
    opt=call('max' if task=='VC' else 'pair','min',7,1)['k']
    for k in (opt-1,opt):
        for mode,r in configs:
            res=call(mode,k,r,5)
            assert res['yes']==int(k==opt), (name,mode,k)
            yield dict(task=task,graph=name,family=kind,n=n,m=len(E),opt=opt,mode=mode,rules=r,**res)

def summarize(rows):
    groups=defaultdict(list)
    for row in rows: groups[row['task'],row['mode'],row['rules']].append(row)
    summary=[]
    for (task,m,r),items in groups.items():
        record=dict(task=task,mode=m,rules=r,cases=len(items))
        for key in ('nodes','us','probes'):
            record[key]=round(sum(x[key] for x in items),3)
        record['median_nodes']=statistics.median(x['nodes'] for x in items)
        record['median_us']=round(statistics.median(x['us'] for x in items),3)
        summary.append(record)
    return summary

def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader();w.writerows(rows)

if __name__=='__main__':
    vc=[('edge',0),('max',0),('max',1),('max',3),('max',5)]
    vc+=[(m,7) for m in ('max','random','min','neighbor','look','tie','lp')]
    rows=[]
    for task,n,configs in [('VC',24,vc),('CVD',14,[(m,0) for m in ('cvd','single','raw','pack','pair')])]:
        for kind in ('ER','BA','WS'):
            for seed in list(range(101,111))+list(range(201,211)):
                rows.extend(instance(task,kind,n,seed,configs))
    save('runs',rows)
    summary=summarize(rows)
    save('summary',summary)
    (out/'machine.txt').write_text(platform.platform()+'\nPython '+platform.python_version()+'\n')
    for label,items in [('vc',[s for s in summary if s['rules']==7]),('cvd',summary[-5:]),('rules',summary[1:6])]:
        svg=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="395" viewBox="0 0 800 395"><rect width="800" height="395" fill="#f6f9fb"/><g font-family="sans-serif" font-size="16" fill="#173450">']
        for j,key in enumerate(['nodes','us']):
            x=125+j*340
            svg.append(f'<text x="{x}" y="32">Total {key} {"(microseconds)" if j else ""}</text>')
            for i,s in enumerate(items):
                y=52+45*i
                w=216*s[key]/max(t[key] for t in items)
                if not j: svg.append(f'<text x="14" y="{y+17}">{s["mode"]} / {s["rules"]}</text>')
                svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="22" fill="{["#176982","#cd622d"][j]}"/><text x="{x+w+5}" y="{y+17}">{s[key]:.0f}</text>')
        (out/(label+'.svg')).write_text(''.join(svg)+'</g></svg>')
    print((out/'summary.csv').read_text())
