#!/usr/bin/env python3
"""Redraw the fiber-bundle diagram for the CHMC geometry slide."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.colors import to_rgb
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

OUT = Path(__file__).resolve().parent / "fiber_bundle.png"

BG = "#ffffff"
INK = "#1c1b19"
MUTED = "#6a6760"
TEAL = "#2a9a93"
BLUE = "#3d6aad"
AMBER = "#c4782e"
PATH = "#b5523a"


def lerp(a, b, t):
    return tuple((1 - t) * x + t * y for x, y in zip(a, b))


def fiber_color(t):
    # Discrete talk palette — avoid muddy blue↔amber mixes
    stops = [to_rgb(TEAL), to_rgb("#3f8f9a"), to_rgb(BLUE), to_rgb(AMBER)]
    x = t * (len(stops) - 1)
    i = min(int(np.floor(x)), len(stops) - 2)
    return lerp(stops[i], stops[i + 1], x - i)


def project(q, p, lam, *, q_scale=0.92, p_scale=0.82, lam_scale=4.6):
    x = lam * lam_scale + q * q_scale * 0.96 - p * 0.14
    y = 1.28 + p * p_scale + q * 0.18 - lam * 0.04
    return np.array([x, y])


def fiber_corners(lam, half=0.92):
    qs = [-half, half, half, -half]
    ps = [-half, -half, half, half]
    return np.array([project(q, p, lam) for q, p in zip(qs, ps)])


def draw_fiber(ax, lam, color, *, z=2):
    corners = fiber_corners(lam)
    # White underlay keeps overlapping fibers from muddying
    ax.add_patch(
        Polygon(
            corners,
            closed=True,
            facecolor=(1, 1, 1, 0.92),
            edgecolor="none",
            zorder=z,
        )
    )
    ax.add_patch(
        Polygon(
            corners,
            closed=True,
            facecolor=(*color, 0.22),
            edgecolor=(*color, 1.0),
            linewidth=2.0,
            joinstyle="round",
            zorder=z + 0.1,
        )
    )
    segs = []
    for u in (-0.45, 0.0, 0.45):
        segs.append([project(-0.78, u, lam), project(0.78, u, lam)])
        segs.append([project(u, -0.78, lam), project(u, 0.78, lam)])
    ax.add_collection(
        LineCollection(segs, colors=[(*color, 0.16)], linewidths=0.7, zorder=z + 0.2)
    )


def path_qp(t):
    q = 0.42 * np.sin(1.0 * np.pi * t) + 0.08
    p = 0.34 * np.cos(0.85 * np.pi * t) + 0.10
    return q, p


def main():
    n_fibers = 4
    lams = np.linspace(0.0, 1.0, n_fibers)

    fig, ax = plt.subplots(figsize=(9.2, 5.2), dpi=220)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    ax.axis("off")

    base_y = 0.18
    x0 = project(0, 0, 0.0)[0]
    x1 = project(0, 0, 1.0)[0]
    ax.plot(
        [x0 - 0.15, x1 + 0.35],
        [base_y, base_y],
        color=INK,
        lw=2.5,
        solid_capstyle="round",
        zorder=1,
    )
    for xb in (x0, x1):
        ax.plot([xb, xb], [base_y - 0.06, base_y + 0.06], color=INK, lw=1.9, zorder=1)

    ax.text(
        (x0 + x1) / 2,
        base_y - 0.38,
        r"Base manifold $\lambda$",
        ha="center",
        va="top",
        fontsize=13,
        color=INK,
        fontweight="bold",
    )
    ax.text(x0, base_y - 0.38, r"$\lambda = 0$", ha="center", va="top", fontsize=11, color=MUTED)
    ax.text(x1, base_y - 0.38, r"$\lambda = 1$", ha="center", va="top", fontsize=11, color=MUTED)

    for i, lam in enumerate(lams):
        color = fiber_color(lam)
        z = 2 + 2 * i
        # Single dashed stalk from fiber center-bottom to base
        mid_bottom = project(0.0, -0.92, lam)
        ax.plot(
            [mid_bottom[0], mid_bottom[0]],
            [base_y + 0.02, mid_bottom[1]],
            color=MUTED,
            lw=0.9,
            ls=(0, (2.4, 2.8)),
            alpha=0.4,
            zorder=1.5,
        )
        draw_fiber(ax, lam, color, z=z)

    # Axes on first fiber
    o = project(0, 0, 0.0)
    qx = project(0.78, 0, 0.0)
    py = project(0, 0.78, 0.0)
    ax.annotate(
        "",
        xy=qx,
        xytext=o,
        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1, mutation_scale=9),
        zorder=25,
    )
    ax.annotate(
        "",
        xy=py,
        xytext=o,
        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1, mutation_scale=9),
        zorder=25,
    )
    ax.annotate(
        r"$q$",
        xy=qx,
        xytext=(3, -1),
        textcoords="offset points",
        fontsize=12.5,
        color=INK,
        ha="left",
        va="center",
        zorder=26,
    )
    ax.annotate(
        r"$\pi$",
        xy=py,
        xytext=(-4, 2),
        textcoords="offset points",
        fontsize=12.5,
        color=INK,
        ha="right",
        va="bottom",
        zorder=26,
    )
    ax.text(
        *project(0, 1.08, 0.0),
        r"fiber $(q,\pi)$",
        ha="center",
        va="bottom",
        fontsize=11.5,
        color=TEAL,
        fontweight="bold",
        zorder=26,
    )

    # Horizontal lift
    ts = np.linspace(0.0, 1.0, 260)
    path = np.array([project(*path_qp(t), t) for t in ts])
    ax.plot(path[:, 0], path[:, 1], color="white", lw=4.0, solid_capstyle="round", zorder=29, alpha=0.9)
    ax.plot(path[:, 0], path[:, 1], color=PATH, lw=2.35, solid_capstyle="round", zorder=30)

    for i, lam in enumerate(lams):
        q, p = path_qp(lam)
        pt = project(q, p, lam)
        tip = project(q - 0.01, p + 0.32, lam)
        ax.add_patch(
            FancyArrowPatch(
                pt,
                tip,
                arrowstyle="-|>",
                mutation_scale=11,
                lw=1.45,
                color=PATH,
                zorder=34,
            )
        )
        ax.scatter(
            [pt[0]],
            [pt[1]],
            s=34,
            color="white",
            edgecolors=PATH,
            linewidths=1.45,
            zorder=35,
        )
        if i == 0:
            label_xy = tip + np.array([0.26, 0.08])
            ax.add_patch(
                FancyBboxPatch(
                    (label_xy[0] - 0.16, label_xy[1] - 0.15),
                    0.32,
                    0.30,
                    boxstyle="round,pad=0.02,rounding_size=0.07",
                    facecolor="white",
                    edgecolor=PATH,
                    linewidth=1.25,
                    zorder=36,
                )
            )
            ax.text(
                label_xy[0],
                label_xy[1],
                r"$A$",
                ha="center",
                va="center",
                fontsize=13.5,
                color=PATH,
                fontweight="bold",
                zorder=37,
            )

    # Caption near path end
    ax.text(
        path[-1, 0] - 0.05,
        path[-1, 1] + 0.48,
        "horizontal lift",
        fontsize=11,
        color=PATH,
        fontstyle="italic",
        ha="right",
        zorder=40,
    )

    xs = [project(q, p, lam)[0] for lam in (0.0, 1.0) for q in (-1.05, 1.05) for p in (-1.05, 1.2)]
    ys = [project(q, p, lam)[1] for lam in (0.0, 1.0) for q in (-1.05, 1.05) for p in (-1.05, 1.2)]
    ax.set_xlim(min(xs) - 0.3, max(xs) + 0.35)
    ax.set_ylim(base_y - 0.75, max(ys) + 0.35)

    fig.savefig(OUT, dpi=240, facecolor=BG, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
