# Presentation outline (draft for review)

15 minutes, about 12 slides plus backups. One message per slide; a figure on every content slide; text kept
to a title and at most three short lines. Every number below comes from the notebook.

**The thread through the whole talk:** one 8-request example (3 replicas, prefixes A, B, C). Every
algorithm is shown on it, so the audience sees where each one wins and where it fails, then the large
experiments confirm what the example suggests.

| # | Slide | Message (one sentence) | Visual | Time |
|---|---|---|---|---|
| 1 | Title | Routing LLM requests: balance the load or reuse the cache? | title only | 0:15 |
| 2 | Motivation: where a request goes decides what it costs | Prompts repeat long prefixes (system prompt, few-shot examples, chat history) and prefill compute grows with prompt length; each replica caches the prefixes it processed (KV cache), so a request costs p − s there and p elsewhere; the router picks the replica, which is the problem studied (routing, not caching) | **running animation**: requests arrive and are routed to 3 replicas; hits shrink, misses do not | 1:15 |
| 3 | The model | m replicas, n requests; request j has work p_j, saving s_j on its home replica; goal: smallest makespan (the busiest replica) | the 8-request example as a diagram; assumptions in one footer line | 1:00 |
| 4 | Proof: NP-hard | Four steps: decision version (ROUTE, target T); in NP (check a routing in O(n + m)); reduce PARTITION (m = 2, p_j = a_j, s_j = 0, T = B); answers match both ways. So NP-complete, and NP-hard to find the best; strongly NP-hard for general m (3-PARTITION) | numbered proof steps + the reduction on 3, 1, 1, 2, 2, 1 | 1:45 |
| 5 | How we measure | Three yardsticks: brute force (tiny inputs), DP for 2 replicas (pseudo-polynomial), a lower bound (any size; our cache-aware part makes it tight far more often) | three small boxes: what each gives, its cost, its limit | 1:15 |
| 6 | Large inputs: no exact answer, so a floor | Brute force needs m^n routings (about 10^602 for 1,000 requests on 4 replicas); the DP is for 2 replicas only and grows like W^(m−1); so large inputs are divided by a lower bound (largest of average, largest request, cache-aware bound). floor ≤ best ≤ rule, so rule ÷ floor overstates the gap: 1.04 means at most 4 % above the best. Tight on 57 % of small inputs and all 9 large 2-replica inputs | why-exact-stops list + number line floor / best / rule | 1:15 |
| 7 | How the floor is computed: the 8-request example | Hit costs add up to 21 on 3 replicas. Average 21 ÷ 3 = 7; largest request 4; cache-aware: A's hit cost 14 sits on replica 0, so for a finish time T the other 14 − T moves and pays its saving back (+1 per unit): T = 7, 8 fail (28 > 21, 27 > 24), T = 9 fits (26 ≤ 27). Floor = 9 = the best from brute force; binary search does this on large inputs | three numbered bounds + T table | 1:15 |
| 8 | The rules, built up | Ignore everything → load only → cache only → both: round-robin, least loaded, pure affinity, bounded-load (c), earliest finish (k) | a ladder: one line and one running time per rule | 1:30 |
| 9 | Blind rules: no load, no cache | **Running animation**, round-robin and random (one fixed draw) side by side on the 8 example requests: both get 2 of 8 hits; round-robin ends at 14, random at 16; the best is 9. Over all 6,561 random routings the average is 18.6 | two animated panels + reveal caption | 0:45 |
| 10 | Why both signals | Least loaded (load only) balances but loses the cache; pure affinity (cache only) keeps every hit but overloads one replica; both 14, best 9, which motivates bounded-load and earliest finish | **running animation**, two routers side by side on the same stream | 1:00 |
| 11 | How the two rules weigh load against cache | Opens with r0–r3 already routed (loads 10, 6, 8 under both rules); only r4 (A, cost 6, saves 3) is left. Under each panel, the calculation: bounded-load: average (10 + 6 + 8) ÷ 3 = 8, limit 1.25 × 8 = 10, 10 ≤ 10 → home; earliest finish: lead 10 − 6 = 4, allowed 1 × 3 = 3, 4 > 3 → replica 1. → routes r4: 13 vs 12 | two panels at the decision point + the worked calculation | 1:30 |
| 12 | Large inputs: what the knob should measure | 1,000 requests, 4 replicas, ÷ the floor. c (a percentage of the average) is best at 1.25, still 1.23; k (a number of savings) reaches 1.04 at k = 3, but on 8 requests k = 1–2 is best: k must fit the input size. Over 9 settings of saving × popularity, earliest finish k = 3 wins 8; bounded-load only with equal popularity and half saved (full map and scoreboard in the backups) | knob sweeps + two lines + one-line summary | 1:30 |
| 13 | Finding 1: seeing load and cache gets close to the best | Average makespan ÷ exact best over 2,700 small inputs (every combination of settings, including per-prefix and per-request savings): random 2.01, round-robin 1.90, pure affinity 1.64, least loaded 1.60, bounded-load 1.34, earliest finish k = 3 1.18, k = 1 1.10 (lowest in 489 of 540 settings). Worst cases only in the Q&A notes The input mix is listed on the slide: replicas 2/3/4 (14/10/9 requests), prefixes 1/2/3/5, popularity 33/33/33, 55/27/18 or 73/18/8 %, sizes equal 5 / 1–10 / heavy (half 1–2, 1 in 8 ≥ 10), savings 30/50/90 % on every hit, 10–90 % per prefix, 0–90 % per request; 540 settings × 5 | average bars + two findings + input-mix list | 1:15 |
| 14 | Limitations and next steps | What the model leaves out, and what would come next | short list (below) | 1:00 |
| 15 | Takeaways | What a router designer should do with this | three lines | 0:45 |
|   | Backup | which rule when (scoreboard + 9-setting map), brute-force growth (m^n), one example with every rule (14 / 11 / 9), DP table, lower bound (cache-aware part), heap version, batching numbers, definitions of c and k | | |

Total about 15:00. If it runs long, shorten slide 6 (yardsticks) to 1:00.

## Where the limitations go

- **Slide 4 (model), one footer line:** the three assumptions the audience must know to read the results:
  all requests are present at the start, each prefix has one fixed home, a hit saves the same fraction of the
  work.
- **Slide 12, the full list:** nothing finishes while others are routed (the online case is not simulated);
  synthetic inputs, not a real trace; on large inputs we divide by a lower bound, so real gaps may be smaller;
  the earliest-finish "never past 2 ×" is observed, not proved.

Saying the key assumptions early stops questions mid-talk; collecting the rest near the end keeps the
findings honest without interrupting them.

## Batching: hint, do not add

One line on slide 12 ("sorting what is already waiting helps when each replica gets few requests at a time;
up to 1.26 → 1.03 in our tests") and one backup slide with the numbers. Reasons: it was not in the proposal,
and it can only be judged fairly in the online model, which is not built. As a hint it shows where the work
goes next without widening the scope.

## Suggested additions (for review)

1. **Slide 9 is new**: the "10 × with a cache" result is the strongest single finding and answers proposal
   question 1 directly.
2. **Slide 13, "how this helps"**, phrased as advice: (1) use the cache, but compare home with the emptiest
   replica, not the average; (2) the slack must fit the scale: a fixed slack for big workloads, a percentage
   for small ones; (3) judge rules against a lower bound, not against each other.
3. **Map the three proposal questions to slides** (9 → Q1, 10 → Q2, 12 → Q3 as future work), so the talk
   visibly answers what the proposal promised.
4. **A proof sketch for slide 5:** with s_j = 0 and m = 2, a routing with makespan (sum of p_j) / 2 exists
   exactly when the numbers can be split into two equal halves (PARTITION). Checking a given routing takes
   O(n), so the decision version is in NP, hence NP-complete; the optimization version is NP-hard.
   For general m it is strongly NP-hard (from 3-PARTITION), which is why the DP only works for fixed m.
