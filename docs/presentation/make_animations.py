"""Running animations for the slides: requests arrive one by one and a router sends each to a replica.

Run from the repository root:   .venv/Scripts/python docs/presentation/make_animations.py
Writes to docs/presentation/figures/:
  routing.gif   one router (earliest finish) on the 8-request example      -> slide 2 (motivation)
  blind.gif     round-robin vs random (one fixed draw) on the same requests -> slide 8 (blind rules)
  conflict.gif  least loaded vs pure affinity on the same requests, side by side -> slide 9 (why both signals)
  split.gif     bounded-load vs earliest finish on five requests that split them -> slide 10 (the two rules)
  plus a PNG of each animation's last frame (for a PDF copy of the slides).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                                   # draw to files, no window
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent / "figures"
OUT.mkdir(exist_ok=True)

# Same colours as the notebook: one fixed colour per prefix.
PREFIX_COLORS = {"A": "#257de0", "B": "#f47230", "C": "#00b894"}
INK, INK_2, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.size": 12, "font.family": ["Segoe UI", "DejaVu Sans"]})

# The 8-request example used throughout the talk: (prefix, work p, saving s), in arrival order.
EXAMPLE = [("A", 8, 4), ("A", 6, 3), ("B", 6, 3), ("A", 6, 3), ("C", 4, 2), ("A", 4, 2), ("B", 4, 2), ("A", 4, 2)]
# Five requests that bring the loads to 10, 6, 8 under both two-signal rules; then r4 splits them.
SPLIT = [("A", 8, 4), ("B", 12, 6), ("C", 16, 8), ("A", 12, 6), ("A", 6, 3)]
REQUESTS = EXAMPLE                                      # the request list being drawn (set by animate)
HOME = {"A": 0, "B": 1, "C": 2}                       # which replica has each prefix cached
M = 3                                                   # number of replicas


def cost(j, r):
    # Price of request j on replica r: p - s on its home (cache hit), the full p anywhere else (miss).
    prefix, p, s = REQUESTS[j]
    return p - s if HOME[prefix] == r else p


# ---- the three routers shown in the animations (same rules as the notebook) ----

def round_robin(j, loads):
    return j % M                                        # replica 0, 1, 2, 0, 1, 2, ...


RANDOM_PICKS = [0, 2, 0, 1, 0, 1, 1, 1]                 # one fixed draw: random.Random(1).randrange(3) per request


def random_pick(j, loads):
    return RANDOM_PICKS[j]


def least_loaded(j, loads):
    return min(range(M), key=lambda r: loads[r])        # the replica with the least work so far


def pure_affinity(j, loads):
    return HOME[REQUESTS[j][0]]                         # always the home replica


def bounded_load(j, loads, c=1.25):
    h = HOME[REQUESTS[j][0]]
    return h if loads[h] <= c * sum(loads) / M else min(range(M), key=lambda r: loads[r])


def earliest_finish(j, loads):
    prefix, p, s = REQUESTS[j]
    h, low = HOME[prefix], min(range(M), key=lambda r: loads[r])
    return h if loads[h] - loads[low] <= s else low     # home unless it is more than one saving ahead


def run(router):
    # Route all requests in arrival order. Returns, per request: (replica, start on that replica, cost).
    loads, steps = [0] * M, []
    for j in range(len(REQUESTS)):
        r = router(j, loads)
        steps.append((r, loads[r], cost(j, r)))
        loads[r] += cost(j, r)
    return steps


# ---- drawing ----

FRAMES_MOVE, FRAMES_HOLD = 9, 7                         # per request: frames flying to the replica, frames resting
LANE_X, SCALE, QSCALE = 0.0, 0.62, 0.22                 # start of the lanes, width per work unit (lanes, queue)
QUEUE_Y = 3.15                                          # the row of waiting requests, above the lanes
LANE_Y = {0: 2.0, 1: 1.0, 2: 0.0}                       # replica 0 on top


def box(ax, x, y, w, prefix, label, hit, alpha=1.0):
    # One request block: solid = cache hit (cheaper), striped outline = cache miss (full price).
    col = PREFIX_COLORS[prefix]
    ax.add_patch(FancyBboxPatch((x, y - 0.3), w, 0.6, boxstyle="round,pad=0.0,rounding_size=0.08",
                                fc=col if hit else "white", ec="white" if hit else col,
                                hatch=None if hit else "////", lw=1.8, alpha=alpha))
    ax.text(x + w / 2, y, label, ha="center", va="center", fontsize=12, weight="bold",
            color="white" if hit and alpha == 1.0 else INK)            # dark text on pale or striped boxes


def draw_panel(ax, steps, frame, title):
    ax.clear()
    ax.set_xlim(-2.8, 11.0)
    ax.set_ylim(-1.15, 3.75)
    ax.axis("off")
    ax.set_title(title, loc="left", color=INK, weight="bold", fontsize=17)

    j_now, t = divmod(frame, FRAMES_MOVE + FRAMES_HOLD)
    j_now = min(j_now, len(REQUESTS))                   # requests 0 .. j_now-1 are placed; j_now is moving
    moving = min(t / FRAMES_MOVE, 1.0) if j_now < len(REQUESTS) else None
    ease = None if moving is None else moving * moving * (3 - 2 * moving)   # smooth start and stop

    # Replica lanes, each labelled with the prefix it caches.
    for r in range(M):
        y = LANE_Y[r]
        ax.plot([LANE_X, LANE_X + 11 * SCALE * 1.45], [y - 0.38, y - 0.38], color=GRID, lw=1)
        ax.text(LANE_X - 0.25, y + 0.08, f"Replica {r}", ha="right", va="center", color=INK, weight="bold", fontsize=14)
        prefix = [p for p, h in HOME.items() if h == r][0]
        ax.text(LANE_X - 0.25, y - 0.28, f"caches {prefix}", ha="right", va="center", fontsize=12,
                color=PREFIX_COLORS[prefix], weight="bold")

    # Requests still waiting, in a row above the lanes (next one on the left).
    if j_now + 1 < len(REQUESTS):
        ax.text(LANE_X - 0.25, QUEUE_Y, "waiting", ha="right", va="center", color=INK_2, fontsize=13)
        x = LANE_X + 2.3                                # leave room for the request that is leaving the queue
        for j in range(j_now + 1, len(REQUESTS)):
            prefix, p, s = REQUESTS[j]
            box(ax, x, QUEUE_Y, p * QSCALE, prefix, f"r{j}", True, alpha=0.45)   # not routed yet: pale
            x += p * QSCALE + 0.12

    # Requests already placed.
    loads = [0] * M
    for j in range(j_now):
        r, start, c = steps[j]
        box(ax, LANE_X + start * SCALE, LANE_Y[r], c * SCALE, REQUESTS[j][0], f"r{j}", HOME[REQUESTS[j][0]] == r)
        loads[r] = start + c

    # The request in flight: flies from the queue (or the left edge) to its slot, shrinking if it is a hit.
    if moving is not None:
        prefix, p, s = REQUESTS[j_now]
        r, start, c = steps[j_now]
        hit = HOME[prefix] == r
        x0, y0, w0 = LANE_X, QUEUE_Y, p * QSCALE          # starts at the front of the queue
        x1, y1, w1 = LANE_X + start * SCALE, LANE_Y[r], c * SCALE
        landed = ease > 0.6                             # pale while flying, then hit (solid) or miss (striped)
        box(ax, x0 + (x1 - x0) * ease, y0 + (y1 - y0) * ease, w0 + (w1 - w0) * ease, prefix, f"r{j_now}",
            hit or not landed, alpha=1.0 if landed else 0.45)
        if moving >= 1.0:
            note = (f"r{j_now} (prefix {prefix}) → replica {r}: " +
                    (f"cache hit, pays {c} instead of {p}" if hit else f"cache miss, pays the full {p}"))
            ax.text(LANE_X, -0.78, note, color=PREFIX_COLORS[prefix] if hit else INK, fontsize=14, weight="bold")

    # Current load at the end of each lane, and the busiest one (the makespan) marked.
    for r in range(M):
        ax.text(LANE_X + loads[r] * SCALE + 0.15, LANE_Y[r], str(loads[r]), va="center", color=INK_2, fontsize=14)
    if j_now == len(REQUESTS):
        ms = max(loads)
        hits = sum(HOME[REQUESTS[j][0]] == steps[j][0] for j in range(len(REQUESTS)))
        ax.plot([LANE_X + ms * SCALE] * 2, [-0.45, 2.45], color=INK, ls="--", lw=1.2)
        ax.text(LANE_X, -0.78, f"busiest replica: {ms}   ·   cache hits: {hits} of {len(REQUESTS)}",
                color=INK, fontsize=15, weight="bold")


def animate(panels, filename, size, requests=EXAMPLE):
    # panels = list of (title, router). All panels play the same requests at the same time.
    global REQUESTS, QSCALE
    REQUESTS = requests
    QSCALE = min(0.22, 8.2 / sum(p for _, p, _ in requests))   # the waiting row must fit
    steps = [run(router) for _, router in panels]
    n_frames = (len(REQUESTS) + 1) * (FRAMES_MOVE + FRAMES_HOLD) + 20     # extra frames: hold the final picture
    fig, axes = plt.subplots(1, len(panels), figsize=size)
    axes = axes if len(panels) > 1 else [axes]

    def update(frame):
        for ax, (title, _), st in zip(axes, panels, steps):
            draw_panel(ax, st, frame, title)

    fig.text(0.99, 0.015, "pale = waiting     solid = cache hit (pays p − s)     striped = cache miss (pays the full p)",
             ha="right", va="bottom", color=INK_2, fontsize=13)
    FuncAnimation(fig, update, frames=n_frames).save(OUT / filename, writer=PillowWriter(fps=12), dpi=110)
    update(n_frames - 1)
    fig.savefig(OUT / filename.replace(".gif", "_final.png"), dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", OUT / filename)


if __name__ == "__main__":
    animate([("A router sends each request to a replica", earliest_finish)], "routing.gif", (9, 4.4))
    animate([("Round-robin: replica 0, 1, 2, 0, 1, ... · O(n)", round_robin),
             ("Random: one fixed draw · O(n)", random_pick)], "blind.gif", (16, 4.4))
    animate([("Least loaded: sees load only · O(n log m)", least_loaded),
             ("Pure affinity: sees cache only · O(n)", pure_affinity)], "conflict.gif", (16, 4.4))
    animate([("Bounded-load, c = 1.25 · O(n log m)", bounded_load),
             ("Earliest finish, k = 1 · O(n log m)", earliest_finish)], "split.gif", (16, 4.4), SPLIT)
