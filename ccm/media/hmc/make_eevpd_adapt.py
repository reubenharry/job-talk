#!/usr/bin/env python3
"""GIF: adaptive step size with cumulative-average EEVPD (talk slide)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams
from PIL import Image

OUT = Path(__file__).resolve().parent / "eevpd_adapt.gif"

bg, fg, muted = "#f7f6f3", "#1c1b19", "#6a6760"
eps_c = "#3d6aad"
eevpd_c = "#2a9a93"
target_c = "#6a6760"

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


def leapfrog(x, u, eps):
    """Velocity Verlet on isotropic Gaussian; returns (x', u', ΔH)."""
    H0 = 0.5 * np.dot(u, u) + 0.5 * np.dot(x, x)
    u_h = u - 0.5 * eps * x
    x_n = x + eps * u_h
    u_n = u_h - 0.5 * eps * x_n
    H1 = 0.5 * np.dot(u_n, u_n) + 0.5 * np.dot(x_n, x_n)
    return x_n, u_n, H1 - H0


def run_adaptation(
    d=36,
    n_steps=160,
    eps0=1.8,
    alpha=3e-3,
    n_forget=50,
    n_display=25,
    sigma_xi=1.5,
    seed=2,
):
    """
    Algorithm 1 (Robnik, Cohn-Gordon, Seljak, App. E).

    Display EEVPD is a shorter forgetting cumulative average of (ΔH)²/d
    so the GIF visibly locks onto the target.
    """
    rng = np.random.default_rng(seed)
    gamma = (n_forget - 1) / (n_forget + 1)
    gamma_disp = (n_display - 1) / (n_display + 1)

    x = rng.normal(size=d)
    u = rng.normal(size=d)
    eps = float(eps0)

    A = 0.0
    B = 0.0
    C = 0.0
    W = 0.0

    eps_hist = []
    dH2_d_hist = []
    eevpd_hist = []

    for step in range(n_steps):
        u = rng.normal(size=d)
        x, u, dH = leapfrog(x, u, eps)
        dH2_d = (dH * dH) / d

        xi = dH2_d / (alpha * (eps**6) + 1e-30)
        xi = float(np.clip(xi, 1e-12, 1e12))
        w = float(np.exp(-0.5 * (np.log(xi) ** 2) / (sigma_xi**2)))

        A = A * gamma + xi * w
        B = B * gamma + w
        eps = float(np.clip((A / max(B, 1e-30)) ** (-1.0 / 6.0), 1e-4, 2.5))

        # Skip the first chaotic step in the displayed cumulative average
        if step >= 1:
            C = gamma_disp * C + dH2_d
            W = gamma_disp * W + 1.0
            eevpd_hat = C / max(W, 1e-30)
        else:
            eevpd_hat = dH2_d

        eps_hist.append(eps)
        dH2_d_hist.append(dH2_d)
        eevpd_hist.append(eevpd_hat)

    return (
        np.asarray(eps_hist),
        np.asarray(dH2_d_hist),
        np.asarray(eevpd_hist),
        alpha,
    )


def make_gif(d=36, alpha=3e-3):
    eps, dH2_d, eevpd, alpha = run_adaptation(d=d, alpha=alpha)
    n = len(eps)
    steps = np.arange(1, n + 1)

    frame_idx = np.unique(
        np.concatenate([np.arange(1, 30), np.arange(30, n + 1, 2), [n]])
    )
    frame_idx = frame_idx[frame_idx <= n]

    eps_ymax = 2.05
    eevpd_ymin = 1e-5
    eevpd_ymax = 1.0

    frames = []
    for t in frame_idx:
        fig, (ax1, ax2) = plt.subplots(
            2,
            1,
            figsize=(7.0, 4.4),
            dpi=120,
            sharex=True,
            gridspec_kw={"height_ratios": [1.0, 1.15]},
        )

        s = steps[:t]
        ax1.plot(s, eps[:t], color=eps_c, lw=2.2)
        ax1.scatter([s[-1]], [eps[t - 1]], color=eps_c, s=32, zorder=3)
        ax1.set_ylim(0, eps_ymax)
        ax1.set_ylabel(r"$\varepsilon$", fontsize=13)
        ax1.set_xlim(0, n)
        ax1.text(
            0.98,
            0.90,
            rf"$\varepsilon={eps[t-1]:.3f}$",
            transform=ax1.transAxes,
            ha="right",
            va="top",
            fontsize=11,
            color=eps_c,
        )

        inst = np.clip(dH2_d[:t], eevpd_ymin, eevpd_ymax * 0.99)
        cum = np.clip(eevpd[:t], eevpd_ymin, eevpd_ymax * 0.99)
        ax2.scatter(s, inst, s=11, color=eevpd_c, alpha=0.25, linewidths=0, zorder=1)
        ax2.plot(s, cum, color=eevpd_c, lw=2.4, zorder=2, label="cumulative avg")
        ax2.axhline(
            alpha,
            color=target_c,
            lw=1.5,
            alpha=0.9,
            label=rf"target $\alpha={alpha:g}$",
        )
        ax2.set_yscale("log")
        ax2.set_ylim(eevpd_ymin, eevpd_ymax)
        ax2.set_ylabel(r"EEVPD $\approx (\Delta H)^{2}/d$", fontsize=11)
        ax2.set_xlabel("step", fontsize=12)
        ax2.legend(frameon=False, fontsize=9, loc="upper right")

        fig.subplots_adjust(left=0.12, right=0.98, top=0.90, bottom=0.12, hspace=0.08)
        fig.suptitle(
            rf"Isotropic Gaussian ($d={d}$): adapt $\varepsilon$ to EEVPD $= {alpha:g}$",
            fontsize=12,
            color=fg,
            y=0.98,
        )
        fig.canvas.draw()
        rgba = np.asarray(fig.canvas.buffer_rgba())
        frames.append(Image.fromarray(rgba[..., :3].copy()))
        plt.close(fig)

    frames[0].save(
        OUT,
        save_all=True,
        append_images=frames[1:],
        duration=70,
        loop=0,
    )
    print(f"wrote {OUT} ({len(frames)} frames, {OUT.stat().st_size / 1024:.0f} KB)")
    print(
        f"final ε={eps[-1]:.4f}, final EEVPD≈{eevpd[-1]:.2e}, "
        f"median late (ΔH)²/d={np.median(dH2_d[-40:]):.2e}, target={alpha:g}"
    )


if __name__ == "__main__":
    make_gif()
