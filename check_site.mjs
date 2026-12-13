import { readFileSync } from "node:fs";
import { evaluate, events } from "./website/engine.mjs";
const d = JSON.parse(readFileSync("website/study.json"));
let checked = 0;
for (const r of d.records)
  for (const arm of ["candidate", "baseline", "oracle"]) {
    const v = evaluate(d.trees[r.seed], r[arm].plan);
    if (v.peak !== r[arm].peak || v.span !== r[arm].span)
      throw Error("Engine mismatch");
    const g = events(d.trees[r.seed], r[arm].plan),
      w = d.witnesses.find(
        (x) => x.seed === r.seed && x.fraction === r.fraction && x.arm === arm,
      );
    const ids = new Set(w.event_ids);
    if (g.edges.some(([a, b]) => ids.has(b) && !ids.has(a)))
      throw Error("Invalid prefix");
    if (
      g.events.filter((e) => ids.has(e.id)).reduce((s, e) => s + e.delta, 0) !==
      v.peak
    )
      throw Error("Witness mismatch");
    checked++;
  }
console.log(
  checked +
    " site plan calculations and event-prefix witnesses match saved evidence",
);
