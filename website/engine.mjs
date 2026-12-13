export function evaluate(tree, plan) {
  const ns = tree.nodes;
  function go(i) {
    const n = ns[i];
    if (!n.children.length)
      return {
        peak: Math.max(n.scratch, n.output),
        span: n.pre + n.post + n.leaf_work,
      };
    const [l, r] = n.children,
      a = go(l),
      b = go(r),
      m = plan[i];
    let peak, span;
    if (m === "P") {
      peak = a.peak + b.peak;
      span = Math.max(a.span, b.span);
    } else {
      peak =
        m === "L"
          ? Math.max(a.peak, ns[l].output + b.peak)
          : Math.max(b.peak, ns[r].output + a.peak);
      span = a.span + b.span;
    }
    return {
      peak: Math.max(n.scratch + peak, n.output),
      span: n.pre + span + n.post,
    };
  }
  return go(0);
}
export function events(tree, plan) {
  const ev = [],
    edges = [];
  function add(delta, ticks, label) {
    let id = ev.length;
    ev.push({ id, delta, ticks, label });
    return id;
  }
  function go(i) {
    const n = tree.nodes[i],
      start = add(n.scratch, n.pre + (n.leaf_work || 0), `${i}:scratch`),
      ends = n.children.map(go);
    for (const [a] of ends) edges.push([start, a]);
    if (ends.length && plan[i] !== "P") {
      let [a, b] = plan[i] === "L" ? [0, 1] : [1, 0];
      edges.push([ends[a][1], ends[b][0]]);
    }
    const release = add(
      -n.scratch - n.children.reduce((s, c) => s + tree.nodes[c].output, 0),
      n.post,
      `${i}:release`,
    );
    if (!ends.length) edges.push([start, release]);
    for (const [, b] of ends) edges.push([b, release]);
    const out = add(n.output, 0, `${i}:output`);
    edges.push([release, out]);
    return [start, out];
  }
  go(0);
  return { events: ev, edges };
}
