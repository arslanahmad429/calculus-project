# Viva & Presentation Q&A Cheatsheet
## Speed, Velocity, and Acceleration Calculator (`motion_calculus_app.py`)

Use this quick-reference guide to present your project clearly and answer your instructor's questions with confidence.

---

## 1. Two-Minute Presentation Script

1. **Problem & Real-Life Connection**:
   > "Our project models a car moving along a straight road using the position function $s(t) = -0.5t^3 + 4.5t^2$ over $t \in [0, 8]$ seconds. It shows how calculus powers real-world speedometers, odometers, and acceleration sensors."
2. **Calculus Concepts Applied (4 of 5)**:
   - **Functions & Continuity**: Smooth polynomial model with domain $[0, 8]\text{ s}$ and range $[0, 54]\text{ m}$.
   - **Limits**: Average velocity $\frac{s(t_0+\Delta t)-s(t_0)}{\Delta t}$ converges to instantaneous velocity as $\Delta t \to 0$.
   - **Derivatives**: $v(t) = s'(t) = -1.5t^2 + 9t$ (velocity), $|v(t)|$ (speed), and $a(t) = v'(t) = -3t + 9$ (acceleration).
   - **Integration**: $\int_0^8 v(t)\,dt = 32\text{ m}$ (net displacement) vs. $\int_0^8 |v(t)|\,dt = 76\text{ m}$ (total distance).
3. **Code Connection**:
   > "In Python, we didn't just hardcode formulas—we also wrote numerical calculus functions (`numerical_derivative` using finite differences and `trapezoidal_integral` using $n$ thin slices) to prove that our code's approximations match the exact analytical calculus formulas."
4. **Live Demo**:
   > Run `python motion_calculus_app.py` (or option `7` for the full summary) and show the 3 generated graphs in the `graphs/` folder.

---

## 2. Likely Viva Questions & Crisp Answers

### Math Questions

**Q1: What is the difference between speed and velocity?**
- **Velocity** $v(t) = s'(t)$ is a signed quantity (includes direction: `+` means forward, `-` means reversing).
- **Speed** $|v(t)|$ is the magnitude of velocity and is always $\ge 0$. For example, at $t = 8\text{ s}$, velocity is $-24\text{ m/s}$, while speed is $24\text{ m/s}$ ($86.4\text{ km/h}$).

**Q2: Why is Total Distance ($76\text{ m}$) different from Net Displacement ($32\text{ m}$)?**
- The car moves **forward $54\text{ m}$** from $t = 0$ to $t = 6\text{ s}$, then stops ($v(6) = 0$) and **reverses $22\text{ m}$** from $t = 6$ to $t = 8\text{ s}$.
- **Net displacement** subtracts the backward motion: $54 - 22 = 32\text{ m}$ (signed area under $v(t)$).
- **Total distance** adds both segments: $54 + 22 = 76\text{ m}$ (unsigned area under $|v(t)|$).

**Q3: How do you know if the car is speeding up or slowing down?**
- Check the signs of $v(t)$ and $a(t)$:
  - **Same sign** ($v \cdot a > 0$): **speeding up** (e.g., $t = 2\text{ s}$ where $v=+12, a=+3$; or $t = 8\text{ s}$ where $v=-24, a=-15$).
  - **Opposite signs** ($v \cdot a < 0$): **slowing down / braking** (e.g., $t = 4\text{ s}$ where $v=+12, a=-3$).

**Q4: What happens at $t = 3\text{ s}$ and $t = 6\text{ s}$?**
- At $t = 3\text{ s}$, $a(3) = 0$, so velocity reaches its **maximum** of $13.5\text{ m/s}$ (inflection point of $s(t)$).
- At $t = 6\text{ s}$, $v(6) = 0$, so the car **momentarily stops** at its farthest forward position ($54\text{ m}$) and then reverses.

**Q5: Why is your function continuous?**
- Because $s(t) = -0.5t^3 + 4.5t^2$ is a polynomial, and every polynomial is continuous and differentiable for all real numbers $t$. Physically, a car cannot teleport instantaneously from one position to another.

---

### Code Questions

**Q6: How does your code compute derivatives without using calculus symbols?**
- In `numerical_derivative(func, t, h=1e-5)`, we use the **central difference formula**:
  ```python
  (func(t + h) - func(t - h)) / (2 * h)
  ```
  By choosing a tiny step $h = 10^{-5}$, the computer approximates the limit $\Delta t \to 0$ accurately to several decimal places.

**Q7: How does your code compute definite integrals numerically?**
- In `trapezoidal_integral(func, t1, t2, n=1000)`, we divide $[t_1, t_2]$ into $n$ tiny intervals of width $\Delta t = (t_2 - t_1)/n$ and sum the areas of $n$ trapezoids under the curve. Increasing $n$ reduces the error toward zero.

**Q8: How does your code find the exact total distance for any custom cubic polynomial?**
- In `analytical_total_distance()`, we first call `find_velocity_roots()` to solve the quadratic equation $v(t) = 3at^2 + 2bt + c = 0$ using the quadratic formula. That tells us every time the vehicle turns around. We then split $[t_1, t_2]$ at those roots and sum $|s(t_{i+1}) - s(t_i)|$ for each segment.

**Q9: What input validation did you include?**
- `get_float_input()` and `get_int_input()` use `try/except` blocks to catch invalid text inputs and check numeric bounds (e.g., preventing negative time $t < 0$, preventing $t_2 \le t_1$, and restricting $t$ to the active domain $[t_1, t_2]$).
