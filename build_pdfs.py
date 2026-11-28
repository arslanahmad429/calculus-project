"""
build_pdfs.py
=============
Generates publication-grade, print-styled PDF documentation:
  1. Project_Report.pdf  (12-section formal Calculus project report)
  2. Viva_Cheatsheet.pdf (2-page presentation & viva Q&A guide)

Uses headless Microsoft Edge / Google Chrome to render clean HTML/CSS
print layouts with embedded high-DPI Matplotlib figures.
"""

import base64
import os
import subprocess
import sys

import calculus_engine as ce

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPHS_DIR = os.path.join(BASE_DIR, "graphs")
IMAGES_DIR = os.path.join(BASE_DIR, "static", "images")


def find_browser():
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise RuntimeError("Neither Microsoft Edge nor Google Chrome was found for PDF rendering.")


def img_to_data_uri(path):
    ext = os.path.splitext(path)[1].lower()
    mime = "image/jpeg" if ext in (".jpg", ".jpeg") else "image/png"
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return f"data:{mime};base64,{b64}"


COMMON_PRINT_CSS = """
@page {
  size: A4;
  margin: 18mm 18mm 20mm 18mm;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Arial, sans-serif;
  color: #17181c;
  font-size: 10.2pt;
  line-height: 1.56;
  background: #ffffff;
}
h1, h2, h3 {
  color: #111317;
  page-break-after: avoid;
}
h1 {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 26pt;
  line-height: 1.15;
  margin: 0 0 8pt;
  font-weight: 700;
}
h2 {
  font-size: 13.5pt;
  margin: 18pt 0 7pt;
  padding-bottom: 4pt;
  border-bottom: 1.5pt solid #17181c;
  letter-spacing: -0.01em;
}
h3 {
  font-size: 11pt;
  margin: 12pt 0 4pt;
  color: #1d4ed8;
}
p { margin: 0 0 8pt; }
ul, ol { margin: 4pt 0 10pt 18pt; padding: 0; }
li { margin-bottom: 3.5pt; }
.cover {
  min-height: 248mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  border: 1.5pt solid #17181c;
  padding: 22mm 18mm;
  page-break-after: always;
  background: #faf9f5;
}
.cover-kicker {
  font-family: Consolas, "Courier New", monospace;
  font-size: 9.5pt;
  font-weight: 700;
  color: #d94626;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  margin-bottom: 10pt;
}
.cover-sub {
  font-size: 13pt;
  color: #4b505c;
  margin-top: 8pt;
  max-width: 92%;
}
.cover-rule {
  width: 64pt;
  height: 3pt;
  background: #d94626;
  margin: 18pt 0;
}
.meta-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 14pt;
  background: #ffffff;
}
.meta-table td {
  padding: 8pt 10pt;
  border: 0.8pt solid #d5d0c3;
  font-size: 9.8pt;
}
.meta-table td:first-child {
  width: 34%;
  font-weight: 700;
  background: #f0ece2;
  color: #17181c;
}
.eq-box {
  background: #f6f4ee;
  border-left: 3pt solid #1d4ed8;
  padding: 8pt 12pt;
  margin: 8pt 0 10pt;
  font-family: Consolas, "Courier New", monospace;
  font-size: 9.8pt;
  page-break-inside: avoid;
}
.eq-box.vel { border-left-color: #047857; }
.eq-box.acc { border-left-color: #d94626; }
table.data {
  width: 100%;
  border-collapse: collapse;
  margin: 8pt 0 12pt;
  font-size: 9pt;
  page-break-inside: avoid;
}
table.data th, table.data td {
  border: 0.7pt solid #d4cfc2;
  padding: 5.5pt 7pt;
  text-align: left;
}
table.data th {
  background: #17181c;
  color: #ffffff;
  font-weight: 600;
  font-size: 8.5pt;
}
table.data tr:nth-child(even) td {
  background: #faf9f5;
}
pre.code {
  background: #16181d;
  color: #eef1f6;
  padding: 10pt 12pt;
  border-radius: 5pt;
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.3pt;
  line-height: 1.48;
  overflow-x: hidden;
  white-space: pre-wrap;
  page-break-inside: avoid;
}
.figure {
  margin: 10pt 0 14pt;
  text-align: center;
  page-break-inside: avoid;
}
.figure img {
  max-width: 100%;
  height: auto;
  border: 0.8pt solid #d4cfc2;
  border-radius: 4pt;
}
.figure-cap {
  font-size: 8.6pt;
  color: #4b505c;
  margin-top: 4pt;
  font-style: italic;
}
.scenario-spread {
  display: grid;
  grid-template-columns: 1.25fr 0.95fr;
  gap: 12pt;
  align-items: start;
  margin: 8pt 0 12pt;
  page-break-inside: avoid;
}
.photo-fig {
  margin: 0;
  border: 0.8pt solid #d4cfc2;
  border-radius: 5pt;
  overflow: hidden;
  background: #faf9f5;
}
.photo-fig img {
  display: block;
  width: 100%;
  height: auto;
}
.photo-fig figcaption {
  padding: 5pt 7pt;
  font-size: 8pt;
  color: #4b505c;
  line-height: 1.35;
  border-top: 0.6pt solid #d4cfc2;
}
.photo-fig figcaption strong {
  color: #9f3318;
  font-family: Consolas, "Courier New", monospace;
}
.tone-accent { color: #9f3318; font-style: italic; }
.callout {
  background: #f6f4ee;
  border: 0.8pt solid #d4cfc2;
  border-radius: 5pt;
  padding: 9pt 11pt;
  margin: 8pt 0 10pt;
  page-break-inside: avoid;
}
.qa-card {
  border: 0.8pt solid #d4cfc2;
  border-left: 3pt solid #1d4ed8;
  border-radius: 4pt;
  padding: 7.5pt 10pt;
  margin-bottom: 8pt;
  background: #ffffff;
  page-break-inside: avoid;
}
.qa-card.code-qa { border-left-color: #d94626; }
.qa-q { font-weight: 700; color: #111317; margin-bottom: 3pt; }
.qa-a { margin: 0; font-size: 9.4pt; color: #2d313b; }
.page-break { page-break-before: always; }
"""


def build_report_html():
    g1 = img_to_data_uri(os.path.join(GRAPHS_DIR, "1_motion_curves.png"))
    g2 = img_to_data_uri(os.path.join(GRAPHS_DIR, "2_limit_tangent_line.png"))
    g3 = img_to_data_uri(os.path.join(GRAPHS_DIR, "3_integration_area.png"))
    g4 = img_to_data_uri(os.path.join(GRAPHS_DIR, "4_continuity_water_tank.png"))
    p_ch1 = img_to_data_uri(os.path.join(IMAGES_DIR, "ch1_water_tank.jpg"))
    p_ch2 = img_to_data_uri(os.path.join(IMAGES_DIR, "ch2_speed_radar.jpg"))
    p_ch3 = img_to_data_uri(os.path.join(IMAGES_DIR, "ch3_autonomous_car.jpg"))
    p_ch4 = img_to_data_uri(os.path.join(IMAGES_DIR, "ch4_delivery_route.jpg"))

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Calculus Project Report - Speed, Velocity &amp; Acceleration Calculator</title>
  <style>{COMMON_PRINT_CSS}</style>
</head>
<body>

  <!-- 1. TITLE PAGE -->
  <section class="cover">
    <div>
      <div class="cover-kicker">Calculus Course Project Report &bull; Topic #02</div>
      <h1>Speed, Velocity, and Acceleration Calculator</h1>
      <p class="cover-sub">
        Connecting Real-World Vehicle Kinematics to Calculus Concepts through an Interactive Python Web Application
      </p>
      <div class="cover-rule"></div>
      <p style="font-size: 10pt; color: #3d414d;">
        <strong>Calculus Concepts Applied:</strong> Functions &amp; Continuity, Limits, Derivatives (First &amp; Second Order), and Definite Integration (Fundamental Theorem of Calculus &amp; Numerical Trapezoidal Rule).
      </p>
    </div>

    <table class="meta-table">
      <tr><td>Project Title</td><td>Speed, Velocity, and Acceleration Calculator (Kinematics Calculus Lab)</td></tr>
      <tr><td>Course</td><td>Calculus</td></tr>
      <tr><td>Student Name(s) &amp; Roll No.</td><td>[Insert Student Name(s) and ID(s)]</td></tr>
      <tr><td>Instructor</td><td>[Insert Instructor Name]</td></tr>
      <tr><td>Technology Stack</td><td>Python 3, Flask, NumPy, Matplotlib, Interactive HTML5/WebGL UI</td></tr>
      <tr><td>Submission Date</td><td>[Insert Date]</td></tr>
    </table>
  </section>

  <!-- 2. INTRODUCTION -->
  <h2>2. Introduction</h2>
  <p>
    Calculus is the mathematical foundation for analyzing continuous change and accumulation. One of its most immediate real-world applications is <strong>kinematics</strong>, the study of motion in vehicles, robotics, and navigation systems. Every time a car's speedometer displays instantaneous speed, an onboard computer monitors braking deceleration, or a GPS tracks total distance traveled, calculus relationships between position, velocity, and acceleration are in action.
  </p>
  <p>
    In everyday language, people frequently treat <strong>speed</strong> and <strong>velocity</strong> as identical, and confuse <strong>total distance</strong> with <strong>net displacement</strong>. When a vehicle accelerates forward, brakes to a halt, and reverses, velocity changes sign while speed remains non-negative. Likewise, total distance continues to accumulate even as net displacement shrinks.
  </p>
  <p>
    This project translates these theoretical concepts into a working interactive <strong>Python web application</strong> (<code>app.py</code> and <code>calculus_engine.py</code>). Users can explore a realistic vehicle trip or enter custom polynomial coefficients, animate a 3D highway vehicle synced to live telemetry, inspect secant-to-tangent limits, compare analytical and numerical integrals, and export high-resolution Matplotlib graphs.
  </p>

  <!-- 3. PROBLEM STATEMENT -->
  <h2>3. Problem Statement</h2>
  <p>Given a vehicle moving along a straight road whose position <em>s(t)</em> (meters) varies over time <em>t</em> (seconds):</p>
  <ol>
    <li>How do we compute exact <strong>position</strong>, <strong>instantaneous velocity</strong>, <strong>speed</strong>, and <strong>acceleration</strong> at any moment <em>t</em>?</li>
    <li>How does the <strong>average velocity</strong> over a shrinking time interval &Delta;t &rarr; 0 converge to instantaneous velocity?</li>
    <li>At what exact instants does the vehicle reach <strong>peak velocity</strong>, <strong>come to a momentary stop</strong>, or <strong>reverse direction</strong>?</li>
    <li>Over a closed interval [t<sub>1</sub>, t<sub>2</sub>], how do we distinguish <strong>net displacement</strong> from <strong>total distance traveled</strong>?</li>
    <li>How can these exact calculus formulas be implemented and verified numerically in clean, interactive Python code?</li>
  </ol>

  <!-- 4. PROJECT OBJECTIVES -->
  <h2>4. Project Objectives</h2>
  <ul>
    <li>Apply four core Calculus topics (<strong>Functions &amp; Continuity, Limits, Derivatives, and Integration</strong>) to a practical vehicle motion scenario.</li>
    <li>Formulate a cubic polynomial position model capable of representing variable acceleration, braking, stopping, and reversing.</li>
    <li>Verify analytical calculus results against numerical Python algorithms (central difference derivatives and the Trapezoidal Rule for definite integrals).</li>
    <li>Deliver a complete, input-validated interactive Python application with real-time synchronized graphs and a 3D vehicle track.</li>
    <li>Provide clear graphical visualizations and step-by-step mathematical proofs suitable for classroom presentation and viva defense.</li>
  </ul>

  <!-- 5. MATHEMATICAL MODEL -->
  <h2>5. Mathematical Model</h2>
  <p>One-dimensional rectilinear motion of a vehicle is modeled by a cubic polynomial position function:</p>
  <div class="eq-box">
    Position: s(t) = a&middot;t&sup3; + b&middot;t&sup2; + c&middot;t + d &nbsp;&nbsp;(meters), &nbsp;&nbsp;t &ge; 0
  </div>

  <table class="data">
    <thead>
      <tr><th>Symbol</th><th>Physical Meaning</th><th>Unit</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>t</strong></td><td>Elapsed time (independent variable, domain [t<sub>1</sub>, t<sub>2</sub>])</td><td>seconds (s)</td></tr>
      <tr><td><strong>s(t)</strong></td><td>Signed position relative to the starting origin</td><td>meters (m)</td></tr>
      <tr><td><strong>v(t) = s'(t)</strong></td><td>Instantaneous velocity (signed rate of change of position)</td><td>m/s</td></tr>
      <tr><td><strong>|v(t)|</strong></td><td>Instantaneous speed (magnitude of velocity, always &ge; 0)</td><td>m/s (or km/h)</td></tr>
      <tr><td><strong>a(t) = v'(t)</strong></td><td>Instantaneous acceleration (second derivative of position)</td><td>m/s&sup2;</td></tr>
    </tbody>
  </table>

  <h3>Default Real-World Case Study (City Car Trip)</h3>
  <p>
    With coefficients <strong>a = -0.5, b = 4.5, c = 0, d = 0</strong> over <strong>t &isin; [0, 8] s</strong>, the position model is:
  </p>
  <div class="eq-box">s(t) = -0.5t&sup3; + 4.5t&sup2; &nbsp;&nbsp;for t &isin; [0, 8] seconds</div>
  <p><strong>Assumptions:</strong> Motion occurs along a straight 1D track (positive = forward, negative = reverse), position is smooth and continuous without abrupt jumps, and external effects such as wind drag or incline are absorbed into the polynomial coefficients.</p>

  <!-- 6. APPLICATION OF CALCULUS -->
  <h2>6. Application of Calculus Across <span class="tone-accent">4 Real-World Scenarios</span></h2>

  <h3>6.1 Functions &amp; Continuity: Smart Water Tank Valve &amp; Sensor Monitor</h3>
  <div class="scenario-spread">
    <div>
      <p>
        A water treatment tank fills over <strong>t &isin; [0, 8] min</strong> with a valve transition at <strong>t = 4 min</strong>. Python checks <code>lim(t&rarr;4<sup>-</sup>) V(t)</code>, <code>lim(t&rarr;4<sup>+</sup>) V(t)</code>, and <code>V(4)</code> across three real engineering conditions: (1) <strong>Smooth Continuous Valve</strong> (LHL = RHL = V(4) = 40 L), (2) <strong>Pipe Surge Jump Discontinuity</strong> (40 L jumps to 68 L, causing water hammer shock), and (3) <strong>Sensor Glitch Removable Hole</strong> (limit is 40 L while the faulty sensor outputs 15 L).
      </p>
    </div>
    <figure class="photo-fig">
      <img src="{p_ch1}" alt="Industrial water tank with valve and sight tube" />
      <figcaption><strong>Fig. 6.1</strong> Industrial water tank with control valve wheel, sight-glass level tube, and pressure gauge.</figcaption>
    </figure>
  </div>

  <h3>6.2 Limits: Police Highway Speed Radar vs. Two-Gate Average Speed</h3>
  <div class="scenario-spread">
    <div>
      <div class="eq-box vel" style="margin-top: 0;">
        v(t<sub>0</sub>) = lim<sub>&Delta;t &rarr; 0</sub> [ s(t<sub>0</sub> + &Delta;t) - s(t<sub>0</sub>) ] / &Delta;t
      </div>
      <p>
        Two distant highway cameras measure average speed &Delta;s/&Delta;t. As Gate B moves closer to Gate A (&Delta;t &rarr; 0), the two cameras merge into a single laser radar reading exact instantaneous speed.
      </p>
    </div>
    <figure class="photo-fig">
      <img src="{p_ch2}" alt="Highway speed camera gantries over expressway" />
      <figcaption><strong>Fig. 6.2</strong> Overhead highway speed-camera gantries spaced along a straight expressway.</figcaption>
    </figure>
  </div>

  <h3>6.3 Derivatives: Autonomous Vehicle Dashboard &amp; Braking System</h3>
  <div class="scenario-spread">
    <div>
      <div class="eq-box vel" style="margin-top: 0;">Velocity: v(t) = ds/dt = 3at&sup2; + 2bt + c = -1.5t&sup2; + 9t</div>
      <div class="eq-box acc">Acceleration: a(t) = dv/dt = 6at + 2b = -3t + 9</div>
      <ul>
        <li><strong>Gear &amp; Direction:</strong> v(t) &gt; 0 drives forward; v(t) &lt; 0 reverses; v(t) = 0 stops.</li>
        <li><strong>Automatic Brake Lights:</strong> Same sign (v&middot;a &gt; 0) speeds up; opposite signs (v&middot;a &lt; 0) triggers braking.</li>
        <li><strong>Peak Speed Cap:</strong> Occurs where a(t) = 0 (inflection point of position).</li>
      </ul>
    </div>
    <figure class="photo-fig">
      <img src="{p_ch3}" alt="Test sedan braking on proving-ground track" />
      <figcaption><strong>Fig. 6.3</strong> Test sedan decelerating smoothly on a proving track as brake lights engage (v&middot;a &lt; 0).</figcaption>
    </figure>
  </div>

  <h3>6.4 Integration: Delivery Car Odometer vs. GPS Net Displacement</h3>
  <div class="scenario-spread">
    <div>
      <div class="eq-box" style="margin-top: 0;">
        GPS Net Displacement: &Delta;s = &int;<sub>t1</sub><sup>t2</sup> v(t) dt = s(t<sub>2</sub>) - s(t<sub>1</sub>)<br/>
        Car Odometer Distance: D = &int;<sub>t1</sub><sup>t2</sup> |v(t)| dt
      </div>
      <p>
        The Fundamental Theorem of Calculus gives exact analytical values, while the <strong>Trapezoidal Rule</strong> in Python sums <em>n</em> discrete GPS sensor pings of width &Delta;t = (t<sub>2</sub> - t<sub>1</sub>)/n to verify both integrals numerically.
      </p>
    </div>
    <figure class="photo-fig">
      <img src="{p_ch4}" alt="Delivery van turning back toward warehouse depot" />
      <figcaption><strong>Fig. 6.4</strong> Delivery van turning back toward the depot: odometer rises while net GPS displacement shrinks.</figcaption>
    </figure>
  </div>

  <!-- 7. STEP-BY-STEP CALCULATIONS -->
  <h2 class="page-break">7. Step-by-Step Calculations</h2>
  <p>Using the default model <strong>s(t) = -0.5t&sup3; + 4.5t&sup2;</strong> on <strong>[0, 8] s</strong>:</p>
  <ol>
    <li><strong>Derivatives:</strong> v(t) = -1.5t&sup2; + 9t (m/s), &nbsp;a(t) = -3t + 9 (m/s&sup2;).</li>
    <li><strong>Turning Points (v(t) = 0):</strong> -1.5t(t - 6) = 0 &rArr; <strong>t = 0 s</strong> (s = 0 m, starts from rest) and <strong>t = 6 s</strong> (s = -0.5(216) + 4.5(36) = <strong>54 m</strong>, stops and reverses).</li>
    <li><strong>Maximum Velocity (a(t) = 0):</strong> -3t + 9 = 0 &rArr; <strong>t = 3 s</strong>. Here v(3) = -1.5(9) + 27 = <strong>13.5 m/s (48.6 km/h)</strong> and s(3) = 27 m.</li>
    <li><strong>Limit Check at t<sub>0</sub> = 4 s:</strong> s(4) = 40 m, exact v(4) = -1.5(16) + 36 = <strong>12.0 m/s</strong>.
      For &Delta;t = 1 s: (s(5) - s(4))/1 = (50 - 40)/1 = 10.0 m/s.
      For &Delta;t = 0.001 s: (s(4.001) - s(4))/0.001 = 11.9985 m/s &rarr; converges to 12.0 m/s.</li>
    <li><strong>Definite Integrals on [0, 8] s:</strong> Since s(8) = -0.5(512) + 4.5(64) = <strong>32 m</strong>:
      <ul>
        <li><strong>Net Displacement:</strong> &int;<sub>0</sub><sup>8</sup> v(t) dt = s(8) - s(0) = 32 - 0 = <strong>32.00 m</strong>.</li>
        <li><strong>Total Distance:</strong> |s(6) - s(0)| + |s(8) - s(6)| = |54 - 0| + |32 - 54| = 54 + 22 = <strong>76.00 m</strong>.</li>
      </ul>
    </li>
  </ol>

  <!-- 8. APPLICATION DESIGN AND IMPLEMENTATION -->
  <h2>8. Application Design and Implementation</h2>
  <p>
    The software uses a clean two-layer Python architecture: <code>calculus_engine.py</code> executes all pure mathematical computations and Matplotlib graph exports, while <code>app.py</code> runs a local Flask web server providing REST endpoints (<code>/api/analyze</code>, <code>/api/evaluate</code>, <code>/api/export-graphs</code>) to the interactive browser interface.
  </p>

  <table class="data">
    <thead>
      <tr><th>Calculus Concept</th><th>Mathematical Formula</th><th>Python Function (calculus_engine.py)</th></tr>
    </thead>
    <tbody>
      <tr><td>Position &amp; Derivatives</td><td>s(t), v(t)=s'(t), |v(t)|, a(t)=v'(t)</td><td><code>position()</code>, <code>velocity()</code>, <code>speed()</code>, <code>acceleration()</code></td></tr>
      <tr><td>Limit Definition</td><td>lim(&Delta;t&rarr;0) [s(t<sub>0</sub>+&Delta;t)-s(t<sub>0</sub>)]/&Delta;t</td><td><code>limit_convergence()</code></td></tr>
      <tr><td>Numerical Derivative</td><td>[f(t+h) - f(t-h)] / (2h)</td><td><code>numerical_derivative()</code></td></tr>
      <tr><td>Critical Points</td><td>v(t) = 0 and a(t) = 0</td><td><code>find_velocity_roots()</code>, <code>find_acceleration_root()</code></td></tr>
      <tr><td>Definite Integration</td><td>FTC &amp; Trapezoidal Rule (n slices)</td><td><code>analytical_displacement()</code>, <code>analytical_total_distance()</code>, <code>trapezoidal_integral()</code></td></tr>
    </tbody>
  </table>

  <p>
    <strong>Input Validation &amp; Usability:</strong> <code>parse_params()</code> in <code>app.py</code> validates numeric inputs, rejects negative start times or inverted intervals (t<sub>2</sub> &le; t<sub>1</sub>), bounds integration slices (2 &le; n &le; 10,000), and returns clear HTTP 400 error banners in the UI.
  </p>

  <!-- 9. SOURCE CODE -->
  <h2>9. Core Python Source Code</h2>
  <p>Below are the core calculus functions from <code>calculus_engine.py</code> (full application code is submitted in <code>calculus_engine.py</code> and <code>app.py</code>):</p>
  <pre class="code">def position(t, a, b, c, d):
    return a * (t ** 3) + b * (t ** 2) + c * t + d

def velocity(t, a, b, c):
    return 3.0 * a * (t ** 2) + 2.0 * b * t + c

def acceleration(t, a, b):
    return 6.0 * a * t + 2.0 * b

def numerical_derivative(func, t, h=1e-5):
    return (func(t + h) - func(t - h)) / (2.0 * h)

def analytical_displacement(t1, t2, a, b, c, d):
    return position(t2, a, b, c, d) - position(t1, a, b, c, d)

def trapezoidal_integral(func, t1, t2, n=100):
    dt = (t2 - t1) / n
    total = 0.5 * (func(t1) + func(t2))
    for i in range(1, n):
        total += func(t1 + i * dt)
    return total * dt</pre>

  <!-- 10. RESULTS -->
  <h2 class="page-break">10. Results and Graphical Representation</h2>

  <h3>10.1 Instantaneous Motion Telemetry (Default Model on [0, 8] s)</h3>
  <table class="data">
    <thead>
      <tr><th>Time t (s)</th><th>Position s(t) (m)</th><th>Velocity v(t) (m/s)</th><th>Speed (km/h)</th><th>Acceleration a(t) (m/s&sup2;)</th><th>Physical State</th></tr>
    </thead>
    <tbody>
      <tr><td>0.00</td><td>0.00</td><td>0.00</td><td>0.00</td><td>+9.00</td><td>Starts from rest</td></tr>
      <tr><td>2.00</td><td>14.00</td><td>+12.00</td><td>43.20</td><td>+3.00</td><td>Forward, speeding up</td></tr>
      <tr><td>3.00</td><td>27.00</td><td>+13.50</td><td>48.60</td><td>0.00</td><td>Peak forward velocity</td></tr>
      <tr><td>6.00</td><td>54.00</td><td>0.00</td><td>0.00</td><td>-9.00</td><td>Momentarily stopped (turning point)</td></tr>
      <tr><td>8.00</td><td>32.00</td><td>-24.00</td><td>86.40</td><td>-15.00</td><td>Reversing, speeding up backward</td></tr>
    </tbody>
  </table>

  <h3>10.2 Limit Convergence at t<sub>0</sub> = 4 s &amp; Integration Verification (n = 1000)</h3>
  <table class="data">
    <thead>
      <tr><th>&Delta;t (s)</th><th>Avg Velocity (m/s)</th><th>Error vs Exact (12.0 m/s)</th><th>Integral Metric</th><th>Analytical</th><th>Trapezoidal</th></tr>
    </thead>
    <tbody>
      <tr><td>1.00000</td><td>10.000000</td><td>2.00000000</td><td><strong>Net Displacement</strong></td><td>32.0000 m</td><td>31.9999 m</td></tr>
      <tr><td>0.10000</td><td>11.845000</td><td>0.15500000</td><td><strong>Total Distance</strong></td><td>76.0000 m</td><td>75.9999 m</td></tr>
      <tr><td>0.00100</td><td>11.998500</td><td>0.00150050</td><td>Forward Segment [0, 6]</td><td>+54.0000 m</td><td>54.0000 m</td></tr>
      <tr><td>0.00001</td><td>11.999985</td><td>0.00001500</td><td>Reverse Segment [6, 8]</td><td>-22.0000 m</td><td>22.0000 m</td></tr>
    </tbody>
  </table>

  <div class="figure">
    <img src="{g1}" alt="Position, Velocity, and Acceleration Curves" style="max-height: 155mm;" />
    <div class="figure-cap">Figure 1: Synchronized position s(t), velocity v(t), and acceleration a(t) curves with turning points and peak velocity marked.</div>
  </div>

  <div class="figure page-break">
    <img src="{g2}" alt="Limit Definition Secant Lines to Tangent" />
    <div class="figure-cap">Figure 2: Secant lines for &Delta;t = 3s, 2s, 1s rotating into the exact tangent line (v = 12 m/s) at t = 4 s.</div>
  </div>

  <div class="figure">
    <img src="{g3}" alt="Net Displacement vs Total Distance Integration" />
    <div class="figure-cap">Figure 3: Definite integration comparing signed area under v(t) (32 m GPS displacement) against unsigned area under |v(t)| (76 m odometer distance).</div>
  </div>

  <div class="figure">
    <img src="{g4}" alt="Smart Water Tank Continuity Modes" />
    <div class="figure-cap">Figure 4: Smart Water Tank volume V(t) comparing a Smooth Continuous Valve, a Pipe Surge Jump Discontinuity, and a Sensor Dropout Removable Hole at t = 4 min.</div>
  </div>

  <!-- 11. CONCLUSION -->
  <h2>11. Conclusion</h2>
  <p>
    This project demonstrates how calculus concepts directly govern physical motion and translate naturally into working Python software. First and second derivatives reveal instantaneous speed, direction, braking, and exact turning points; limits explain how computers approximate instantaneous rates using finite steps; and definite integration clarifies why total distance traveled (76 m) exceeds net displacement (32 m) whenever a vehicle reverses.
  </p>
  <div class="callout">
    <strong>Model Limitations:</strong> Because a cubic polynomial implies linear acceleration a(t) = 6at + 2b, velocity grows without bound for very large time values. Real vehicles involve speed limits, gear shifts, and aerodynamic drag, which require piecewise functions or differential equations in advanced automotive engineering.
  </div>

  <!-- 12. REFERENCES -->
  <h2>12. References</h2>
  <ol>
    <li>Stewart, J. (2020). <em>Calculus: Early Transcendentals</em> (9th ed.). Cengage Learning.</li>
    <li>Anton, H., Bivens, I., &amp; Davis, S. (2016). <em>Calculus</em> (11th ed.). Wiley.</li>
    <li>Python Software Foundation. <em>Python 3 Documentation</em>. https://docs.python.org/3/</li>
    <li>Pallets Projects. <em>Flask Web Framework Documentation</em>. https://flask.palletsprojects.com/</li>
    <li>Hunter, J. D. (2007). <em>Matplotlib: A 2D Graphics Environment</em>. Computing in Science &amp; Engineering, 9(3), 90-95.</li>
  </ol>

</body>
</html>"""


def build_viva_html():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Viva &amp; Presentation Q&amp;A Cheatsheet</title>
  <style>{COMMON_PRINT_CSS}</style>
</head>
<body>
  <div style="border-bottom: 2pt solid #17181c; padding-bottom: 8pt; margin-bottom: 12pt;">
    <div class="cover-kicker" style="margin-bottom: 4pt;">Presentation &amp; Viva Quick-Reference Guide</div>
    <h1 style="font-size: 20pt; margin: 0;">Speed, Velocity &amp; Acceleration Calculator</h1>
    <p style="margin: 4pt 0 0; color: #4b505c; font-size: 9.5pt;">
      Model: s(t) = -0.5t&sup3; + 4.5t&sup2; &nbsp;|&nbsp; v(t) = -1.5t&sup2; + 9t &nbsp;|&nbsp; a(t) = -3t + 9 &nbsp;|&nbsp; Domain: t &isin; [0, 8] s
    </p>
  </div>

  <h2>1. Two-Minute Live Demo Script (4 Chapters)</h2>
  <ol>
    <li><strong>Chapter 1 &mdash; Continuity (Water Tank Valve):</strong> Switch between <em>Smooth valve</em>, <em>Pipe surge</em>, and <em>Sensor glitch</em>, then click <em>Replay test at t = 4</em>. Show how the water surface aligns horizontally with V(t) and how Python checks Left Limit, Right Limit, and V(4).</li>
    <li><strong>Chapter 2 &mdash; Limits (Speed Cameras &amp; Radar):</strong> Click <em>Close the gap</em> to slide Gate B into Gate A (&Delta;t &rarr; 0). Watch the orange 2-camera needle merge onto the green true-speed needle while the &Delta;s/&Delta;t triangle collapses into the tangent line.</li>
    <li><strong>Chapter 3 &mdash; Derivatives (Self-Driving Car &amp; 3D Track):</strong> Click <em>Drive</em> on the 3D highway. Show the car pitching under acceleration/braking, brake lights turning on when v&middot;a &lt; 0, and drag the curves below to show the tangent slopes matching v(t) and a(t).</li>
    <li><strong>Chapter 4 &mdash; Integration (Odometer vs. GPS):</strong> Click <em>Drive the route</em> and <em>Refine the slices</em> to show why GPS net displacement (32 m) differs from odometer total distance (76 m), and how Trapezoidal slices converge to the exact Fundamental Theorem value.</li>
  </ol>

  <h2>2. Likely Calculus Viva Questions</h2>

  <div class="qa-card">
    <div class="qa-q">Q1: What is the difference between speed and velocity?</div>
    <p class="qa-a">Velocity v(t) = s'(t) includes direction (+ forward, - reverse). Speed |v(t)| is always non-negative. At t = 8 s, velocity is -24 m/s while speed is 24 m/s (86.4 km/h).</p>
  </div>

  <div class="qa-card">
    <div class="qa-q">Q2: Why is Total Distance (76 m) greater than Net Displacement (32 m)?</div>
    <p class="qa-a">The car travels +54 m forward on [0, 6] s, stops at t = 6 s, then reverses 22 m on [6, 8] s. Net displacement subtracts reverse motion (54 - 22 = 32 m), while total distance adds both segments (54 + 22 = 76 m).</p>
  </div>

  <div class="qa-card">
    <div class="qa-q">Q3: How do you tell if the vehicle is speeding up or slowing down?</div>
    <p class="qa-a">Compare the signs of v(t) and a(t). Same sign (v&middot;a &gt; 0) means speeding up (e.g., t = 2 s or t = 8 s). Opposite signs (v&middot;a &lt; 0) means slowing down / braking (e.g., t = 4 s).</p>
  </div>

  <div class="qa-card">
    <div class="qa-q">Q4: What is the significance of t = 3 s and t = 6 s?</div>
    <p class="qa-a">At t = 3 s, a(3) = 0, giving maximum velocity (13.5 m/s) and an inflection point on s(t). At t = 6 s, v(6) = 0, so the car momentarily stops at its maximum position (54 m) before reversing.</p>
  </div>

  <div class="qa-card">
    <div class="qa-q">Q5: Why is s(t) continuous on [0, 8]?</div>
    <p class="qa-a">Every polynomial is continuous and differentiable for all real numbers. Physically, a real vehicle cannot teleport instantaneously from one position to another.</p>
  </div>

  <h2>3. Likely Python Code Viva Questions</h2>

  <div class="qa-card code-qa">
    <div class="qa-q">Q6: How does Python calculate derivatives numerically without symbolic algebra?</div>
    <p class="qa-a">In <code>numerical_derivative(func, t, h=1e-5)</code>, we compute the central difference <code>(func(t + h) - func(t - h)) / (2 * h)</code>. Using a tiny step h = 10<sup>-5</sup> approximates the limit &Delta;t &rarr; 0 accurately.</p>
  </div>

  <div class="qa-card code-qa">
    <div class="qa-q">Q7: How does Python compute definite integrals numerically?</div>
    <p class="qa-a"><code>trapezoidal_integral(func, t1, t2, n)</code> divides [t<sub>1</sub>, t<sub>2</sub>] into n equal slices of width &Delta;t = (t<sub>2</sub> - t<sub>1</sub>)/n and sums the area of each trapezoid. Increasing n drives the error toward zero.</p>
  </div>

  <div class="qa-card code-qa">
    <div class="qa-q">Q8: How does your app handle total distance for any custom cubic polynomial?</div>
    <p class="qa-a"><code>find_velocity_roots()</code> solves 3at&sup2; + 2bt + c = 0 via the quadratic formula to locate every turning point inside [t<sub>1</sub>, t<sub>2</sub>]. <code>analytical_total_distance()</code> splits the interval at those roots and sums |s(t<sub>i+1</sub>) - s(t<sub>i</sub>)|.</p>
  </div>

  <div class="qa-card code-qa">
    <div class="qa-q">Q9: How is the web UI connected to Python?</div>
    <p class="qa-a"><code>app.py</code> runs a local Flask server. Whenever the user changes coefficients, presets, or slices, the UI sends a JSON request to <code>/api/analyze</code>, Python validates the inputs, runs all calculus calculations in <code>calculus_engine.py</code>, and returns exact results to render the 3D scene and graphs.</p>
  </div>
</body>
</html>"""


def render_pdf(browser_exe, html_content, out_pdf_path):
    tmp_html = out_pdf_path.replace(".pdf", ".print.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(html_content)
    try:
        file_url = "file:///" + os.path.abspath(tmp_html).replace("\\", "/")
        cmd = [
            browser_exe,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={os.path.abspath(out_pdf_path)}",
            file_url,
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)


def main():
    # Ensure high-DPI graphs exist before embedding
    ce.export_static_graphs(-0.5, 4.5, 0.0, 0.0, 0.0, 8.0, t0=4.0, output_dir=GRAPHS_DIR)
    browser = find_browser()

    report_pdf = os.path.join(BASE_DIR, "Project_Report.pdf")
    viva_pdf = os.path.join(BASE_DIR, "Viva_Cheatsheet.pdf")

    render_pdf(browser, build_report_html(), report_pdf)
    render_pdf(browser, build_viva_html(), viva_pdf)

    print("Generated PDFs successfully:")
    print(f"  1. {report_pdf} ({os.path.getsize(report_pdf):,} bytes)")
    print(f"  2. {viva_pdf} ({os.path.getsize(viva_pdf):,} bytes)")


if __name__ == "__main__":
    main()
