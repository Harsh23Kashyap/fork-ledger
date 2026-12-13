# Fork-budget planning: first registered result

This is a new authored ideal-cost experiment related to Scheduler Augmentation, not the authors' performance benchmark or a measured RSS/runtime result. Frozen protocol/inputs 9f5840f, runner cb5f154, checker aa9580b and summary/control completion 0274eca preceded scoring. First results 15a14f5 are retained unchanged.

64 trees × three budgets produced 192 decisions. Candidate feasibility 192/192; preorder baseline 191/192. Across 191 jointly feasible comparisons: 108 wins, 35 ties, 48 losses. Primary tree-cluster mean candidate minus baseline normalized excess span is -0.1484440585, 95% paired tree bootstrap [-0.1822222790, -0.1165559135]. This is a 14.84 percentage-point difference in span/oracle-span, not a 14.84% measured runtime improvement. One baseline-infeasible pair is excluded only from the prespecified conditional endpoint and remains visible in the records.

## Descriptive strata

- balanced: 96 decisions; 95 jointly feasible; candidate failures 0, baseline failures 1; descriptive case-mean difference -0.145559.
- left-heavy: 96 decisions; 96 jointly feasible; candidate failures 0, baseline failures 0; descriptive case-mean difference -0.152845.

## Evidence and practical limits

Independent event-DAG minimum-cut reconstruction verified 576 selected plan peaks, critical-path spans and predecessor-closed peak witnesses. Separate bottom-up enumeration verified all 2187 achievable plan pairs for each of 64 trees. Three two-leaf controls also matched exhaustive event-subset enumeration. Primary metrics and bootstrap independently recomputed. Fresh run records, summary and witnesses are completely byte-identical; see FRESH_PROOF.json.

The candidate is a heuristic and has 48 regressions; optimality is not established. Only eight-leaf balanced and left-heavy authored trees were studied. Atomic allocation bookkeeping, ideal unlimited workers, abstract work costs and no scheduling overhead are assumptions. The witness is an allowed worst-case prefix, not an observed machine schedule. Retained outputs are explicit, and only valid owner lifetimes are modeled. Larger trees, real traces, worker limits and actual program performance remain untested. The author's native minimal example ran, but callback-to-author-space-vertex integration remains pending and is not included in the independent-check claim. App, accessibility checks, GitHub and hosting are pending.
