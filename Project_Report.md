# Speed, Velocity, and Acceleration Calculator
## A Calculus-Based Vehicle Motion Analysis Application in Python

---

## 1. Title Page

| Field | Details |
| :--- | :--- |
| **Project Title** | Speed, Velocity, and Acceleration Calculator (Topic #2) |
| **Course** | Calculus |
| **Student Name(s) & ID(s)** | *[Insert Your Name(s) and Roll Number(s)]* |
| **Instructor** | *[Insert Instructor Name]* |
| **Programming Language** | Python 3 |
| **Date of Submission** | *[Insert Date]* |

---

## 2. Introduction

Calculus is the mathematical language of change and accumulation. One of its most direct and relatable real-world applications is **kinematics**—the study of motion in vehicles, robotics, aerospace, and navigation systems. Every time a car's dashboard displays instantaneous speed (km/h), a GPS calculates total distance traveled, or an autonomous braking system measures deceleration, calculus is running under the hood.

In everyday life, people often confuse **speed** with **velocity**, and **total distance** with **net displacement**. When a vehicle moves forward, brakes to a stop, and reverses, its speedometer always shows a non-negative value (speed), while its signed rate of change of position (velocity) becomes negative. Similarly, the odometer keeps increasing (total distance), even though the car is moving back toward its starting point (decreasing net displacement).

This project bridges calculus theory and software engineering by building a clean, interactive console application in **Python** (`motion_calculus_app.py`). The program models one-dimensional vehicle motion using a mathematical position function $s(t)$, computes limits, derivatives, and integrals both **analytically** (exact calculus formulas) and **numerically** (computer algorithms), and generates visual graphs of the motion.

---

## 3. Problem Statement

Given a vehicle traveling along a straight road whose position $s(t)$ (in meters) changes over time $t$ (in seconds):

1. How can we determine the vehicle's exact **position**, **instantaneous velocity**, **speed**, and **acceleration** at any given moment $t$?
2. How does the **average velocity** over a shrinking time interval $\Delta t \to 0$ lead to **instantaneous velocity**?
3. At what exact times does the vehicle reach **peak velocity**, **come to a momentary stop**, or **reverse direction**?
4. Over a time interval $[t_1, t_2]$, how do we compute both the **net displacement** and the **total distance traveled**, especially when the vehicle changes direction?
5. How can these calculus formulas be translated into working **Python code** that validates user input, verifies exact answers numerically, and plots the curves?

---

## 4. Project Objectives

- Apply core Calculus concepts—**Functions & Continuity**, **Limits**, **Derivatives**, and **Integration**—to a practical real-world vehicle motion problem.
- Formulate a realistic cubic polynomial mathematical model $s(t)$ that captures variable acceleration, braking, stopping, and reversing.
- Demonstrate both **exact analytical calculus** and **numerical approximation in code** (finite differences for derivatives and the Trapezoidal Rule for definite integrals).
- Develop a simple, well-structured, input-validated **Python console application** that accepts custom parameters or uses a realistic preset.
- Produce clear **graphical representations** of position, velocity, acceleration, secant-to-tangent limit convergence, and signed vs. unsigned areas under the velocity curve.

---

## 5. Mathematical Model

We model the 1D rectilinear motion of a vehicle along a straight track using a cubic polynomial position function:

$$s(t) = a t^3 + b t^2 + c t + d$$

### Variables and Units

| Symbol | Meaning | Unit |
| :--- | :--- | :--- |
| $t$ | Elapsed time (independent variable, $t \ge 0$) | seconds ($\text{s}$) |
| $s(t)$ | Position relative to the starting reference point | meters ($\text{m}$) |
| $v(t) = s'(t)$ | Instantaneous velocity (signed rate of change of position) | $\text{m/s}$ |
| $|v(t)|$ | Instantaneous speed (magnitude of velocity, always $\ge 0$) | $\text{m/s}$ |
| $a(t) = v'(t) = s''(t)$ | Instantaneous acceleration (rate of change of velocity) | $\text{m/s}^2$ |
| $a, b, c, d$ | Real-valued model coefficients | $\text{m/s}^3, \text{m/s}^2, \text{m/s}, \text{m}$ |

### Default Real-World Case Study

To demonstrate a realistic trip where a car accelerates from rest, reaches peak speed, decelerates to a complete stop, and then reverses, we use:

$$s(t) = -0.5t^3 + 4.5t^2 \quad \text{for } t \in [0, 8]\text{ seconds}$$

(Here $a = -0.5,\; b = 4.5,\; c = 0,\; d = 0$.)

### Model Assumptions

1. **One-Dimensional Motion**: The vehicle moves along a straight path (forward is positive, reverse is negative).
2. **Smooth Continuous Motion**: Because $s(t)$ is a polynomial, position, velocity, and acceleration are continuous and differentiable everywhere—no instantaneous "teleportation" or infinite acceleration jumps.
3. **Idealized Dynamics**: External disturbances such as wind gusts, road incline changes, and tire slip are abstracted into the smooth polynomial coefficients.

---

## 6. Application of Calculus

This project applies **four** of the five core Calculus topics (exceeding the minimum requirement of three):

### 6.1 Functions & Continuity
- **Domain**: Physical time is restricted to $t \in [0, 8]\text{ s}$.
- **Continuity**: Since $s(t) = -0.5t^3 + 4.5t^2$ is a polynomial function, $\lim_{t \to t_0} s(t) = s(t_0)$ holds for every $t_0 \in [0, 8]$. There are no removable, jump, or infinite discontinuities.
- **Range**: Evaluating $s(t)$ at endpoints and critical points gives the position range $s \in [0, 54]\text{ m}$.

### 6.2 Limits (Average Velocity $\to$ Instantaneous Velocity)
Average velocity over $[t_0, t_0 + \Delta t]$ is the slope of the secant line:

$$v_{\text{avg}} = \frac{s(t_0 + \Delta t) - s(t_0)}{\Delta t}$$

Instantaneous velocity at $t_0$ is defined by taking the limit as $\Delta t \to 0$:

$$v(t_0) = \lim_{\Delta t \to 0} \frac{s(t_0 + \Delta t) - s(t_0)}{\Delta t}$$

In our Python program, `limit_table()` evaluates this quotient for $\Delta t = 1, 0.1, 0.01, 0.001, 0.0001, 0.00001$ to show numerical convergence directly to the exact derivative.

### 6.3 Derivatives (Velocity, Speed, Acceleration & Critical Points)
Using the power rule:
- **First Derivative (Velocity)**:
  $$v(t) = \frac{ds}{dt} = 3at^2 + 2bt + c = -1.5t^2 + 9t$$
- **Speed**:
  $$\text{Speed}(t) = |v(t)| = |-1.5t^2 + 9t|$$
- **Second Derivative (Acceleration)**:
  $$a(t) = \frac{dv}{dt} = \frac{d^2s}{dt^2} = 6at + 2b = -3t + 9$$

**Physical interpretation of signs**:
- $v(t) > 0$: moving forward; $v(t) < 0$: reversing; $v(t) = 0$: momentarily stopped (turning point).
- $v(t) \cdot a(t) > 0$: vehicle is **speeding up**; $v(t) \cdot a(t) < 0$: vehicle is **slowing down (braking)**.
- $a(t) = 0$: vehicle reaches its **maximum velocity** (inflection point of $s(t)$).

### 6.4 Integration (Net Displacement vs. Total Distance Traveled)
By the **Fundamental Theorem of Calculus**:
- **Net Displacement** (signed area under $v(t)$):
  $$\Delta s = \int_{t_1}^{t_2} v(t)\,dt = s(t_2) - s(t_1)$$
- **Total Distance Traveled** (unsigned area under speed $|v(t)|$):
  $$D = \int_{t_1}^{t_2} |v(t)|\,dt$$

When $v(t)$ changes sign at a root $t = r \in (t_1, t_2)$, we split the integral at $r$ so backward travel adds positively to total distance. In code, we also compute both integrals numerically using the **Trapezoidal Rule** to show how software integrates functions by summing thin slices of width $\Delta t = \frac{t_2 - t_1}{n}$.

---

## 7. Step-by-Step Calculations

For the default car model $s(t) = -0.5t^3 + 4.5t^2$ on $t \in [0, 8]\text{ s}$:

### Step 1: Derivatives
$$v(t) = \frac{d}{dt}(-0.5t^3 + 4.5t^2) = -1.5t^2 + 9t$$
$$a(t) = \frac{d}{dt}(-1.5t^2 + 9t) = -3t + 9$$

### Step 2: Turning Points ($v(t) = 0$)
$$-1.5t^2 + 9t = 0 \implies -1.5t(t - 6) = 0 \implies t = 0\text{ s} \quad \text{or} \quad t = 6\text{ s}$$
- At $t = 0\text{ s}$: $s(0) = 0\text{ m}$, $a(0) = 9\text{ m/s}^2 > 0$ (starts from rest, local minimum).
- At $t = 6\text{ s}$: $s(6) = -0.5(216) + 4.5(36) = -108 + 162 = 54\text{ m}$, $a(6) = -9\text{ m/s}^2 < 0$ (stops and reverses, local maximum).

### Step 3: Peak Velocity ($a(t) = 0$)
$$-3t + 9 = 0 \implies t = 3\text{ s}$$
- At $t = 3\text{ s}$:
  $$v(3) = -1.5(9) + 9(3) = -13.5 + 27 = 13.5\text{ m/s} \; (48.6\text{ km/h})$$
  $$s(3) = -0.5(27) + 4.5(9) = -13.5 + 40.5 = 27\text{ m}$$

### Step 4: Limit Verification at $t_0 = 4\text{ s}$
At $t_0 = 4\text{ s}$, $s(4) = -0.5(64) + 4.5(16) = 40\text{ m}$ and exact $v(4) = -1.5(16) + 36 = 12\text{ m/s}$.
Checking the difference quotient $\frac{s(4 + \Delta t) - s(4)}{\Delta t}$:
- $\Delta t = 1.0\text{ s}$: $\frac{s(5) - s(4)}{1} = \frac{50 - 40}{1} = 10.0\text{ m/s}$
- $\Delta t = 0.1\text{ s}$: $\frac{s(4.1) - s(4)}{0.1} = 11.845\text{ m/s}$
- $\Delta t = 0.001\text{ s}$: $\frac{s(4.001) - s(4)}{0.001} = 11.9985\text{ m/s}$
- $\Delta t \to 0$: converges to exact $v(4) = 12.0\text{ m/s}$.

### Step 5: Definite Integrals on $[0, 8]\text{ s}$
First evaluate $s(8) = -0.5(512) + 4.5(64) = -256 + 288 = 32\text{ m}$.

- **Net Displacement**:
  $$\Delta s = \int_0^8 (-1.5t^2 + 9t)\,dt = \Big[-0.5t^3 + 4.5t^2\Big]_0^8 = s(8) - s(0) = 32 - 0 = 32\text{ m}$$

- **Total Distance Traveled** (splitting at $t = 6\text{ s}$ where $v(t)$ switches from positive to negative):
  $$D = \int_0^6 v(t)\,dt + \int_6^8 (-v(t))\,dt = |s(6) - s(0)| + |s(8) - s(6)| = |54 - 0| + |32 - 54| = 54 + 22 = 76\text{ m}$$

---

## 8. Application Design and Implementation

The application is built as a modular, menu-driven Python console program in `motion_calculus_app.py`.

### Architecture & Code-to-Calculus Mapping

| Calculus Concept | Mathematical Formula | Python Function in `motion_calculus_app.py` |
| :--- | :--- | :--- |
| Position Function | $s(t) = at^3 + bt^2 + ct + d$ | `position(t, a, b, c, d)` |
| First Derivative (Velocity) | $v(t) = 3at^2 + 2bt + c$ | `velocity(t, a, b, c)` |
| Speed | $|v(t)|$ | `speed(t, a, b, c)` |
| Second Derivative (Acceleration) | $a(t) = 6at + 2b$ | `acceleration(t, a, b)` |
| Limit Definition of Derivative | $\lim_{\Delta t \to 0} \frac{s(t_0+\Delta t)-s(t_0)}{\Delta t}$ | `limit_table(t0, a, b, c, d)` |
| Numerical Derivative Check | $\frac{f(t+h)-f(t-h)}{2h}$ | `numerical_derivative(func, t, h=1e-5)` |
| Critical Points | $v(t) = 0$ and $a(t) = 0$ | `find_velocity_roots()`, `find_acceleration_root()` |
| Fundamental Theorem of Calculus | $\int_{t_1}^{t_2} v(t)\,dt = s(t_2) - s(t_1)$ | `analytical_displacement()` & `analytical_total_distance()` |
| Numerical Integration | Trapezoidal Rule with $n$ slices | `trapezoidal_integral(func, t1, t2, n)` |
| Graphical Representation | 3 high-DPI PNG charts | `generate_graphs()` using `matplotlib` |

### Input Validation
- `get_float_input()` rejects non-numeric text and enforces domain bounds (e.g., $t_1 \ge 0$, $t_2 > t_1$, and $t \in [t_1, t_2]$).
- `get_int_input()` validates the number of numerical integration slices $n \in [2, 100000]$.
- `clean_zero()` eliminates IEEE floating-point `-0.0` display artifacts.

### How to Run
```bash
# Interactive console menu
python motion_calculus_app.py

# One-command full demonstration (prints all analyses + saves graphs)
python motion_calculus_app.py --demo
```

---

## 9. Source Code

The complete, runnable source code is provided in the accompanying file `motion_calculus_app.py`. Key core calculus functions are highlighted below:

```python
def position(t, a, b, c, d):
    return a * (t ** 3) + b * (t ** 2) + c * t + d

def velocity(t, a, b, c):
    return 3 * a * (t ** 2) + 2 * b * t + c

def acceleration(t, a, b):
    return 6 * a * t + 2 * b

def numerical_derivative(func, t, h=1e-5):
    return (func(t + h) - func(t - h)) / (2 * h)

def trapezoidal_integral(func, t1, t2, n=1000):
    dt = (t2 - t1) / n
    total = 0.5 * (func(t1) + func(t2))
    for i in range(1, n):
        total += func(t1 + i * dt)
    return total * dt
```

*(See `motion_calculus_app.py` for the full implementation including input validation, critical-point solvers, menu UI, and Matplotlib graph generation.)*

---

## 10. Results

### 10.1 Sample Console Output (Default Car Model on $[0, 8]\text{ s}$)

| Time $t$ (s) | Position $s(t)$ (m) | Velocity $v(t)$ (m/s) | Speed $|v(t)|$ (km/h) | Acceleration $a(t)$ ($\text{m/s}^2$) | Physical State |
| :---: | :---: | :---: | :---: | :---: | :--- |
| $0$ | $0.00$ | $0.00$ | $0.00$ | $+9.00$ | Starts from rest |
| $2$ | $14.00$ | $+12.00$ | $43.20$ | $+3.00$ | Moving forward, speeding up |
| $3$ | $27.00$ | $+13.50$ | $48.60$ | $0.00$ | Peak forward velocity |
| $6$ | $54.00$ | $0.00$ | $0.00$ | $-9.00$ | Momentarily stopped (turning point) |
| $8$ | $32.00$ | $-24.00$ | $86.40$ | $-15.00$ | Reversing, speeding up backward |

### 10.2 Limit Convergence at $t_0 = 4\text{ s}$ (Exact $v(4) = 12.000000\text{ m/s}$)

| $\Delta t$ (s) | Average Velocity (m/s) | Absolute Error |
| :---: | :---: | :---: |
| $1.00000$ | $10.000000$ | $2.00000000$ |
| $0.10000$ | $11.845000$ | $0.15500000$ |
| $0.01000$ | $11.984950$ | $0.01505000$ |
| $0.00100$ | $11.998500$ | $0.00150050$ |
| $0.00010$ | $11.999850$ | $0.00015000$ |
| $0.00001$ | $11.999985$ | $0.00001500$ |

### 10.3 Integration Comparison ($n = 1000$ Trapezoidal Slices)

| Quantity | Analytical (Exact) | Numerical (Trapezoidal) | Absolute Error |
| :--- | :---: | :---: | :---: |
| **Net Displacement** $\int_0^8 v(t)\,dt$ | $32.0000\text{ m}$ | $31.9999\text{ m}$ | $0.000128\text{ m}$ |
| **Total Distance** $\int_0^8 |v(t)|\,dt$ | $76.0000\text{ m}$ | $75.9999\text{ m}$ | $0.000064\text{ m}$ |

### 10.4 Graphical Representations

#### Figure 1: Position, Velocity, and Acceleration Curves
![Calculus of Motion: Position, Velocity & Acceleration](graphs/1_motion_curves.png)

#### Figure 2: Limit Definition of Instantaneous Velocity (Secant Lines $\to$ Tangent Line at $t = 4\text{ s}$)
![Limit Definition of Velocity](graphs/2_limit_tangent_line.png)

#### Figure 3: Integration — Net Displacement (Signed Area) vs. Total Distance Traveled (Unsigned Area)
![Integration in Motion](graphs/3_integration_area.png)

---

## 11. Conclusion

This project successfully demonstrates how core Calculus concepts—**Functions, Continuity, Limits, Derivatives, and Integration**—directly govern real-world vehicle motion and can be computed, verified, and visualized in Python code.

### Key Takeaways
1. **Derivatives reveal instantaneous behavior**: The first derivative turns position into velocity (and speed), while the second derivative reveals acceleration and exact turning/peak points.
2. **Limits bridge discrete code and continuous math**: Shrinking $\Delta t$ in a simple loop shows how a computer approximates instantaneous rates of change.
3. **Integration distinguishes displacement from distance**: Integrating $v(t)$ yields net displacement ($32\text{ m}$), whereas integrating $|v(t)|$ yields total distance traveled ($76\text{ m}$)—explaining why a car's odometer reads higher than its straight-line distance from the starting point after reversing.

### Limitations of the Model
- A cubic polynomial assumes acceleration varies linearly ($a(t) = 6at + 2b$), so for very large $t$ the predicted speed grows unrealistically without bound.
- Real vehicles experience gear shifts, aerodynamic drag, and speed limits, which would require piecewise functions or differential equations in advanced engineering models.

---

## 12. References

1. Stewart, J. (2020). *Calculus: Early Transcendentals* (9th ed.). Cengage Learning.
2. Anton, H., Bivens, I., & Davis, S. (2016). *Calculus* (11th ed.). Wiley.
3. Python Software Foundation. *Python 3 Documentation*. https://docs.python.org/3/
4. Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering, 9(3), 90–95.
