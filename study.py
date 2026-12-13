"""Registered fork-budget experiment. Costs are abstract, not wall-clock timings."""
import itertools
import json
import math
import random
import sys
from pathlib import Path


def evaluate(tree, plan):
    nodes = tree['nodes']
    def visit(i):
        n = nodes[i]
        if not n['children']:
            return max(n['scratch'], n['output']), n['pre'] + n['leaf_work'] + n['post']
        l, r = n['children']; lp, ls = visit(l); rp, rs = visit(r)
        mode = plan[str(i)]
        if mode == 'P': peak, span = lp + rp, max(ls, rs)
        elif mode == 'L': peak, span = max(lp, nodes[l]['output'] + rp), ls + rs
        else: peak, span = max(rp, nodes[r]['output'] + lp), ls + rs
        return max(n['scratch'] + peak, n['output']), n['pre'] + span + n['post']
    return visit(0)


def plans(tree):
    forks = [str(n['id']) for n in tree['nodes'] if n['children']]
    return [dict(zip(forks, modes)) for modes in itertools.product('PLR', repeat=len(forks))]


def choose(tree, budget, greedy):
    p = {str(n['id']): 'P' for n in tree['nodes'] if n['children']}; steps = []
    while evaluate(tree, p)[0] > budget and 'P' in p.values():
        old_peak, old_span = evaluate(tree, p)
        if not greedy:
            ident = next(k for k, v in p.items() if v == 'P'); mode = 'L'
        else:
            options = []
            for k, v in p.items():
                if v != 'P': continue
                for m in 'LR':
                    q = dict(p); q[k] = m; peak, span = evaluate(tree, q)
                    reduction, penalty = old_peak - peak, span - old_span
                    ratio = float('inf') if penalty == 0 else reduction / penalty
                    options.append((k, m, peak, span, reduction, ratio))
            good = [o for o in options if o[4] > 0]
            best = min(good, key=lambda o: (-o[5], -o[4], int(o[0]), o[1])) if good else min(options, key=lambda o: (o[2], o[3], int(o[0]), o[1]))
            ident, mode = best[:2]
        p[ident] = mode; peak, span = evaluate(tree, p)
        steps.append({'node': int(ident), 'mode': mode, 'peak': peak, 'span': span})
    peak, span = evaluate(tree, p)
    return {'plan': p, 'peak': peak, 'span': span, 'feasible': peak <= budget, 'steps': steps}


def interval(values):
    if not values: return None
    rng = random.Random(8173); n = len(values)
    samples = sorted(sum(values[rng.randrange(n)] for _ in values) / n for _ in range(10000))
    def q(f):
        x = (len(samples)-1)*f; lo = math.floor(x); hi = math.ceil(x)
        return samples[lo] + (samples[hi]-samples[lo])*(x-lo)
    return [q(.025), q(.975)]


def run(out):
    trees = json.loads(Path('inputs/trees.json').read_text()); records = []; cluster = []
    for t in trees:
        allplans = plans(t); scored = [(evaluate(t,p),p) for p in allplans]
        minimum = min(v[0][0] for v in scored); fully = scored[0][0][0]; deltas = []
        for fraction in [.25,.5,.75]:
            budget = math.ceil(minimum + fraction*(fully-minimum))
            oracle = min((v for v in scored if v[0][0] <= budget), key=lambda v:(v[0][1],v[0][0],tuple(v[1].values())))
            a,b = choose(t,budget,True),choose(t,budget,False)
            delta = (a['span']-b['span'])/oracle[0][1] if a['feasible'] and b['feasible'] else None
            if delta is not None: deltas.append(delta)
            records.append({'seed':t['seed'],'shape':t['shape'],'fraction':fraction,'budget':budget,'minimum_peak':minimum,'parallel_peak':fully,'candidate':a,'baseline':b,'oracle':{'peak':oracle[0][0],'span':oracle[0][1],'plan':oracle[1]},'normalized_delta':delta})
        if deltas: cluster.append(sum(deltas)/len(deltas))
    ds=[r['normalized_delta'] for r in records if r['normalized_delta'] is not None]
    summary={'cases':len(records),'trees':len(trees),'joint_feasible':len(ds),'candidate_failures':sum(not r['candidate']['feasible'] for r in records),'baseline_failures':sum(not r['baseline']['feasible'] for r in records),'cluster_count':len(cluster),'primary_mean':sum(cluster)/len(cluster) if cluster else None,'bootstrap_ci':interval(cluster),'wins':sum(x < -1e-12 for x in ds),'ties':sum(abs(x)<=1e-12 for x in ds),'losses':sum(x>1e-12 for x in ds)}
    out.mkdir(parents=True,exist_ok=True)
    for name,data in [('records',records),('summary',summary)]: (out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__ == '__main__':run(Path(sys.argv[1] if len(sys.argv)>1 else 'results/first'))
