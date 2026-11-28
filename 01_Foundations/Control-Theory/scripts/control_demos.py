"""
Control theory demos for the notes in 01_Foundations/Control-Theory.

Generates figures (PNG) into ../images :
  01_open_vs_closed_loop.png   open-loop vs feedback under a disturbance
  02_pid_gains.png             P / PD / PID step responses of a robot joint
  03_pid_tuning_grid.png       effect of Kp and Kd separately
  04_integral_windup.png       windup with actuator saturation vs anti-windup
  05_stability_poles.png       pole locations vs step responses (2nd order)
  06_sampling_delay.png        same PD gains, different control rates / delays
  07_lqr_cartpole.png          LQR balancing a cart-pole, two Q/R choices
  08_mpc_vs_lqr.png            MPC with input/velocity limits vs saturated LQR

Usage (Ubuntu):
    ./tools/setup_linux.sh                                   # once, from repo root
    .venv/bin/python 01_Foundations/Control-Theory/scripts/control_demos.py
Requires: numpy, scipy, matplotlib
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import solve_continuous_are, solve_discrete_are
from scipy.optimize import minimize

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight")
    plt.close(fig)
    print("saved", name)


# ---------------------------------------------------------------------------------------
# Plant used in most demos: a single robot joint  J*qdd + b*qd = tau + disturbance
# ---------------------------------------------------------------------------------------
J, B_FRIC = 0.5, 0.2  # inertia [kg m^2], viscous friction [N m s/rad]


def sim_joint(controller, T=3.0, dt=0.001, q0=0.0, dist=None, tau_max=None, ctrl_dt=None, delay=0.0):
    """Simulate the joint with a controller(t, q, qd, ref, state) -> tau. Returns t, q, tau."""
    n = int(T / dt)
    t = np.arange(n) * dt
    q, qd = q0, 0.0
    qs, taus = np.zeros(n), np.zeros(n)
    state = {"i": 0.0}
    tau_hold, next_ctrl = 0.0, 0.0
    hist = []  # for measurement delay
    ctrl_dt = ctrl_dt or dt
    for k in range(n):
        hist.append((q, qd))
        lag = int(delay / dt)
        qm, qdm = hist[max(0, len(hist) - 1 - lag)]
        if t[k] >= next_ctrl - 1e-12:
            tau_hold = controller(t[k], qm, qdm, 1.0, state, ctrl_dt)
            if tau_max is not None:
                tau_hold = float(np.clip(tau_hold, -tau_max, tau_max))
            next_ctrl += ctrl_dt
        d = dist(t[k]) if dist else 0.0
        qdd = (tau_hold + d - B_FRIC * qd) / J
        qd += qdd * dt
        q += qd * dt
        qs[k], taus[k] = q, tau_hold
    return t, qs, taus


def pid(kp, ki=0.0, kd=0.0, anti_windup=False, tau_max=None):
    def c(t, q, qd, ref, s, dt):
        e = ref - q
        u_unsat = kp * e + ki * s["i"] - kd * qd  # derivative on measurement (no derivative kick)
        if anti_windup and tau_max is not None and abs(u_unsat) >= tau_max and np.sign(e) == np.sign(u_unsat):
            pass  # conditional integration: stop integrating while saturated
        else:
            s["i"] += e * dt
        return kp * e + ki * s["i"] - kd * qd

    return c


def gravity_like(t):  # constant load torque (e.g. gravity on the link) that P control cannot remove
    return -2.0 if t > 0 else 0.0


# 1. open loop vs closed loop ------------------------------------------------------------
T_ACC = 0.5  # plan: accelerate for 0.5 s, brake until the joint stops, then zero torque


def plan_brake(amp, dt=0.001):
    """Simulate the nominal plant offline: return (stop_time, final_position) of the plan."""
    q, qd, t = 0.0, 0.0, 0.0
    while True:
        tau = amp if t < T_ACC else -amp
        qd += (tau - B_FRIC * qd) / J * dt
        q += qd * dt
        t += dt
        if t > T_ACC and qd <= 0:
            return t, q


lo, hi = 0.1, 20.0
for _ in range(50):  # choose amplitude so the planned motion stops exactly at 1 rad
    amp = 0.5 * (lo + hi)
    t_stop, q_end = plan_brake(amp)
    lo, hi = (amp, hi) if q_end < 1.0 else (lo, amp)


def open_loop(t, q, qd, ref, s, dt):  # replays the plan, never looks at q
    return amp if t < T_ACC else (-amp if t < t_stop else 0.0)

t, q_ol0, _ = sim_joint(open_loop, T=3)
_, q_ol1, _ = sim_joint(open_loop, T=3, dist=lambda t: -1.0 if t > 1.5 else 0.0)
_, q_cl1, _ = sim_joint(pid(40, 0, 8), T=3, dist=lambda t: -1.0 if t > 1.5 else 0.0)
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(t, q_ol0, label="open loop, no disturbance")
ax.plot(t, q_ol1, label="open loop, push at t=1.5 s")
ax.plot(t, q_cl1, label="feedback (PD), push at t=1.5 s", lw=2)
ax.axhline(1, ls="--", c="k", lw=1, label="target")
ax.axvline(1.5, c="gray", lw=0.8)
ax.set(xlabel="time [s]", ylabel="joint angle [rad]", title="Open loop vs closed loop (feedback)")
ax.legend()
save(fig, "01_open_vs_closed_loop.png")

# 2. P / PD / PID ------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.2))
for lbl, c in [("P  (Kp=40)", pid(40)), ("PD (Kp=40, Kd=8)", pid(40, 0, 8)), ("PID (Kp=40, Ki=60, Kd=8)", pid(40, 60, 8))]:
    t, qq, _ = sim_joint(c, T=3, dist=gravity_like)
    ax.plot(t, qq, label=lbl, lw=2 if "PID" in lbl else 1.5)
ax.axhline(1, ls="--", c="k", lw=1)
ax.annotate("PD: steady-state error\n(load torque 2 N·m)", xy=(2.6, 0.95), xytext=(1.9, 0.6), arrowprops=dict(arrowstyle="->"))
ax.set(xlabel="time [s]", ylabel="joint angle [rad]", title="Step response of a joint with constant load: P vs PD vs PID")
ax.legend()
save(fig, "02_pid_gains.png")

# 3. tuning grid -------------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(12, 4))
for kp in [10, 40, 160]:
    t, qq, _ = sim_joint(pid(kp, 0, 4), T=2)
    axs[0].plot(t, qq, label=f"Kp={kp}")
axs[0].set(title="Increase Kp (Kd=4): faster but more overshoot", xlabel="time [s]", ylabel="angle [rad]")
for kd in [1, 6, 25]:
    t, qq, _ = sim_joint(pid(40, 0, kd), T=2)
    axs[1].plot(t, qq, label=f"Kd={kd}")
axs[1].set(title="Increase Kd (Kp=40): less overshoot, slower if too big", xlabel="time [s]")
for a in axs:
    a.axhline(1, ls="--", c="k", lw=1)
    a.legend()
save(fig, "03_pid_tuning_grid.png")

# 4. integral windup ---------------------------------------------------------------------
TM = 4.0
fig, axs = plt.subplots(2, 1, figsize=(8, 5.5), sharex=True)
for lbl, c in [("PID, no anti-windup", pid(40, 80, 6, False, TM)), ("PID + anti-windup", pid(40, 80, 6, True, TM))]:
    t, qq, tt = sim_joint(c, T=4, tau_max=TM, dist=gravity_like)
    axs[0].plot(t, qq, label=lbl)
    axs[1].plot(t, tt, label=lbl)
axs[0].axhline(1, ls="--", c="k", lw=1)
axs[0].set(ylabel="angle [rad]", title=f"Integral windup with torque limit ±{TM} N·m")
axs[1].axhline(TM, c="r", ls=":", lw=1)
axs[1].axhline(-TM, c="r", ls=":", lw=1)
axs[1].set(xlabel="time [s]", ylabel="torque [N·m]")
axs[0].legend()
save(fig, "04_integral_windup.png")

# 5. stability: poles vs response ------------------------------------------------------
cases = [
    ("stable, overdamped (ζ=1.5)", 1.5),
    ("stable, underdamped (ζ=0.2)", 0.2),
    ("marginal (ζ=0)", 0.0),
    ("unstable (ζ=-0.1)", -0.1),
]
fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
tt = np.linspace(0, 12, 1200)
for (lbl, zeta) in cases:
    wn = 2.0
    # 2nd order system: x'' + 2 zeta wn x' + wn^2 x = wn^2 u
    A = np.array([[0, 1], [-wn ** 2, -2 * zeta * wn]])
    Bm = np.array([0, wn ** 2])
    poles = np.linalg.eigvals(A)
    x = np.zeros(2)
    ys = []
    dt = tt[1] - tt[0]
    for _ in tt:  # semi-implicit Euler keeps the marginal case from drifting
        x[1] += dt * (A[1] @ x + Bm[1])
        x[0] += dt * x[1]
        ys.append(x[0])
    line, = axs[1].plot(tt, ys, label=lbl)
    axs[0].scatter(poles.real, poles.imag, s=60, color=line.get_color(), marker="x", label=lbl)
axs[0].axvline(0, c="k", lw=1)
axs[0].fill_betweenx([-3, 3], 0, 1, color="red", alpha=0.08)
axs[0].text(0.15, 2.4, "unstable\nregion", color="red")
axs[0].set(xlim=(-3.5, 1), ylim=(-3, 3), xlabel="Re(pole)", ylabel="Im(pole)", title="Pole locations (s-plane)")
axs[1].set(ylim=(-1, 3), xlabel="time [s]", ylabel="output", title="Step response")
axs[1].legend(fontsize=8)
save(fig, "05_stability_poles.png")

# 6. control rate and delay ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4))
for lbl, kw in [("1000 Hz, no delay", {}), ("50 Hz", {"ctrl_dt": 0.02}), ("50 Hz + 20 ms delay", {"ctrl_dt": 0.02, "delay": 0.02}),
                ("20 Hz + 40 ms delay", {"ctrl_dt": 0.05, "delay": 0.04})]:
    t, qq, _ = sim_joint(pid(120, 0, 10), T=2, **kw)
    ax.plot(t, qq, label=lbl)
ax.axhline(1, ls="--", c="k", lw=1)
ax.set(xlabel="time [s]", ylabel="angle [rad]", ylim=(-0.2, 2.2), title="Same PD gains (Kp=120, Kd=10), slower control loop / delay")
ax.legend()
save(fig, "06_sampling_delay.png")

# 7. LQR cart-pole -------------------------------------------------------------------------
M, m, l, g = 1.0, 0.2, 0.5, 9.81  # cart mass, pole mass, pole length (to COM), gravity
# linearized around upright: x = [x, xd, th, thd]
A = np.array([[0, 1, 0, 0], [0, 0, -m * g / M, 0], [0, 0, 0, 1], [0, 0, (M + m) * g / (M * l), 0]])
Bc = np.array([[0], [1 / M], [0], [-1 / (M * l)]])


def cartpole_nl(x, u):
    xx, xd, th, thd = x
    s, c = np.sin(th), np.cos(th)
    den = M + m * s * s
    xdd = (u + m * s * (l * thd ** 2 - g * c)) / den
    thdd = (-u * c - m * l * thd ** 2 * s * c + (M + m) * g * s) / (l * den)
    return np.array([xd, xdd, thd, thdd])


fig, axs = plt.subplots(1, 3, figsize=(15, 4))
for lbl, Q, R in [("Q=diag(1,1,10,1), R=1", np.diag([1, 1, 10, 1]), np.array([[1.0]])),
                  ("Q=diag(100,1,100,1), R=0.1  (aggressive)", np.diag([100, 1, 100, 1]), np.array([[0.1]]))]:
    P = solve_continuous_are(A, Bc, Q, R)
    K = np.linalg.solve(R, Bc.T @ P)
    x = np.array([0.0, 0, 0.25, 0])  # 0.25 rad (~14 deg) tilt
    dt, T = 0.002, 6
    X, U = [], []
    for _ in range(int(T / dt)):
        u = float(-(K @ x)[0])
        x = x + dt * cartpole_nl(x, u)
        X.append(x.copy())
        U.append(u)
    X = np.array(X)
    tt = np.arange(len(X)) * dt
    axs[0].plot(tt, np.degrees(X[:, 2]), label=lbl)
    axs[1].plot(tt, X[:, 0], label=lbl)
    axs[2].plot(tt, U, label=lbl)
    print("LQR K =", np.round(K, 2), "for", lbl)
axs[0].set(title="pole angle [deg]", xlabel="time [s]")
axs[1].set(title="cart position [m]", xlabel="time [s]")
axs[2].set(title="force on cart [N]", xlabel="time [s]")
axs[0].legend(fontsize=8)
save(fig, "07_lqr_cartpole.png")

# 8. MPC vs saturated LQR on a double integrator (e.g. AMR moving 1 m along a corridor) -----
dt = 0.1
Ad = np.array([[1, dt], [0, 1]])
Bd = np.array([[0.5 * dt * dt], [dt]])
U_MAX, V_MAX, TARGET, N = 1.0, 0.6, 2.0, 20
Qd, Rd = np.diag([10.0, 1.0]), np.array([[0.1]])
Pd = solve_discrete_are(Ad, Bd, Qd, Rd)
Kd = np.linalg.solve(Rd + Bd.T @ Pd @ Bd, Bd.T @ Pd @ Ad)


def mpc_control(x0, u_warm):
    def cost(u):
        x, c = x0.copy(), 0.0
        for k in range(N):
            x = Ad @ x + Bd[:, 0] * u[k]
            e = x - np.array([TARGET, 0])
            c += e @ Qd @ e + Rd[0, 0] * u[k] ** 2
            c += 1e3 * max(0.0, abs(x[1]) - V_MAX) ** 2  # soft velocity limit
        return c

    res = minimize(cost, u_warm, method="L-BFGS-B", bounds=[(-U_MAX, U_MAX)] * N)
    return res.x


steps = 80
logs = {}
for name in ["LQR (clipped)", "MPC"]:
    x = np.array([0.0, 0.0])
    xs, us = [], []
    u_warm = np.zeros(N)
    for k in range(steps):
        if name == "MPC":
            useq = mpc_control(x, u_warm)
            u = useq[0]
            u_warm = np.r_[useq[1:], useq[-1]]
        else:
            u = float(np.clip(-(Kd @ (x - np.array([TARGET, 0])))[0], -U_MAX, U_MAX))
        x = Ad @ x + Bd[:, 0] * u
        xs.append(x.copy())
        us.append(u)
    logs[name] = (np.array(xs), np.array(us))
tt = np.arange(steps) * dt
fig, axs = plt.subplots(1, 3, figsize=(15, 4))
for name, (xs, us) in logs.items():
    axs[0].plot(tt, xs[:, 0], label=name)
    axs[1].plot(tt, xs[:, 1], label=name)
    axs[2].step(tt, us, where="post", label=name)
axs[0].axhline(TARGET, ls="--", c="k", lw=1)
axs[0].set(title="position [m] (target 2 m)", xlabel="time [s]")
axs[1].axhline(V_MAX, c="r", ls=":", lw=1.2)
axs[1].text(0.2, V_MAX + 0.03, "speed limit 0.6 m/s", color="r", fontsize=8)
axs[1].set(title="velocity [m/s]", xlabel="time [s]")
axs[2].axhline(U_MAX, c="r", ls=":", lw=1)
axs[2].axhline(-U_MAX, c="r", ls=":", lw=1)
axs[2].set(title="acceleration command [m/s²] (limit ±1)", xlabel="time [s]")
axs[0].legend()
save(fig, "08_mpc_vs_lqr.png")
