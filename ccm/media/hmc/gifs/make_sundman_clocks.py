"""Same isokinetic orbit, two clocks.

tau moves at constant speed (Sundman time). t moves with the Hamiltonian
clock: fast on the outer loops, slow near the crossing. One period of each.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "sundman_clocks.gif"
BG = "#f7f6f3"
BLUE = "#3d6aad"
TEAL = "#2a9a93"


def step(x, u, eps):
    x = x + eps * u
    g = x
    gn = np.linalg.norm(g)
    theta = eps * gn
    e = -g / gn
    eu = float(np.dot(e, u))
    sh, ch = np.sinh(theta), np.cosh(theta)
    u = (u + (sh + eu * (ch - 1.0)) * e) / (ch + eu * sh)
    u = u / np.linalg.norm(u)
    return x, u


def orbit(eps=0.025):
    x = np.array([1.8, 0.15])
    u = np.array([-0.2, 1.0])
    u = u / np.linalg.norm(u)
    xs = [x.copy()]
    for _ in range(4000):
        x, u = step(x, u, eps)
        xs.append(x.copy())
        if len(xs) > 80 and np.linalg.norm(x - xs[0]) < 0.05 and abs(u[1]) > 0.9:
            break
    pts = np.asarray(xs)
    # dt ∝ exp(V) dτ, V = ||x||^2 / 2, dτ = eps
    weight = np.exp(0.5 * np.sum(pts**2, axis=1))
    t_cum = np.cumsum(weight)
    t_cum -= t_cum[0]
    tau = np.linspace(0.0, 1.0, len(pts))
    t_frac = t_cum / t_cum[-1]
    return pts, tau, t_frac


def at_fraction(pts, frac, s):
    s = np.clip(s, 0.0, 1.0)
    i = np.searchsorted(frac, s, side="right") - 1
    i = int(np.clip(i, 0, len(pts) - 2))
    span = frac[i + 1] - frac[i]
    a = 0.0 if span <= 0 else (s - frac[i]) / span
    return (1 - a) * pts[i] + a * pts[i + 1]


def main():
    pts, tau, t_frac = orbit()
    n_frames = 48
    fig, ax = plt.subplots(figsize=(2.55, 2.55), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    def animate(frame):
        ax.clear()
        ax.set_facecolor(BG)
        s = frame / (n_frames - 1)
        closed = np.vstack([pts, pts[:1]])
        ax.plot(closed[:, 0], closed[:, 1], color="#b7b2a8", lw=1.6, solid_capstyle="round", zorder=1)
        pt = at_fraction(pts, tau, s)
        pp = at_fraction(pts, t_frac, s)
        ax.plot(pt[0], pt[1], "o", color=TEAL, ms=7, zorder=3)
        ax.plot(pp[0], pp[1], "o", color=BLUE, ms=7, zorder=3)
        ax.set_xlim(-2.15, 2.15)
        ax.set_ylim(-2.15, 2.15)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(
            0.02,
            0.98,
            r"$t$",
            color=BLUE,
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=11,
            fontweight="medium",
        )
        ax.text(
            0.02,
            0.84,
            r"$\tau$",
            color=TEAL,
            transform=ax.transAxes,
            ha="left",
            va="top",
            fontsize=11,
            fontweight="medium",
        )

    fig.subplots_adjust(0, 0, 1, 1)
    anim = animation.FuncAnimation(fig, animate, frames=n_frames, interval=90)
    anim.save(OUT, writer="pillow", dpi=100, savefig_kwargs={"facecolor": BG})
    print(f"Saved: {OUT}  points={len(pts)}")


if __name__ == "__main__":
    main()
