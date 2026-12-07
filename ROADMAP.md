# Roadmap

Follows the timeline in the proposal. Each task names the folder it lands in. **Freeze results on
Sat Nov 28**; after that, only fix bugs.

| Dates | Phase |
|---|---|
| Nov 12 | 1. Proposal submitted |
| Nov 13–18 | 2. Foundations |
| Nov 19–22 | 3. Feedback, analysis, simulator |
| Nov 23–28 | 4. Experiments, then freeze |
| Nov 29 – Dec 2 | 5. Presentation |
| Dec 3–8 | 6. Presentation given; report and code submitted |

If time runs short, cut the online simulation before any of the analysis.

## 1. Proposal (Nov 12)

- [ ] Submit `docs/proposal/proposal.pdf` (two pages, font 11, references excluded)
- [ ] Open Graham 1966, Graham 1969 and Garey and Johnson before they stay in the references

## 2. Foundations (Nov 13–18)

- [ ] Formal problem statement and notation, reused everywhere → `docs/analysis/`
- [ ] Analysis (a): NP-hardness by reduction from set-partition → `docs/analysis/`
- [ ] Problem model: requests ($p_j$, $s_j$, prefix label), home replica, loads, makespan → `src/routing/`
- [ ] Routing rules: round-robin, random, least loaded, pure affinity, bounded-load affinity, earliest finish (+ miss penalty k) → `src/routing/`
- [ ] Exact methods: brute force; DP over reachable loads for $m = 2$ → `src/routing/`
- [ ] Lower bounds on the optimum (analysis (b)) → `src/routing/`, `docs/analysis/`
- [ ] Synthetic input generators: request sizes (equal, uniform, heavy-tailed), prefix popularity (even to skewed) → `src/routing/`
- [ ] Tests: every rule and the DP against brute force on small inputs → `tests/`

## 3. Feedback, analysis, simulator (Nov 19–22)

- [ ] Record the instructor's feedback and any change of plan → `docs/proposal/feedback.md`
- [ ] Analysis (c): worst-case ratios for least loaded and bounded-load in the cached setting → `docs/analysis/`
- [ ] Analysis (d): trap inputs for pure affinity and for cache-blind rules → `docs/analysis/`, `src/routing/`
- [ ] Analysis (e): running time and space of every algorithm → `docs/analysis/`
- [ ] Download the Azure trace and write the loader and cost model → `data/raw/`, `src/routing/`
- [ ] Event-driven simulator of $m$ replicas → `src/routing/`

## 4. Experiments (Nov 23–28)

Fixed random seeds; several repetitions; report the median; record machine-independent counts (loads,
hits) alongside wall-clock time.

| Experiment | Folder |
|---|---|
| Gap to optimum: exact optimum on small inputs, lower bound on large ones | `experiments/offline/` |
| Input size: $n$ up to $10^5$, $m$ up to 64; measured time against predicted growth | `experiments/offline/` |
| Input type: request-size distributions and prefix popularity | `experiments/offline/` |
| The parameter: $c$ from 1 to $\infty$, $\alpha$ from 0 to 0.9 | `experiments/offline/` |
| Worst cases: trap inputs, measured ratio against predicted | `experiments/offline/` |
| Arrivals over time: trace-driven simulation | `experiments/online/` |

Measures: makespan and its ratio to the optimum or lower bound; cache hit rate; algorithm running time;
in the simulation, mean and 95th-percentile response time.

- [ ] Figures → `results/figures/`, tables → `results/tables/`
- [ ] **Freeze Sat Nov 28**

## 5–6. Presentation and report (Nov 29 – Dec 8)

- [ ] Slides, 10–15 minutes, rehearsed twice → `docs/presentation/`
- [ ] Report in the required order: title, author, keywords, abstract, introduction, background, system
      model, analysis and results, discussion, conclusion, references → `docs/report/`
- [ ] Clean code, README with how to reproduce every figure
- [ ] Submit report and code (Dec 8)

Questions to expect at the presentation: why is this correct, what is the running time and why, where
does it fail, and why does the measured result differ from the theory.
