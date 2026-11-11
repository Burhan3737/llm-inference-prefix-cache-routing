# Prefix-Cache-Aware Routing for LLM Inference: Load Balance versus Cache Reuse as a Makespan Scheduling Problem

**CP600 project proposal · Implementation and experimental evaluation approach**
**Author:** Muhammad Burhan Tahir

## 1. Problem description and motivation

A service that runs a large language model keeps several identical copies (replicas) of the model, and a
router sends each incoming request to one of them. Many requests begin with the same text, such as a shared
system prompt. A replica that has already processed that beginning keeps the result in a cache and can skip
that part of the work for later requests. The router therefore has two goals that pull in opposite
directions: spread the work evenly, and send requests with the same beginning to the same replica.

The project studies this as an optimization problem. There are $m$ identical replicas and $n$ requests.
Request $j$ has work $p_j$ and a prefix label. Each prefix has one home replica that holds it in cache. On
its home replica request $j$ costs $p_j - s_j$, where the saving satisfies $0 \le s_j \le \alpha p_j$ for a
constant $\alpha < 1$; on any other replica it costs $p_j$. The task is to assign every request to one
replica so that the largest total cost on any replica (the makespan) is as small as possible.

Without the cache ($s_j = 0$) this is the classical problem of scheduling jobs on identical parallel
machines, which is NP-hard. The questions the project will answer are:

1. How far from optimal are simple routing rules, in the worst case and on realistic inputs?
2. Routing only by load ignores the cache, and routing only by cache can overload one replica. Can a rule
   with one parameter move between the two, and how does the best setting depend on how much the cache
   saves and on how unevenly prefixes are shared?
3. Do conclusions drawn when all requests are known in advance still hold when requests arrive over time?

## 2. Background and existing algorithms

**Scheduling on identical machines.** Graham's list scheduling places each job on the machine with the
least load so far; its makespan is at most $2 - 1/m$ times the optimum [3]. Sorting the jobs from longest to
shortest first (LPT) improves this to $4/3 - 1/(3m)$ [4]. CLRS presents the problem and the greedy
2-approximation as Problem 35-5 [1]. With two machines the problem is NP-hard by a reduction from the
set-partition problem [1, Ex. 34.5-5; 2].

**Routing rules used in practice.** Round-robin and random assignment ignore both load and cache.
Consistent hashing sends each key to a fixed server, which keeps caches useful but can overload a server.
Mirrokni, Thorup and Zadimoghaddam bound this by giving every server a capacity of $c$ times the average
load and passing a request on when its server is full [5]. The Ray Serve library applies a similar idea to
language models: it routes by matching prefix while replica queues are close in length, and otherwise falls
back to load balancing [6]. Recent research states that balancing load and maximizing cache hits are
conflicting objectives and treats cache eviction and routing together [7].

These sources give rules and measurements for full systems. This project instead isolates the routing
decision (which replica each request goes to), so that each rule can be compared with an exact optimum and
with a proven bound.

## 3. Proposed work

**Routing rules to implement (Python).**

| Algorithm | Rule |
|---|---|
| Round-robin, random | Baselines that use neither load nor cache |
| Least loaded | Graham's list scheduling |
| LPT | Longest request first, then least loaded (requires all requests in advance) |
| Pure affinity | Always the home replica |
| Bounded-load affinity | The home replica if its load is at most $c$ times the average load, otherwise the least loaded replica |

**Exact methods (the yardstick and test check, not routing rules).**

| Method | Scope |
|---|---|
| Brute force | Tries every assignment; any $m$, small $n$ |
| Dynamic programming over reachable loads | $m = 2$; time proportional to $n$ times the total work |

Bounded-load affinity is the modification studied. It adapts the idea of [5] to requests of different sizes
and to a cache saving; $c = 1$ gives pure load balancing and $c = \infty$ gives pure affinity.

**Analysis.** (a) A proof that the problem is NP-hard, by reduction from set-partition. (b) Lower bounds on
the optimum, following CLRS Problem 35-5. (c) Worst-case ratios for least loaded and for bounded-load
affinity in the cached setting, where Graham's bounds no longer apply directly; the aim is to prove bounds
that depend on $m$, $c$ and $\alpha$. (d) Inputs on which pure affinity and cache-blind balancing each
perform badly. (e) Running time and space of every algorithm, including the pseudo-polynomial time of the
exact dynamic program.

**Experiments.**

- *Gap to optimum:* makespan divided by the exact optimum on small inputs, and by the lower bound on large
  ones.
- *Input size:* $n$ up to $10^5$ and $m$ up to 64; measured running time compared with the predicted
  growth.
- *Input type:* equal, uniform and heavy-tailed request sizes; prefix popularity from even to highly skewed.
- *The parameter:* $c$ from 1 to $\infty$ and $\alpha$ from 0 to 0.9, showing the trade-off between
  makespan and cache hits.
- *Worst cases:* the inputs from (d), comparing the measured ratio with the predicted one.
- *Arrivals over time:* an event-driven simulation of $m$ servers that replays arrival times and token
  counts from the Azure LLM inference trace [8, 9].

**Performance measures.** Makespan and its ratio to the optimum or lower bound; cache hit rate; algorithm
running time (median of repeated runs); and, in the simulation, mean and 95th-percentile response time.

**Assumptions.** The trace records only arrival time and token counts, so prefix labels are generated
synthetically and the work of a request is modelled as a weighted sum of its input and output tokens. Each
replica serves one request at a time, although real servers process several together. The cache contents
are fixed. All three will be stated as limitations.

**Evaluation of the outcome.** Every routing rule, and the dynamic program, is tested against brute force
on small inputs, and the project succeeds if each question in Section 1 is answered by a proof or by a
measurement.

## 4. Timeline

| Dates | Work |
|---|---|
| Nov 13–18 | Formal problem statement; routing rules and exact solvers; tests against brute force; NP-hardness proof |
| Nov 19–22 | Respond to feedback; bounds and worst-case inputs; trace loading and simulator |
| Nov 23–28 | Run all experiments; results frozen Nov 28 |
| Nov 29 – Dec 2 | Presentation slides and rehearsal |
| Dec 3–8 | Presentation; final report and code |

If time is short, the simulation with arrivals over time is reduced before any of the analysis.

## References

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, C. Stein. *Introduction to Algorithms*, 3rd ed. MIT Press, 2009.
   Problem 35-5 (parallel machine scheduling), Exercise 34.5-5 (set-partition).
2. M. R. Garey, D. S. Johnson. *Computers and Intractability: A Guide to the Theory of NP-Completeness*.
   W. H. Freeman, 1979.
3. R. L. Graham. Bounds for certain multiprocessing anomalies. *Bell System Technical Journal*,
   45(9):1563–1581, 1966.
4. R. L. Graham. Bounds on multiprocessing timing anomalies. *SIAM Journal on Applied Mathematics*,
   17(2):416–429, 1969.
5. V. Mirrokni, M. Thorup, M. Zadimoghaddam. Consistent hashing with bounded loads. arXiv:1608.01350, 2016.
6. Ray Serve documentation. Prefix-aware routing (`PrefixCacheAffinityRouter`).
   https://docs.ray.io/en/master/serve/llm/prefix-aware-request-router.html (accessed Nov 11, 2026).
7. F. Wu, S. Silwal, Q. Zhang. Randomization boosts KV caching, learning balances query load: a joint
   perspective. ICLR 2026. arXiv:2601.18999.
8. Microsoft Azure. Azure LLM inference trace 2024. https://github.com/Azure/AzurePublicDataset (accessed
   Nov 11, 2026).
9. J. Stojkovic, C. Zhang, Í. Goiri, J. Torrellas, E. Choukse. DynamoLLM: designing LLM inference clusters
   for performance and energy efficiency. HPCA 2025.
