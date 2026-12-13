import { evaluate, events } from "./engine.mjs";
const $ = (id) => document.getElementById(id);
let data,
  row,
  arm = "candidate",
  node = 0,
  plan,
  custom = false,
  timer = null;
function stop() {
  clearInterval(timer);
  timer = null;
  $("stop").disabled = true;
  $("reveal").disabled = false;
}
function feedback(text) {
  $("feedback").textContent = text;
}
$("theme").onclick = () => {
  const dark = document.body.classList.toggle("dark");
  $("theme").setAttribute("aria-pressed", dark);
  $("theme").textContent = dark ? "Light view" : "Dark view";
  if (row) drawTree();
};
$("open").onclick = async () => {
  $("desk").hidden = false;
  $("desk-title").tabIndex = -1;
  $("desk-title").focus();
  if (!data) await load();
};
$("close").onclick = () => {
  stop();
  $("desk").hidden = true;
  $("open").focus();
};
async function load() {
  try {
    $("retry").hidden = true;
    $("status").textContent = "Loading saved study…";
    const r = await fetch("study.json");
    if (!r.ok) throw Error(`HTTP ${r.status}`);
    const d = await r.json();
    if (d.records.length !== 192 || d.trees.length !== 64)
      throw Error("Unexpected study structure");
    data = d;
    $("controls").hidden = false;
    filter();
  } catch (e) {
    $("status").textContent = `Could not load the study (${e.message}).`;
    $("retry").hidden = false;
  }
}
$("retry").onclick = load;
function filter() {
  stop();
  const q = $("search").value.trim().toLowerCase(),
    f = $("filter").value;
  const choices = data.records
    .map((r, i) => ({ r, i }))
    .filter(
      ({ r }) =>
        `${r.seed} ${r.shape}`.includes(q) &&
        (f === "all" ||
          (f === "loss" && r.normalized_delta > 1e-12) ||
          (f === "win" && r.normalized_delta < -1e-12) ||
          (f === "failure" && !r.baseline.feasible)),
    );
  $("case").replaceChildren(
    ...choices.map(
      ({ r, i }) =>
        new Option(
          `Seed ${r.seed} · ${r.shape} · budget ${r.budget} (${r.fraction})`,
          i,
        ),
    ),
  );
  $("status").textContent = `${choices.length} of 192 saved comparisons`;
  $("case").disabled = !choices.length;
  if (choices.length) select();
  else {
    $("metrics").textContent =
      "No matching cases. Clear the search or change the comparison filter.";
    $("tree").replaceChildren();
    $("events").replaceChildren();
    row = null;
    for (const id of [
      "override",
      "reset",
      "reveal",
      "save",
      "clear",
      "export",
      "note",
    ])
      $(id).disabled = true;
    for (const id of [
      "case-note",
      "node-info",
      "custom",
      "witness-note",
      "feedback",
    ])
      $(id).textContent = "";
    $("note").value = "";
  }
}
$("search").oninput = filter;
$("filter").onchange = filter;
$("case").onchange = select;
function select() {
  stop();
  row = data.records[Number($("case").value)];
  node = 0;
  custom = false;
  plan = { ...row[arm].plan };
  for (const id of ["reset", "reveal", "save", "clear", "export", "note"])
    $(id).disabled = false;
  feedback("");
  try {
    $("note").value =
      localStorage.getItem(`fork-ledger:${row.seed}:${row.fraction}`) || "";
  } catch {
    $("note").value = "";
    feedback("Device storage is unavailable. You can still export your note.");
  }
  render();
}
for (const b of document.querySelectorAll("[data-arm]"))
  b.onclick = () => {
    if (!row) return;
    arm = b.dataset.arm;
    for (const a of document.querySelectorAll("[data-arm]"))
      a.setAttribute("aria-pressed", a === b);
    custom = false;
    plan = { ...row[arm].plan };
    stop();
    render();
  };
function render() {
  const t = data.trees[row.seed],
    v = evaluate(t, plan);
  $("metrics").replaceChildren();
  for (const [label, value] of [
    ["Peak allocation", `${v.peak} units`],
    ["Budget", `${row.budget} units`],
    ["Modeled span", `${v.span} ticks`],
    ["Budget check", v.peak <= row.budget ? "Within budget" : "Over budget"],
  ]) {
    const p = document.createElement("div"),
      s = document.createElement("strong");
    s.textContent = value;
    p.append(s, document.createTextNode(label));
    $("metrics").append(p);
  }
  $("case-note").textContent =
    `Seed ${row.seed}, ${row.shape}. Candidate ${row.candidate.span} ticks; preorder ${row.baseline.span}; reference ${row.oracle.span}. ${row.normalized_delta === null ? "Baseline misses this budget; excluded from the conditional mean." : row.normalized_delta > 0 ? "The candidate is slower in this comparison." : row.normalized_delta < 0 ? "The candidate is faster in this comparison." : "The two methods tie in this comparison."}`;
  $("custom").textContent = custom
    ? "User-edited plan: calculated locally; not a saved study outcome."
    : "Saved study plan. Peak witness below was independently checked.";
  drawTree();
  drawEvents();
  nodeInfo();
}
function svg(tag, attrs) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  return e;
}
function drawTree() {
  const t = data.trees[row.seed],
    ns = t.nodes,
    pos = {},
    dark = document.body.classList.contains("dark"),
    ink = dark ? "#f1eaf5" : "#302437",
    bg = dark ? "#322838" : "#f4f1f5";
  let leaf = 0;
  function place(i, depth) {
    const n = ns[i];
    let x;
    if (!n.children.length) x = 45 + leaf++ * 94;
    else {
      x =
        n.children.map((c) => place(c, depth + 1)).reduce((a, b) => a + b) / 2;
    }
    pos[i] = [x, 35 + depth * 45];
    return x;
  }
  place(0, 0);
  $("tree").replaceChildren();
  for (const n of ns)
    for (const c of n.children) {
      const [x, y] = pos[n.id],
        [a, b] = pos[c];
      $("tree").append(
        svg("path", {
          d: `M${x} ${y + 10}L${a} ${b - 10}`,
          stroke: dark ? "#ad9ab8" : "#81718d",
          fill: "none",
          "stroke-width": 2,
        }),
      );
    }
  for (const n of ns) {
    const [x, y] = pos[n.id],
      g = svg("g", {
        role: "button",
        tabindex: 0,
        "aria-label": `Node ${n.id}, ${n.children.length ? "fork " + plan[n.id] : "leaf"}, scratch ${n.scratch}, output ${n.output}`,
      });
    g.append(
      svg("rect", {
        x: x - 24,
        y: y - 13,
        width: 48,
        height: 27,
        rx: 3,
        fill: n.id === node ? "#d9ed54" : bg,
        stroke: ink,
        "stroke-width": n.id === node ? 3 : 1,
      }),
    );
    const text = svg("text", {
      x,
      y: y + 5,
      "text-anchor": "middle",
      fill: n.id === node ? "#302437" : ink,
      "font-size": 13,
    });
    text.textContent = `${n.id}${n.children.length ? " " + plan[n.id] : ""}`;
    g.append(text);
    const pick = () => {
      node = n.id;
      drawTree();
      nodeInfo();
    };
    g.onclick = pick;
    g.onkeydown = (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        pick();
      }
    };
    $("tree").append(g);
  }
}
function nodeInfo() {
  const n = data.trees[row.seed].nodes[node];
  $("node-info").textContent =
    `Node ${node}: scratch ${n.scratch}, retained output ${n.output} units; pre ${n.pre}, post ${n.post}${n.leaf_work ? ", leaf work " + n.leaf_work : ""} ticks.`;
  $("override").disabled = !n.children.length;
  $("override").value = plan[node] || "P";
}
$("override").onchange = () => {
  if (!row) return;
  plan[node] = $("override").value;
  custom = true;
  stop();
  render();
};
$("reset").onclick = () => {
  if (!row) return;
  custom = false;
  plan = { ...row[arm].plan };
  stop();
  render();
};
function drawEvents() {
  const graph = events(data.trees[row.seed], plan),
    w = data.witnesses.find(
      (w) =>
        w.seed === row.seed && w.fraction === row.fraction && w.arm === arm,
    );
  $("events").replaceChildren();
  const chosen = new Set(custom ? [] : w.event_ids);
  $("witness-note").textContent = custom
    ? "The saved witness does not apply to an edited plan. Restore it to inspect the checked prefix."
    : "Yellow events form a predecessor-closed prefix. Their signed allocations sum to the saved peak. Event IDs are construction order, not a timed execution.";
  $("reveal").disabled = custom;
  $("stop").disabled = true;
  for (const e of graph.events) {
    const d = document.createElement("div");
    d.className = "event" + (chosen.has(e.id) ? " selected" : "");
    d.dataset.chosen = chosen.has(e.id);
    d.append(document.createTextNode(`${e.id} · ${e.label}`));
    const span = document.createElement("span");
    span.textContent = `${e.delta > 0 ? "+" : ""}${e.delta}`;
    d.append(span);
    $("events").append(d);
  }
}
$("reveal").onclick = () => {
  stop();
  const els = [...$("events").children];
  for (const e of els) e.classList.remove("selected");
  let i = 0;
  const advance = () => {
    if (i >= els.length) {
      stop();
      return;
    }
    const e = els[i++];
    e.classList.toggle("selected", e.dataset.chosen === "true");
  };
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    for (const e of els)
      e.classList.toggle("selected", e.dataset.chosen === "true");
    return;
  }
  $("stop").disabled = false;
  $("reveal").disabled = true;
  timer = setInterval(advance, 90);
};
$("stop").onclick = stop;
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((es) => {
  if (!es[0].isIntersecting) stop();
}).observe($("events"));
$("save").onclick = () => {
  try {
    localStorage.setItem(
      `fork-ledger:${row.seed}:${row.fraction}`,
      $("note").value,
    );
    feedback("Note saved on this device.");
  } catch {
    feedback("Could not save on this device. Export JSON to keep the note.");
  }
};
$("clear").onclick = () => {
  try {
    localStorage.removeItem(`fork-ledger:${row.seed}:${row.fraction}`);
    $("note").value = "";
    feedback("Note cleared.");
  } catch {
    feedback("Device storage is unavailable.");
  }
};
$("export").onclick = () => {
  const t = data.trees[row.seed],
    saved = data.witnesses.find(
      (w) =>
        w.seed === row.seed && w.fraction === row.fraction && w.arm === arm,
    ),
    out = {
      study: "Fork Ledger authored ideal-cost study",
      case: row,
      tree: t,
      selected_arm: arm,
      plan,
      calculation: evaluate(t, plan),
      user_edited: custom,
      witness: custom ? null : saved,
      note: $("note").value,
    };
  const u = URL.createObjectURL(
      new Blob([JSON.stringify(out, null, 2) + "\n"], {
        type: "application/json",
      }),
    ),
    a = document.createElement("a");
  a.href = u;
  a.download = `fork-ledger-${row.seed}-${row.fraction}.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(u), 1000);
  feedback("Case JSON download requested.");
};
