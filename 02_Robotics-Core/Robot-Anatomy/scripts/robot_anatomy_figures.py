"""
Figures for 02_Robotics-Core/Robot-Anatomy (saved to ../images).

  ra_01_topdown_tree.png       Level 0 -> 1 -> 2: robot = subsystems = components
  ra_02_sense_think_act.png    the Sense-Think-Act loop and which subsystem does what
  ra_03_zoom_actuator.png      zoom in: humanoid -> leg -> knee joint -> actuator parts
  ra_04_robot_types_matrix.png which subsystem is hard / expensive for each robot type
  ra_05_dof_examples.png       degrees of freedom of typical robots
  ra_06_motor_gear.png         motor torque-speed curve and what a gearbox does to it
  ra_07_joint_torque.png       worked example: shoulder torque of a 2-link arm + payload
  ra_08_gearbox_ranges.png     typical reduction-ratio ranges of gearbox types
  ra_09_control_rates.png      control/software layers and their loop rates
  ra_10_comm_buses.png         communication buses: bandwidth vs. typical cycle time
  ra_11_amr_power_budget.png   worked example: AMR power budget and battery runtime
  ra_12_bom_share.png          illustrative BOM cost shares (assumptions, not market data)

All numbers are teaching examples or typical ranges. Check datasheets / quotes before
using them for a real product.

Usage (Ubuntu, repo root):
    ./tools/setup_linux.sh       # once
    .venv/bin/python 02_Robotics-Core/Robot-Anatomy/scripts/robot_anatomy_figures.py
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})

# one color per Level-1 subsystem, reused in every figure
C = {
    "Mechanism": "#4C78A8",
    "Actuation": "#F58518",
    "Sensing": "#54A24B",
    "Compute": "#B279A2",
    "Power": "#E45756",
    "Software": "#72B7B2",
}


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


def box(ax, x, y, w, h, text, color, fs=9, alpha=0.9, tc="white", weight="normal"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                                fc=color, ec="black", lw=0.8, alpha=alpha))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=tc, weight=weight, wrap=True)


def arrow(ax, p, q, color="black", style="-|>", lw=1.2, rad=0.0, ls="-"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=12, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls))


def blank(ax, xlim, ylim):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")


# ---------------------------------------------------------------- 1. top-down tree
def fig_topdown_tree():
    fig, ax = plt.subplots(figsize=(14, 7.2))
    blank(ax, (-1.0, 14), (0, 7.2))
    box(ax, 7, 6.6, 4.6, 0.7, "LEVEL 0   ROBOT\nsenses, decides and acts in the physical world", "#333333", fs=10, weight="bold")
    level1 = [
        ("Mechanism", "1 Mechanism / Body", ["links & joints", "kinematic chain", "end-effector / gripper",
                                              "wheels / legs", "frame, cover, IP rating"]),
        ("Actuation", "2 Actuation", ["motor (BLDC/PMSM)", "gearbox (harmonic,\nplanetary, cycloidal)",
                                      "motor driver (FOC)", "encoder, brake", "hydraulic / pneumatic"]),
        ("Sensing", "3 Sensing", ["proprioceptive:\nencoder, IMU, current", "force/torque, tactile",
                                  "camera, depth", "LiDAR, radar, ultrasonic", "safety scanner"]),
        ("Compute", "4 Compute &\nCommunication", ["MCU (real-time)", "SoC / GPU (Jetson)", "IPC / PLC",
                                                   "EtherCAT, CAN, Ethernet", "Wi-Fi / 5G, cloud"]),
        ("Power", "5 Power &\nSafety", ["battery + BMS", "DC/DC, power rails", "charging / docking",
                                       "E-stop, STO", "safety PLC, standards"]),
        ("Software", "6 Software & AI", ["firmware / RTOS", "control (PID, WBC)", "perception, SLAM",
                                         "planning, ROS 2", "policy / VLA, fleet"]),
    ]
    xs = np.linspace(1.25, 12.75, 6)
    for x, (key, title, items) in zip(xs, level1):
        arrow(ax, (7, 6.22), (x, 5.62), color="gray", style="-", lw=1.0)
        box(ax, x, 5.25, 2.05, 0.7, title, C[key], fs=10, weight="bold")
        for k, it in enumerate(items):
            y = 4.25 - k * 0.8
            box(ax, x, y, 2.05, 0.62, it, C[key], fs=8.5, alpha=0.35, tc="black")
            if k == 0:
                arrow(ax, (x, 4.9), (x, y + 0.33), color=C[key], style="-", lw=1.0)
    ax.text(-0.95, 5.25, "LEVEL 1\nsubsystem", fontsize=9, va="center", color="gray")
    ax.text(-0.95, 2.6, "LEVEL 2\ncomponent", fontsize=9, va="center", color="gray")
    ax.text(7, 0.15, "LEVEL 3 (part / spec): e.g. 'BLDC 48 V, 1.3 Nm continuous, 3000 rpm' -> see each note",
            ha="center", fontsize=9, color="gray", style="italic")
    ax.set_title("Robot anatomy, top-down: 1 robot = 6 subsystems = many components", fontsize=13)
    save(fig, "ra_01_topdown_tree.png")


# ---------------------------------------------------------------- 2. sense-think-act
def fig_sense_think_act():
    fig, ax = plt.subplots(figsize=(12, 5.6))
    blank(ax, (0, 12), (0, 5.6))
    box(ax, 2, 3.4, 2.8, 1.3, "SENSE\ncamera, LiDAR, IMU,\nencoder, F/T, tactile", C["Sensing"], fs=10)
    box(ax, 6, 3.4, 2.8, 1.3, "THINK\nperception -> state est.\n-> planning -> control", C["Compute"], fs=10)
    box(ax, 10, 3.4, 2.8, 1.3, "ACT\ndriver -> motor ->\ngearbox -> joint", C["Actuation"], fs=10)
    box(ax, 6, 0.8, 9.6, 0.8, "PHYSICAL WORLD  (body + environment: gravity, contact, friction, people)",
        C["Mechanism"], fs=10)
    box(ax, 6, 5.1, 9.6, 0.55, "POWER (battery, BMS, rails)  +  SAFETY (E-stop, STO, safety scanner) under everything",
        C["Power"], fs=9.5)
    arrow(ax, (3.45, 3.4), (4.55, 3.4), lw=2)
    arrow(ax, (7.45, 3.4), (8.55, 3.4), lw=2)
    arrow(ax, (10, 2.72), (10, 1.22), lw=2)
    arrow(ax, (2, 1.22), (2, 2.72), lw=2)
    ax.text(6.0, 2.35, "SOFTWARE & AI lives in THINK (and inside smart sensors / drivers)", ha="center",
            fontsize=9, color=C["Software"], weight="bold")
    ax.text(10.15, 1.95, "torque / force", fontsize=9)
    ax.text(0.35, 1.95, "light, sound,\nmotion, contact", fontsize=9)
    ax.set_title("Every robot is a Sense -> Think -> Act loop closed through the physical world", fontsize=12)
    save(fig, "ra_02_sense_think_act.png")


# ---------------------------------------------------------------- 3. zoom into one actuator
def fig_zoom_actuator():
    fig, ax = plt.subplots(figsize=(14, 5.2))
    blank(ax, (0, 14), (0, 5.2))
    steps = [
        (1.1, "HUMANOID\n~20-40 DoF", "#333333"),
        (3.5, "LEG\n6 DoF\n(hip 3, knee 1,\nankle 2)", C["Mechanism"]),
        (5.9, "KNEE JOINT\n1 DoF, revolute\npeak ~100-300 Nm", C["Mechanism"]),
        (8.3, "JOINT ACTUATOR\n(module)", C["Actuation"]),
    ]
    for x, t, c in steps:
        box(ax, x, 3.6, 1.9, 1.6, t, c, fs=10)
    for a, b in [(2.1, 2.5), (4.5, 4.9), (6.9, 7.3)]:
        arrow(ax, (a, 3.6), (b, 3.6), lw=2)
        ax.text((a + b) / 2, 4.55, "zoom", ha="center", fontsize=8, color="gray")
    parts = [
        ("motor\n(PMSM/BLDC)", C["Actuation"]), ("gearbox\n(planetary /\nharmonic)", C["Actuation"]),
        ("encoder(s)\nmotor + output", C["Sensing"]), ("driver\n(FOC inverter)", C["Compute"]),
        ("brake\n(optional)", C["Power"]), ("torque sensor\n(optional)", C["Sensing"]),
    ]
    for k, (t, c) in enumerate(parts):
        x = 10.8 + (k % 2) * 1.75
        y = 4.55 - (k // 2) * 1.25
        box(ax, x, y, 1.6, 1.0, t, c, fs=8.5, alpha=0.85)
    arrow(ax, (9.3, 3.6), (9.95, 3.6), lw=2)
    ax.plot([10.0, 10.0], [1.2, 5.1], color="gray", lw=1, ls="--")
    ax.text(7.0, 0.55, "Each level answers a different question:  robot = WHAT job?   leg = HOW does it move?   "
                       "joint = HOW MUCH torque/speed?   actuator = WHICH parts, cost, supplier?",
            ha="center", fontsize=9.5, style="italic")
    ax.set_title("Top-down zoom: from the whole robot to the parts you actually buy", fontsize=12)
    save(fig, "ra_03_zoom_actuator.png")


# ---------------------------------------------------------------- 4. robot type x subsystem matrix
def fig_robot_types_matrix():
    types = ["Industrial arm", "Cobot", "SCARA / Delta", "AMR (logistics)", "Quadruped", "Humanoid", "Drone"]
    subs = ["Mechanism", "Actuation", "Sensing", "Compute", "Power", "Software"]
    # 1 = commodity / solved, 2 = important, 3 = hardest / most expensive part (teaching judgement)
    M = np.array([
        [3, 3, 1, 1, 1, 2],
        [2, 3, 2, 2, 1, 2],
        [3, 3, 1, 1, 1, 1],
        [1, 1, 3, 2, 3, 3],
        [2, 3, 2, 2, 3, 3],
        [3, 3, 3, 3, 3, 3],
        [2, 2, 2, 2, 3, 3],
    ])
    fig, ax = plt.subplots(figsize=(9, 5.4))
    im = ax.imshow(M, cmap="YlOrRd", vmin=0.5, vmax=3.3)
    ax.set_xticks(range(len(subs)), subs)
    ax.set_yticks(range(len(types)), types)
    ax.grid(False)
    lab = {1: "solved", 2: "key", 3: "HARD"}
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.text(j, i, lab[M[i, j]], ha="center", va="center", fontsize=9,
                    color="white" if M[i, j] == 3 else "black", weight="bold" if M[i, j] == 3 else "normal")
    ax.set_title("Where the difficulty (and cost) is, by robot type\n(qualitative teaching judgement)", fontsize=11)
    save(fig, "ra_04_robot_types_matrix.png")


# ---------------------------------------------------------------- 5. DoF examples
def fig_dof_examples():
    names = ["Diff-drive AMR\n(actuated wheels)", "SCARA", "6-axis arm\n(UR, ABB ...)", "Franka\n(7-axis)",
             "Quadruped\n(Go2, ANYmal)", "Allegro hand", "Humanoid\n(Unitree G1 base)"]
    dof = [2, 4, 6, 7, 12, 16, 23]
    cols = [C["Mechanism"]] * 4 + [C["Actuation"]] * 3
    fig, ax = plt.subplots(figsize=(10, 4.2))
    b = ax.bar(names, dof, color=cols, edgecolor="black")
    ax.bar_label(b, padding=2)
    ax.axhline(6, color="gray", ls="--", lw=1)
    ax.text(-0.45, 6.4, "6 = minimum for any position + orientation in 3D", fontsize=8.5, color="gray")
    ax.set_ylabel("actuated degrees of freedom")
    ax.set_title("Degrees of freedom (DoF) = number of independent motors/joints you must buy, wire and control")
    ax.set_ylim(0, 27)
    save(fig, "ra_05_dof_examples.png")


# ---------------------------------------------------------------- 6. motor + gearbox
def fig_motor_gear():
    tau_stall, w0 = 1.6, 4000.0            # motor peak torque [Nm], no-load speed [rpm] (illustrative)
    tau_cont = 0.55                        # continuous torque [Nm]
    w = np.linspace(0, w0, 200)
    tau = tau_stall * (1 - w / w0)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    ax = axs[0]
    ax.plot(w, tau, color=C["Actuation"], lw=2, label="peak (short time)")
    ax.fill_between(w, 0, np.minimum(tau, tau_cont), color=C["Actuation"], alpha=0.25, label="continuous region")
    ax.set_xlabel("motor speed [rpm]")
    ax.set_ylabel("motor torque [Nm]")
    ax.set_title("Motor alone: fast but weak")
    ax.legend()
    ax = axs[1]
    eta = 0.8
    for N, c in [(1, "gray"), (9, C["Software"]), (50, C["Actuation"]), (100, C["Power"])]:
        ax.plot(w / N, tau * N * eta, lw=2, color=c, label=f"ratio N = {N}")
    ax.axhline(40, color="black", ls="--", lw=1)
    ax.text(5, 42, "joint needs 40 Nm (example in ra_07)", fontsize=8.5)
    ax.set_xscale("log")
    ax.set_xlabel("joint (output) speed [rpm], log")
    ax.set_ylabel("joint torque [Nm]  (efficiency 80%)")
    ax.set_title("After a gearbox: torque x N x eff, speed / N")
    ax.legend()
    save(fig, "ra_06_motor_gear.png")


# ---------------------------------------------------------------- 7. joint torque worked example
def fig_joint_torque():
    g = 9.81
    L1, L2, m1, m2, mp = 0.4, 0.4, 2.0, 2.0, 3.0      # [m], [kg]
    th = np.radians(np.linspace(-90, 90, 181))       # shoulder angle from horizontal, elbow straight
    tau_link1 = m1 * g * (L1 / 2) * np.cos(th)
    tau_link2 = m2 * g * (L1 + L2 / 2) * np.cos(th)
    tau_pay = mp * g * (L1 + L2) * np.cos(th)
    total = tau_link1 + tau_link2 + tau_pay
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [1, 1.3]})
    ax = axs[0]
    blank(ax, (-0.15, 1.0), (-0.35, 0.45))
    ax.plot([0, L1], [0, 0], color=C["Mechanism"], lw=8, solid_capstyle="round")
    ax.plot([L1, L1 + L2], [0, 0], color=C["Mechanism"], lw=6, solid_capstyle="round", alpha=0.7)
    ax.plot(0, 0, "o", ms=16, color=C["Actuation"], mec="black")
    ax.add_patch(plt.Rectangle((L1 + L2 - 0.03, -0.12), 0.08, 0.1, color=C["Power"]))
    for x, t in [(L1 / 2, "m1 = 2 kg"), (L1 + L2 / 2, "m2 = 2 kg"), (L1 + L2 + 0.01, "payload 3 kg")]:
        ax.annotate("", (x, -0.25), (x, -0.06), arrowprops=dict(arrowstyle="-|>", color="black"))
        ax.text(x, -0.31, t, ha="center", fontsize=8.5)
    ax.text(0, 0.12, "shoulder\nmotor", ha="center", fontsize=9)
    ax.text(0.4, 0.3, "L1 = L2 = 0.4 m, arm horizontal (worst case)", ha="center", fontsize=9)
    ax = axs[1]
    ax.stackplot(np.degrees(th), tau_link1, tau_link2, tau_pay, colors=[C["Mechanism"], "#9ecae9", C["Power"]],
                 labels=["link 1", "link 2", "payload"], alpha=0.85)
    ax.plot(np.degrees(th), total, color="black", lw=1.5)
    ax.axhline(total.max() * 1.5, color=C["Actuation"], ls="--")
    ax.text(-88, total.max() * 1.5 + 1, f"x1.5 safety margin -> {total.max() * 1.5:.0f} Nm peak", fontsize=8.5)
    ax.set_xlabel("shoulder angle from horizontal [deg]")
    ax.set_ylabel("gravity torque at shoulder [Nm]")
    ax.set_title(f"Max static torque = {total.max():.1f} Nm at 0 deg (horizontal)")
    ax.legend(loc="lower center")
    save(fig, "ra_07_joint_torque.png")


# ---------------------------------------------------------------- 8. gearbox ratio ranges
def fig_gearbox_ranges():
    rows = [  # name, ratio range, note  (typical single-unit ranges, approximate)
        ("Quasi-direct drive\n(1-stage planetary)", 3, 10, "backdrivable, robust to impact\n(quadrupeds, some humanoids)"),
        ("Planetary\n(multi-stage)", 10, 100, "cheap, efficient,\nsome backlash"),
        ("Harmonic (strain wave)", 30, 160, "near-zero backlash, compact\n(cobot & humanoid arms)"),
        ("Cycloidal / RV", 30, 200, "very stiff, high shock load\n(industrial arm base joints)"),
        ("Ball / roller screw\n(rotary -> linear)", 0, 0, "linear actuators (humanoid legs,\nlinear axes)"),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    for i, (n, lo, hi, note) in enumerate(rows):
        if hi > 0:
            ax.plot([lo, hi], [i, i], lw=12, color=C["Actuation"], solid_capstyle="butt", alpha=0.85)
            ax.text(hi * 1.15, i, note, va="center", fontsize=8.5)
        else:
            ax.text(3.2, i, "ratio expressed as lead [mm/rev] -> " + note.replace("\n", " "), va="center", fontsize=8.5)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.set_xscale("log")
    ax.set_xlim(2.5, 3000)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    ax.set_xlabel("typical reduction ratio N (log)  - approximate ranges, check vendor catalogs")
    ax.set_title("Gearbox types: higher N = more torque, less speed, less backdrivability")
    save(fig, "ra_08_gearbox_ranges.png")


# ---------------------------------------------------------------- 9. control loop rates
def fig_control_rates():
    layers = [  # name, low Hz, high Hz, where it runs, color
        ("Fleet / task planning, LLM", 0.01, 1, "server / cloud", C["Software"]),
        ("VLA / AI policy (high level)", 1, 30, "GPU (Jetson Thor/Orin)", C["Software"]),
        ("Perception, SLAM, path planning", 5, 60, "GPU / CPU, ROS 2", C["Compute"]),
        ("Whole-body / RL locomotion policy", 50, 500, "CPU / GPU, real-time", C["Compute"]),
        ("Joint position / velocity loop", 500, 4000, "MCU / driver", C["Actuation"]),
        ("Motor current (FOC) loop", 8000, 40000, "driver MCU / FPGA", C["Actuation"]),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.6))
    for i, (n, lo, hi, where, c) in enumerate(layers):
        ax.plot([lo, hi], [i, i], lw=14, color=c, solid_capstyle="butt")
        ax.text(hi * 1.4, i, where, va="center", fontsize=9)
    ax.set_yticks(range(len(layers)), [l[0] for l in layers])
    ax.set_xscale("log")
    ax.set_xlim(0.005, 1e6)
    ax.set_xlabel("loop rate [Hz] (log) - typical ranges")
    ax.set_title("Software is layered by speed: slow & smart at the top, fast & simple at the bottom")
    save(fig, "ra_09_control_rates.png")


# ---------------------------------------------------------------- 10. communication buses
def fig_comm_buses():
    buses = [  # name, bandwidth [Mbit/s], typical cycle / latency [ms] (approximate, setup dependent)
        ("UART / RS-485", 1, 5, C["Compute"]),
        ("CAN 2.0", 1, 1, C["Actuation"]),
        ("CAN FD", 5, 0.5, C["Actuation"]),
        ("EtherCAT", 100, 0.25, C["Actuation"]),
        ("Ethernet (ROS 2 / DDS)", 1000, 5, C["Software"]),
        ("USB 3 (cameras)", 5000, 10, C["Sensing"]),
        ("GMSL2 (cameras)", 6000, 1, C["Sensing"]),
        ("Wi-Fi / 5G (fleet)", 300, 30, C["Power"]),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 5))
    for n, bw, lat, c in buses:
        ax.scatter(bw, lat, s=180, color=c, edgecolor="black", zorder=3)
        ax.annotate(n, (bw, lat), xytext=(8, 6), textcoords="offset points", fontsize=9)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.5, 30000)
    ax.set_ylim(100, 0.1)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g} ms"))
    ax.set_xlabel("bandwidth [Mbit/s] (log)")
    ax.set_ylabel("typical cycle / latency [ms] (log, faster = up)")
    ax.set_title("Buses: motors need fast & deterministic, cameras need bandwidth\n(approximate, depends on setup)")
    save(fig, "ra_10_comm_buses.png")


# ---------------------------------------------------------------- 11. AMR power budget
def fig_amr_power():
    items = [  # name, average power [W] (teaching example of a ~300 kg payload logistics AMR)
        ("drive motors (avg)", 150, C["Actuation"]),
        ("lift mechanism (avg)", 40, C["Actuation"]),
        ("computer (Jetson AGX Orin)", 40, C["Compute"]),
        ("2x safety LiDAR", 16, C["Sensing"]),
        ("4x depth cameras", 12, C["Sensing"]),
        ("Wi-Fi, lights, fans, misc", 30, C["Power"]),
        ("DC/DC + driver losses", 25, C["Power"]),
    ]
    total = sum(p for _, p, _ in items)
    cap_wh = 48 * 40            # 48 V x 40 Ah
    usable = 0.8                # do not drain below 20 %
    hours = cap_wh * usable / total
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.4, 1]})
    ax = axs[0]
    names = [i[0] for i in items]
    b = ax.barh(names, [i[1] for i in items], color=[i[2] for i in items], edgecolor="black")
    ax.bar_label(b, fmt="%d W", padding=3)
    ax.invert_yaxis()
    ax.set_xlabel("average power [W]")
    ax.set_title(f"Power budget: total = {total} W")
    ax = axs[1]
    loads = np.linspace(150, 600, 100)
    ax.plot(loads, cap_wh * usable / loads, color=C["Power"], lw=2)
    ax.plot(total, hours, "o", color="black")
    ax.annotate(f"{total} W -> {hours:.1f} h", (total, hours), xytext=(15, 10), textcoords="offset points")
    ax.set_xlabel("average power [W]")
    ax.set_ylabel("runtime [h]")
    ax.set_title("48 V x 40 Ah = 1920 Wh, 80 % usable")
    save(fig, "ra_11_amr_power_budget.png")


# ---------------------------------------------------------------- 12. illustrative BOM share
def fig_bom_share():
    cats = ["Mechanism", "Actuation", "Sensing", "Compute", "Power", "Software"]
    # ASSUMED hardware BOM shares [%] for teaching (software = licences / embedded SW on the BOM only)
    bom = {
        "Cobot arm (6-axis)": [15, 50, 8, 12, 5, 10],
        "Logistics AMR": [25, 15, 25, 15, 15, 5],
        "Humanoid": [15, 50, 12, 10, 8, 5],
    }
    fig, ax = plt.subplots(figsize=(10, 3.8))
    left = np.zeros(len(bom))
    for k, cat in enumerate(cats):
        vals = np.array([v[k] for v in bom.values()])
        ax.barh(list(bom.keys()), vals, left=left, color=C[cat], edgecolor="black", label=cat)
        for i, (l, v) in enumerate(zip(left, vals)):
            if v >= 8:
                ax.text(l + v / 2, i, f"{v}%", ha="center", va="center", color="white", fontsize=9, weight="bold")
        left += vals
    ax.set_xlim(0, 100)
    ax.invert_yaxis()
    ax.set_xlabel("share of hardware BOM [%]  - ILLUSTRATIVE ASSUMPTION, verify with real quotes")
    ax.legend(ncol=6, loc="upper center", bbox_to_anchor=(0.5, -0.25), fontsize=8.5)
    ax.set_title("Where the money goes (teaching assumption): actuators dominate arms & humanoids, sensing/power dominate AMRs")
    save(fig, "ra_12_bom_share.png")


if __name__ == "__main__":
    fig_topdown_tree()
    fig_sense_think_act()
    fig_zoom_actuator()
    fig_robot_types_matrix()
    fig_dof_examples()
    fig_motor_gear()
    fig_joint_torque()
    fig_gearbox_ranges()
    fig_control_rates()
    fig_comm_buses()
    fig_amr_power()
    fig_bom_share()
