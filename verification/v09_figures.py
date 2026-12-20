"""Publication figures generated from the data computed by modules v01-v08.

Figures are static (PNG at 300 dpi and SVG).  Colours: the first three slots
of a CVD-validated categorical palette (blue, orange, aqua) plus neutral grays;
identity is never carried by colour alone (labels, line styles, markers).
"""

from __future__ import annotations

import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from cdhill.quantizers import UNITS_26  # noqa: E402
from cdhill.reported import orig, rep  # noqa: E402

from .common import Context  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
TEXT, TEXT2, GRID, NEUTRAL = "#191919", "#666666", "#e6e6e6", "#9c9c9c"

STYLE = {
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10, "axes.labelsize": 9,
    "axes.edgecolor": NEUTRAL, "axes.labelcolor": TEXT, "axes.titlecolor": TEXT,
    "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "lines.linewidth": 2, "svg.hashsalt": "cd-hill", "svg.fonttype": "none",
}


def _save(fig, ctx: Context, name: str) -> list[str]:
    out = []
    for ext, kw in (("png", {"dpi": 300}), ("svg", {})):
        p = ctx.path("figures", f"{name}.{ext}")
        fig.savefig(p, bbox_inches="tight", metadata={"Date": None} if ext == "svg" else {"Software": None},
                    **kw)
        if ext == "svg":  # matplotlib writes text mode; normalise to LF for cross-platform checksums
            p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n"))
        out.append(p.relative_to(ctx.outdir).as_posix())
    plt.close(fig)
    return out


def fig_convergence(ctx: Context) -> list[str]:
    rows = ctx.artifacts["convergence"]
    configs = list(dict.fromkeys(r["config"] for r in rows))
    fig, axes = plt.subplots(1, len(configs), figsize=(9, 3.4))
    for ax, cfg in zip(axes, configs):
        rr = [r for r in rows if r["config"] == cfg and r["error"] > 0]
        n = [r["n"] for r in rr]
        ax.semilogy(n, [r["error"] for r in rr], color=BLUE, zorder=2)
        ax.semilogy(n, [r["bound"] for r in rr], color=TEXT2, linestyle=(0, (4, 3)), linewidth=1.2, zorder=3)
        tight = all(abs(r["bound"] - r["error"]) <= 1e-12 * r["bound"] for r in rr)
        ax.axhline(1 / 12, color=ORANGE, linewidth=1)
        nstar = rr[0]["N_star"]
        ax.axvline(nstar, color=TEXT2, linewidth=1, linestyle=":")
        ax.text(nstar, ax.get_ylim()[0] * 3, f" N* = {nstar}", color=TEXT2, fontsize=8)
        ax.text(n[-1], 1 / 12, "δφ = 1/12", color=TEXT2, fontsize=8, ha="right", va="bottom")
        j = len(n) // 2
        if tight:
            ax.text(n[j], rr[j]["bound"] * 3, "exact error = a priori bound (2)\n(bound is attained here)",
                    color=TEXT, fontsize=8)
        else:
            ax.text(n[j], rr[j]["bound"] * 2.5, "a priori bound (2), dashed", color=TEXT2, fontsize=8)
            ax.text(n[j], rr[j]["error"] / 10, "exact ‖xₙ − x*‖∞ (solid) ", color=TEXT, fontsize=8, ha="right")
        ax.set_title(cfg, loc="left")
        ax.set_xlabel("iteration n")
    axes[0].set_ylabel("distance to fixed point")
    fig.suptitle("Contraction convergence and the Banach a priori bound", x=0.01, ha="left", color=TEXT)
    fig.tight_layout()
    files = _save(fig, ctx, "fig1_contraction_convergence")

    # coordinate trajectories, Section 5 configuration
    rr = [r for r in rows if r["config"] == configs[0]][:16]
    fig, ax = plt.subplots(figsize=(5.2, 3.4))
    colors = [BLUE, ORANGE, AQUA, TEXT2]
    styles = ["-", "--", "-.", ":"]
    for i in range(4):
        ys = [r[f"x{i + 1}"] for r in rr]
        ax.plot([r["n"] for r in rr], ys, color=colors[i], linestyle=styles[i], marker="o", markersize=3)
        ax.text(rr[-1]["n"] + 0.3, ys[-1], f"x{i + 1} → {ys[-1]:.1f}", color=TEXT, fontsize=8, va="center")
    for j in range(1, 12):
        ax.axhline(j / 12, color=GRID, linewidth=0.8, zorder=0)
    ax.set_xlim(0, rr[-1]["n"] + 3)
    ax.set_xlabel("iteration n")
    ax.set_ylabel("coordinate value (gray lines: φ-cell boundaries j/12)")
    ax.set_title("Section 5 trajectory converging to x* = (0.4, 0.6, 0.2, 0.8)", loc="left")
    ax.grid(False)
    fig.tight_layout()
    return files + _save(fig, ctx, "fig1b_section5_coordinates")


def fig_keystream(ctx: Context) -> list[str]:
    t3 = ctx.artifacts["table3"]
    counts = t3["counts"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    xs = list(range(len(UNITS_26)))
    vals = [counts[u] for u in UNITS_26]
    ax.bar(xs, vals, color=BLUE, width=0.6)
    expected = sum(vals) / len(vals)
    ax.axhline(expected, color=ORANGE, linewidth=1.5, linestyle="--")
    ax.text(len(xs) - 0.5, expected, f"uniform expectation {expected:.0f}", color=TEXT2, fontsize=8,
            ha="right", va="bottom")
    for x, v in zip(xs, vals):
        if v:
            ax.text(x, v, f"{v}", ha="center", va="bottom", fontsize=8, color=TEXT)
    ax.set_xticks(xs, [str(u) for u in UNITS_26])
    ax.set_xlabel("unit u ∈ U (value of φ(xₙ,₁))")
    ax.set_ylabel("count over 10 000 blocks")
    ax.set_title(f"Key-stream distribution, Section 6.2 configuration (χ² = {t3['chi2']:.3g}, "
                 f"log₁₀ p = {t3['log10p']:.0f})", loc="left")
    fig.tight_layout()
    files = _save(fig, ctx, "fig2_keystream_distribution")

    st = ctx.artifacts["staircase"]
    fig, axes = plt.subplots(len(st), 1, figsize=(6.4, 4.4), sharex=True)
    for ax, (label, s), col in zip(axes, st.items(), (BLUE, AQUA)):
        ax.step(range(1, len(s) + 1), [UNITS_26.index(v) for v in s], where="post", color=col, linewidth=1.5)
        ax.set_yticks(range(12), [str(u) for u in UNITS_26], fontsize=7)
        ax.set_ylabel("φ(xₙ,₁)")
        ax.set_title(label, loc="left", fontsize=9)
    axes[-1].set_xlabel("block n")
    fig.suptitle("Monotone staircase within each epoch (Lemma 10)", x=0.01, ha="left", color=TEXT)
    fig.tight_layout()
    return files + _save(fig, ctx, "fig2b_keystream_staircase")


def fig_singularity(ctx: Context) -> list[str]:
    k = ctx.artifacts["kpa"]
    ens = k["ensemble"]
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    import math
    band = 2.5758293035489 * math.sqrt(k["theory"] * (1 - k["theory"]) / 1000)
    ax.axhspan(k["theory"] - band, k["theory"] + band, color="#eef4fc", zorder=0)
    ax.axhline(k["theory"], color=TEXT2, linewidth=1, linestyle="--")
    ax.text(len(ens) + 3.3, k["theory"], "Remark 8: 0.718\n(99% band, n=1000)", fontsize=7, color=TEXT2, va="center")
    ax.plot(range(1, len(ens) + 1), [e["cd_singular_rate"] for e in ens], "o", color=BLUE, markersize=5,
            label=f"this repository, replication seeds (n={len(ens)})")
    ax.plot([0], [k["main"]["cd_singular_rate"]], "D", color=AQUA, markersize=6,
            label="this repository, seed 1")
    ax.plot([0], [rep("kpa_singular_rate")], "s", color=ORANGE, markersize=9, fillstyle="none", markeredgewidth=1.5,
            label="revised manuscript, seed 1 (0.698)")
    old = [orig("kpa_singular") / 1000] + list(orig("kpa_replication_rates"))
    ax.plot([len(ens) + 1.5] * 3, old, "o", color=TEXT2, markersize=6, fillstyle="none",
            label="first submission (withdrawn): 0.732, 0.757, 0.702")
    for v in old:
        ax.text(len(ens) + 2.0, v, f"{v:.3f}", fontsize=7, color=TEXT2, va="center")
    ax.axhline(k["pooled"], color=BLUE, linewidth=1)
    ax.text(len(ens) + 0.6, k["pooled"] + 0.0015, f"pooled {k['pooled']:.4f} (manuscript {rep('rem8_pooled_rate')})",
            fontsize=7, color=TEXT, va="bottom", ha="right")
    ax.set_xlim(-1, len(ens) + 7.5)
    ax.set_xticks([])
    ax.set_ylabel("fraction of trials with singular K̂ (mod 26)")
    ax.set_title("Linear KPA: singularity rate of the recovered matrix (1000 trials per run)", loc="left")
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo, hi + 0.012)
    ax.legend(loc="upper left", fontsize=7, ncol=2, frameon=False)
    fig.tight_layout()
    return _save(fig, ctx, "fig3_singularity_rates")


def fig_freezing(ctx: Context) -> list[str]:
    f = ctx.artifacts["freezing"]
    data = f["main"]
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.5))
    ax = axes[0]
    bins = range(0, max(data) + 5, 4)
    ax.hist(data, bins=bins, color=BLUE, edgecolor="white", linewidth=0.8)
    s = f["stats"]
    ymax = ax.get_ylim()[1]
    ax.axvline(s["median"], color=TEXT, linewidth=1, linestyle="-")
    ax.text(s["median"], ymax * 0.97, f"median {s['median']:g} ", fontsize=7, color=TEXT, va="top", ha="right")
    ax.axvline(s["p90"], color=TEXT, linewidth=1, linestyle="--")
    ax.text(s["p90"], ymax * 0.97, f" 90th pct {s['p90']:g}", fontsize=7, color=TEXT, va="top", ha="left")
    ax.plot([rep("freeze_median"), rep("freeze_p90"), rep("freeze_max")], [0, 0, 0], linestyle="none",
            marker="^", color=ORANGE, markersize=7, clip_on=False,
            label=f"revised manuscript: median {rep('freeze_median')}, 90th {rep('freeze_p90')}, max {rep('freeze_max')}")
    ax.plot([orig("freeze_median"), orig("freeze_p90"), orig("freeze_max")], [0, 0, 0], linestyle="none",
            marker="v", color=TEXT2, markersize=7, fillstyle="none", clip_on=False,
            label=f"first submission (withdrawn): {orig('freeze_median')}, {orig('freeze_p90')}, {orig('freeze_max')}")
    ax.legend(loc="center right", fontsize=7)
    ax.set_xlabel("freezing block F (key constant from block F on)")
    ax.set_ylabel("instances (seed 2, n = 1000)")
    ax.set_title("Freezing without re-seeding", loc="left")

    ax = axes[1]
    pts = [(fb, b) for fb, b in f["bounds"] if b is not None]
    ax.plot([b + 1 for _, b in pts], [fb for fb, _ in pts], "o", color=BLUE, markersize=3, alpha=0.5)
    hi = max(b + 1 for _, b in pts)
    ax.plot([0, hi], [0, hi], color=ORANGE, linewidth=1.5)
    ax.text(0.97, 0.06, "orange line: F = max N(η) + 1\n(Prop. 5(b) guarantee; points must lie on or below)",
            transform=ax.transAxes, ha="right", color=TEXT2, fontsize=7)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("guaranteed bound max(N(ηφ), N(ηψ)) + 1")
    ax.set_ylabel("observed freezing block F")
    ax.set_title("Observed freezing never exceeds the bound", loc="left")
    fig.tight_layout()
    return _save(fig, ctx, "fig4_freezing")


def run(ctx: Context) -> list[str]:
    plt.rcParams.update(STYLE)
    files = []
    files += fig_convergence(ctx)
    files += fig_keystream(ctx)
    files += fig_singularity(ctx)
    files += fig_freezing(ctx)
    return files
