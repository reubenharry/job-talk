#!/usr/bin/env python3
"""GIFs for the moving-mean equilibrium / counterdiabatic slides.

Simulates leapfrog Hamiltonian dynamics throughout (no quantile morphing,
no overdamped catch-up hack).

Produces:
  - moving_mean_target.gif  — black dotted target only (λ: 0→1, then linger)
  - moving_mean_lag.gif     — target + naive histogram
  - moving_mean.gif         — stacked naive over counterdiabatic (synced)
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import rcParams
from PIL import Image

OUT_DIR = Path(__file__).resolve().parent

bg, fg, muted = "#f7f6f3", "#1c1b19", "#6a6760"
naive_c, cd_c = "#c45c5c", "#3d6aad"

# Animation timing (screen seconds) — snappy, close to the earlier talk GIFs
FRAME_DT = 0.10
LINGER_S = 1.5  # hold at λ=1

# Physics: λ(t)=t on [0,1], then hold. Slide text: V=½(q-λ)², λ(t)=t.
T_MOVE = 1.0
T_HOLD = 0.45  # physical time after λ freezes — show catch-up *begin*, not finish
N_PARTICLES = 4000
EPS = 0.05  # leapfrog step
N_FRAMES_MOVE = 20
N_FRAMES_HOLD = max(1, int(round(LINGER_S / FRAME_DT)))

Q_GRID = np.linspace(-4, 6, 500)
BINS = np.linspace(-4, 6, 45)
XLIM = (-3.5, 4.5)
YLIM = (0, 0.55)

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


def dens_moving(q, lam, sigma=1.0):
    return np.exp(-0.5 * ((q - lam) / sigma) ** 2) / (sigma * np.sqrt(2 * np.pi))


def leapfrog_naive(q, p, lam, eps):
    """One leapfrog step of H = p²/2 + (q-λ)²/2."""
    p = p - 0.5 * eps * (q - lam)
    q = q + eps * p
    p = p - 0.5 * eps * (q - lam)
    return q, p


def leapfrog_cd(q, p, lam, lam_dot, eps):
    """Leapfrog for H_c = H + λ̇ A with A=p: dq/dt = p+λ̇, dp/dt = -(q-λ)."""
    p = p - 0.5 * eps * (q - lam)
    q = q + eps * (p + lam_dot)
    p = p - 0.5 * eps * (q - lam)
    return q, p


def schedule(t: float) -> tuple[float, float]:
    """Return (λ(t), λ̇(t)) with λ(t)=t until 1, then held."""
    if t < T_MOVE:
        return float(t), 1.0
    return 1.0, 0.0


def integrate_to(q, p, t, t_target, kind: str):
    """Leapfrog from t to t_target in steps of size ≤ EPS."""
    while t + 1e-15 < t_target:
        t_next = min(t + EPS, t_target)
        dt = t_next - t
        lam, lam_dot = schedule(t_next)  # V_next, as in make_leapfrog_step
        if kind == "naive":
            q, p = leapfrog_naive(q, p, lam, dt)
        else:
            q, p = leapfrog_cd(q, p, lam, lam_dot, dt)
        t = t_next
    return q, p, t


def simulate(kind: str = "naive", seed: int = 0):
    """Integrate from t=0 through move+hold; return (qs_frames, lams) at frame times."""
    rng = np.random.default_rng(seed)
    q = rng.normal(0.0, 1.0, size=N_PARTICLES)
    p = rng.normal(0.0, 1.0, size=N_PARTICLES)

    t_frames = np.concatenate(
        [
            np.linspace(0.0, T_MOVE, N_FRAMES_MOVE, endpoint=True),
            np.linspace(T_MOVE, T_MOVE + T_HOLD, N_FRAMES_HOLD + 1, endpoint=True)[1:],
        ]
    )

    qs_frames, lams = [], []
    t = 0.0
    for t_target in t_frames:
        q, p, t = integrate_to(q, p, t, float(t_target), kind)
        lam, _ = schedule(float(t_target))
        qs_frames.append(q.copy())
        lams.append(lam)

    return qs_frames, lams


def render_single(qs, lam, *, show_hist: bool, color=naive_c, title: str):
    dens = dens_moving(Q_GRID, lam)
    fig, ax = plt.subplots(figsize=(6.2, 2.7), dpi=130)
    if show_hist and qs is not None:
        ax.hist(qs, bins=BINS, density=True, color=color, alpha=0.55, label="histogram")
    ax.plot(Q_GRID, dens, "k--", lw=1.8, label="target")
    ax.set_xlim(*XLIM)
    ax.set_ylim(*YLIM)
    ax.set_xlabel("$q$")
    ax.set_ylabel(r"$p(q)$")
    ax.set_title(title, fontsize=11)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(pad=0.3)
    fig.canvas.draw()
    frame = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return frame


def render_stack(qs_n, qs_c, lam):
    dens = dens_moving(Q_GRID, lam)
    fig, axes = plt.subplots(2, 1, figsize=(6.2, 4.4), dpi=130, sharex=True)
    for ax, qs, color, label in [
        (axes[0], qs_n, naive_c, "Naive"),
        (axes[1], qs_c, cd_c, "Counterdiabatic"),
    ]:
        ax.hist(qs, bins=BINS, density=True, color=color, alpha=0.55, label="histogram")
        ax.plot(Q_GRID, dens, "k--", lw=1.8, label="target")
        ax.set_xlim(*XLIM)
        ax.set_ylim(*YLIM)
        ax.set_ylabel(r"$p(q)$")
        ax.set_title(label, fontsize=11)
        ax.legend(frameon=False, fontsize=8, loc="upper right")
    axes[1].set_xlabel("$q$")
    fig.suptitle(rf"Moving mean · $\lambda={lam:.2f}$", fontsize=11, y=0.995)
    fig.tight_layout(pad=0.35, rect=(0, 0, 1, 0.97))
    fig.canvas.draw()
    frame = np.asarray(fig.canvas.buffer_rgba())[..., :3].copy()
    plt.close(fig)
    return frame


def save_gif(path: Path, frames, durations):
    imgs = [Image.fromarray(f) for f in frames]
    durs_ms = [max(20, int(round(1000 * d))) for d in durations]
    imgs[0].save(
        path,
        save_all=True,
        append_images=imgs[1:],
        duration=durs_ms,
        loop=0,
        optimize=False,
        disposal=2,
    )
    print(
        f"wrote {path.name} ({len(frames)} frames, "
        f"{sum(durs_ms)/1000:.1f}s, {path.stat().st_size} bytes)"
    )


def frame_durations(lams):
    """Uniform frame timing; linger is already extra hold frames at λ=1."""
    return [FRAME_DT] * len(lams)


def main():
    naive_qs, naive_lams = simulate("naive", seed=0)
    cd_qs, cd_lams = simulate("cd", seed=0)

    means = [float(np.mean(q)) for q in naive_qs]
    print(
        "naive mean q: start={:.3f}, at λ=1={:.3f}, end={:.3f}".format(
            means[0],
            means[N_FRAMES_MOVE - 1],
            means[-1],
        )
    )
    print(
        "cd    mean q: start={:.3f}, at λ=1={:.3f}, end={:.3f}".format(
            float(np.mean(cd_qs[0])),
            float(np.mean(cd_qs[N_FRAMES_MOVE - 1])),
            float(np.mean(cd_qs[-1])),
        )
    )

    # --- 1) target-only ---
    # Show move, then hold last frame (no fake particle dynamics needed)
    move_lams = naive_lams[:N_FRAMES_MOVE]
    frames, durs = [], []
    for lam in move_lams:
        frames.append(
            render_single(
                None,
                lam,
                show_hist=False,
                title=rf"Moving mean · $\lambda={lam:.2f}$",
            )
        )
        durs.append(FRAME_DT)
    durs[-1] = FRAME_DT + LINGER_S
    save_gif(OUT_DIR / "moving_mean_target.gif", frames, durs)

    # --- 2) naive lag (full leapfrog trajectory) ---
    frames, durs = [], []
    for qs, lam in zip(naive_qs, naive_lams):
        frames.append(
            render_single(
                qs,
                lam,
                show_hist=True,
                color=naive_c,
                title=rf"Naive HMC · moving mean · $\lambda={lam:.2f}$",
            )
        )
        durs.append(FRAME_DT)
    save_gif(OUT_DIR / "moving_mean_lag.gif", frames, durs)

    # --- 3) stacked naive / CD ---
    frames, durs = [], []
    for qs_n, qs_c, lam in zip(naive_qs, cd_qs, naive_lams):
        frames.append(render_stack(qs_n, qs_c, lam))
        durs.append(FRAME_DT)
    save_gif(OUT_DIR / "moving_mean.gif", frames, durs)


if __name__ == "__main__":
    main()
