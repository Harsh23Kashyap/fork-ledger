"""Independent event-DAG maximum-closure checks; imports no study implementation."""
import itertools
import json
from collections import deque
from pathlib import Path


def graph(tree,plan):
    events=[]; edges=[]
    def add(delta,time,label):
        k=len(events);events.append({'id':k,'delta':delta,'ticks':time,'label':label});return k
    def visit(i):
        n=tree['nodes'][i];cs=n['children']
        start=add(n['scratch'],n['pre']+n.get('leaf_work',0),f'{i}:scratch')
        ends=[]
        for c in cs:
            a,b=visit(c);edges.append((start,a));ends.append((a,b))
        if cs and plan[str(i)]!='P':
            first,second=(0,1) if plan[str(i)]=='L' else (1,0)
            edges.append((ends[first][1],ends[second][0]))
        free=add(-n['scratch']-sum(tree['nodes'][c]['output'] for c in cs),n['post'],f'{i}:release')
        for _,b in ends:edges.append((b,free))
        if not ends:edges.append((start,free))
        output=add(n['output'],0,f'{i}:output');edges.append((free,output))
        return start,output
    visit(0);return events,edges


def closure(events,edges):
    # Maximum-weight predecessor-closed set by an s-t minimum cut.
    n=len(events);source=n;sink=n+1;cap=[{} for _ in range(n+2)];adj=[set() for _ in cap]
    def edge(a,b,c):
        adj[a].add(b);adj[b].add(a);cap[a][b]=cap[a].get(b,0)+c;cap[b].setdefault(a,0)
    positive=sum(max(0,e['delta']) for e in events);infinite=positive+1
    for e in events:
        if e['delta']>0:edge(source,e['id'],e['delta'])
        elif e['delta']<0:edge(e['id'],sink,-e['delta'])
    for a,b in edges:edge(b,a,infinite)
    flow=0
    while True:
        prev={source:None};q=deque([source])
        while q and sink not in prev:
            u=q.popleft()
            for v in sorted(adj[u]):
                if v not in prev and cap[u][v]>0:prev[v]=u;q.append(v)
        if sink not in prev:break
        v=sink;amount=infinite
        while prev[v] is not None:amount=min(amount,cap[prev[v]][v]);v=prev[v]
        v=sink
        while prev[v] is not None:
            u=prev[v];cap[u][v]-=amount;cap[v][u]+=amount;v=u
        flow+=amount
    reached={source};q=deque([source])
    while q:
        u=q.popleft()
        for v in adj[u]:
            if v not in reached and cap[u][v]>0:reached.add(v);q.append(v)
    witness=sorted(reached-{source,sink});assert all(b not in witness or a in witness for a,b in edges)
    assert sum(events[i]['delta'] for i in witness)==positive-flow
    return positive-flow,witness


def span(events,edges):
    pred={i:[] for i in range(len(events))}
    for a,b in edges:pred[b].append(a)
    done={}
    def go(i):
        if i not in done:done[i]=events[i]['ticks']+max((go(a) for a in pred[i]),default=0)
        return done[i]
    return max(go(i) for i in pred)


def exhaustive(tree):
    # Independent bottom-up Cartesian-product enumeration of all achievable triples.
    ns=tree['nodes']
    def visit(i):
        n=ns[i]
        if not n['children']:return [(max(n['scratch'],n['output']),n['pre']+n['post']+n['leaf_work'])]
        l,r=n['children'];out=[]
        for (lp,ls),(rp,rs) in itertools.product(visit(l),visit(r)):
            alternatives=[(lp+rp,max(ls,rs)),(max(lp,ns[l]['output']+rp),ls+rs),(max(rp,ns[r]['output']+lp),ls+rs)]
            out.extend((max(n['scratch']+p,n['output']),n['pre']+n['post']+s) for p,s in alternatives)
        return out
    return visit(0)


def check(folder):
    trees=json.loads(Path('inputs/trees.json').read_text());rows=json.loads((folder/'records.json').read_text());allvalues={t['seed']:exhaustive(t) for t in trees};proof=[]
    assert len(rows)==192
    for row in rows:
        t=trees[row['seed']];vals=allvalues[t['seed']];assert len(vals)==2187
        assert row['minimum_peak']==min(p for p,s in vals)
        opt=min(s for p,s in vals if p<=row['budget']);assert row['oracle']['span']==opt
        for arm in ['candidate','baseline','oracle']:
            a=row[arm];events,edges=graph(t,a['plan']);peak,witness=closure(events,edges)
            assert (peak,span(events,edges))==(a['peak'],a['span'])
            if arm!='oracle':assert a['feasible']==(peak<=row['budget'])
            proof.append({'seed':t['seed'],'fraction':row['fraction'],'arm':arm,'peak':peak,'event_ids':witness})
    summary=json.loads((folder/'summary.json').read_text())
    deltas=[];clusters=[]
    for seed in range(64):
        group=[]
        for r in rows:
            if r['seed']!=seed:continue
            a,b=r['candidate'],r['baseline']
            expected=(a['span']-b['span'])/r['oracle']['span'] if a['feasible'] and b['feasible'] else None
            assert r['normalized_delta']==expected
            if expected is not None:group.append(expected);deltas.append(expected)
        if group:clusters.append(sum(group)/len(group))
    assert summary['joint_feasible']==len(deltas)
    assert summary['candidate_failures']==sum(not r['candidate']['feasible'] for r in rows)
    assert summary['baseline_failures']==sum(not r['baseline']['feasible'] for r in rows)
    assert summary['primary_mean']==(sum(clusters)/len(clusters) if clusters else None)
    import random,math
    rng=random.Random(8173)
    if clusters:
        samples=sorted(sum(clusters[rng.randrange(len(clusters))] for _ in range(len(clusters)))/len(clusters) for _ in range(10000))
        ci=[]
        for q in [.025,.975]:
            pos=9999*q;lo=math.floor(pos);hi=math.ceil(pos)
            ci.append(samples[lo]+(samples[hi]-samples[lo])*(pos-lo))
        assert summary['bootstrap_ci']==ci
    for key,test in [('wins',lambda x:x < -1e-12),('ties',lambda x:abs(x)<=1e-12),('losses',lambda x:x > 1e-12)]:
        assert summary[key]==sum(test(x) for x in deltas)
    # Exhaustive closed-subset reference for a two-leaf control, all three orders.
    tiny={'nodes':[{'id':0,'scratch':10,'output':2,'pre':1,'post':1,'children':[1,2]},
        {'id':1,'scratch':7,'output':3,'pre':1,'post':1,'leaf_work':1,'children':[]},
        {'id':2,'scratch':5,'output':4,'pre':1,'post':1,'leaf_work':1,'children':[]}]}
    for mode in 'PLR':
        ev,ed=graph(tiny,{'0':mode});best=0
        for mask in range(1<<len(ev)):
            if all(not (mask>>b&1) or (mask>>a&1) for a,b in ed):
                best=max(best,sum(e['delta'] for e in ev if mask>>e['id']&1))
        assert closure(ev,ed)[0]==best
    (folder/'witnesses.json').write_text(json.dumps(proof,indent=2)+'\n')
    print('Independent event graphs: 576 plan peaks, spans and closed witnesses; 64 x 2187 oracle pairs verified')

if __name__=='__main__':
    import sys
    check(Path(sys.argv[1] if len(sys.argv)>1 else 'results/first'))
