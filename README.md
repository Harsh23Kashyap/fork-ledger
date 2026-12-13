# Fork Ledger

A small research workbench related to Sam Westrick, Darshan Dinesh Kumar and Seong-Heon Jung's **Scheduler Augmentation** (SPAA 2026). It asks how selecting forks to serialize changes ideal span under an allocation budget, and exposes the predecessor-closed event prefix establishing each selected plan's worst-case memory bound.

[Interactive study](https://harsh23kashyap.github.io/fork-ledger/) · [First findings](FINDINGS.md) · [Prospective protocol](PROTOCOL.md)

## What was run

64 authored eight-leaf trees, three memory budgets each. All 2,187 plans per tree were enumerated for a small-tree reference. The candidate met192/192 budgets; fixed preorder met191/192. Jointly feasible comparisons:108improvements,35ties,48regressions. The primary normalized-span difference was−0.148444,95%tree-cluster interval[−0.182222,−0.116556]. This is an ideal-cost model, not measured program acceleration, RSS, or a reproduction of the paper's80-core benchmark.

An independently implemented allocation-event maximum-closure checker verifies selected peak bounds and witnesses; a separate enumeration checks reference spans. A fresh rerun matched all first-run artifacts byte for byte. Full limitations and regressions are retained.

## Reproduce

Python3.12+ and Node24; no Python packages required for this authored study.

```sh
python3 study.py results/fresh
python3 check_study.py results/fresh
python3 verify_release.py
node check_site.mjs
python3 -m http.server 4565 --directory website
```

The fresh output directory is ignored. The first results are sealed and should not be overwritten. `build_site_data.py` projects saved inputs/results into website/study.json; `verify_release.py` compares the full projection, all scientific seals and every published file hash.

## Native author code

The upstream development revisione89af5563c0417c5c87faa799e3196d954183e74 was separately cloned. Its minimal custom-vertex example built with AppleClang and returnedfib(26)=121393 on two workers. This is only a native smoke observation. The upstream master dynamic interface differs from its paper-evaluation branch. Full scheduler-space-vertex integration for our trees is not claimed; the bounded study uses our independently checked model.

## Application

Inspect192saved comparisons, filter regressions, compare three plans, select nodes, change a fork locally, inspect a checked allocation prefix, retain device-local notes and exportJSON. Edited plans have no saved witness and are labelled local calculations. Notes are stored only in this site's local browser storage and included only when the user exports.

[Local QA and unresolved manual checks](LOCAL_QA.md). Automated checks do not establish full screen-reader accessibility or performance scores.

## Attribution

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The paper's profiling recurrence, correctness proof, source-timed profiling and graph visualization are existing contributions. No university or author endorsement is implied.
