#!/usr/bin/env python3
"""Regenerate moving_mean_lag.gif for the equilibrium slide."""

import pickle
from pathlib import Path

import imageio.v2 as imageio
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams

OUT = Path(__file__).resolve().parent / "moving_mean_lag.gif"
DATA = Path("/Users/reubencohn-gordon/counterdiabatic-hmc/data/naive/gaussian_moving_mean/leapfrog/unweighted.pkl")

bg, fg, muted = "#f7f6f3", "#1c1b19", "#6a6760"
naive_c = "#c45c5c"

rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Avenir Next", "Helvetica Neue", "Helvetica", "Arial"],
        "axes.edgecolor": muted,
        "axes.labelcolor": fg,
        "xtick.color": muted,
        "ytick.color": muted,
        "text.color": fg,
        "figure.facecolor": bg,
        "axes.facecolor": bg,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)

with open(DATA, "rb") as f:
    snap = pickle.load(f)["snapshots"]


def dens_moving(q, lam, sigma=1.0):
    return np.exp(-0.5 * ((q - lam) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


qs_list, lams, times = [], [], []
for qs, lam, t in zip(snap["qs"], snap["lam"], snap["times"]):
    lam = float(np.asarray(lam).ravel()[0])
    if lam > 1 + 1e-6:
        continue
    qs_list.append(np.asarray(qs).ravel())
    lams.append(lam)
    times.append(float(np.asarray(t).ravel()[0]))

n_sub = 8
smooth_qs, smooth_lam = [], []
for i in range(len(qs_list) - 1):
    a = np.sort(qs_list[i])
    b = np.sort(qs_list[i + 1])
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    for k in range(n_sub):
        u = k / n_sub
        smooth_qs.append((1 - u) * a + u * b)
        smooth_lam.append((1 - u) * lams[i] + u * lams[i + 1])
smooth_qs.append(np.sort(qs_list[-1])[: len(smooth_qs[0])])
smooth_lam.append(lams[-1])

q_grid = np.linspace(-4, 6, 500)
bins = np.linspace(-4, 6, 45)
frames = []
for qs, lam in zip(smooth_qs, smooth_lam):
    dens = dens_moving(q_grid, lam)
    fig, ax = plt.subplots(figsize=(6.2, 2.7), dpi=130)
    ax.hist(qs, bins=bins, density=True, color=naive_c, alpha=0.55, label="histogram")
    ax.plot(q_grid, dens, "k--", lw=1.8, label="target")
    ax.set_xlim(-3.5, 4.5)
    ax.set_ylim(0, 0.55)
    ax.set_xlabel("$q$")
    ax.set_ylabel(r"$p(q)$")
    ax.set_title(rf"Naive HMC · moving mean · $\lambda={lam:.2f}$", fontsize=11)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(pad=0.3)
    fig.canvas.draw()
    frames.append(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy())
    plt.close(fig)

imageio.mimsave(OUT, frames, duration=0.22, loop=0)
print(f"wrote {OUT} ({len(frames)} frames, {OUT.stat().st_size} bytes)")
