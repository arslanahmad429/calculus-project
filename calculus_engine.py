"""
calculus_engine.py
==================
Core Calculus Engine powering 4 Real-World Calculus Demonstrations in Python:
  1. Functions & Continuity  -> Smart Water Tank Valve & Sensor Monitor
  2. Limits                  -> Highway Speed Radar Gates (dt -> 0)
  3. Derivatives             -> Autonomous Vehicle Dashboard & 3D Track
  4. Integration             -> GPS Odometer (Distance) vs. Net Displacement
"""

import math
import os

try:
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


def clean_zero(val, tol=1e-12):
    """Avoids returning -0.0 for values numerically equal to zero."""
    return 0.0 if abs(val) < tol else float(val)


# ===========================================================================
# SCENARIO 1: FUNCTIONS & CONTINUITY (SMART WATER TANK VALVE MONITOR)
# ===========================================================================

def tank_volume(t, mode="continuous"):
    """
    Piecewise water tank volume V(t) in liters over t in [0, 8] minutes.
    Transition event happens at t = 4.0 minutes:
      - 'continuous': Smooth valve throttling (LHL == RHL == V(4) == 40 L)
      - 'jump':       Sudden pipe dump / valve slam (LHL = 40 L, RHL = 68 L)
      - 'removable':  Sensor dropout glitch at t = 4.0 (LHL == RHL == 40 L, V(4) = 15 L)
    """
    if mode == "continuous":
        # Continuous piecewise: fills fast 0..4 (10*t), then slows 4..8 (40 + 4*(t-4))
        return 10.0 * t if t <= 4.0 else 40.0 + 4.0 * (t - 4.0)
    elif mode == "jump":
        # Jump discontinuity at t = 4: instant +28 L surge from emergency dump valve
        return 10.0 * t if t < 4.0 else 68.0 + 3.0 * (t - 4.0)
    elif mode == "removable":
        # Removable discontinuity (hole): sensor drops to 15 L right at t = 4.0
        if abs(t - 4.0) < 1e-6:
            return 15.0
        return 10.0 * t if t < 4.0 else 40.0 + 4.0 * (t - 4.0)
    return 10.0 * t


def analyze_continuity(mode="continuous", t_probe=4.0):
    """Evaluates left-hand limit, right-hand limit, point value, and continuity."""
    if mode not in ("continuous", "jump", "removable"):
        mode = "continuous"
    t_probe = max(0.0, min(8.0, float(t_probe)))
    eps = 1e-5

    lhl = tank_volume(max(0.0, t_probe - eps), mode)
    rhl = tank_volume(min(8.0, t_probe + eps), mode)
    val = tank_volume(t_probe, mode)

    limit_exists = abs(lhl - rhl) < 1e-2
    is_continuous = limit_exists and abs(lhl - val) < 1e-2

    if is_continuous:
        verdict = "CONTINUOUS"
        explanation = (
            f"Left limit ({lhl:.2f} L) = Right limit ({rhl:.2f} L) = V({t_probe:g}) ({val:.2f} L). "
            "Water level transitions smoothly with no hydraulic shock."
        )
    elif not limit_exists:
        verdict = "JUMP DISCONTINUITY"
        explanation = (
            f"Left limit ({lhl:.2f} L) != Right limit ({rhl:.2f} L). "
            "The limit does not exist at t = 4 min, indicating an instant surge/pipe shock."
        )
    else:
        verdict = "REMOVABLE DISCONTINUITY (HOLE)"
        explanation = (
            f"Limit exists ({lhl:.2f} L), but sensor reading V({t_probe:g}) = {val:.2f} L disagrees. "
            "Real controllers detect this hole and replace the faulty reading with the limit."
        )

    # Sample curve (split around t=4 so jump/hole plots cleanly)
    samples = []
    for i in range(161):
        ti = round(i * 0.05, 4)
        samples.append({"t": ti, "v": round(tank_volume(ti, mode), 4)})

    return {
        "mode": mode,
        "t_probe": round(t_probe, 4),
        "lhl": round(lhl, 4),
        "rhl": round(rhl, 4),
        "value": round(val, 4),
        "limit_exists": limit_exists,
        "is_continuous": is_continuous,
        "verdict": verdict,
        "explanation": explanation,
        "domain": "[0, 8] min",
        "range": "[0, 80] L" if mode == "jump" else "[0, 56] L",
        "samples": samples,
    }


# ===========================================================================
# CORE MOTION FUNCTIONS (SHARED BY LIMITS, DERIVATIVES & INTEGRATION)
# ===========================================================================

def position(t, a, b, c, d):
    """Position function s(t) = a*t^3 + b*t^2 + c*t + d (meters)."""
    return a * (t ** 3) + b * (t ** 2) + c * t + d


def velocity(t, a, b, c):
    """First derivative v(t) = ds/dt = 3*a*t^2 + 2*b*t + c (m/s)."""
    return 3.0 * a * (t ** 2) + 2.0 * b * t + c


def speed(t, a, b, c):
    """Instantaneous speed = |v(t)| (m/s)."""
    return abs(velocity(t, a, b, c))


def acceleration(t, a, b):
    """Second derivative a(t) = dv/dt = 6*a*t + 2*b (m/s^2)."""
    return 6.0 * a * t + 2.0 * b


def numerical_derivative(func, t, h=1e-5):
    """Central difference approximation of f'(t)."""
    return clean_zero((func(t + h) - func(t - h)) / (2.0 * h))


# ===========================================================================
# SCENARIO 2: LIMITS (HIGHWAY SPEED RADAR GATES, dt -> 0)
# ===========================================================================

def limit_convergence(t0, a, b, c, d):
    """Evaluates average speed [s(t0 + dt) - s(t0)] / dt as Gate B approaches Gate A."""
    dt_values = [3.0, 2.0, 1.0, 0.5, 0.1, 0.01, 0.001, 0.0001, 0.00001]
    exact_v = clean_zero(velocity(t0, a, b, c))
    s0 = clean_zero(position(t0, a, b, c, d))
    rows = []
    for dt in dt_values:
        s_next = position(t0 + dt, a, b, c, d)
        avg_v = clean_zero((s_next - s0) / dt)
        error = abs(avg_v - exact_v)
        rows.append({
            "dt": dt,
            "s_next": round(s_next, 4),
            "avg_v": round(avg_v, 6),
            "avg_kmh": round(abs(avg_v) * 3.6, 2),
            "error": round(error, 8),
        })
    return {
        "t0": round(t0, 4),
        "s0": round(s0, 4),
        "exact_v": round(exact_v, 6),
        "exact_kmh": round(abs(exact_v) * 3.6, 2),
        "rows": rows,
    }


# ===========================================================================
# SCENARIO 3 & 4: DERIVATIVES & INTEGRATION HELPERS
# ===========================================================================

def find_velocity_roots(a, b, c, t1, t2):
    """Solves v(t) = 3*a*t^2 + 2*b*t + c = 0 inside [t1, t2]."""
    A, B, C = 3.0 * a, 2.0 * b, c
    roots = []
    if abs(A) < 1e-12:
        if abs(B) > 1e-12:
            r = -C / B
            if t1 - 1e-9 <= r <= t2 + 1e-9:
                roots.append(max(t1, min(t2, r)))
    else:
        disc = B * B - 4.0 * A * C
        if disc > 1e-12:
            sq = math.sqrt(disc)
            for r in [(-B - sq) / (2.0 * A), (-B + sq) / (2.0 * A)]:
                if t1 - 1e-9 <= r <= t2 + 1e-9:
                    roots.append(max(t1, min(t2, r)))
        elif abs(disc) <= 1e-12:
            r = -B / (2.0 * A)
            if t1 - 1e-9 <= r <= t2 + 1e-9:
                roots.append(max(t1, min(t2, r)))
    unique = []
    for r in sorted(clean_zero(x) for x in roots):
        if not unique or abs(r - unique[-1]) > 1e-6:
            unique.append(r)
    return unique


def find_acceleration_root(a, b, t1, t2):
    """Solves a(t) = 6*a*t + 2*b = 0 inside [t1, t2]."""
    if abs(a) < 1e-12:
        return None
    r = clean_zero(-b / (3.0 * a))
    if t1 - 1e-9 <= r <= t2 + 1e-9:
        return max(t1, min(t2, r))
    return None


def analytical_displacement(t1, t2, a, b, c, d):
    """Fundamental Theorem of Calculus: integral_{t1}^{t2} v(t) dt = s(t2) - s(t1)."""
    return clean_zero(position(t2, a, b, c, d) - position(t1, a, b, c, d))


def analytical_total_distance(t1, t2, a, b, c, d):
    """Exact total distance traveled: integral_{t1}^{t2} |v(t)| dt."""
    roots = [r for r in find_velocity_roots(a, b, c, t1, t2) if t1 + 1e-7 < r < t2 - 1e-7]
    points = [t1] + roots + [t2]
    total = 0.0
    segments = []
    for i in range(len(points) - 1):
        start, end = points[i], points[i + 1]
        disp = clean_zero(position(end, a, b, c, d) - position(start, a, b, c, d))
        dist = abs(disp)
        total += dist
        segments.append({
            "start": round(start, 4),
            "end": round(end, 4),
            "displacement": round(disp, 4),
            "distance": round(dist, 4),
            "direction": "Forward" if disp >= 0 else "Reverse",
        })
    return round(total, 6), segments


def trapezoidal_integral(func, t1, t2, n=100):
    """Numerical definite integral via the Trapezoidal Rule with n sensor pings."""
    dt = (t2 - t1) / n
    total = 0.5 * (func(t1) + func(t2))
    for i in range(1, n):
        total += func(t1 + i * dt)
    return clean_zero(total * dt)


def format_polynomials(a, b, c, d):
    """Returns clean human-readable strings for s(t), v(t), and a(t)."""
    def fmt_terms(terms):
        parts = []
        for coeff, var in terms:
            if abs(coeff) < 1e-12:
                continue
            sign = "-" if coeff < 0 else "+"
            mag = abs(coeff)
            mag_str = f"{mag:g}"
            term_str = var if (var and mag == 1) else f"{mag_str}{var}"
            if not parts:
                parts.append(f"-{term_str}" if coeff < 0 else term_str)
            else:
                parts.append(f" {sign} {term_str}")
        return "".join(parts) if parts else "0"

    return {
        "s": fmt_terms([(a, "t³"), (b, "t²"), (c, "t"), (d, "")]),
        "v": fmt_terms([(3 * a, "t²"), (2 * b, "t"), (c, "")]),
        "a": fmt_terms([(6 * a, "t"), (2 * b, "")]),
        "s_ascii": fmt_terms([(a, "t^3"), (b, "t^2"), (c, "t"), (d, "")]),
        "v_ascii": fmt_terms([(3 * a, "t^2"), (2 * b, "t"), (c, "")]),
        "a_ascii": fmt_terms([(6 * a, "t"), (2 * b, "")]),
    }


def evaluate_state(t, a, b, c, d):
    """Instantaneous vehicle telemetry and dashboard state at time t."""
    s_val = clean_zero(position(t, a, b, c, d))
    v_val = clean_zero(velocity(t, a, b, c))
    spd_val = clean_zero(abs(v_val))
    a_val = clean_zero(acceleration(t, a, b))
    v_num = numerical_derivative(lambda x: position(x, a, b, c, d), t)
    a_num = numerical_derivative(lambda x: velocity(x, a, b, c), t)

    if abs(v_val) < 1e-5:
        direction = "At Rest"
    elif v_val > 0:
        direction = "Forward"
    else:
        direction = "Reverse"

    if abs(v_val) < 1e-5:
        trend = "Turning / Launching" if abs(a_val) > 1e-5 else "Stationary"
    elif v_val * a_val > 0:
        trend = "Speeding Up"
    elif v_val * a_val < 0:
        trend = "Braking"
    else:
        trend = "Peak Velocity"

    return {
        "t": round(t, 4),
        "s": round(s_val, 4),
        "v": round(v_val, 4),
        "speed_ms": round(spd_val, 4),
        "speed_kmh": round(spd_val * 3.6, 2),
        "a": round(a_val, 4),
        "g_force": round(abs(a_val) / 9.81, 2),
        "v_num": round(v_num, 4),
        "a_num": round(a_num, 4),
        "direction": direction,
        "trend": trend,
        "braking": bool(v_val * a_val < -1e-4),
        "reversing": bool(v_val < -1e-4),
    }


def full_analysis(a, b, c, d, t1, t2, t0=4.0, n=100):
    """Runs the complete motion calculus analysis and returns structured JSON."""
    t0 = max(t1, min(t2, t0))
    n = max(2, min(10000, int(n)))

    num_samples = 200
    step = (t2 - t1) / (num_samples - 1)
    samples = []
    for i in range(num_samples):
        ti = t1 + i * step
        vi = clean_zero(velocity(ti, a, b, c))
        samples.append({
            "t": round(ti, 4),
            "s": round(clean_zero(position(ti, a, b, c, d)), 4),
            "v": round(vi, 4),
            "speed": round(abs(vi), 4),
            "a": round(clean_zero(acceleration(ti, a, b)), 4),
        })

    v_roots = find_velocity_roots(a, b, c, t1, t2)
    a_root = find_acceleration_root(a, b, t1, t2)

    turning_points = []
    for r in v_roots:
        ar = clean_zero(acceleration(r, a, b))
        kind = "Local Maximum" if ar < 0 else ("Local Minimum" if ar > 0 else "Inflection")
        turning_points.append({
            "t": round(r, 4),
            "s": round(clean_zero(position(r, a, b, c, d)), 4),
            "a": round(ar, 4),
            "kind": kind,
        })

    peak_velocity = None
    if a_root is not None:
        vr = clean_zero(velocity(a_root, a, b, c))
        peak_velocity = {
            "t": round(a_root, 4),
            "v": round(vr, 4),
            "speed_kmh": round(abs(vr) * 3.6, 2),
            "s": round(clean_zero(position(a_root, a, b, c, d)), 4),
            "kind": "Maximum Velocity" if a < 0 else "Minimum Velocity",
        }

    candidates = [t1, t2] + v_roots
    s_evals = [(t, clean_zero(position(t, a, b, c, d))) for t in candidates]
    min_t, min_s = min(s_evals, key=lambda x: x[1])
    max_t, max_s = max(s_evals, key=lambda x: x[1])

    phase_cuts = sorted(set([t1, t2] + v_roots + ([a_root] if a_root is not None else [])))
    phases = []
    for i in range(len(phase_cuts) - 1):
        p1, p2 = phase_cuts[i], phase_cuts[i + 1]
        if p2 - p1 < 1e-6:
            continue
        mid = 0.5 * (p1 + p2)
        st = evaluate_state(mid, a, b, c, d)
        phases.append({
            "start": round(p1, 3),
            "end": round(p2, 3),
            "direction": st["direction"],
            "trend": st["trend"],
            "v_sign": "+" if st["v"] >= 0 else "-",
            "a_sign": "+" if st["a"] >= 0 else "-",
        })

    exact_disp = analytical_displacement(t1, t2, a, b, c, d)
    exact_dist, segments = analytical_total_distance(t1, t2, a, b, c, d)
    num_disp = trapezoidal_integral(lambda x: velocity(x, a, b, c), t1, t2, n)
    num_dist = trapezoidal_integral(lambda x: speed(x, a, b, c), t1, t2, n)

    return {
        "params": {"a": a, "b": b, "c": c, "d": d, "t1": t1, "t2": t2, "t0": t0, "n": n},
        "formulas": format_polynomials(a, b, c, d),
        "samples": samples,
        "range": {
            "min_s": round(min_s, 4),
            "min_t": round(min_t, 4),
            "max_s": round(max_s, 4),
            "max_t": round(max_t, 4),
        },
        "limits": limit_convergence(t0, a, b, c, d),
        "derivatives": {
            "turning_points": turning_points,
            "peak_velocity": peak_velocity,
            "phases": phases,
        },
        "integration": {
            "n": n,
            "exact_displacement": round(exact_disp, 4),
            "numerical_displacement": round(num_disp, 4),
            "displacement_error": round(abs(exact_disp - num_disp), 6),
            "exact_distance": round(exact_dist, 4),
            "numerical_distance": round(num_dist, 4),
            "distance_error": round(abs(exact_dist - num_dist), 6),
            "segments": segments,
        },
    }


def export_static_graphs(a, b, c, d, t1, t2, t0=4.0, output_dir="graphs"):
    """Generates and saves 4 high-DPI Matplotlib PNG graphs (one per concept)."""
    if not HAS_MATPLOTLIB:
        return []
    os.makedirs(output_dir, exist_ok=True)
    t_vals = np.linspace(t1, t2, 500)
    s_vals = position(t_vals, a, b, c, d)
    v_vals = velocity(t_vals, a, b, c)
    a_vals = acceleration(t_vals, a, b)

    fm = format_polynomials(a, b, c, d)
    v_roots = find_velocity_roots(a, b, c, t1, t2)
    a_root = find_acceleration_root(a, b, t1, t2)

    plt.rcParams.update({
        "font.size": 10,
        "axes.grid": True,
        "grid.alpha": 0.28,
        "figure.facecolor": "white",
    })

    # 1. Derivatives: Motion Curves
    fig, axes = plt.subplots(3, 1, figsize=(9, 8.6), sharex=True)
    fig.suptitle("Derivatives in Motion: Position, Velocity & Acceleration", fontsize=13.5, fontweight="bold")
    axes[0].plot(t_vals, s_vals, color="#1d4ed8", linewidth=2.4, label=f"s(t) = {fm['s_ascii']}")
    s_span = max(s_vals) - min(s_vals) if max(s_vals) > min(s_vals) else 1.0
    for r in v_roots:
        sr = clean_zero(position(r, a, b, c, d))
        axes[0].scatter([r], [sr], color="#d94626", zorder=5, s=55)
        xytext = (r + 0.35, sr + 0.16 * s_span) if r <= (t1 + t2) / 2 else (r - 1.55, sr - 0.25 * s_span)
        axes[0].annotate(f"Stop ({r:g}s, {sr:g}m)", xy=(r, sr), xytext=xytext,
                         arrowprops=dict(arrowstyle="->", color="#d94626"), fontsize=9, color="#9a3412")
    axes[0].set_ylabel("Position s(t) [m]")
    axes[0].set_title("1. Position Function s(t)", loc="left", fontsize=11, fontweight="bold")
    axes[0].legend(loc="upper left")

    axes[1].plot(t_vals, v_vals, color="#047857", linewidth=2.4, label=f"v(t) = s'(t) = {fm['v_ascii']}")
    axes[1].axhline(0, color="#18191c", linewidth=0.9, linestyle="--")
    axes[1].fill_between(t_vals, v_vals, 0, where=(v_vals >= 0), color="#10b981", alpha=0.2, label="Forward (+)")
    axes[1].fill_between(t_vals, v_vals, 0, where=(v_vals < 0), color="#d94626", alpha=0.2, label="Reverse (-)")
    if a_root is not None:
        vp = clean_zero(velocity(a_root, a, b, c))
        axes[1].scatter([a_root], [vp], color="#1d4ed8", zorder=5, s=55)
        axes[1].annotate(f"Peak v({a_root:g}) = {vp:g} m/s", xy=(a_root, vp),
                         xytext=(a_root + 0.5, vp - 7.5),
                         arrowprops=dict(arrowstyle="->", color="#1d4ed8"), fontsize=9, color="#1e3a8a")
    axes[1].set_ylabel("Velocity v(t) [m/s]")
    axes[1].set_title("2. First Derivative: Velocity v(t) = ds/dt", loc="left", fontsize=11, fontweight="bold")
    axes[1].legend(loc="lower left", fontsize=8.5)

    axes[2].plot(t_vals, a_vals, color="#d94626", linewidth=2.4, label=f"a(t) = v'(t) = {fm['a_ascii']}")
    axes[2].axhline(0, color="#18191c", linewidth=0.9, linestyle="--")
    if a_root is not None:
        axes[2].scatter([a_root], [0], color="#1d4ed8", zorder=5, s=55)
        axes[2].annotate(f"a({a_root:g}) = 0", xy=(a_root, 0), xytext=(a_root + 0.35, 2.5),
                         arrowprops=dict(arrowstyle="->", color="#1d4ed8"), fontsize=9, color="#1e3a8a")
    axes[2].set_xlabel("Time t [seconds]")
    axes[2].set_ylabel("Acceleration a(t) [m/s^2]")
    axes[2].set_title("3. Second Derivative: Acceleration a(t) = dv/dt", loc="left", fontsize=11, fontweight="bold")
    axes[2].legend(loc="upper right")
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    p1 = os.path.join(output_dir, "1_motion_curves.png")
    plt.savefig(p1, dpi=200)
    plt.close()

    # 2. Limits: Secant to Tangent
    fig, ax = plt.subplots(figsize=(8.5, 4.9))
    ax.plot(t_vals, s_vals, color="#1d4ed8", linewidth=2.5, label=f"Position s(t) = {fm['s_ascii']}")
    s0 = position(t0, a, b, c, d)
    v0 = velocity(t0, a, b, c)
    for dt, col in zip([3.0, 2.0, 1.0], ["#f59e0b", "#ea580c", "#d94626"]):
        if t0 + dt <= t2:
            slope = (position(t0 + dt, a, b, c, d) - s0) / dt
            lt = np.linspace(max(t1, t0 - 0.8), min(t2, t0 + dt + 0.4), 100)
            ax.plot(lt, s0 + slope * (lt - t0), linestyle="--", color=col, linewidth=1.6,
                    label=f"Gate B dt={dt:g}s (avg v = {slope:.2f} m/s)")
            ax.scatter([t0 + dt], [position(t0 + dt, a, b, c, d)], color=col, s=40, zorder=5)
    tt = np.linspace(max(t1, t0 - 1.5), min(t2, t0 + 1.8), 100)
    ax.plot(tt, s0 + v0 * (tt - t0), color="#047857", linewidth=2.4,
            label=f"Radar Tangent at t={t0:g}s (instant v = {v0:.2f} m/s)")
    ax.scatter([t0], [s0], color="#047857", s=65, zorder=6)
    ax.set_title(f"Highway Speed Radar Limit: Gate B -> Gate A at t = {t0:g} s", fontsize=12, fontweight="bold")
    ax.set_xlabel("Time t [seconds]")
    ax.set_ylabel("Position s(t) [meters]")
    ax.legend(loc="best", fontsize=9)
    plt.tight_layout()
    p2 = os.path.join(output_dir, "2_limit_tangent_line.png")
    plt.savefig(p2, dpi=200)
    plt.close()

    # 3. Integration: Displacement vs. Distance
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5))
    fig.suptitle("GPS Odometer Integration: Net Displacement vs. Total Distance", fontsize=13, fontweight="bold")
    exact_disp = analytical_displacement(t1, t2, a, b, c, d)
    exact_dist, _ = analytical_total_distance(t1, t2, a, b, c, d)

    axes[0].plot(t_vals, v_vals, color="#1d4ed8", linewidth=2.2, label="Velocity v(t)")
    axes[0].axhline(0, color="#18191c", linewidth=0.9)
    axes[0].fill_between(t_vals, v_vals, 0, where=(v_vals >= 0), color="#10b981", alpha=0.25, label="Forward (+)")
    axes[0].fill_between(t_vals, v_vals, 0, where=(v_vals < 0), color="#d94626", alpha=0.25, label="Reverse (-)")
    n_rect = 16
    rt = np.linspace(t1, t2, n_rect, endpoint=False)
    rw = (t2 - t1) / n_rect
    axes[0].bar(rt, velocity(rt + rw / 2, a, b, c), width=rw, align="edge",
                facecolor="none", edgecolor="#334155", linewidth=0.75, alpha=0.7, label="GPS pings")
    axes[0].set_title(f"GPS Net Displacement = {exact_disp:.2f} m", fontsize=10.5, fontweight="bold")
    axes[0].set_xlabel("Time t [seconds]")
    axes[0].set_ylabel("Velocity v(t) [m/s]")
    axes[0].legend(loc="lower left", fontsize=8.5)

    spd_vals = np.abs(v_vals)
    axes[1].plot(t_vals, spd_vals, color="#047857", linewidth=2.2, label="Speed |v(t)|")
    axes[1].fill_between(t_vals, spd_vals, 0, color="#10b981", alpha=0.24, label="Odometer accumulation")
    axes[1].set_title(f"Car Odometer Total Distance = {exact_dist:.2f} m", fontsize=10.5, fontweight="bold")
    axes[1].set_xlabel("Time t [seconds]")
    axes[1].set_ylabel("Speed |v(t)| [m/s]")
    axes[1].legend(loc="upper left", fontsize=8.5)
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    p3 = os.path.join(output_dir, "3_integration_area.png")
    plt.savefig(p3, dpi=200)
    plt.close()

    # 4. Functions & Continuity: Water Tank Valve Modes
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.8), sharey=True)
    fig.suptitle("Functions & Continuity: Smart Water Tank Volume V(t) at Valve Event t = 4 min",
                 fontsize=12.5, fontweight="bold")
    t_left = np.linspace(0, 3.99, 100)
    t_right = np.linspace(4.01, 8, 100)

    # Continuous
    axes[0].plot(t_left, [tank_volume(x, "continuous") for x in t_left], color="#047857", lw=2.3)
    axes[0].plot(t_right, [tank_volume(x, "continuous") for x in t_right], color="#047857", lw=2.3)
    axes[0].scatter([4], [40], color="#047857", s=60, zorder=5)
    axes[0].set_title("Smooth Valve\n(Continuous: LHL = RHL = V(4))", fontsize=9.8, fontweight="bold")
    axes[0].set_xlabel("Time [min]")
    axes[0].set_ylabel("Volume V(t) [Liters]")

    # Jump Discontinuity
    axes[1].plot(t_left, [tank_volume(x, "jump") for x in t_left], color="#d94626", lw=2.3)
    axes[1].plot(t_right, [tank_volume(x, "jump") for x in t_right], color="#d94626", lw=2.3)
    axes[1].scatter([4], [40], facecolors="white", edgecolors="#d94626", s=60, lw=2, zorder=5)
    axes[1].scatter([4], [68], color="#d94626", s=60, zorder=5)
    axes[1].set_title("Instant Surge Dump\n(Jump Discontinuity: 40L -> 68L)", fontsize=9.8, fontweight="bold")
    axes[1].set_xlabel("Time [min]")

    # Removable Discontinuity
    axes[2].plot(t_left, [tank_volume(x, "removable") for x in t_left], color="#1d4ed8", lw=2.3)
    axes[2].plot(t_right, [tank_volume(x, "removable") for x in t_right], color="#1d4ed8", lw=2.3)
    axes[2].scatter([4], [40], facecolors="white", edgecolors="#1d4ed8", s=60, lw=2, zorder=5)
    axes[2].scatter([4], [15], color="#d94626", s=60, zorder=5)
    axes[2].set_title("Sensor Glitch Dropout\n(Removable Hole: V(4)=15L)", fontsize=9.8, fontweight="bold")
    axes[2].set_xlabel("Time [min]")

    plt.tight_layout(rect=[0, 0, 1, 0.90])
    p4 = os.path.join(output_dir, "4_continuity_water_tank.png")
    plt.savefig(p4, dpi=200)
    plt.close()

    return [p1, p2, p3, p4]
