# Scheduler Augmentation — reading notes

Paper: Sam Westrick, Darshan Dinesh Kumar, Seong-Heon Jung, SPAA 2026. Author-hosted PDF acquired with SHA-256 in sources/acquisition.json. Layout text 1–1126 read; overlapping 910–1000 reread after combined output truncation. Figure visual review remains pending.

The interface supplies start, stop, fork and join callbacks on vertex-local data. Scheduler integration is a change to ParlayLib, not a new compiler. The paper already covers granularity profiling, source-timed work/span, graph visualization, burdened span and space profiling; these cannot be claimed as our novel contributions.

Figure 6 computes arbitrary-processor worst-case allocated-byte high-water mark, not observed resident memory. Appendix Figure 13 additionally computes the fixed left-before-right sequential high-water mark. Signed net allocation can be negative within subcomputations. S-infinity sums independent child-prefix maxima; S-one incorporates left-child net allocation before visiting the right child. The final continuation can create a later peak. Appendix supplies the proof, so independent checks would validate implementation rather than establish a new theorem.

Potential extension, not yet registered or executed: reconstruct a source-bound witness prefix for the arbitrary-processor bound, then explore budget-constrained fork serialization while retaining the original bound as a control. Any cost/parallelism benefit needs an explicit scheduling model and an independent exhaustive small-DAG oracle. A synthetic event graph cannot support claims about measured ParlayLib RSS or multicore performance.

Paper evaluation: 30 PBBS/ParlayLib benchmarks, 80-core Intel Xeon x86-64 Ubuntu setup, 20 measured runs after 3s warmup; representative augmentation geomean overhead 2.6% across processor counts. These are author-reported measurements, not locally reproduced results. Range-query sensitivity and quickhull clear-before-recursion optimization are existing paper findings.

Author-code clone is currently acquiring; build feasibility and native path have not been inspected. No scoring, outcome or improvement claim has been made.

## Author code intake and native smoke

Pinned master e89af5563c0417c5c87faa799e3196d954183e74. Read root README, MIT license, CMake configuration, submodules, space_vertex.h and complete minimal example. Master contains a dynamic interface newer than the paper evaluation branch; preserve that distinction. Native Apple Clang build succeeded; two-worker fib(26) returned 121393. Single timing is a smoke observation only, no speedup/overhead claim. Rendered paper page 6 visually checked, including the highlighted prefix and signed deltas in Figure 7 (S-infinity 19, total delta 10). Remaining implementation dependency review and prospective experiment freeze are pending.
