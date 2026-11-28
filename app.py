"""
app.py
======
Interactive Python Web Application demonstrating 4 Real-World Calculus Scenarios:
  1. Functions & Continuity  (Smart Water Tank Valve & Sensor Monitor)
  2. Limits                  (Highway Speed Radar Gates, dt -> 0)
  3. Derivatives             (Autonomous Car 3D Track & Live Dashboard)
  4. Integration             (GPS Odometer vs. Net Displacement)

Run:
    python app.py
"""

import os
import sys
import threading
import webbrowser
from flask import Flask, jsonify, render_template, request, send_from_directory

import calculus_engine as ce

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_dotenv(path):
    """Lightweight .env loader using only the Python standard library."""
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


load_dotenv(os.path.join(BASE_DIR, ".env"))

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["TEMPLATES_AUTO_RELOAD"] = True


def parse_params(data):
    """Validates incoming motion model parameters."""
    try:
        a = float(data.get("a", -0.5))
        b = float(data.get("b", 4.5))
        c = float(data.get("c", 0.0))
        d = float(data.get("d", 0.0))
        t1 = float(data.get("t1", 0.0))
        t2 = float(data.get("t2", 8.0))
        t0 = float(data.get("t0", 4.0))
        n = int(data.get("n", 100))
    except (TypeError, ValueError):
        return None, "All model coefficients and time bounds must be valid numbers."

    if t1 < 0:
        return None, "Start time t1 must be >= 0 seconds."
    if t2 <= t1:
        return None, "End time t2 must be strictly greater than start time t1."
    if t2 - t1 > 120:
        return None, "Time interval (t2 - t1) must be 120 seconds or less."
    if n < 2 or n > 10000:
        return None, "GPS sampling pings n must be between 2 and 10,000."
    if not (t1 <= t0 <= t2):
        t0 = (t1 + t2) / 2.0

    return (a, b, c, d, t1, t2, t0, n), None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/continuity", methods=["POST"])
def api_continuity():
    payload = request.get_json(silent=True) or {}
    mode = str(payload.get("mode", "continuous"))
    try:
        t_probe = float(payload.get("t_probe", 4.0))
    except (TypeError, ValueError):
        return jsonify({"error": "Probe time must be a valid number."}), 400
    if not (0.0 <= t_probe <= 8.0):
        return jsonify({"error": "Probe time must be between 0 and 8 minutes."}), 400
    return jsonify(ce.analyze_continuity(mode=mode, t_probe=t_probe))


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    payload = request.get_json(silent=True) or {}
    parsed, err = parse_params(payload)
    if err:
        return jsonify({"error": err}), 400
    a, b, c, d, t1, t2, t0, n = parsed
    return jsonify(ce.full_analysis(a, b, c, d, t1, t2, t0=t0, n=n))


@app.route("/api/export-graphs", methods=["POST"])
def api_export_graphs():
    payload = request.get_json(silent=True) or {}
    parsed, err = parse_params(payload)
    if err:
        return jsonify({"error": err}), 400
    a, b, c, d, t1, t2, t0, _ = parsed
    out_dir = os.path.join(BASE_DIR, "graphs")
    paths = ce.export_static_graphs(a, b, c, d, t1, t2, t0=t0, output_dir=out_dir)
    return jsonify({
        "saved": [os.path.basename(p) for p in paths],
        "directory": out_dir,
    })


@app.route("/graphs/<path:filename>")
def serve_graph(filename):
    return send_from_directory(os.path.join(BASE_DIR, "graphs"), filename)


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5050"))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    auto_open = os.environ.get("AUTO_OPEN_BROWSER", "true").lower() == "true"
    url = f"http://{host}:{port}"
    if auto_open and "--no-browser" not in sys.argv:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    print(f"Calculus in Motion running at {url}")
    app.run(host=host, port=port, debug=debug)
