"""
Kinematics demos for 02_Robotics-Core/Kinematics (figures saved to ../images).

  kin_01_frames.png           composing transforms: world -> base -> end-effector
  kin_02_fk_2link.png         forward kinematics of a 2-link planar arm + workspace
  kin_03_ik_two_solutions.png analytic IK: elbow-up / elbow-down, unreachable target
  kin_04_jacobian_ellipses.png manipulability ellipses, singularity
  kin_05_numeric_ik.png       numerical IK: pseudo-inverse vs damped least squares (DLS)
  kin_06_diff_drive.png       differential-drive (AMR) kinematics for different wheel speeds

Usage (Ubuntu, repo root):
    ./tools/setup_linux.sh       # once
    .venv/bin/python 02_Robotics-Core/Kinematics/scripts/kinematics_demos.py
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3})
L1, L2 = 0.5, 0.4  # link lengths [m]


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


def T2(theta, x, y):
    """2D homogeneous transform."""
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, -s, x], [s, c, y], [0, 0, 1]])


def draw_frame(ax, T, name, scale=0.25, color="k"):
    o = T[:2, 2]
    ax.arrow(*o, *(T[:2, 0] * scale), head_width=0.03, color="r", length_includes_head=True)
    ax.arrow(*o, *(T[:2, 1] * scale), head_width=0.03, color="g", length_includes_head=True)
    ax.text(o[0] - 0.08, o[1] - 0.1, name, color=color, fontsize=10)


def fk(q1, q2):
    x1, y1 = L1 * np.cos(q1), L1 * np.sin(q1)
    x2, y2 = x1 + L2 * np.cos(q1 + q2), y1 + L2 * np.sin(q1 + q2)
    return np.array([[0, 0], [x1, y1], [x2, y2]])


def jac(q1, q2):
    return np.array([
        [-L1 * np.sin(q1) - L2 * np.sin(q1 + q2), -L2 * np.sin(q1 + q2)],
        [L1 * np.cos(q1) + L2 * np.cos(q1 + q2), L2 * np.cos(q1 + q2)],
    ])


def ik_analytic(x, y, elbow_up=True):
    c2 = (x * x + y * y - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    if abs(c2) > 1 + 1e-9:
        return None
    c2 = float(np.clip(c2, -1.0, 1.0))
    s2 = np.sqrt(1 - c2 * c2) * (-1 if elbow_up else 1)
    q2 = np.arctan2(s2, c2)
    q1 = np.arctan2(y, x) - np.arctan2(L2 * s2, L1 + L2 * c2)
    return q1, q2


# 1. frames ------------------------------------------------------------------------------
T_wb = T2(np.radians(30), 1.0, 0.5)   # robot base in world
T_be = T2(np.radians(45), 0.6, 0.2)   # end-effector in base
T_we = T_wb @ T_be
fig, ax = plt.subplots(figsize=(7, 5.5))
draw_frame(ax, np.eye(3), "{W} world")
draw_frame(ax, T_wb, "{B} base")
draw_frame(ax, T_we, "{E} end-effector")
ax.plot([0, T_wb[0, 2]], [0, T_wb[1, 2]], "k:", lw=1)
ax.plot([T_wb[0, 2], T_we[0, 2]], [T_wb[1, 2], T_we[1, 2]], "k:", lw=1)
p_e_in_b = np.array([0.6, 0.2, 1])
txt = (f"T_WE = T_WB · T_BE\n"
       f"base in world: (1.0, 0.5), 30°\n"
       f"EE in base: (0.6, 0.2), 45°\n"
       f"=> EE in world: ({T_we[0,2]:.3f}, {T_we[1,2]:.3f}), {np.degrees(np.arctan2(T_we[1,0], T_we[0,0])):.0f}°")
ax.text(-0.15, 1.45, txt, fontsize=9, family="monospace", bbox=dict(fc="white", ec="gray"))
ax.set(xlim=(-0.3, 2.0), ylim=(-0.3, 2.0), aspect="equal", title="Chaining coordinate frames (red = x, green = y)")
save(fig, "kin_01_frames.png")

# 2. FK of a 2-link arm ------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(12, 5))
q = np.radians([30, 45])
P = fk(*q)
ax = axs[0]
ax.plot(P[:, 0], P[:, 1], "-o", lw=4, ms=8, c="#1f77b4")
ax.annotate(f"θ1 = 30°", (0.05, 0.02))
ax.annotate(f"θ2 = 45°", (P[1, 0] + 0.03, P[1, 1] - 0.05))
ax.annotate(f"EE = ({P[2,0]:.3f}, {P[2,1]:.3f})", P[2], xytext=(P[2, 0] - 0.35, P[2, 1] + 0.12),
            arrowprops=dict(arrowstyle="->"))
ax.set(xlim=(-0.2, 1.0), ylim=(-0.2, 1.0), aspect="equal", title=f"FK: L1={L1} m, L2={L2} m")
ax = axs[1]
qs = np.radians(np.linspace(-150, 150, 61))
pts = np.array([fk(a, b)[2] for a in np.radians(np.linspace(-180, 180, 121)) for b in qs])
ax.scatter(pts[:, 0], pts[:, 1], s=1, c="#888")
ax.add_patch(Circle((0, 0), L1 + L2, fill=False, ec="g", lw=2, label=f"outer limit L1+L2 = {L1+L2} m"))
r_in = np.sqrt(L1**2 + L2**2 + 2 * L1 * L2 * np.cos(np.radians(150)))
ax.add_patch(Circle((0, 0), r_in, fill=False, ec="r", lw=2, label=f"inner limit with |θ2|≤150°: {r_in:.3f} m (|L1-L2|={abs(L1-L2):.1f} m if θ2 could reach 180°)"))
ax.set(xlim=(-1, 1), ylim=(-1, 1), aspect="equal", title="Workspace (joint 2 limited to ±150°)")
ax.legend(loc="lower right", fontsize=8)
save(fig, "kin_02_fk_2link.png")

# 3. analytic IK -------------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(12, 5))
target = np.array([0.6, 0.3])
ax = axs[0]
for up, col in [(True, "#1f77b4"), (False, "#ff7f0e")]:
    q1, q2 = ik_analytic(*target, elbow_up=up)
    P = fk(q1, q2)
    ax.plot(P[:, 0], P[:, 1], "-o", lw=4, ms=7, c=col,
            label=f"{'elbow-up  ' if up else 'elbow-down'}: θ1={np.degrees(q1):6.1f}°, θ2={np.degrees(q2):6.1f}°")
ax.plot(*target, "k*", ms=15, label="target (0.6, 0.3)")
ax.set(xlim=(-0.2, 1.0), ylim=(-0.4, 0.8), aspect="equal", title="Same target, two IK solutions")
ax.legend(fontsize=8, loc="lower left")
ax = axs[1]
far = np.array([1.0, 0.4])
d = far / np.linalg.norm(far) * (L1 + L2)
q1, q2 = ik_analytic(*d)
P = fk(q1, q2)
ax.plot(P[:, 0], P[:, 1], "-o", lw=4, ms=7, c="gray", label="closest reachable (arm fully stretched)")
ax.plot(*far, "rx", ms=14, mew=3, label=f"target (1.0, 0.4): |p|={np.linalg.norm(far):.2f} m > {L1+L2} m")
ax.add_patch(Circle((0, 0), L1 + L2, fill=False, ec="g", ls="--"))
ax.set(xlim=(-0.2, 1.2), ylim=(-0.4, 0.8), aspect="equal", title="Unreachable target: no IK solution")
ax.legend(fontsize=8, loc="lower left")
save(fig, "kin_03_ik_two_solutions.png")

# 4. Jacobian ellipses -------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 6))
for q2d, col in [(90, "#1f77b4"), (45, "#2ca02c"), (15, "#ff7f0e"), (2, "#d62728")]:
    q = (np.radians(20), np.radians(q2d))
    P = fk(*q)
    J = jac(*q)
    U, S, _ = np.linalg.svd(J)
    w = np.sqrt(np.linalg.det(J @ J.T))
    ax.plot(P[:, 0], P[:, 1], "-o", c=col, lw=2.5, ms=5)
    ang = np.degrees(np.arctan2(U[1, 0], U[0, 0]))
    ax.add_patch(Ellipse(P[2], 2 * S[0] * 0.25, 2 * S[1] * 0.25, angle=ang, fc=col, alpha=0.25, ec=col))
    ax.text(P[2, 0] + 0.02, P[2, 1] + 0.05, f"θ2={q2d}°\nw={w:.3f}", color=col, fontsize=8)
ax.set(xlim=(-0.1, 1.1), ylim=(-0.1, 0.9), aspect="equal",
       title="Manipulability ellipses (EE velocity for unit joint speed)\nθ2 → 0: arm stretched, ellipse collapses = singularity")
save(fig, "kin_04_jacobian_ellipses.png")

# 5. numerical IK ------------------------------------------------------------------------
def numeric_ik(target, q0, method, lam=0.05, iters=60, alpha=1.0):
    q = np.array(q0, float)
    errs, path = [], []
    for _ in range(iters):
        p = fk(*q)[2]
        e = target - p
        errs.append(np.linalg.norm(e))
        path.append(p)
        J = jac(*q)
        if method == "pinv":
            dq = np.linalg.pinv(J) @ e
        else:  # damped least squares
            dq = J.T @ np.linalg.solve(J @ J.T + lam ** 2 * np.eye(2), e)
        dq = np.clip(dq, -0.5, 0.5)  # step limit for safety
        q = q + alpha * dq
    return np.array(errs), np.array(path)


fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
cases = [("reachable (0.6, 0.3)", np.array([0.6, 0.3])), ("just out of reach (0.95, 0.05)", np.array([0.95, 0.05]))]
for (name, tgt), ls in zip(cases, ["-", "--"]):
    for method, col in [("pinv", "#d62728"), ("dls", "#1f77b4")]:
        errs, path = numeric_ik(tgt, np.radians([10, 30]), method)
        axs[0].semilogy(errs + 1e-9, ls, c=col, label=f"{method.upper()} – {name}")
        axs[1].plot(path[:, 0], path[:, 1], ls, c=col, marker=".", ms=3, label=f"{method.upper()} – {name}")
    axs[1].plot(*tgt, "k*", ms=12)
axs[0].set(xlabel="iteration", ylabel="position error [m]", title="Convergence")
axs[0].legend(fontsize=8)
axs[1].add_patch(Circle((0, 0), L1 + L2, fill=False, ec="g", ls=":"))
axs[1].set(xlim=(0, 1.0), ylim=(-0.3, 0.7), aspect="equal", title="End-effector path during iterations")
axs[1].legend(fontsize=7, loc="upper left")
save(fig, "kin_05_numeric_ik.png")

# 6. differential drive ------------------------------------------------------------------
R_W, B_W = 0.1, 0.5  # wheel radius, wheel separation [m]
fig, ax = plt.subplots(figsize=(8, 6))
for (wl, wr), col in [((5, 5), "#1f77b4"), ((4, 6), "#2ca02c"), ((2, 6), "#ff7f0e"), ((-3, 3), "#d62728")]:
    v = R_W * (wr + wl) / 2
    w = R_W * (wr - wl) / B_W
    x, y, th = 0.0, 0.0, 0.0
    xs, ys = [x], [y]
    for _ in range(300):
        x += v * np.cos(th) * 0.01
        y += v * np.sin(th) * 0.01
        th += w * 0.01
        xs.append(x)
        ys.append(y)
    lbl = f"ωL={wl}, ωR={wr} rad/s → v={v:.2f} m/s, ω={w:.2f} rad/s"
    if abs(w) > 1e-9 and abs(v) > 1e-9:
        lbl += f", R={v / w:.2f} m"
    ax.plot(xs, ys, c=col, lw=2, label=lbl)
    ax.plot(xs[-1], ys[-1], "o", c=col)
ax.set(aspect="equal", xlabel="x [m]", ylabel="y [m]", title=f"Differential drive, 3 s (wheel r={R_W} m, track b={B_W} m)")
ax.legend(fontsize=8, loc="upper left")
save(fig, "kin_06_diff_drive.png")
