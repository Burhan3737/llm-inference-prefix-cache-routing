# Assumptions and limitations

A running list of what the model assumes, what has not been tested yet, and what could be added.
Feeds three places: the report's **System Model** section (assumptions), its **Discussion** section
(limitations and future work), and one **"Assumptions and limitations"** slide. Also useful for questions
at the presentation.

Notation: `p_j` = work of request j, `s_j` = work saved on its home replica, `m` = replicas,
`n` = requests, `alpha` = largest fraction of work a cache hit can save.

## 1. Model assumptions (what the model takes as given)

| # | Assumption | What it means | Reality |
|---|---|---|---|
| A1 | **No time passes while requests are routed; nothing finishes in between** | Every request is there at time 0. The router may see them one at a time (r0 first, r7 last), but when r7 is routed, r0 still counts in full on its replica's load, as if it had not started. "Load" = all work ever sent to a replica. | Requests arrive over time. By the time r7 arrives, r0 may be finished and its replica empty again; the router sees the work still **waiting** in each queue, not all work ever sent. Replicas can also sit idle between arrivals. That is the online version (`experiments/online/`), measured by response time instead of makespan. |
| A1b | **The rules route requests in arrival order and may not reorder them** (the order the generator produced) | A real router cannot wait to see later requests, so every rule decides one request at a time, in the order given. This is why **LPT was dropped** (Dec 5): it sorts all requests largest first, which needs every request in advance. The optimum (brute force, DP, lower bound) does see every request, but it only measures; it does not route. Round-robin, random, least loaded and bounded-load affinity can give another makespan for the same requests in another order. Example, least loaded on 2 replicas: order 1, 1, 2 gives 3; order 2, 1, 1 gives 2. Pure affinity does not depend on order. Worst-case bounds (e.g. Graham's 2 − 1/m) hold for every order. | In practice the order is the real arrival order, which the router cannot choose. |
| A2 | **A replica's load = the sum of its costs** | Each replica runs its requests one after another with no gaps; its load is its finish time. The order inside a replica does not change the load. | Real servers run several requests together (batching). |
| A3 | **The cache never changes** | A prefix's home holds it from the start. A hit does not depend on whether an earlier request with that prefix ran there. | The first request creates the cache entry; entries can be evicted later. |
| A4 | **Each prefix has exactly one home** | Sending an A request to another replica is a miss, and it does **not** make that replica a second home for A. | Any replica that processed an A request now holds A's cache, so a prefix can be cached on several replicas. |
| A5 | **Cache space is unlimited** | A replica can hold any number of prefixes (with more prefixes than replicas, several share a home). | GPU memory is limited; rarely used prefixes get evicted. |
| A6 | **Every prefix has a home** | No request is "homeless". | Some prefixes are cached nowhere (evicted), and many prompts share no prefix with anything. A homeless request is the same as one with `s_j = 0`, which the model already allows, but the generator never produces it. |
| A7 | **Homes are placed by `prefix number mod m`** | A → 0, B → 1, C → 2, D → 0, … Popular prefixes (A, B, C, …) always land on different replicas. | Real routers hash the prefix; two popular prefixes can collide on one replica, which is a harder case. |
| A8 | **Every hit saves the same fraction**: `s_j = floor(alpha × p_j)` | The proposal allows any saving from 0 to `alpha × p_j`; the code uses the maximum for every request. | The saving depends on how long the shared prefix is compared with the rest of the prompt. **Relaxed on small inputs (Dec 8):** the notebook's full grid also tries a share per prefix (10–90 %) and a share per request (0–90 %); the order of the rules does not change. Large inputs still use one share. |
| A9 | **Replicas are identical** | Same speed, same hardware. | Usually true within one deployment. |
| A10 | **Inputs are synthetic** | Work values are whole numbers (equal, uniform 1–10, or heavy-tailed). Prefix labels are random (Zipf popularity with a `skew` knob). | The Azure trace gives real token counts and arrival times, but no prompt text, so prefix labels stay synthetic even with the trace. |

## 2. What has been tested so far

Only one setting, in `notebooks/01_problem_and_brute_force.ipynb`:

| Knob | Tested | Not yet |
|---|---|---|
| replicas `m` | 3 (brute-force timing: 2, 3, 4) | larger `m` (proposal: up to 64, fast rules only) |
| requests `n` | 8 (brute-force timing: up to 18) | large `n` (proposal: up to 100,000) |
| prefixes | 3, one per replica | more prefixes than replicas; fewer prefixes than replicas (replicas with no prefix) |
| skew | 1 | 0 (even) up to strongly skewed |
| `alpha` | 0.5 | 0 to 0.9 (proposal) |
| request sizes | uniform 1–10 | equal, heavy-tailed |
| seeds | 0–4 | — |
| request order | the generator's order only | the same requests shuffled into several orders |

Three settings, for reference: **offline** (order known, may be rearranged: brute force, DP, lower
bound; LPT would belong here, which is why it was dropped); **one at a time, all at time 0** (fixed order, no time passes: the rules in the notebook,
Graham's list-scheduling setting); **online over time** (real arrival times, requests finish and replicas
can idle: the trace simulation).

## 3. Possible extensions

| Extension | Relaxes | Effort | Plan |
|---|---|---|---|
| Vary the number of prefixes (more or fewer than `m`) | — | trivial: a parameter | do with the experiments |
| Shuffle each seed's requests into several orders; report the spread of each rule's ratio | A1b | small: a loop around the scoreboard | worth doing: shows whether a rule's result is luck of the order |
| Homeless requests: a fraction of requests with no shared prefix | A6 | small: `cost` uses `inst.home.get(...)` | if time allows |
| Random-hash placement of homes (seeded) | A7 | small | if time allows |
| Several homes per prefix, e.g. copy the most popular prefix to 2 replicas | A4 | small: the cost check becomes "is this replica one of the homes?" | if time allows |
| Arrivals over time (online simulation) | A1 | medium | in the proposal; first to cut if time is short |
| Caches that grow as requests run (first request on a replica pays full, later ones are hits) | A3, A4 | large: becomes scheduling with setup costs, a different problem | future work |
| Limited cache space with eviction | A5 | large | future work |
| Batching | A2 | large | future work |

## 4. Open items

- [ ] **Notebook error:** section 3 says brute force uses `O(n + m)` space. With the precomputed `cost_table`
      and `is_hit` it is `Θ(n·m)`. The loop alone needs only `O(n + m)`. Fix the sentence.

### Does ignoring departures (A1) change the algorithms? (Dec 5)

- **For the makespan with every request present at time 0: no.** A replica works through its own requests
  one after another, so it finishes at the sum of their costs whether or not earlier ones "leave" first.
  Departures do not change any replica's finish time, so the makespan, the optimum, the DP and the lower bound
  are exactly the same. A1 costs nothing in this setting.
- **With real arrival times: the rules keep their shape, but "load" changes meaning.** Least loaded would
  compare the work still *waiting* in each queue, and bounded-load affinity would compare home's waiting work
  with the average waiting work. Same code, different number, so decisions (and results) can differ: a replica
  that was busy early may be empty by the time a later request arrives. Replicas can also sit idle, so the goal
  becomes response time, not makespan.
- **The measuring sticks would not carry over.** Brute force, the DP and the lower bound solve the time-0
  problem; with release times the optimum is a different (also NP-hard) problem and they would need rework.
