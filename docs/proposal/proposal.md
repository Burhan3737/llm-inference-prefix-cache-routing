# Prefix-Cache-Aware Routing for LLM Inference: Load Balance versus Cache Reuse as a Makespan Scheduling Problem

**CP600 project proposal · Implementation and experimental evaluation approach**
**Author:** Muhammad Burhan Tahir

## 1. Problem description and motivation

An LLM service runs several identical copies (replicas) of the same model, and a router decides which
replica handles each incoming request. Many requests start with the same text, for example a system
prompt that a product sends with every user question. A replica that has already processed this shared
prefix keeps the result in its cache and can skip that work for later requests with the same prefix. So
the router has two goals that conflict: keep the load even across replicas, and send requests with the
same prefix to the same replica.

I model this as an optimization problem. There are $m$ identical replicas and $n$ requests. Request $j$
has work $p_j$ and a prefix label, and each prefix has one home replica that holds it in cache. On its
home replica, request $j$ costs $p_j - s_j$, where the saving satisfies $0 \le s_j \le \alpha p_j$ for a
constant $\alpha < 1$; on any other replica it costs $p_j$. The goal is to assign every request to a
replica so that the largest total cost on any replica (the makespan) is as small as possible.

With no cache ($s_j = 0$) this is the classical problem of scheduling jobs on identical parallel
machines, which is NP-hard. The project will answer three questions:

1. How far from the optimum are simple routing rules, both in the worst case and on realistic inputs?
2. Routing by load alone ignores the cache, and routing by cache alone can overload one replica. Can a
   rule with a single parameter cover the range between the two, and how does the best value of that
   parameter depend on the size of the cache saving and on how unevenly requests share prefixes?
3. Do the results obtained when all requests are known in advance still hold when requests arrive over
   time?

## 2. Background and existing algorithms

**Scheduling on identical machines.** Graham's list scheduling places each job on the machine with the
smallest current load; its makespan is at most $2 - 1/m$ times the optimum [3]. Sorting the jobs from
longest to shortest first (LPT) improves the bound to $4/3 - 1/(3m)$ [4]. CLRS covers the problem and
the greedy 2-approximation in Problem 35-5 [1]. Even with two machines the problem is NP-hard, by a
reduction from set-partition [1, Ex. 34.5-5; 2].

**Routing rules used in practice.** Round-robin and random assignment ignore both load and cache.
Consistent hashing always sends a key to the same server, which keeps caches useful but can overload a
server. Mirrokni, Thorup and Zadimoghaddam limit this by giving each server a capacity of $c$ times the
average load and passing a request on when its server is full [5]. The Ray Serve library uses a similar
idea for LLMs: it routes by prefix match while replica queue lengths are close, and switches to load
balancing when they are not [6]. Recent work notes that balancing load and maximizing cache hits are
conflicting objectives, and handles cache eviction and routing together [7].

These works evaluate complete serving systems. I study the routing decision (which replica each request
goes to) on its own, so that each rule can be compared with the exact optimum and with a proven bound.

## 3. Proposed work

**Routing rules to implement (Python).**

| Algorithm | Rule |
|---|---|
| Round-robin, random | Baselines that use neither load nor cache |
| Least loaded | Graham's list scheduling |
| LPT | Longest request first, then least loaded (needs all requests in advance) |
| Pure affinity | Always the home replica |
| Bounded-load affinity | The home replica if its load is at most $c$ times the average load, otherwise the least loaded replica |

**Exact methods (used to check the rules, not to route).**

| Method | Scope |
|---|---|
| Brute force | Tries every assignment; any $m$, small $n$ |
| Dynamic programming over reachable loads | $m = 2$; time proportional to $n$ times the total work |

Bounded-load affinity is the modification I study. It adapts the idea of [5] to requests of different
sizes and to a cache saving; $c = 1$ gives pure load balancing and $c = \infty$ gives pure affinity.

**Analysis.** (a) A proof that the problem is NP-hard, by reduction from set-partition. (b) Lower bounds on
the optimal makespan, following CLRS Problem 35-5, used to judge the rules on inputs too large to solve
exactly. (c) Worst-case ratios to the optimum for least loaded and for bounded-load affinity when the
cache makes costs depend on the replica, a case Graham's bounds do not cover; the aim is bounds in terms
of $m$, $c$ and $\alpha$. (d) Inputs on which pure affinity, and rules that ignore the cache, each perform
badly. (e) Running time and space of every algorithm, including the pseudo-polynomial time of the
dynamic program.

**Experiments.**

- *Gap to optimum:* makespan divided by the exact optimum on small inputs, and by the lower bound on large
  ones.
- *Input size:* $n$ up to $10^5$ and $m$ up to 64; measured running time compared with the predicted
  growth.
- *Input type:* equal, uniform and heavy-tailed request sizes; prefix popularity from even to highly skewed.
- *The parameter:* $c$ from 1 to $\infty$ and $\alpha$ from 0 to 0.9, showing the trade-off between
  makespan and cache hits.
- *Worst cases:* the inputs from (d), comparing the measured ratio with the predicted one.
- *Arrivals over time:* an event-driven simulation of $m$ replicas that replays arrival times and token
  counts from the Azure LLM inference trace [8, 9].

**Performance measures.** Makespan and its ratio to the optimum or lower bound; cache hit rate; running
time of each algorithm (median of repeated runs); and, in the simulation, mean and 95th-percentile
response time.

**Assumptions.** The trace records only arrival times and token counts, so prefix labels are generated
synthetically and the work of a request is modelled as a weighted sum of its input and output tokens.
Each replica serves one request at a time, although real servers batch several together, and the cache
contents are fixed. I will state all three as limitations.

**Evaluation of the outcome.** Every routing rule, and the dynamic program, is tested against brute force
on small inputs. The project succeeds if each question in Section 1 is answered by a proof or by a
measurement.

## 4. Timeline

| Dates | Work |
|---|---|
| Nov 13–18 | Formal problem statement; routing rules and exact methods; tests against brute force; NP-hardness proof |
| Nov 19–22 | Respond to feedback; bounds and worst-case inputs; trace loading and simulator |
| Nov 23–28 | Run all experiments; results frozen Nov 28 |
| Nov 29 – Dec 2 | Presentation slides and rehearsal |
| Dec 3–8 | Presentation; final report and code |

If time runs short, I will reduce the simulation of arrivals over time before cutting any of the analysis.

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
