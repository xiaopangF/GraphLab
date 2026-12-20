"""Paired, relabelled benchmark. Each base graph gets equal weight."""
from bench import generate,save,base,exe
from functools import lru_cache
from statistics import median
from collections import defaultdict
import random,json,subprocess
def optimum(n,edges):
    # independent set computed by include/exclude, with isolated vertices stripped
    adj=[0]*n
    for a,b in edges:
        adj[a]|=1<<b
        adj[b]|=1<<a
    @lru_cache(None)
    def alpha(s):
        if not s: return 0
        z=s; best=-1; isolated=0
        while z:
            i=(z&-z).bit_length()-1
            z&=z-1
            d=bin(adj[i]&s).count('1')
            if d==0: isolated|=1<<i
            if d>best: best=d; v=i
        if isolated: return bin(isolated).count('1')+alpha(s^isolated)
        rest=s^(1<<v)
        return max(alpha(rest),1+alpha(rest&~adj[v]))
    result=n-alpha((1<<n)-1)
    alpha.cache_clear()
    return result
def make(family,n,seed):
    if family!='cubic': return generate(family,n,seed)
    rng=random.Random(seed)
    cycle={tuple(sorted((i,(i+1)%n))) for i in range(n)}
    while True:
        perm=list(range(n));rng.shuffle(perm)
        match={tuple(sorted(perm[i:i+2])) for i in range(0,n,2)}
        if match.isdisjoint(cycle):return cycle|match
def benchmark():
    folder=base/'study_graphs';folder.mkdir(exist_ok=True)
    n=40
    for family in ['cubic','ER','WS']:
        for seed in range(301,311):
            E=make(family,n,seed)
            opt=optimum(n,E)
            name=f'{family}_{seed}'
            for order in range(5):
                p=list(range(n))
                if order: random.Random(seed*100+order).shuffle(p)
                edges=sorted(tuple(sorted((p[u]+1,p[v]+1))) for u,v in E)
                data=f'{n} {len(edges)}\n'+''.join(f'{u} {v}\n' for u,v in edges)
                (folder/f'{name}_{order}.txt').write_text(data)
                for k in (opt-1,opt):
                    modes=['max','measure','clique','both']
                    random.Random(1000*seed+order*100+k).shuffle(modes)
                    for mode in modes:
                        r=json.loads(subprocess.run([str(exe),mode,str(k),'7','7'],
                            input=data,text=True,check=True,capture_output=True,timeout=30).stdout)
                        assert r['yes']==(k==opt)
                        if r['yes']:
                            cover=set(r['vertices'])
                            assert len(cover)==opt and cover<=set(range(1,n+1))
                            assert all(a in cover or b in cover for a,b in edges)
                        yield dict(graph=name,family=family,order=order,opt=opt,mode=mode,**r)
def summary(rows):
    result=[]
    for fam in ['all','cubic','ER','WS']:
        data=[r for r in rows if fam=='all' or r['family']==fam]
        for mode in ['max','measure','clique','both']:
            subset=[r for r in data if r['mode']==mode]
            per=defaultdict(lambda:[0]*5)
            for r in subset: per[r['graph']][r['order']]+=r['nodes']
            totals={g:sum(x) for g,x in per.items()}
            if mode=='max': ref=totals
            changes=[ref[g]-x for g,x in totals.items()]
            result.append(dict(family=fam,mode=mode,nodes=sum(totals.values()),
                us=round(sum(r['us'] for r in subset),3),
                spread=round(median(max(x)/min(x) for x in per.values()),3),
                wins=sum(x>0 for x in changes),ties=changes.count(0),losses=sum(x<0 for x in changes)))
    return result
if __name__=='__main__':
    rows=list(benchmark())
    assert len(rows)==1200
    save('study',rows)
    save('comparison',summary(rows))
    print((base/'results/comparison.csv').read_text())
