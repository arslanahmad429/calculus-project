# Calculus in Motion

An interactive **Python + WebGL** learning laboratory demonstrating how four foundational Calculus concepts (**Functions & Continuity**, **Limits**, **Derivatives**, and **Integration**) govern real-world engineering systems — backed by exact analytical calculations, numerical verification in Python, high-DPI Matplotlib figures, and print-ready PDF documentation.

---

## Four Real-World Interactive Chapters

| # | Calculus Concept | Real-World Scenario | What You Can Interact With |
| :-: | :--- | :--- | :--- |
| **1** | **Functions & Continuity** | Smart Water Tank Valve & Pressure Control | Switch between *Smooth Valve* (continuous), *Pipe Surge* (jump discontinuity), and *Sensor Glitch* (removable hole); watch the horizontal sightline link the animated water level to $V(t)$ and run Python's 4-step Left/Right Limit test at $t = 4$. |
| **2** | **Limits ($\Delta t \to 0$)** | Highway Speed Cameras vs. Laser Radar | Slide Gate B toward Gate A to watch two average-speed cameras collapse into a single instantaneous speed radar while the orange average-speed needle merges onto the green true-speed needle and the $\Delta s / \Delta t$ triangle shrinks into the tangent line. |
| **3** | **Derivatives (1st & 2nd)** | Autonomous Vehicle Dashboard & 3D Highway Track | Drive a Three.js 3D car with live Velocity $\vec{v}$ and Acceleration $\vec{a}$ vectors, suspension pitch, automatic brake lights ($v \cdot a < 0$), custom polynomial models, and clickable synchronized $s(t)$, $v(t)$, and $a(t)$ curves. |
| **4** | **Integration ($\int v\,dt$)** | Delivery Van Odometer vs. GPS Displacement | Animate a delivery van driving forward ($+54\text{ m}$) and reversing ($-22\text{ m}$) to compare GPS Net Displacement ($32\text{ m} = \int v\,dt$) against Odometer Total Distance ($76\text{ m} = \int |v|\,dt$), and refine Trapezoidal slices $n$ live. |

### Chapter Visual Previews

| Continuity: Water Tank Valve | Limits: Highway Speed Cameras |
| :---: | :---: |
| ![Water Tank Valve](static/images/ch1_water_tank.jpg) | ![Highway Speed Cameras](static/images/ch2_speed_radar.jpg) |
| **Derivatives: Proving-Ground Braking** | **Integration: Delivery Route & Odometer** |
| ![Autonomous Test Car](static/images/ch3_autonomous_car.jpg) | ![Delivery Van Route](static/images/ch4_delivery_route.jpg) |

---

## Quick Start

### Option 1: One-Click Windows Launcher (Recommended for Non-Technical Users)

Simply **double-click** [`START_CALCULUS_APP.bat`](START_CALCULUS_APP.bat).

It automatically:
1. Detects Python 3 (and guides or installs it via `winget` if missing).
2. Verifies and installs `flask`, `numpy`, and `matplotlib` from `requirements.txt` if needed.
3. Launches the local Python server and opens **http://127.0.0.1:5050** in your default browser.

### Option 2: Manual Setup (Cross-Platform)

```bash
# 1. Clone the repository
git clone https://github.com/arslanahmad429/calculus-project.git
cd calculus-project

# 2. (Optional) Create & activate a virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env

# 5. Run the application
python app.py
```

Open **http://127.0.0.1:5050** in your browser.

---

## Connecting Calculus Concepts to Python Code

All mathematical computations live in pure Python inside [`calculus_engine.py`](calculus_engine.py):

| Calculus Concept | Mathematical Formula | Python Implementation |
| :--- | :--- | :--- |
| Position, Velocity, Speed, Acceleration | $s(t) = at^3+bt^2+ct+d$, $v(t)=s'(t)$, $\|v(t)\|$, $a(t)=v'(t)$ | `position()`, `velocity()`, `speed()`, `acceleration()` |
| Continuity Test | $\lim_{t\to t_0^-} V(t) = \lim_{t\to t_0^+} V(t) = V(t_0)$ | `tank_volume()`, `analyze_continuity()` |
| Limit Definition of Derivative | $v(t_0) = \lim_{\Delta t \to 0} \frac{s(t_0+\Delta t)-s(t_0)}{\Delta t}$ | `limit_convergence()` |
| Numerical Derivative Check | $f'(t) \approx \frac{f(t+h)-f(t-h)}{2h}$ | `numerical_derivative()` |
| Critical Points & Extrema | Solve $v(t) = 0$ and $a(t) = 0$ on $[t_1, t_2]$ | `find_velocity_roots()`, `find_acceleration_root()` |
| Definite Integration (FTC & Numerical) | $\int_{t_1}^{t_2} v(t)\,dt$ and $\int_{t_1}^{t_2} \|v(t)\|\,dt$ | `analytical_displacement()`, `analytical_total_distance()`, `trapezoidal_integral()` |

### REST API Endpoints (`app.py`)

- `POST /api/continuity` — Evaluates left-hand limit, right-hand limit, $V(t_0)$, and continuity verdict for the water tank model.
- `POST /api/analyze` — Validates polynomial parameters and returns sampled curves, limits convergence table, critical points, motion phases, and analytical vs. Trapezoidal integration results.
- `POST /api/export-graphs` — Generates and saves four high-DPI Matplotlib figures to `graphs/`.

---

## Reports, Viva Guide & Static Graphs

- **12-Section Academic Project Report**: [`Project_Report.pdf`](Project_Report.pdf) (source: [`Project_Report.md`](Project_Report.md))
- **Presentation & Viva Q&A Cheatsheet**: [`Viva_Cheatsheet.pdf`](Viva_Cheatsheet.pdf) (source: [`Viva_Cheatsheet.md`](Viva_Cheatsheet.md))
- **Regenerate PDFs & High-DPI Figures**:
  ```bash
  python build_pdfs.py
  ```
- **Standalone Console Version**: [`motion_calculus_app.py`](motion_calculus_app.py) (`python motion_calculus_app.py --demo`)

---

## Project Structure

```text
calculus-project/
├── START_CALCULUS_APP.bat      # One-click Windows dependency checker & launcher
├── app.py                      # Flask server, .env loader & validated REST API
├── calculus_engine.py          # Pure Python calculus engine & Matplotlib exporter
├── build_pdfs.py               # Styled HTML-to-PDF generator for report & viva guide
├── motion_calculus_app.py      # Standalone console-mode demonstration
├── requirements.txt            # Python dependencies (flask, numpy, matplotlib)
├── .env.example                # Environment variable template (safe to commit)
├── .gitignore                  # Git ignore rules (.env, __pycache__, venv, OS files)
├── DESIGN.md                   # Visual identity, palette & motion specification
├── templates/
│   └── index.html              # 4-chapter interactive notebook UI
├── static/
│   ├── styles.css              # Two-tone editorial CSS (light & dark themes)
│   ├── app.js                  # Unified 60 fps canvas explainers & Three.js 3D track
│   ├── three.min.js            # Vendored Three.js r160 for offline reliability
│   └── images/                 # 4 real-world chapter textbook photographs
├── graphs/                     # 4 high-DPI Matplotlib PNG figures
├── Project_Report.pdf          # Complete 12-section styled PDF report
└── Viva_Cheatsheet.pdf         # 2-page presentation & viva Q&A guide
```

---

## Environment Variables

Copy `.env.example` to `.env` to customize local runtime behavior (`.env` is gitignored):

| Variable | Default | Description |
| :--- | :--- | :--- |
| `HOST` | `127.0.0.1` | Bind address for the local Flask server |
| `PORT` | `5050` | Port number for the local web app |
| `FLASK_DEBUG` | `false` | Enable Flask debug mode (`true` / `false`) |
| `AUTO_OPEN_BROWSER` | `true` | Automatically open the browser on launch |

---

## License

Released under the [MIT License](LICENSE).
