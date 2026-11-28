"""
Speed, Velocity, and Acceleration Calculator
============================================
Calculus Project — Connecting Calculus Concepts to Real-World Motion via Code

Mathematical Model (1D Rectilinear Motion of a Vehicle):
    Position:      s(t) = a*t^3 + b*t^2 + c*t + d      (meters)
    Velocity:      v(t) = s'(t) = 3*a*t^2 + 2*b*t + c  (m/s)
    Speed:         |v(t)|                               (m/s)
    Acceleration:  a(t) = v'(t) = 6*a*t + 2*b           (m/s^2)

Calculus Concepts Demonstrated:
    1. Functions & Continuity  (domain, range, smooth polynomial motion)
    2. Limits                  (average velocity -> instantaneous velocity as dt -> 0)
    3. Derivatives             (velocity, speed, acceleration, critical points)
    4. Integration             (net displacement vs. total distance traveled)
"""

import math
import os
import sys

try:
    import numpy as np
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


# ==============================================================================
# 1. MATHEMATICAL MODEL (FUNCTIONS)
# ==============================================================================

def position(t, a, b, c, d):
    """Position function s(t) = a*t^3 + b*t^2 + c*t + d (meters)."""
    return a * (t ** 3) + b * (t ** 2) + c * t + d


def velocity(t, a, b, c):
    """First derivative v(t) = ds/dt = 3*a*t^2 + 2*b*t + c (m/s)."""
    return 3 * a * (t ** 2) + 2 * b * t + c


def speed(t, a, b, c):
    """Instantaneous speed = |v(t)| (always non-negative, m/s)."""
    return abs(velocity(t, a, b, c))


def acceleration(t, a, b):
    """Second derivative a(t) = dv/dt = d^2s/dt^2 = 6*a*t + 2*b (m/s^2)."""
    return 6 * a * t + 2 * b


# ==============================================================================
# 2. NUMERICAL CALCULUS (SHOWING HOW CODE COMPUTES CALCULUS)
# ==============================================================================

def clean_zero(val, tol=1e-12):
    """Avoids printing '-0.0' for values numerically equal to zero."""
    return 0.0 if abs(val) < tol else val


def numerical_derivative(func, t, h=1e-5):
    """
    Approximates f'(t) using the central difference quotient:
        f'(t) ≈ (f(t + h) - f(t - h)) / (2 * h)
    """
    return clean_zero((func(t + h) - func(t - h)) / (2 * h))


def limit_table(t0, a, b, c, d):
    """
    Computes average velocity [s(t0 + dt) - s(t0)] / dt for shrinking dt
    to demonstrate:  v(t0) = lim_{dt -> 0} [s(t0 + dt) - s(t0)] / dt
    """
    dt_values = [1.0, 0.1, 0.01, 0.001, 0.0001, 0.00001]
    exact_v = velocity(t0, a, b, c)
    rows = []
    for dt in dt_values:
        avg_v = (position(t0 + dt, a, b, c, d) - position(t0, a, b, c, d)) / dt
        error = abs(avg_v - exact_v)
        rows.append((dt, avg_v, error))
    return exact_v, rows


def find_velocity_roots(a, b, c, t1, t2):
    """
    Solves v(t) = 3*a*t^2 + 2*b*t + c = 0 to find turning points
    (instants where the vehicle momentarily stops) inside [t1, t2].
    """
    A = 3 * a
    B = 2 * b
    C = c
    roots = []

    if abs(A) < 1e-12:
        # Linear velocity: B*t + C = 0
        if abs(B) > 1e-12:
            r = -C / B
            if t1 <= r <= t2:
                roots.append(r)
    else:
        discriminant = B ** 2 - 4 * A * C
        if discriminant > 1e-12:
            sqrt_d = math.sqrt(discriminant)
            for r in [(-B - sqrt_d) / (2 * A), (-B + sqrt_d) / (2 * A)]:
                if t1 <= r <= t2:
                    roots.append(r)
        elif abs(discriminant) <= 1e-12:
            r = -B / (2 * A)
            if t1 <= r <= t2:
                roots.append(r)

    return sorted(clean_zero(r) for r in roots)


def find_acceleration_root(a, b, t1, t2):
    """
    Solves a(t) = 6*a*t + 2*b = 0 to find the instant of maximum or minimum
    velocity (inflection point of position) inside [t1, t2].
    """
    if abs(a) < 1e-12:
        return None
    r = clean_zero(-b / (3 * a))
    if t1 <= r <= t2:
        return r
    return None


def analytical_displacement(t1, t2, a, b, c, d):
    """
    Fundamental Theorem of Calculus:
        Net Displacement = integral_{t1}^{t2} v(t) dt = s(t2) - s(t1)
    """
    return position(t2, a, b, c, d) - position(t1, a, b, c, d)


def analytical_total_distance(t1, t2, a, b, c, d):
    """
    Exact Total Distance Traveled:
        Distance = integral_{t1}^{t2} |v(t)| dt
    Split the interval at every turning point where v(t) = 0, then sum
    |s(t_{i+1}) - s(t_i)| across each sub-interval.
    """
    roots = [r for r in find_velocity_roots(a, b, c, t1, t2) if t1 < r < t2]
    points = [t1] + roots + [t2]
    total = 0.0
    segments = []
    for i in range(len(points) - 1):
        start, end = points[i], points[i + 1]
        seg_disp = position(end, a, b, c, d) - position(start, a, b, c, d)
        total += abs(seg_disp)
        segments.append((start, end, seg_disp, abs(seg_disp)))
    return total, segments


def trapezoidal_integral(func, t1, t2, n=1000):
    """
    Numerical definite integration using the Trapezoidal Rule:
        integral_{t1}^{t2} f(t) dt ≈ (dt/2) * [f(t1) + 2*sum f(t_i) + f(t2)]
    """
    dt = (t2 - t1) / n
    total = 0.5 * (func(t1) + func(t2))
    for i in range(1, n):
        total += func(t1 + i * dt)
    return total * dt


# ==============================================================================
# 3. DISPLAY & FORMATTING HELPERS
# ==============================================================================

def format_polynomial(a, b, c, d):
    """Returns clean readable formulas for s(t), v(t), and a(t)."""
    def fmt_terms(terms):
        parts = []
        for coeff, var in terms:
            if abs(coeff) < 1e-12:
                continue
            sign = "-" if coeff < 0 else "+"
            mag = abs(coeff)
            mag_str = f"{mag:g}"
            if var and mag == 1:
                term_str = var
            else:
                term_str = f"{mag_str}{var}"
            if not parts:
                parts.append(f"-{term_str}" if coeff < 0 else term_str)
            else:
                parts.append(f" {sign} {term_str}")
        return "".join(parts) if parts else "0"

    s_str = fmt_terms([(a, "t^3"), (b, "t^2"), (c, "t"), (d, "")])
    v_str = fmt_terms([(3 * a, "t^2"), (2 * b, "t"), (c, "")])
    a_str = fmt_terms([(6 * a, "t"), (2 * b, "")])
    return s_str, v_str, a_str


def print_header(a, b, c, d, t1, t2):
    s_str, v_str, a_str = format_polynomial(a, b, c, d)
    print("\n" + "=" * 70)
    print("   SPEED, VELOCITY & ACCELERATION CALCULUS ANALYZER")
    print("=" * 70)
    print(f"  Position:      s(t) = {s_str}   [meters]")
    print(f"  Velocity:      v(t) = {v_str}   [m/s]")
    print(f"  Acceleration:  a(t) = {a_str}   [m/s^2]")
    print(f"  Time Domain:   t in [{t1:g}, {t2:g}] seconds")
    print("=" * 70)


def get_float_input(prompt, min_val=None, max_val=None):
    """Validated floating-point input from the user."""
    while True:
        raw = input(prompt).strip()
        try:
            val = float(raw)
        except ValueError:
            print("  [Invalid input] Please enter a valid number.")
            continue
        if min_val is not None and val < min_val:
            print(f"  [Out of range] Value must be >= {min_val:g}.")
            continue
        if max_val is not None and val > max_val:
            print(f"  [Out of range] Value must be <= {max_val:g}.")
            continue
        return val


def get_int_input(prompt, min_val=1, max_val=100000):
    """Validated integer input from the user."""
    while True:
        raw = input(prompt).strip()
        try:
            val = int(raw)
        except ValueError:
            print("  [Invalid input] Please enter a whole number.")
            continue
        if val < min_val or val > max_val:
            print(f"  [Out of range] Enter an integer between {min_val} and {max_val}.")
            continue
        return val


# ==============================================================================
# 4. ANALYSIS FEATURES
# ==============================================================================

def analyze_at_time(t, a, b, c, d):
    """Evaluates position, velocity, speed, acceleration & physical state at time t."""
    s_val = position(t, a, b, c, d)
    v_val = velocity(t, a, b, c)
    spd_val = speed(t, a, b, c)
    a_val = acceleration(t, a, b)

    # Numerical derivative verification (connecting code to calculus)
    v_num = numerical_derivative(lambda x: position(x, a, b, c, d), t)
    a_num = numerical_derivative(lambda x: velocity(x, a, b, c), t)

    # Physical interpretation
    if abs(v_val) < 1e-6:
        direction = "Momentarily at rest (stopped)"
    elif v_val > 0:
        direction = "Moving FORWARD (positive direction)"
    else:
        direction = "Moving BACKWARD / REVERSING (negative direction)"

    if abs(v_val) < 1e-6:
        speed_trend = "Starting/reversing motion" if abs(a_val) > 1e-6 else "Completely stationary"
    elif v_val * a_val > 0:
        speed_trend = "SPEEDING UP (velocity and acceleration have the same sign)"
    elif v_val * a_val < 0:
        speed_trend = "SLOWING DOWN / BRAKING (velocity and acceleration have opposite signs)"
    else:
        speed_trend = "Constant instantaneous velocity (zero acceleration)"

    print(f"\n--- Motion Analysis at t = {t:g} s ---")
    print(f"  Position      s({t:g})  = {s_val:10.4f} m")
    print(f"  Velocity      v({t:g})  = {v_val:10.4f} m/s   (Numerical check: {v_num:.4f} m/s)")
    print(f"  Speed        |v({t:g})| = {spd_val:10.4f} m/s   ({spd_val * 3.6:.2f} km/h)")
    print(f"  Acceleration  a({t:g})  = {a_val:10.4f} m/s^2 (Numerical check: {a_num:.4f} m/s^2)")
    print(f"  Direction:    {direction}")
    print(f"  Speed Trend:  {speed_trend}")


def analyze_limit(t0, a, b, c, d):
    """Demonstrates the limit definition of instantaneous velocity at t0."""
    exact_v, rows = limit_table(t0, a, b, c, d)
    print(f"\n--- Limit Demonstration at t0 = {t0:g} s ---")
    print("  Concept: v(t0) = lim_{dt -> 0} [s(t0 + dt) - s(t0)] / dt")
    print(f"  Exact Analytical Velocity v({t0:g}) = {exact_v:.6f} m/s\n")
    print(f"  {'dt (s)':>12} | {'Avg Velocity (m/s)':>20} | {'|Error from Exact|':>20}")
    print("  " + "-" * 58)
    for dt, avg_v, err in rows:
        print(f"  {dt:12.5f} | {avg_v:20.6f} | {err:20.8f}")
    print("\n  Observation: As dt -> 0, the average velocity converges smoothly to")
    print(f"  the instantaneous velocity {exact_v:.6f} m/s. Since s(t) is a polynomial,")
    print("  both the limit exists and s(t) is continuous for all real t.")


def analyze_derivatives_and_range(a, b, c, d, t1, t2):
    """Finds critical points, turning points, peak velocity, and range of s(t)."""
    v_roots = find_velocity_roots(a, b, c, t1, t2)
    a_root = find_acceleration_root(a, b, t1, t2)

    print(f"\n--- Derivative Analysis & Range on [{t1:g}, {t2:g}] s ---")

    # 1. Turning points (v(t) = 0)
    print("  1. Turning Points (where v(t) = s'(t) = 0):")
    if v_roots:
        for r in v_roots:
            s_r = position(r, a, b, c, d)
            a_r = acceleration(r, a, b)
            kind = "Local Maximum position" if a_r < 0 else ("Local Minimum position" if a_r > 0 else "Stationary inflection")
            print(f"     - t = {r:.4f} s  ->  s(t) = {s_r:.4f} m, a(t) = {a_r:.4f} m/s^2 ({kind})")
    else:
        print("     - None inside this time interval (vehicle does not reverse direction).")

    # 2. Peak / minimum velocity (a(t) = 0)
    print("\n  2. Critical Point of Velocity (where a(t) = v'(t) = 0):")
    if a_root is not None:
        v_r = velocity(a_root, a, b, c)
        s_r = position(a_root, a, b, c, d)
        kind = "Maximum Velocity" if a < 0 else "Minimum Velocity"
        print(f"     - t = {a_root:.4f} s  ->  v(t) = {v_r:.4f} m/s ({v_r * 3.6:.2f} km/h), s(t) = {s_r:.4f} m ({kind})")
    else:
        print("     - None inside this time interval.")

    # 3. Domain and Range of s(t) on [t1, t2]
    candidates = [t1, t2] + v_roots
    s_values = [(t, position(t, a, b, c, d)) for t in candidates]
    min_t, min_s = min(s_values, key=lambda x: x[1])
    max_t, max_s = max(s_values, key=lambda x: x[1])

    print(f"\n  3. Function Domain & Range of Position s(t):")
    print(f"     - Domain: t in [{t1:g}, {t2:g}] s")
    print(f"     - Range:  s in [{min_s:.4f}, {max_s:.4f}] m")
    print(f"       (Min position at t = {min_t:.4f} s, Max position at t = {max_t:.4f} s)")


def analyze_integration(a, b, c, d, t1, t2, n=1000):
    """Computes net displacement and total distance via FTC and Trapezoidal Rule."""
    exact_disp = analytical_displacement(t1, t2, a, b, c, d)
    exact_dist, segments = analytical_total_distance(t1, t2, a, b, c, d)

    num_disp = trapezoidal_integral(lambda x: velocity(x, a, b, c), t1, t2, n)
    num_dist = trapezoidal_integral(lambda x: speed(x, a, b, c), t1, t2, n)

    print(f"\n--- Integration Analysis on [{t1:g}, {t2:g}] s (n = {n} slices) ---")
    print("  1. Net Displacement = integral of v(t) dt = s(t2) - s(t1):")
    print(f"     - Analytical (FTC):            {exact_disp:10.4f} m")
    print(f"     - Numerical (Trapezoidal):     {num_disp:10.4f} m   (Error: {abs(exact_disp - num_disp):.6f} m)")

    print("\n  2. Total Distance Traveled = integral of |v(t)| dt:")
    print(f"     - Analytical (Split at v=0):   {exact_dist:10.4f} m")
    print(f"     - Numerical (Trapezoidal):     {num_dist:10.4f} m   (Error: {abs(exact_dist - num_dist):.6f} m)")

    print("\n  3. Breakdown by Motion Segment:")
    for start, end, seg_disp, seg_dist in segments:
        direction = "Forward" if seg_disp >= 0 else "Backward"
        print(f"     - t in [{start:.2f}, {end:.2f}] s ({direction:8s}): displacement = {seg_disp:+8.4f} m, distance = {seg_dist:8.4f} m")

    if abs(exact_dist - abs(exact_disp)) > 1e-6:
        print(f"\n  Key Insight: Total Distance ({exact_dist:.2f} m) > Net Displacement ({exact_disp:.2f} m)")
        print("  because the vehicle changed direction during the trip!")
    else:
        print("\n  Key Insight: Distance equals |Displacement| because the vehicle never reversed.")


# ==============================================================================
# 5. GRAPHICAL REPRESENTATION (AUTO-SAVED PNG CHARTS)
# ==============================================================================

def generate_graphs(a, b, c, d, t1, t2, t0=4.0, output_dir="graphs"):
    """Generates and saves 3 clean calculus plots for the report and presentation."""
    if not HAS_MATPLOTLIB:
        print("\n  [Warning] matplotlib/numpy not installed. Install them with:")
        print("            pip install matplotlib numpy")
        return

    os.makedirs(output_dir, exist_ok=True)
    t_vals = np.linspace(t1, t2, 500)
    s_vals = position(t_vals, a, b, c, d)
    v_vals = velocity(t_vals, a, b, c)
    a_vals = acceleration(t_vals, a, b)

    s_str, v_str, a_str = format_polynomial(a, b, c, d)
    v_roots = find_velocity_roots(a, b, c, t1, t2)
    a_root = find_acceleration_root(a, b, t1, t2)

    plt.rcParams.update({
        "font.size": 10,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "figure.facecolor": "white",
    })

    # ------------------------------------------------------------------
    # Graph 1: Stacked Position s(t), Velocity v(t), Acceleration a(t)
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(3, 1, figsize=(9, 9), sharex=True)
    fig.suptitle("Calculus of Motion: Position, Velocity & Acceleration", fontsize=14, fontweight="bold")

    # Panel 1: Position
    axes[0].plot(t_vals, s_vals, color="#1d4ed8", linewidth=2.4, label=f"s(t) = {s_str}")
    s_span = max(s_vals) - min(s_vals) if max(s_vals) > min(s_vals) else 1.0
    for r in v_roots:
        sr = clean_zero(position(r, a, b, c, d))
        axes[0].scatter([r], [sr], color="#dc2626", zorder=5, s=55)
        if r <= (t1 + t2) / 2:
            xytext = (r + 0.35, sr + 0.16 * s_span)
        else:
            xytext = (r - 1.55, sr - 0.25 * s_span)
        axes[0].annotate(f"Turning pt\n({r:g}s, {sr:g}m)",
                         xy=(r, sr), xytext=xytext,
                         arrowprops=dict(arrowstyle="->", color="#dc2626"), fontsize=9, color="#991b1b")
    axes[0].set_ylabel("Position s(t) [m]")
    axes[0].set_title("1. Position Function s(t)", loc="left", fontsize=11, fontweight="bold")
    axes[0].legend(loc="upper left")

    # Panel 2: Velocity
    axes[1].plot(t_vals, v_vals, color="#059669", linewidth=2.4, label=f"v(t) = s'(t) = {v_str}")
    axes[1].axhline(0, color="black", linewidth=0.9, linestyle="--")
    axes[1].fill_between(t_vals, v_vals, 0, where=(v_vals >= 0), color="#10b981", alpha=0.2, label="Forward (+ displacement)")
    axes[1].fill_between(t_vals, v_vals, 0, where=(v_vals < 0), color="#ef4444", alpha=0.2, label="Backward (- displacement)")
    if a_root is not None:
        v_peak = clean_zero(velocity(a_root, a, b, c))
        axes[1].scatter([a_root], [v_peak], color="#7c3aed", zorder=5, s=55)
        axes[1].annotate(f"Peak v({a_root:g}) = {v_peak:g} m/s",
                         xy=(a_root, v_peak), xytext=(a_root + 0.5, v_peak - 7.5),
                         arrowprops=dict(arrowstyle="->", color="#7c3aed"), fontsize=9, color="#5b21b6")
    axes[1].set_ylabel("Velocity v(t) [m/s]")
    axes[1].set_title("2. First Derivative: Velocity v(t) = ds/dt", loc="left", fontsize=11, fontweight="bold")
    axes[1].legend(loc="lower left", fontsize=8.5)

    # Panel 3: Acceleration
    axes[2].plot(t_vals, a_vals, color="#d97706", linewidth=2.4, label=f"a(t) = v'(t) = {a_str}")
    axes[2].axhline(0, color="black", linewidth=0.9, linestyle="--")
    if a_root is not None:
        axes[2].scatter([a_root], [0], color="#7c3aed", zorder=5, s=55)
        axes[2].annotate(f"a({a_root:g}) = 0", xy=(a_root, 0), xytext=(a_root + 0.3, 2.5),
                         arrowprops=dict(arrowstyle="->", color="#7c3aed"), fontsize=9, color="#5b21b6")
    axes[2].set_xlabel("Time t [seconds]")
    axes[2].set_ylabel("Acceleration a(t) [m/s^2]")
    axes[2].set_title("3. Second Derivative: Acceleration a(t) = dv/dt", loc="left", fontsize=11, fontweight="bold")
    axes[2].legend(loc="upper right")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    path1 = os.path.join(output_dir, "1_motion_curves.png")
    plt.savefig(path1, dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # Graph 2: Limit Concept (Secant Lines -> Tangent Line at t0)
    # ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.plot(t_vals, s_vals, color="#1d4ed8", linewidth=2.5, label=f"Position s(t) = {s_str}")

    s0 = position(t0, a, b, c, d)
    v0 = velocity(t0, a, b, c)

    secant_dts = [3.0, 2.0, 1.0]
    secant_colors = ["#f59e0b", "#ea580c", "#e11d48"]
    for dt, col in zip(secant_dts, secant_colors):
        if t0 + dt <= t2:
            slope = (position(t0 + dt, a, b, c, d) - s0) / dt
            line_t = np.linspace(max(t1, t0 - 0.8), min(t2, t0 + dt + 0.4), 100)
            line_s = s0 + slope * (line_t - t0)
            ax.plot(line_t, line_s, linestyle="--", color=col, linewidth=1.6,
                    label=f"Secant dt={dt:g}s (avg v = {slope:.2f} m/s)")
            ax.scatter([t0 + dt], [position(t0 + dt, a, b, c, d)], color=col, s=40, zorder=5)

    tan_t = np.linspace(max(t1, t0 - 1.5), min(t2, t0 + 1.8), 100)
    tan_s = s0 + v0 * (tan_t - t0)
    ax.plot(tan_t, tan_s, color="#059669", linewidth=2.4,
            label=f"Tangent at t={t0:g}s (instant v = {v0:.2f} m/s)")
    ax.scatter([t0], [s0], color="#059669", s=65, zorder=6)

    ax.set_title(f"Limit Definition of Velocity: Secant Lines Converging to Tangent at t = {t0:g} s",
                 fontsize=12, fontweight="bold")
    ax.set_xlabel("Time t [seconds]")
    ax.set_ylabel("Position s(t) [meters]")
    ax.legend(loc="best", fontsize=9)
    plt.tight_layout()
    path2 = os.path.join(output_dir, "2_limit_tangent_line.png")
    plt.savefig(path2, dpi=180)
    plt.close()

    # ------------------------------------------------------------------
    # Graph 3: Integration (Net Displacement vs. Total Distance Traveled)
    # ------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=False)
    fig.suptitle("Integration in Motion: Net Displacement vs. Total Distance Traveled",
                 fontsize=13, fontweight="bold")

    exact_disp = analytical_displacement(t1, t2, a, b, c, d)
    exact_dist, _ = analytical_total_distance(t1, t2, a, b, c, d)

    # Left: Signed Area = Net Displacement (with Riemann rectangles)
    axes[0].plot(t_vals, v_vals, color="#1d4ed8", linewidth=2.2, label="Velocity v(t)")
    axes[0].axhline(0, color="black", linewidth=0.9)
    axes[0].fill_between(t_vals, v_vals, 0, where=(v_vals >= 0), color="#10b981", alpha=0.28, label="Positive area (+)")
    axes[0].fill_between(t_vals, v_vals, 0, where=(v_vals < 0), color="#ef4444", alpha=0.28, label="Negative area (-)")

    # Overlay coarse Riemann rectangles to visualize numerical integration
    n_rect = 16
    rect_t = np.linspace(t1, t2, n_rect, endpoint=False)
    rect_w = (t2 - t1) / n_rect
    rect_h = velocity(rect_t + rect_w / 2, a, b, c)
    axes[0].bar(rect_t, rect_h, width=rect_w, align="edge", facecolor="none",
                edgecolor="#334155", linewidth=0.7, alpha=0.65, label="Midpoint slices")
    axes[0].set_title(f"Net Displacement = {exact_disp:.2f} m\n(Signed Area under v(t))", fontsize=10.5, fontweight="bold")
    axes[0].set_xlabel("Time t [seconds]")
    axes[0].set_ylabel("Velocity v(t) [m/s]")
    axes[0].legend(loc="lower left", fontsize=8.5)

    # Right: Unsigned Area = Total Distance Traveled
    spd_vals = np.abs(v_vals)
    axes[1].plot(t_vals, spd_vals, color="#7c3aed", linewidth=2.2, label="Speed |v(t)|")
    axes[1].fill_between(t_vals, spd_vals, 0, color="#8b5cf6", alpha=0.28, label="Total accumulated distance")
    axes[1].set_title(f"Total Distance Traveled = {exact_dist:.2f} m\n(Area under Speed |v(t)|)", fontsize=10.5, fontweight="bold")
    axes[1].set_xlabel("Time t [seconds]")
    axes[1].set_ylabel("Speed |v(t)| [m/s]")
    axes[1].legend(loc="upper left", fontsize=8.5)

    plt.tight_layout(rect=[0, 0, 1, 0.92])
    path3 = os.path.join(output_dir, "3_integration_area.png")
    plt.savefig(path3, dpi=180)
    plt.close()

    print("\n--- Graphs Generated Successfully ---")
    print(f"  1. {os.path.abspath(path1)}")
    print(f"  2. {os.path.abspath(path2)}")
    print(f"  3. {os.path.abspath(path3)}")


# ==============================================================================
# 6. MAIN CONSOLE INTERFACE
# ==============================================================================

def run_full_demo(a, b, c, d, t1, t2):
    """Runs all calculus analyses and generates graphs in one go."""
    print_header(a, b, c, d, t1, t2)
    for sample_t in [0, 2, 3, 6, 8]:
        if t1 <= sample_t <= t2:
            analyze_at_time(sample_t, a, b, c, d)
    t0 = 4.0 if t1 <= 4.0 <= t2 else (t1 + t2) / 2
    analyze_limit(t0, a, b, c, d)
    analyze_derivatives_and_range(a, b, c, d, t1, t2)
    analyze_integration(a, b, c, d, t1, t2, n=1000)
    generate_graphs(a, b, c, d, t1, t2, t0=t0)


def main():
    # Default real-world car motion model: s(t) = -0.5*t^3 + 4.5*t^2 on [0, 8] s
    a, b, c, d = -0.5, 4.5, 0.0, 0.0
    t1, t2 = 0.0, 8.0

    # Support non-interactive demo mode via command line: python motion_calculus_app.py --demo
    if "--demo" in sys.argv:
        run_full_demo(a, b, c, d, t1, t2)
        return

    while True:
        print_header(a, b, c, d, t1, t2)
        print("  MENU:")
        print("   1. Configure Motion Model (Custom Coefficients & Time Interval)")
        print("   2. Evaluate Position, Velocity, Speed & Acceleration at Time t")
        print("   3. Limit Demo: Average Velocity -> Instantaneous Velocity (dt -> 0)")
        print("   4. Derivative Analysis: Turning Points, Peak Velocity & Range")
        print("   5. Integration Analysis: Net Displacement vs. Total Distance")
        print("   6. Generate & Save All Calculus Graphs (PNG)")
        print("   7. Run Complete Viva Summary Report (All Steps + Graphs)")
        print("   0. Exit")
        print("-" * 70)

        choice = input("  Select an option (0-7): ").strip()

        if choice == "1":
            print("\n  Enter coefficients for s(t) = a*t^3 + b*t^2 + c*t + d")
            print("  (Press Enter or type 'default' at 'a' to restore the default car model)")
            raw_a = input("  a (t^3 coefficient) [default -0.5]: ").strip().lower()
            if raw_a in ("", "default"):
                a, b, c, d, t1, t2 = -0.5, 4.5, 0.0, 0.0, 0.0, 8.0
                print("  -> Restored default car motion model.")
            else:
                try:
                    a = float(raw_a)
                except ValueError:
                    print("  [Invalid input] Keeping previous model.")
                    continue
                b = get_float_input("  b (t^2 coefficient): ")
                c = get_float_input("  c (t coefficient):   ")
                d = get_float_input("  d (constant):        ")
                t1 = get_float_input("  Start time t1 (>= 0): ", min_val=0.0)
                t2 = get_float_input(f"  End time t2 (> {t1:g}): ", min_val=t1 + 1e-6)

        elif choice == "2":
            t = get_float_input(f"  Enter time t in [{t1:g}, {t2:g}] s: ", min_val=t1, max_val=t2)
            analyze_at_time(t, a, b, c, d)

        elif choice == "3":
            t0 = get_float_input(f"  Enter time t0 in [{t1:g}, {t2:g}] s: ", min_val=t1, max_val=t2)
            analyze_limit(t0, a, b, c, d)

        elif choice == "4":
            analyze_derivatives_and_range(a, b, c, d, t1, t2)

        elif choice == "5":
            n = get_int_input("  Number of numerical integration slices n (e.g., 100 or 1000): ", min_val=2, max_val=100000)
            analyze_integration(a, b, c, d, t1, t2, n=n)

        elif choice == "6":
            t0 = get_float_input(f"  Enter time t0 for tangent-line graph in [{t1:g}, {t2:g}] s: ", min_val=t1, max_val=t2)
            generate_graphs(a, b, c, d, t1, t2, t0=t0)

        elif choice == "7":
            run_full_demo(a, b, c, d, t1, t2)

        elif choice == "0":
            print("\n  Goodbye! Good luck with your Calculus presentation and viva.\n")
            break
        else:
            print("  [Invalid option] Please choose a number from 0 to 7.")


if __name__ == "__main__":
    main()
