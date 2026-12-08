"""Static figures made for the slides (simplified versions of the notebook's results).

Run from the repository root:   .venv/Scripts/python docs/presentation/make_figures.py
Writes to docs/presentation/figures/. The numbers are copied from the outputs of
notebooks/01_problem_and_brute_force.ipynb (the section is named next to each one); the
8-request example is recomputed here.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)

PREFIX_COLORS = {"A": "#257de0", "B": "#f47230", "C": "#00b894"}
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
OURS, OTHER, PURPLE = "#008f74", "#aab3bf", "#6a4ce2"      # our rule (earliest finish), other rules, bounded-load
plt.rcParams.update({"font.size": 14, "font.family": ["Segoe UI", "DejaVu Sans"], "axes.edgecolor": AXIS,
                     "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK_2,
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / name)


# ---------------------------------------------------------------------------------------------
# 1. The 8-request example under each rule (slide 8)
# ---------------------------------------------------------------------------------------------
REQUESTS = [("A", 8, 4), ("A", 6, 3), ("B", 6, 3), ("A", 6, 3), ("C", 4, 2), ("A", 4, 2), ("B", 4, 2), ("A", 4, 2)]
HOME = {"A": 0, "B": 1, "C": 2}
M = 3


def cost(j, r):
    prefix, p, s = REQUESTS[j]
    return p - s if HOME[prefix] == r else p


def route(rule):
    loads, a = [0] * M, []
    for j in range(len(REQUESTS)):
        r = rule(j, loads)
        a.append(r)
        loads[r] += cost(j, r)
    return a


def least_loaded(j, loads):
    return min(range(M), key=lambda r: loads[r])


def pure_affinity(j, loads):
    return HOME[REQUESTS[j][0]]


def bounded_load(j, loads, c=1.25):
    h = HOME[REQUESTS[j][0]]
    return h if loads[h] <= c * sum(loads) / M else least_loaded(j, loads)


def earliest_finish(j, loads, k=1):
    prefix, p, s = REQUESTS[j]
    h, low = HOME[prefix], least_loaded(j, loads)
    return h if loads[h] - loads[low] <= k * s else low


BEST = [0, 0, 1, 2, 2, 0, 1, 1]          # an optimal routing, found by brute force in the notebook (makespan 9)


def draw_lanes(ax, a, title, xmax=15):
    loads = [0] * M
    for j, r in enumerate(a):
        prefix = REQUESTS[j][0]
        c, hit = cost(j, r), HOME[prefix] == r
        col = PREFIX_COLORS[prefix]
        ax.barh(r, c, left=loads[r], height=0.72, color=col if hit else "white", edgecolor="white" if hit else col,
                hatch=None if hit else "////", linewidth=1.6)
        ax.text(loads[r] + c / 2, r, f"r{j}", ha="center", va="center", fontsize=13, weight="bold",
                color="white" if hit else INK)
        loads[r] += c
    ms = max(loads)
    hits = sum(HOME[REQUESTS[j][0]] == r for j, r in enumerate(a))
    ax.axvline(ms, color=INK, ls="--", lw=1.1)
    ax.text(ms + 0.3, -0.66, str(ms), color=INK, weight="bold", fontsize=22, va="center")
    ax.set_yticks(range(M), [f"replica {r}" for r in range(M)])
    ax.tick_params(axis="y", labelsize=15)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_title(f"{title}\n{hits} of 8 hits", loc="left", color=INK, fontsize=16, weight="bold", pad=14)


panels = [("Least loaded\nload only", route(least_loaded)),
          ("Pure affinity\ncache only", route(pure_affinity)),
          ("Bounded-load\nc = 1.25", route(bounded_load)),
          ("Earliest finish\nk = 1", route(earliest_finish)),
          ("Best possible\nbrute force", BEST)]
fig, axes = plt.subplots(1, 5, figsize=(15.5, 4.0), sharey=True)
for ax, (title, a) in zip(axes, panels):
    draw_lanes(ax, a, title)
fig.tight_layout(w_pad=2.0)
save(fig, "example_rules.png")

# ---------------------------------------------------------------------------------------------
# 2. Average and worst ratio to the best answer, with a cache (slide 9)
#    Notebook section "Every kind of input": every combination of replicas, prefixes, popularity, sizes and
#    savings, 5 seeds each, 2,700 inputs, makespan / exact best. (rule, average, worst), sorted by the average.
# ---------------------------------------------------------------------------------------------
RATIOS = [("earliest finish (k = 1)", 1.10, 1.67), ("bounded-load (c = 1.25)", 1.34, 9.43), ("least loaded", 1.60, 10.00),
          ("pure affinity", 1.64, 3.33), ("round-robin", 1.90, 10.20), ("random", 2.01, 10.43)]
fig, ax = plt.subplots(figsize=(7.4, 4.6))
for y, (name, avg, worst) in enumerate(RATIOS):
    color = OURS if name.startswith("earliest") else (PURPLE if name.startswith("bounded") else "#7b8594")
    ax.plot([avg, worst], [y, y], color=color, lw=2, alpha=0.35, solid_capstyle="round")       # the spread
    ax.scatter(avg, y, s=190, color=color, zorder=3)                                            # average: filled
    ax.scatter(worst, y, s=190, facecolor="white", edgecolor=color, linewidth=2.2, zorder=3)   # worst: hollow
    ax.text(avg - 0.04, y - 0.3, f"{avg:.2f}", ha="left", fontsize=15, color=INK, weight="bold")
    ax.text(worst + 0.28, y, f"{worst:.1f}", ha="left", va="center", fontsize=15, color=INK_2)
ax.set_yticks(range(len(RATIOS)), [r[0] for r in RATIOS], fontsize=16)
ax.tick_params(axis="x", labelsize=15)
ax.invert_yaxis()
ax.axvline(1, color=INK, lw=1)
ax.text(1.08, len(RATIOS) - 0.35, "1 = the best possible", color=INK_2, fontsize=13, va="center")
ax.set_xlim(0.6, 11.4); ax.set_ylim(len(RATIOS) - 0.1, -0.75)
ax.set_xlabel("makespan ÷ best possible (2,700 small inputs, every setting)", fontsize=14)
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=11, color="#7b8594", label="average"),
                   Line2D([], [], marker="o", ls="", ms=11, mfc="white", mec="#7b8594", mew=2, label="worst seen")],
          frameon=False, loc="upper right", fontsize=15)
save(fig, "worst_ratio.png")

# ---------------------------------------------------------------------------------------------
# 3. The two knobs (slide 10). Notebook sections "The knob c" and "The knob k".
# ---------------------------------------------------------------------------------------------
C = ["0", "0.5", "0.75", "1", "1.25", "1.5", "2", "3", "∞"]
C_RATIO = [1.432, 1.432, 1.433, 1.246, 1.232, 1.413, 1.682, 1.687, 1.688]
K = ["0", "0.5", "1", "2", "3", "4", "6", "10", "∞"]
K_LARGE = [1.386, 1.231, 1.131, 1.061, 1.041, 1.038, 1.037, 1.037, 1.688]
K_SMALL = [1.333, 1.222, 1.148, 1.143, 1.222, 1.273, 1.300, 1.321, 1.369]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(13.5, 4.5), sharey=True)
a1.plot(C, C_RATIO, marker="o", ms=7, lw=2.5, color=PURPLE)
a1.set_title("Bounded-load: home ≤ c × average", loc="left", color=INK, weight="bold")
a1.set_xlabel("c   (0 ≈ least loaded … ∞ = always home)")
a1.annotate("best: 1.23 at c = 1.25", xy=(4, 1.232), xytext=(4.6, 1.12), color=INK, fontsize=12,
            arrowprops=dict(arrowstyle="-", color=INK_2))
a2.plot(K, K_LARGE, marker="o", ms=7, lw=2.5, color=OURS, label="1,000 requests (÷ lower bound)")
a2.plot(K, K_SMALL, marker="o", ms=7, lw=2.5, color=OURS, ls=":", label="8 requests (÷ best possible)")
a2.set_title("Earliest finish: lead ≤ k × saving", loc="left", color=INK, weight="bold")
a2.set_xlabel("k   (1 = plain earliest finish … ∞ = always home)")
a2.text(4.2, 1.06, "1.04 at k = 3", color=OURS, fontsize=12, weight="bold")
a2.legend(frameon=False, loc="upper center")
a1.set_ylabel("makespan ratio (lower is better)")
for ax in (a1, a2):
    ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.set_ylim(1.0, 1.75)
fig.tight_layout(w_pad=3)
save(fig, "knobs.png")

# ---------------------------------------------------------------------------------------------
# 4. Scoreboard on large inputs (slide 11). Notebook section 7: 1,000 requests, 4 replicas, 5 seeds.
# ---------------------------------------------------------------------------------------------
SCORE = [("earliest finish, k = 3", 1.041, 65), ("earliest finish, k = 1", 1.131, 57),
         ("bounded-load, c = 1.25", 1.232, 88), ("least loaded", 1.433, 27), ("round-robin", 1.539, 24),
         ("random", 1.654, 24), ("pure affinity", 1.688, 100)]
fig, ax = plt.subplots(figsize=(8.2, 5.2))
for y, (name, ratio, hits) in enumerate(SCORE):
    col = OURS if name.startswith("earliest") else (PURPLE if name.startswith("bounded") else OTHER)
    ax.barh(y, ratio - 1, left=1, height=0.62, color=col)
    ax.text(ratio + 0.01, y, f"{ratio:.2f} ×    {hits} % hits", va="center", fontsize=12, color=INK)
ax.set_yticks(range(len(SCORE)), [s[0] for s in SCORE])
ax.invert_yaxis()
ax.axvline(1, color=INK, lw=1.2)
ax.text(1.005, -0.75, "lower bound: no routing can do better", color=INK_2, fontsize=11, va="center")
ax.set_ylim(len(SCORE) - 0.5, -1.1)
ax.set_xlim(1, 2.05)
ax.set_xlabel("makespan ÷ lower bound (lower is better)")
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
save(fig, "scoreboard.png")


# ---------------------------------------------------------------------------------------------
# 5. The model as a picture (slide 4): requests -> router -> replicas, larger text than the notebook's.
# ---------------------------------------------------------------------------------------------
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(9.2, 5.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 8.6); ax.axis("off")
for j, (prefix, p, s_) in enumerate(REQUESTS):
    y = 7.75 - j * 0.98
    ax.add_patch(FancyBboxPatch((0.05, y), 2.6, 0.74, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=PREFIX_COLORS[prefix], ec="white", lw=2))
    ax.text(1.35, y + 0.37, f"r{j}  {prefix}  p = {p}", ha="center", va="center", color="white", weight="bold", fontsize=14)
    ax.plot([2.7, 4.2], [y + 0.37, 4.3], color=GRID, lw=1.2, zorder=0)
ax.add_patch(FancyBboxPatch((4.2, 3.7), 1.7, 1.2, boxstyle="round,pad=0.05", fc="#f4f4f4", ec=AXIS, lw=1.5))
ax.text(5.05, 4.3, "router", ha="center", va="center", color=INK, weight="bold", fontsize=16)
for r in range(M):
    y = 6.6 - r * 2.55
    prefix = [q for q, h in HOME.items() if h == r][0]
    ax.add_patch(FancyBboxPatch((7.0, y), 2.9, 1.3, boxstyle="round,pad=0.05", fc="white", ec=AXIS, lw=1.5))
    ax.text(7.2, y + 0.92, f"replica {r}", color=INK, weight="bold", fontsize=15, va="center")
    ax.add_patch(FancyBboxPatch((7.2, y + 0.22), 0.36, 0.32, boxstyle="round,pad=0.01", fc=PREFIX_COLORS[prefix], ec="none"))
    ax.text(7.7, y + 0.38, f"caches {prefix}", color=INK_2, fontsize=14, va="center")
    ax.annotate("", xy=(6.95, y + 0.65), xytext=(5.95, 4.3), arrowprops=dict(arrowstyle="-|>", color=INK_2, lw=1.5))
save(fig, "model.png")

# ---------------------------------------------------------------------------------------------
# 6. How many routings brute force must try (slide 5): m^n, exact counts.
# ---------------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8.2, 5.0))
ns = list(range(2, 21))
for m, col in [(2, PREFIX_COLORS["A"]), (3, PREFIX_COLORS["B"]), (4, PREFIX_COLORS["C"])]:
    ax.plot(ns, [m ** n for n in ns], marker="o", ms=5, lw=2.5, color=col)
    ax.text(20.3, m ** 20, f"m = {m}", color=col, va="center", fontsize=14, weight="bold")
ax.set_yscale("log")
ax.plot(12, 3 ** 12, "o", ms=13, mfc="none", mec=INK, mew=2)
ax.annotate("3 replicas, 12 requests:\n531,441 routings", xy=(12, 3 ** 12), xytext=(4.0, 3e8), fontsize=14, color=INK,
            arrowprops=dict(arrowstyle="-", color=INK_2))
ax.set_xlabel("n, number of requests")
ax.set_ylabel("routings to try (log scale)")
ax.set_xticks([2, 5, 10, 15, 20])
ax.grid(color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.set_xlim(1.5, 22)
save(fig, "growth.png")
