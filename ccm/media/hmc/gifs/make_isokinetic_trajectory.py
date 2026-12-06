"""Three-panel isokinetic animation, matching hmc_trajectory.gif.

2D standard Gaussian. Unit velocity: the direction turns with the force,
the speed stays 1. Panels are deterministic orbit, the same orbit with
partial velocity refresh, and a square of points relaxing to the target.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "isokinetic_trajectory.gif"


def det_step(x, u, eps):
    """Position step, then the exact isokinetic velocity rotation. ||u|| = 1."""
    x = x + eps * u
    g = x  # ∇V for V = ||x||^2 / 2, d = 2 so d - 1 = 1
    gn = np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-8)
    theta = eps * gn
    e = -g / gn
    eu = np.sum(e * u, axis=-1, keepdims=True)
    sh, ch = np.sinh(theta), np.cosh(theta)
    u = (u + (sh + eu * (ch - 1.0)) * e) / (ch + eu * sh)
    u = u / np.linalg.norm(u, axis=-1, keepdims=True)
    return x, u


def refresh(u, nu, rng):
    u = u + nu * rng.normal(size=u.shape)
    return u / np.linalg.norm(u, axis=-1, keepdims=True)


def main():
    eps = 0.08
    substeps = 4
    n_frames = 56
    xlim = (-2.7, 2.7)

    x0 = np.array([[1.8, 0.15]])
    u0 = np.array([[-0.2, 1.0]])
    u0 = u0 / np.linalg.norm(u0)

    def trajectory(nu, seed):
        rng = np.random.default_rng(seed)
        x, u = x0.copy(), u0.copy()
        xs, us = [x.copy()], [u.copy()]
        for _ in range(n_frames - 1):
            for _s in range(substeps):
                x, u = det_step(x, u, eps)
            if nu:
                u = refresh(u, nu, rng)
            xs.append(x.copy())
            us.append(u.copy())
        return np.concatenate(xs, axis=0), np.concatenate(us, axis=0)

    x_det, u_det = trajectory(0.0, 0)
    x_noise, u_noise = trajectory(0.16, 3)

    rng = np.random.default_rng(7)
    n_grid = 11
    grid = np.linspace(1.15, 2.05, n_grid)
    xg, yg = np.meshgrid(grid, grid)
    pts0 = np.stack([xg.ravel(), yg.ravel()], axis=-1)
    direction = u0[0]
    vel = np.tile(direction, (len(pts0), 1))
    pts = pts0.copy()
    cloud = [pts.copy()]
    for _ in range(n_frames - 1):
        for _s in range(substeps):
            pts, vel = det_step(pts, vel, eps)
        vel = refresh(vel, 0.15, rng)
        cloud.append(pts.copy())

    xx = np.linspace(*xlim, 180)
    xx, yy = np.meshgrid(xx, xx)
    potential = 0.5 * (xx**2 + yy**2)
    levels = np.linspace(0.2, 2.4, 8)

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 6.6))
    # Fixed margins + box aspect (not set_aspect('equal')): pillow GIF export
    # ignores bbox_inches='tight', and equal-aspect rescaling clips x-labels.
    fig.subplots_adjust(left=0.06, right=0.99, bottom=0.18, top=0.88, wspace=0.30)

    def draw_path(ax, xs, us, frame, color, title):
        ax.contour(xx, yy, potential, levels=levels, colors="gray", alpha=0.55, linewidths=1)
        ax.plot(xs[: frame + 1, 0], xs[: frame + 1, 1], color=color, linewidth=2, alpha=0.8)
        pos = xs[frame]
        direction = us[frame]
        ax.annotate(
            "",
            xy=pos + 0.45 * direction,
            xytext=pos,
            arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=1.6, mutation_scale=14),
        )
        ax.plot(pos[0], pos[1], "o", color="#c0392b", markersize=10, zorder=3)
        ax.set_xlim(*xlim)
        ax.set_ylim(*xlim)
        ax.set_title(title)
        ax.set_xlabel(r"$q_1$")
        ax.set_ylabel(r"$q_2$")
        ax.grid(True, alpha=0.3)
        ax.set_box_aspect(1)

    def animate(frame):
        ax1.clear()
        ax2.clear()
        ax3.clear()
        draw_path(ax1, x_det, u_det, frame, "#3d6aad", f"Isokinetic — step {frame}")
        draw_path(ax2, x_noise, u_noise, frame, "#c4782e", f"Isokinetic + noise — step {frame}")

        ax3.contour(xx, yy, potential, levels=levels, colors="gray", alpha=0.4, linewidths=1)
        ax3.plot(
            pts0[:, 0],
            pts0[:, 1],
            "o",
            color="#9bb7d4",
            markersize=3.5,
            alpha=0.55,
            label="initial square",
        )
        ax3.plot(
            cloud[frame][:, 0],
            cloud[frame][:, 1],
            "o",
            color="#c0392b",
            markersize=4.0,
            alpha=0.8,
            label="current",
        )
        ax3.set_xlim(*xlim)
        ax3.set_ylim(*xlim)
        ax3.set_title("Noisy isokinetic → stationary")
        ax3.set_xlabel(r"$q_1$")
        ax3.set_ylabel(r"$q_2$")
        ax3.legend(loc="upper right", fontsize=8, framealpha=0.9)
        ax3.grid(True, alpha=0.3)
        ax3.set_box_aspect(1)
        fig.subplots_adjust(left=0.06, right=0.99, bottom=0.18, top=0.88, wspace=0.30)

    anim = animation.FuncAnimation(fig, animate, frames=n_frames, interval=120)
    anim.save(OUT, writer="pillow", dpi=110)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()
