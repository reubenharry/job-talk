#!/usr/bin/env python3
"""Regenerate smc_path_ridge.png with p_k notation."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "smc_path_ridge.png"

BG = "#ffffff"
INK = "#1c1b19"
MUTED = "#6a6760"
TEAL = "#2a9a93"
PATH = "#b5523a"


def mixture(q, alpha=0.2, sigma=0.2, means=(-1.0, 1.0)):
    def gauss(m, s):
        return np.exp(-0.5 * ((q - m) / s) ** 2) / (s * np.sqrt(2 * np.pi))

    return alpha * gauss(means[0], sigma) + (1 - alpha) * gauss(means[1], sigma)


def base(q, sigma=1.0):
    return np.exp(-0.5 * (q / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def path_density(q, lam):
    # Geometric annealing in density space, then renormalize for display.
    unnorm = base(q) ** (1 - lam) * mixture(q) ** lam
    z = np.trapezoid(unnorm, q)
    return unnorm / z


def main():
    lams = np.linspace(0.0, 1.0, 8)
    q = np.linspace(-3.2, 3.2, 700)
    dens = [path_density(q, lam) for lam in lams]
    peak = max(d.max() for d in dens)
    offset = 0.85 * peak

    fig, ax = plt.subplots(figsize=(6.4, 5.4), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    for i, (lam, d) in enumerate(zip(lams, dens)):
        y0 = i * offset
        ax.fill_between(q, y0, y0 + d, color=TEAL, alpha=0.22, linewidth=0, zorder=2 * i)
        ax.plot(q, y0 + d, color=INK, lw=1.5, zorder=2 * i + 1)
        ax.axhline(y0, color="#d8d5ce", lw=0.8, zorder=1)
        ax.text(
            3.35,
            y0 + 0.08 * peak,
            rf"$\lambda={lam:.2f}$",
            color=PATH,
            fontsize=10,
            ha="left",
            va="bottom",
        )

    ax.set_xlim(-3.2, 4.4)
    ax.set_ylim(-0.05 * peak, (len(lams) - 1) * offset + 1.15 * peak)
    ax.set_yticks([])
    ax.set_xlabel(r"Position $q$", fontsize=12, color=INK)
    ax.set_title(r"SMC path: $p_0 \rightarrow \cdots \rightarrow p_1$", fontsize=13, color=INK, pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(colors=MUTED)
    ax.spines["bottom"].set_color(MUTED)
    fig.tight_layout(pad=0.35)
    fig.savefig(OUT, dpi=220, facecolor=BG, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
