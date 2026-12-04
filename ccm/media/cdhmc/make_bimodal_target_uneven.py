#!/usr/bin/env python3
"""Regenerate bimodal_target_uneven.png with p(q) notation."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent / "bimodal_target_uneven.png"

BG = "#ffffff"
INK = "#1c1b19"
MUTED = "#6a6760"
FILL = "#d9e2ea"


def mixture(q, alpha=0.2, sigma=0.2, means=(-1.0, 1.0)):
    def gauss(m):
        return np.exp(-0.5 * ((q - m) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))

    return alpha * gauss(means[0]) + (1 - alpha) * gauss(means[1])


def main():
    alpha, sigma = 0.2, 0.2
    q = np.linspace(-3, 3, 800)
    dens = mixture(q, alpha=alpha, sigma=sigma)

    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=200)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.fill_between(q, dens, color=FILL, alpha=0.95, linewidth=0)
    ax.plot(q, dens, color=INK, lw=2.2, ls="--")
    ax.set_xlim(-3, 3)
    ax.set_ylim(0, 1.65)
    ax.set_xlabel(r"Position $q$", fontsize=12, color=INK)
    ax.set_ylabel(r"$p(q)$", fontsize=12, color=INK)
    ax.set_title(
        rf"Target: uneven mixture, $\alpha={alpha}$, $\sigma={sigma}$, means $\pm 1$",
        fontsize=12,
        color=INK,
        pad=10,
    )
    ax.text(
        0.02,
        0.92,
        r"$\alpha\,N(-1,0.2^{2})+(1-\alpha)\,N(1,0.2^{2})$",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=11,
        color=MUTED,
    )
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.tick_params(colors=MUTED)
    for spine in ax.spines.values():
        spine.set_color(MUTED)
    fig.tight_layout(pad=0.4)
    fig.savefig(OUT, dpi=220, facecolor=BG, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
