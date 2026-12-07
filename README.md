# Prefix-Cache-Aware Routing for LLM Inference

Prefix-cache-aware request routing for LLM inference: load balance versus cache reuse, studied as makespan
scheduling with exact solvers, worst-case analysis and trace-driven simulation.

**Topics:** `llm-inference` · `load-balancing` · `prefix-caching` · `scheduling` ·
`approximation-algorithms` · `simulation`

Muhammad Burhan Tahir · CP600 Practical Algorithm Design, Fall 2026 · project in progress

## The problem

An LLM service runs several identical replicas of a model, and a router sends each request to one of
them. Many requests share a prefix (a system prompt), and a replica that has already processed that
prefix can skip that work. The router therefore has two goals that conflict: spread the load evenly, and
send requests with the same prefix to the same replica.

The project isolates that routing decision as an optimisation problem. With $m$ replicas and $n$
requests, request $j$ costs $p_j - s_j$ on the replica that caches its prefix and $p_j$ anywhere else;
the goal is to minimise the busiest replica's load (the makespan). Without the cache this is scheduling
on identical parallel machines, which is NP-hard.

**Questions**

1. How far from optimal are simple routing rules, in the worst case and on realistic inputs?
2. Can a rule with one parameter move between load balancing and cache affinity, and how does the best
   setting depend on the cache saving and on how unevenly prefixes are shared?
3. Do conclusions drawn when all requests are known in advance hold when requests arrive over time?

**Routing rules:** round-robin, random, least loaded, pure affinity, bounded-load affinity, earliest finish (+ miss penalty k)
(the modification studied). **Exact methods** (yardstick and test check): brute force, and dynamic
programming over reachable loads for two replicas.

No language model is run: replicas, caches and requests are simulated, with request sizes and arrival
times from the [Azure LLM inference trace](https://github.com/Azure/AzurePublicDataset).

Full plan: [`docs/proposal/proposal.pdf`](docs/proposal/proposal.pdf). Schedule and checklist:
[`ROADMAP.md`](ROADMAP.md).

## Repository layout

```
.
├── README.md
├── ROADMAP.md                 phases, dates and checklist, mapped to the folders below
├── requirements.txt
├── docs/
│   ├── proposal/              proposal (md source, docx, pdf) and its build script
│   ├── analysis/              problem statement and proofs: NP-hardness, lower bounds, ratios, trap inputs
│   ├── report/                final report (due Dec 8)
│   └── presentation/          slides (Dec 3 or 8)
├── src/routing/               the library: model, rules, exact methods, bounds, simulator, trace loading
├── tests/                     every rule and the DP checked against brute force on small inputs
├── experiments/
│   ├── offline/               all requests known in advance; measure: makespan
│   └── online/                trace-driven, requests arrive over time; measure: response time
├── data/raw/                  Azure trace CSVs (downloaded, not committed)
└── results/
    ├── figures/               plots for the report and slides
    └── tables/                CSV and markdown tables of results
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Download the trace as described in [`data/raw/README.md`](data/raw/README.md).
