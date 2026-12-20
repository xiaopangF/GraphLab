"""Embed paired observations and verified root clique certificates in a local HTML report."""
from pathlib import Path
import csv,json
root=Path(__file__).resolve().parent
data={}
with (root/'results/study.csv').open() as f:
    for r in csv.DictReader(f):
        g=data.setdefault(r['graph'],{'opt':int(r['opt']),'rows':[],'groups':[]})
        g['rows'].append([r['mode'],int(r['order']),int(r['yes']),int(r['nodes']),float(r['us'])])
for name,g in data.items():
    for i in range(5):
        lines=(root/f'study_graphs/{name}_{i}.txt').read_text().splitlines()
        adj={v:set() for v in range(1,41)}
        for line in lines[1:]:
            a,b=map(int,line.split())
            adj[a].add(b);adj[b].add(a)
        left=set(adj)
        groups=[]
        while left:
            part=[]; candidates=set(left)
            while candidates:
                v=min(candidates)
                part.append(v);left.remove(v);candidates&=adj[v]
            assert all(a==b or b in adj[a] for a in part for b in part)
            groups.append(part)
        assert 40-len(groups)<=g['opt']
        g['groups'].append(groups)
assert len(data)==30 and all(len(g['rows'])==40 for g in data.values())
print('WS_306 input bounds:',[40-len(x) for x in data['WS_306']['groups']])
p=root/'GraphLab3.html'
template=p.read_text().split('/*BEGIN*/')[0]+'/*BEGIN*/'+json.dumps(data,separators=(',',':'))+'/*END*/'+p.read_text().split('/*END*/')[1]
p.write_text(template)
