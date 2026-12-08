# Speaker notes

What to say over each slide. The slides carry only the key line; the explanation is spoken. About 15 minutes.
`build_slides.py` copies each slide's bullets into the deck's speaker notes (press N while presenting), so
edit them here.

## 1. Balance the load or reuse the cache? (0:15)

- One question for the next fifteen minutes: when an LLM service routes requests to its replicas, should it
  balance the load, or send each request where its prompt is already cached?

## 2. The problem (1:00)

- m replicas, n requests. Request j has work p_j and a prefix. On its prefix's home replica it costs
  p_j − s_j; anywhere else, p_j.
- The goal is the makespan: the total work on the busiest replica, as small as possible.
- With no cache, all s_j = 0, this is the classic problem of scheduling jobs on identical machines.
- Footer: these are the assumptions the results depend on. The full list comes near the end.
- Transition: "Why does the replica change the cost? Because of what LLM servers cache."

## 3. Where a request goes decides what it costs (1:15)

- A service runs several copies of the same model: replicas.
- Before a model answers, it must process the whole prompt. This is the prefill step, and it costs compute in
  proportion to the prompt's length.
- Many prompts start with the same long text: the product's system prompt, few-shot examples, the chat so far.
- A replica keeps what it has already processed, in its KV cache. A request whose prefix is cached there skips
  that part: it costs p − s instead of p. On any other replica it pays the full p.
- So the router does not just decide where work waits; it changes how much work there is.
- To be clear about scope: we take the caches as given. The problem is routing, not caching.
- Animation: press → to route each request (P plays them all). Colour is the prefix; replica 0 caches A, 1
  caches B, 2 caches C. A solid block is a hit and shrinks; a striped block is a miss and pays full price.
- Transition: "First question: can we just solve it exactly?"

## 4. Proof: routing is NP-hard (1:45)

- No: it is NP-hard. The proof follows the standard four steps.
- Step 1: turn the optimisation into a yes/no question. ROUTE(T): is there a routing with makespan at most T?
- Step 2: ROUTE is in NP. The certificate is the routing; add up each replica's costs and compare the largest
  with T. That is O(n + m).
- Step 3: reduce PARTITION, which is known to be NP-complete: can numbers with sum 2B be split into two halves
  of B? Build our instance in O(n): two replicas, one request per number, p_j = a_j, no saving, T = B.
- Step 4: the answers match.
  - Forward: an equal split puts B on each replica, so the makespan is B.
  - Backward: with no saving, the two loads always add up to 2B. If both are at most B, both must be exactly
    B, and replica 0's requests are the split.
- Right side: the same steps on 3, 1, 1, 2, 2, 1. The sum is 10, so B = 5, and the routing 3, 2 against
  1, 1, 2, 1 is exactly the split.
- Conclusion: a fast exact router would solve PARTITION fast. ROUTE is NP-complete; finding the best routing
  is NP-hard, already with no cache and two replicas. With savings it is only more general.
- With m as part of the input it is strongly NP-hard (from 3-PARTITION). That is why our exact DP exists only
  for a fixed m.
- Transition: "So for real sizes we use fast rules. But how do we judge them, if the best is hard to compute?"

## 5. Large inputs: no exact answer, so a floor (1:15)

- On small inputs, up to about 12 requests, we compare every rule with the exact best from brute force.
  On large ones we cannot, and here is why.
- Brute force tries every routing: m to the power n. 12 requests on 3 replicas is half a million routings;
  1,000 requests on 4 replicas is about 10 to the 602. Impossible.
- The DP is much faster, n times W cells, but our DP only works for 2 replicas. With m replicas the table
  has to track m − 1 loads, so it grows like W to the m − 1: for 4 replicas, billions of cells.
- So for 1,000 requests on 4 replicas we do not know the best makespan. Instead we compute a floor: a value
  that no routing can go below.
- The floor is the largest of three simple facts: the busiest replica carries at least the average load; at
  least the largest single request; and our cache-aware bound. That one says: if a prefix's requests add up to
  more than its home can take, the overflow has to run somewhere else at full price, which raises the total.
- Picture on the right: floor, then the best, then the rule. Dividing the rule by the floor gives a bigger
  number than dividing by the best. So the ratios on large inputs are a safe over-estimate: 1.04 means at
  most 4 % above the best.
- And the floor is usually tight: on small inputs it equals the best 57 % of the time (the average alone only
  24 %), and on 2 replicas, where the DP still gives the exact best at 1,000 requests, it matched it on all
  9 inputs.
- Transition: "Here is how the floor is computed, on the example from slide 3."

## 6. How the floor is computed: the 8-request example (1:15)

- Same 8 requests as slide 3, 3 replicas. The best routing, from brute force, finishes at 9.
- Start from the cheapest a request can ever be: its hit cost, p − s, when it runs on its home replica.
  Added up: 4 + 3 + 3 + 3 + 2 + 2 + 2 + 2 = 21.
- Bound 1, the average: 21 units of work shared by 3 replicas. Even perfectly balanced, some replica gets at
  least 21 ÷ 3 = 7.
- Bound 2, the largest request: a request is never split, so the replica that runs the biggest one (4) works
  at least 4.
- Bound 3, ours, the cache-aware bound. Prefix A is the problem: its five requests have hit cost 14, and only
  replica 0 has A cached.
  - Say everything finishes by time T. Replica 0 can do at most T of A's 14. The rest, 14 − T, must run on
    another replica, where it is a miss and pays full price: it costs its saving extra. Here every request
    saves half its work, so its saving equals its hit cost: each moved unit costs 1 extra.
  - So the total work is at least 21 + (14 − T), and it must fit in 3 replicas of size T, room 3 × T.
  - T = 7: 28 of work, room 21: does not fit. T = 8: 27 against 24: no. T = 9: 26 against 27: fits.
  - So no routing can finish before 9.
- The floor is the largest of the three: 9, exactly the best. The average alone would have said 7.
- On large inputs the same test is run by the computer: binary search tries values of T until it finds the
  smallest that fits. When requests save different shares, the ones that lose the least by moving are moved
  first, so the floor stays safe.
- Transition: "Now the rules we are measuring."

## 7. Fast rules, from blind to cache-aware (1:30)

- Read the ladder top to bottom: each rule sees one more thing.
- Round-robin and random see nothing. Least loaded sees only load: Graham's list scheduling. Pure affinity sees
  only the cache: always home.
- The last two see both.
  - Bounded-load, from the consistent-hashing literature: go home if home is at most c times the average load,
    otherwise least loaded.
  - Earliest finish, the rule we propose: go home unless home is ahead of the emptiest replica by more than k
    savings. Only home and the emptiest replica can ever finish first, so that is the whole rule.
- The symbols, in plain words:
  - c: how far above the average load home is allowed to be. Average = all work sent so far ÷ m. With
    c = 1.25, home may carry up to 25 % more than the average before requests are sent elsewhere.
  - s: the work this request saves if it runs on its home replica (s = floor(share × p)).
  - k: how many of those savings home may be ahead of the emptiest replica. With k = 1, the request goes home
    exactly when it would still finish there no later than on the emptiest replica: home finishes at
    load(home) + p − s, the emptiest at min load + p. A larger k values a hit more, because every miss adds s
    to the total work.
- All decide one request at a time, in arrival order. The right column is the time for all n requests: the
  blind rules and pure affinity O(n); the three that look at load O(n log m), because a heap keeps the emptiest
  replica on top. Scanning all m loads for every request would be O(n·m); the heap avoids that.
- LPT is left out: it sorts largest first, which needs requests that have not arrived yet.
- Transition: "First, what happens with no information at all?"

## 8. Blind rules: no load, no cache (0:45)

- Same 8 requests as slide 3, two rules that look at nothing. The number above each waiting request is its full cost.
- Press → to route both sides at once.
- Left, round-robin: replica 0, 1, 2, 0, 1, 2, … It ignores load and cache, so only 2 of 8 requests land on
  their home replica by chance. Ends at 14.
- Right, random: each request goes to a replica chosen at random. This is one fixed draw, so the slide shows
  the same run every time: 2 of 8 hits, ends at 16. Over all 3^8 = 6,561 possible random routings of these
  requests the average makespan is 18.6 and the average number of hits is 2.7 (1 in 3 by chance).
- The best routing is 9. Seeing nothing costs both balance and cache hits.
- Time, in the titles: the cost of routing all n requests. Both are O(n): each request is one step,
  either "the next replica in turn" or one random number. They never look at the loads.
- Transition: "What if a rule sees one signal: only load, or only the cache?"

## 9. Why a rule must see both load and cache (1:00)

- Press → to route both sides at once.
- Left, least loaded: perfectly balanced, but only 2 of 8 hits. Six requests pay full price, so there is more
  work in total.
- Right, pure affinity: every request is a hit, but replica 0 gets all the A requests, 14 units.
- Both finish at 14. The best routing, from brute force, is 9.
- Each signal on its own fails. The two-signal rules look for the middle ground: stay home while home is not
  too far ahead. Next: how each of them decides what "too far" means.

- Time: least loaded is O(n log m). It needs the emptiest replica every time; a heap keeps it on top, and
  after each request only one replica's load changes, which costs log m to fix. Pure affinity is O(n): it only
  looks up the prefix's home.
## 10. How the two rules weigh load against cache (1:30)

- Both rules answer one question for every request: stay home and take the hit, or go to the emptiest replica
  and pay full price?
- The slide opens mid-way: r0 to r3 went home under both rules, so the loads are the same on both sides:
  replica 0 has 10, replica 1 has 6, replica 2 has 8. One request is left, r4: prefix A, so its home is
  replica 0. Full cost 6, it saves 3 at home. Same request, same loads; only the rule differs.
- Left, bounded-load, c = 1.25. Read the three lines under it:
  - the average load is (10 + 6 + 8) ÷ 3 = 8;
  - home may go up to 1.25 × 8 = 10;
  - home is at 10, not above the limit, so r4 stays home.
- Right, earliest finish, k = 1:
  - home is ahead of the emptiest replica by 10 − 6 = 4;
  - the allowed lead is k × s = 1 × 3 = 3;
  - 4 is more than 3, so r4 goes to the emptiest replica, replica 1, at full price.
- Press →: r4 moves. Left, a hit: replica 0 ends at 10 + 3 = 13. Right, a miss: replica 1 ends at 6 + 6 = 12.
- Why earliest finish is right here: at home r4 would finish at 13, on replica 1 at 12. With k = 1 the rule
  sends each request where it finishes first. Bounded-load compared home with the average (8) instead of the
  emptiest replica (6), and never looked at how much r4 saves.
- A larger k values a hit more, because every miss adds s to the total work: with k = 2 the allowed lead would
  be 6, and r4 would have stayed home too.
- Time: both O(n log m). Each request needs home's load (one lookup) and the emptiest replica (top of a
  heap); bounded-load also needs the average, which is just a running total ÷ m. Then one heap update, log m.
  So the better rule costs no more time than least loaded.
- Transition: "Both rules have a knob. What should it measure, and which rule wins on large inputs?"

## 11. Large inputs: what the knob should measure (1:30)

- Proposal question 2: can one knob cover the whole range? Large inputs: 1,000 requests on 4 replicas,
  divided by the floor.
- Both knobs slide between least loaded and always home.
- Left, bounded-load's c, a percentage of the average. Below 1 it acts like least loaded, at 2 or more like
  always home. The best is c = 1.25, and even then it is 1.23 × the floor: home may sit 25 % above the
  average, and that excess is the makespan.
- Right, earliest finish's k, a number of savings. Solid line, 1,000 requests: from k = 2 up it is close to the
  floor, 1.04 at k = 3. Dotted line, 8 requests: k = 1 or 2 is best; at k = 3 a lead of 3 savings is most of a
  replica's load, so it waits too long. k must fit the input size.
- Across 9 settings (how much a hit saves × how skewed the popularity is), earliest finish with k = 3 wins 8.
  Bounded-load wins only when every prefix is equally popular and half the work is saved: then always home is
  already balanced, and the rule that stays home most does well. The full map is in the backup slides.
- On the same large inputs: earliest finish k = 3 is 1.04 × the floor with 65 % hits; bounded-load 1.23 with
  88 % hits; least loaded 1.43. More hits is not the same as a smaller makespan.
- Both rules run in O(n log m): seeing both signals is no slower than seeing load alone.
- Transition: "And over every kind of small input, against the exact best?"

## 12. Seeing load and cache gets close to the best (1:15)

- Proposal question 1: how far from the best are the rules?
- The inputs, listed on the right. Every combination of:
  - replicas: 2, 3 or 4 (with 14, 10 or 9 requests, the most brute force can still solve exactly);
  - prefixes: 1, 2, 3 or 5;
  - popularity: with 3 prefixes, all equal (33 % each), skewed (A 55 %, B 27 %, C 18 %) or one far more
    common (A 73 %);
  - sizes: all 5; any whole number from 1 to 10; or heavy, where half the requests are 1–2 units and 1 in 8 is
    10 or more, up to 100 (for example 24, 1, 11, 1, 4, 3, 22, 1, 1, 6);
  - savings: the same 30, 50 or 90 % on every hit; each prefix its own share between 10 and 90 %; or each
    request its own share between 0 and 90 %.
  - 3 × 4 × 3 × 3 × 5 = 540 settings, 5 random inputs each: 2,700 inputs.
- Each bar is a rule's makespan divided by the exact best, averaged over all 2,700 inputs. 1 is the best.
- Read left to right: random 2.01 and round-robin 1.90 see nothing. Pure affinity 1.64 and least loaded 1.60
  see one signal each. Bounded-load sees both: 1.34. Earliest finish: 1.18 with k = 3 and 1.10 with k = 1,
  about 10 % above the best.
- So the more a rule knows, and the better it weighs the two signals, the closer it gets to the best.
- Earliest finish has the lowest average in 489 of the 540 settings (k = 1 in 370, k = 3 in 119); bounded-load
  in about 24.
- The row under the bars is the time to route n requests: the blind rules and pure affinity O(n), every
  rule that looks at load O(n log m). log m is tiny (2 for 4 replicas), and earliest finish routes 20,000
  requests on 1,024 replicas in about 0.1 s, so the closer-to-best rules cost almost nothing extra.
- Transition: "What does this leave out, and what comes next?"

## 13. Limitations and next steps (1:00)

- Be upfront. The biggest gap is time: in a real system queues drain, so load means work still waiting.
- One fixed home per prefix. Every hit saves the same share of its work. Synthetic inputs, not a real trace.
  - If asked: the large inputs use one share per input (50 %, or 20/50/80 % in the map); the small inputs on
    slide 11 also tried a share per prefix and per request, and the order of the rules did not change.
- Large inputs are judged against a floor, not the exact best: the true gap can only be smaller.
- Next: simulate arrivals over time on a real trace (proposal question 3).
- Set k from the input. On 8 requests k = 1–2 was best, on 1,000 requests k = 3. With few requests, a lead
  given to home stays until the end, so the safe choice is k = 1: send each request where it finishes first.
  With many requests, later requests fill the other replicas and close the gap, so home can be allowed further
  ahead to keep more hits. Today we pick k by hand; a rule that chooses it from the number of requests or the
  load would fit every size.
- Then a proof of a worst-case bound, and batching, which helped when each replica got only a few requests at a time.

## 14. What a router should do (0:45)

- Three things to remember.
- Price the cache in: cache-blind rules averaged 1.6 to 2 times the best; earliest finish 1.10.
- Compare home with the emptiest replica, not with the average: 1.04 times the floor instead of 1.23.
- Fit k to the input size, and measure against a lower bound so you know how much room is left.
- Thank you. Questions?
- If asked about the worst case: on the same 2,700 inputs the single worst input was 1.7 × the best for
  earliest finish, 9.4 × for bounded-load (when hits save 90 %: its fallback to least loaded drops the
  saving), 3.3 × for pure affinity and about 10 × for the cache-blind rules. Without a cache, least loaded is
  proven within 2 − 1/m (Graham); with a cache that guarantee no longer holds. Details are in the notebook.
- Likely questions: why is it correct (checked against brute force and Graham's bound); running time (n·m, or
  n log m with a heap); where it fails (tiny inputs with a large k; equal popularity); why measured results
  differ from theory (the bound is a floor, so real gaps are smaller).
