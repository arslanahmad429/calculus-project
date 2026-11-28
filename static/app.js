/* Calculus in Motion
   One unified RAF loop, physics-damped needles/water/suspension, crisp high-DPI canvases,
   and visual sightlines that connect each physical mechanism directly to its calculus graph. */
(function () {
  "use strict";

  // ------------------------------------------------------------------ helpers
  const $ = (id) => document.getElementById(id);
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const damp = (cur, target, lambda, dt) => lerp(cur, target, 1 - Math.exp(-lambda * dt));
  const easeOut = (t) => 1 - Math.pow(1 - t, 3);
  const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const TAU = Math.PI * 2;

  const C = {};
  function readColors() {
    const cs = getComputedStyle(document.documentElement);
    ["paper", "panel", "ink", "muted", "rule", "s", "v", "a", "road"].forEach((k) => {
      C[k] = cs.getPropertyValue("--" + k).trim();
    });
  }
  function hexA(hex, alpha) {
    let h = (hex || "#1a1916").replace("#", "");
    if (h.length === 3) h = h.split("").map((x) => x + x).join("");
    const n = parseInt(h, 16);
    return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${alpha})`;
  }
  const SANS = "'Instrument Sans', system-ui, sans-serif";
  const MONO = "'IBM Plex Mono', monospace";

  function text(ctx, str, x, y, o = {}) {
    ctx.font = `${o.weight || 500} ${o.size || 12}px ${o.mono ? MONO : SANS}`;
    ctx.fillStyle = o.color || C.muted;
    ctx.textAlign = o.align || "left";
    ctx.textBaseline = o.base || "alphabetic";
    ctx.fillText(str, x, y);
  }

  function niceTicks(a, b, n) {
    const raw = (b - a) / n;
    if (raw <= 0) return [a];
    const p = Math.pow(10, Math.floor(Math.log10(raw)));
    const f = raw / p;
    const step = (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p;
    const out = [];
    for (let v = Math.ceil(a / step) * step; v <= b + 1e-9; v += step) out.push(+v.toFixed(6));
    return out;
  }

  function plot(ctx, x, y, w, h, x0, x1, y0, y1, o = {}) {
    const mx = (t) => x + ((t - x0) / (x1 - x0)) * w;
    const my = (v) => y + h - ((v - y0) / (y1 - y0)) * h;
    ctx.lineWidth = 1;
    const yticks = o.yticks || niceTicks(y0, y1, o.yt || 3);
    yticks.forEach((v) => {
      if (v < y0 - 1e-6 || v > y1 + 1e-6) return;
      ctx.strokeStyle = v === 0 ? C.muted : C.rule;
      ctx.beginPath(); ctx.moveTo(x, my(v)); ctx.lineTo(x + w, my(v)); ctx.stroke();
      text(ctx, String(v), x - 8, my(v) + 4, { align: "right", size: 11, mono: true });
    });
    if (o.xlabels) {
      const xticks = o.xticks || niceTicks(x0, x1, o.xt || 4);
      xticks.forEach((t) => {
        ctx.strokeStyle = C.muted;
        ctx.beginPath(); ctx.moveTo(mx(t), y + h); ctx.lineTo(mx(t), y + h + 5); ctx.stroke();
        text(ctx, String(t), mx(t), y + h + 18, { align: "center", size: 11, mono: true });
      });
    }
    return { mx, my };
  }

  function reveal(ctx, x, y, w, h, fn) {
    const p = S.revealE;
    if (p >= 0.999) { fn(); return; }
    ctx.save();
    ctx.beginPath(); ctx.rect(x - 6, y - 12, (w + 12) * p, h + 24); ctx.clip();
    fn();
    ctx.restore();
  }

  // ------------------------------------------------------------------ state
  const PRESETS = {
    city: { a: -0.5, b: 4.5, c: 0, d: 0, t1: 0, t2: 8, t0: 4.0, n: 100 },
    launch: { a: -0.15, b: 2.4, c: 1.5, d: 0, t1: 0, t2: 12, t0: 5.0, n: 100 },
    brake: { a: 0.1, b: -2.2, c: 14, d: 0, t1: 0, t2: 10, t0: 3.0, n: 100 },
  };
  const MODE_NOTES = {
    continuous: "The valve eases the inflow from 10 to 4 litres per minute at minute 4. The water level bends cleanly without breaking.",
    jump: "An emergency dump valve opens at minute 4, adding 28 litres instantaneously. The limit does not exist and the pipe takes a pressure surge.",
    removable: "The water inside the tank stays smooth, but the level sensor glitches for one instant at minute 4 and reports 15 L. The limit still reads 40 L.",
  };

  const S = {
    scene: "continuity",
    revealE: 1, revealP: 1,
    tank: {
      mode: "continuous", t: 3.2, prevT: 3.2, playing: false, data: null,
      level: 32 / 90, impulse: 0, shake: 0, glitch: 0, flow: 10, flowShown: 10,
      valve: 1.3, phase: 0,
      test: { started: true, running: false, p: 5.0 },
    },
    motion: {
      params: { ...PRESETS.city }, analysis: null, t: 2, playing: false, hit: null,
      pitch: 0, camX: 14, velLen: 1.6, accLen: 0.8,
    },
    radar: {
      t0: 4.0, dt: 2.0, shrinking: false,
      needleAvg: 25.2, needleExact: 43.2, phase: 0.35,
      flashA: 0, flashB: 0, prevCarT: 3.1,
    },
    integ: { t: 8, playing: false, n: 100, nShown: 100, refining: false, disp: 32, dist: 76 },
  };

  const evalS = (t) => { const p = S.motion.params; return p.a * t * t * t + p.b * t * t + p.c * t + p.d; };
  const evalV = (t) => { const p = S.motion.params; return 3 * p.a * t * t + 2 * p.b * t + p.c; };
  const evalA = (t) => { const p = S.motion.params; return 6 * p.a * t + 2 * p.b; };
  const tankSensor = (t, m) => {
    if (m === "continuous") return t <= 4 ? 10 * t : 40 + 4 * (t - 4);
    if (m === "jump") return t < 4 ? 10 * t : 68 + 3 * (t - 4);
    return Math.abs(t - 4) < 0.03 ? 15 : t < 4 ? 10 * t : 40 + 4 * (t - 4);
  };
  const tankTrue = (t, m) => (m === "removable" ? (t <= 4 ? 10 * t : 40 + 4 * (t - 4)) : tankSensor(t, m));

  function showStatus(msg, type) {
    const el = $("statusBanner");
    el.textContent = msg; el.className = "status-banner " + type; el.hidden = false;
    clearTimeout(showStatus._t);
    if (type === "success") showStatus._t = setTimeout(() => { el.hidden = true; }, 4200);
  }

  async function api(path, body) {
    const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "Request failed");
    return d;
  }
  function engine(ok, label) {
    $("engineStatus").dataset.state = ok ? "ok" : "bad";
    $("engineText").textContent = label;
  }

  // ------------------------------------------------------------------ crisp high-DPI stage
  class Stage {
    constructor(id, ratioFn, draw) {
      this.c = $(id); this.ratioFn = ratioFn; this.draw = draw;
      this.ctx = this.c.getContext("2d"); this.w = 0; this.h = 0; this.dpr = 1;
      new ResizeObserver(() => {
        if (this.resize()) this.render();
      }).observe(this.c.parentElement);
      this.resize();
    }
    resize() {
      const w = this.c.parentElement.clientWidth;
      if (!w) return false;
      const h = Math.round(w / this.ratioFn(w));
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const pw = Math.round(w * dpr), ph = Math.round(h * dpr);
      // Only mutate canvas backing store when dimensions actually change (avoids blank wipe!)
      if (this.w === w && this.h === h && this.c.width === pw && this.c.height === ph) {
        return false;
      }
      this.w = w; this.h = h; this.dpr = dpr;
      this.c.width = pw; this.c.height = ph;
      this.c.style.height = h + "px";
      return true;
    }
    render() {
      if (!this.w) { this.resize(); if (!this.w) return; }
      const ctx = this.ctx;
      ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
      ctx.clearRect(0, 0, this.w, this.h);
      ctx.fillStyle = C.panel; ctx.fillRect(0, 0, this.w, this.h);
      ctx.lineJoin = "round"; ctx.lineCap = "round";
      this.draw(ctx, this.w, this.h);
    }
  }

  // ================================================================== 1. CONTINUITY
  function drawTank(ctx, w, h) {
    const T = S.tank, narrow = w < 620;
    const maxV = 90;
    // Align tank vertical bounds identically with the graph y-axis [0..90 L] so sightline is strictly horizontal!
    const topY = h * 0.22, botY = h * 0.84, spanH = botY - topY;
    const tank = { x: w * 0.11, y: topY, w: w * (narrow ? 0.28 : 0.23), h: spanH };
    const gx = w * (narrow ? 0.54 : 0.50);
    const gr = { x: gx, y: topY, w: w - gx - w * 0.04, h: spanH };
    const cx = tank.x + tank.w / 2, pipeY = h * 0.09;
    const trueV = tankTrue(T.t, T.mode);
    const sensorV = T.glitch > 0 ? 15 : tankSensor(T.t, T.mode);

    // inlet pipe + rotating valve + mini pressure gauge
    ctx.fillStyle = C.muted;
    ctx.fillRect(0, pipeY, cx + 6, 11);
    ctx.fillRect(cx - 6, pipeY, 12, tank.y - pipeY + 4);
    const vx = Math.max(36, tank.x * 0.52);
    ctx.fillStyle = C.panel; ctx.strokeStyle = C.ink; ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.arc(vx, pipeY + 5.5, 14, 0, TAU); ctx.fill(); ctx.stroke();
    ctx.save(); ctx.translate(vx, pipeY + 5.5); ctx.rotate(T.valve);
    ctx.strokeStyle = T.impulse > 0.06 ? C.a : C.ink; ctx.lineWidth = 3.2;
    ctx.beginPath(); ctx.moveTo(-9, 0); ctx.lineTo(9, 0); ctx.stroke(); ctx.restore();
    text(ctx, "valve", vx, pipeY - 9, { align: "center", size: 11 });

    // Pipe pressure badge (spikes on jump discontinuity)
    const pGaugeX = cx + 44, pGaugeY = pipeY + 5;
    const pressure = clamp(0.28 + T.impulse * 0.72, 0.2, 1);
    ctx.fillStyle = C.panel; ctx.strokeStyle = pressure > 0.65 ? C.a : C.rule; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(pGaugeX, pGaugeY, 13, 0, TAU); ctx.fill(); ctx.stroke();
    const pAng = Math.PI * 0.8 + pressure * Math.PI * 1.4;
    ctx.strokeStyle = pressure > 0.65 ? C.a : C.ink; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(pGaugeX, pGaugeY); ctx.lineTo(pGaugeX + Math.cos(pAng) * 9, pGaugeY + Math.sin(pAng) * 9); ctx.stroke();
    text(ctx, pressure > 0.65 ? "SURGE!" : "pressure", pGaugeX + 18, pGaugeY + 4, {
      color: pressure > 0.65 ? C.a : C.muted, weight: pressure > 0.65 ? 700 : 500, size: 11,
    });

    // tank body (shakes on surge)
    const wy = tank.y + tank.h * (1 - clamp(T.level, 0, 1));
    ctx.save();
    ctx.translate(Math.sin(T.phase * 14) * T.shake * 3.5, 0);
    if (T.level < 0.99) {
      const sw = 2.5 + T.flowShown * 0.42;
      ctx.strokeStyle = hexA(C.s, 0.55); ctx.lineWidth = sw;
      ctx.beginPath(); ctx.moveTo(cx, tank.y + 2); ctx.lineTo(cx, wy); ctx.stroke();
      ctx.strokeStyle = hexA("#ffffff", 0.65); ctx.lineWidth = Math.max(1, sw * 0.28);
      ctx.setLineDash([7, 13]); ctx.lineDashOffset = -T.phase * 48;
      ctx.beginPath(); ctx.moveTo(cx, tank.y + 2); ctx.lineTo(cx, wy); ctx.stroke(); ctx.setLineDash([]);
    }

    // Animated water + surface wave + splash ring
    ctx.save();
    ctx.beginPath(); ctx.rect(tank.x + 2, tank.y, tank.w - 4, tank.h - 1); ctx.clip();
    const amp = 2.0 + T.impulse * 11;
    ctx.beginPath(); ctx.moveTo(tank.x, tank.y + tank.h);
    for (let x = 0; x <= tank.w; x += 4) {
      const yy = wy + Math.sin(x * 0.075 + T.phase * 2.4) * amp + Math.sin(x * 0.16 - T.phase * 3.2) * amp * 0.35;
      ctx.lineTo(tank.x + x, yy);
    }
    ctx.lineTo(tank.x + tank.w, tank.y + tank.h); ctx.closePath();
    ctx.fillStyle = hexA(C.s, 0.78); ctx.fill();
    // Crisp meniscus highlight along surface
    ctx.strokeStyle = hexA("#ffffff", 0.5); ctx.lineWidth = 1.6;
    ctx.beginPath();
    for (let x = 2; x <= tank.w - 2; x += 4) {
      const yy = wy + Math.sin(x * 0.075 + T.phase * 2.4) * amp + Math.sin(x * 0.16 - T.phase * 3.2) * amp * 0.35;
      if (x === 2) ctx.moveTo(tank.x + x, yy); else ctx.lineTo(tank.x + x, yy);
    }
    ctx.stroke();
    ctx.restore();

    // Tank walls
    ctx.strokeStyle = C.ink; ctx.lineWidth = 3.5;
    ctx.beginPath(); ctx.moveTo(tank.x, tank.y); ctx.lineTo(tank.x, tank.y + tank.h);
    ctx.lineTo(tank.x + tank.w, tank.y + tank.h); ctx.lineTo(tank.x + tank.w, tank.y); ctx.stroke();
    ctx.restore();

    // Litre ticks matching graph ticks [0, 20, 40, 60, 80]
    [0, 20, 40, 60, 80].forEach((lv) => {
      const y = tank.y + tank.h * (1 - lv / maxV);
      ctx.strokeStyle = C.muted; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(tank.x - 8, y); ctx.lineTo(tank.x - 2, y); ctx.stroke();
      text(ctx, lv + " L", tank.x - 12, y + 4, { align: "right", size: 11, mono: true });
    });

    // Graph on right
    text(ctx, "Volume V(t), litres", gr.x, gr.y - 12, { size: 12, weight: 600, color: C.ink });
    text(ctx, "minutes", gr.x + gr.w, gr.y + gr.h + 32, { align: "right", size: 11 });
    const g = plot(ctx, gr.x, gr.y, gr.w, gr.h, 0, 8, 0, maxV, {
      yticks: [0, 20, 40, 60, 80], xlabels: true, xticks: [0, 2, 4, 6, 8],
    });

    // Horizontal sightline linking real water surface directly to the graph point!
    ctx.strokeStyle = hexA(C.s, 0.42); ctx.lineWidth = 1.4; ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(tank.x + tank.w + 2, wy); ctx.lineTo(g.mx(T.t), wy); ctx.stroke();
    ctx.setLineDash([]);

    // Level readout between tank & graph
    const midX = tank.x + tank.w + 10;
    text(ctx, trueV.toFixed(1) + " L", midX, wy - 6, { color: C.ink, weight: 700, size: 12.5, mono: true });
    text(ctx, "actual level", midX, wy + 12, { size: 10.5 });

    if (T.mode === "removable" && (T.glitch > 0 || Math.abs(T.t - 4) < 0.08)) {
      const sy = g.my(15);
      ctx.strokeStyle = C.a; ctx.setLineDash([3, 3]);
      ctx.beginPath(); ctx.moveTo(tank.x + tank.w, sy); ctx.lineTo(g.mx(4), sy); ctx.stroke(); ctx.setLineDash([]);
      text(ctx, "sensor: 15.0 L", midX, sy - 6, { color: C.a, weight: 700, size: 11.5, mono: true });
    }
    text(ctx, "Inflow " + T.flowShown.toFixed(1) + " L/min", tank.x, tank.y + tank.h + 28, { mono: true, size: 12, color: C.ink });

    // Piecewise curve
    const rightEnd = T.mode === "jump" ? 80 : 56, rightStart = T.mode === "jump" ? 68 : 40;
    const pieces = (col, lw) => {
      ctx.strokeStyle = col; ctx.lineWidth = lw;
      ctx.beginPath(); ctx.moveTo(g.mx(0), g.my(0)); ctx.lineTo(g.mx(4), g.my(40)); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(g.mx(4), g.my(rightStart)); ctx.lineTo(g.mx(8), g.my(rightEnd)); ctx.stroke();
    };
    reveal(ctx, gr.x, gr.y, gr.w, gr.h, () => {
      pieces(hexA(C.muted, 0.35), 2);
      ctx.save(); ctx.beginPath();
      ctx.rect(gr.x - 4, gr.y - 6, g.mx(clamp(T.t, 0, 8)) - gr.x + 4, gr.h + 12); ctx.clip();
      pieces(C.s, 3.2); ctx.restore();
    });

    // Event line t = 4
    ctx.strokeStyle = C.rule; ctx.setLineDash([3, 5]);
    ctx.beginPath(); ctx.moveTo(g.mx(4), gr.y); ctx.lineTo(g.mx(4), gr.y + gr.h); ctx.stroke(); ctx.setLineDash([]);

    const ring = (v, filled, col) => {
      ctx.beginPath(); ctx.arc(g.mx(4), g.my(v), 6, 0, TAU);
      if (filled) { ctx.fillStyle = col; ctx.fill(); }
      else { ctx.fillStyle = C.panel; ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 2.4; ctx.stroke(); }
    };
    if (T.mode === "continuous") ring(40, true, C.s);
    else if (T.mode === "jump") { ring(40, false, C.a); ring(68, true, C.a); }
    else { ring(40, false, C.s); ring(15, true, C.a); }

    // Live cursor dot
    ctx.beginPath(); ctx.arc(g.mx(T.t), g.my(sensorV), 5.5, 0, TAU);
    ctx.fillStyle = (T.glitch > 0 || (T.mode === "removable" && Math.abs(T.t - 4) < 0.08)) ? C.a : C.ink; ctx.fill();

    // Animated left/right limit dots during continuity test
    const test = T.test;
    if (test.started && T.data) {
      const p = test.p, d = T.data;
      const rf = (t) => (T.mode === "jump" ? 68 + 3 * (t - 4) : 40 + 4 * (t - 4));
      const lx = 4 - 1.8 * (1 - easeOut(clamp(p / 1.1, 0, 1)));
      ctx.beginPath(); ctx.arc(g.mx(lx), g.my(10 * lx), 5.5, 0, TAU); ctx.fillStyle = C.v; ctx.fill();
      if (p >= 1.1) {
        text(ctx, "LHL " + d.lhl.toFixed(0) + "L", g.mx(4) - 10, g.my(d.lhl) - 10, { color: C.v, weight: 700, mono: true, size: 11, align: "right" });
      }
      if (p > 1.1) {
        const rx = 4 + 1.8 * (1 - easeOut(clamp((p - 1.1) / 1.1, 0, 1)));
        ctx.beginPath(); ctx.arc(g.mx(rx), g.my(rf(rx)), 5.5, 0, TAU); ctx.fillStyle = C.s; ctx.fill();
      }
      if (p >= 2.2) {
        text(ctx, "RHL " + d.rhl.toFixed(0) + "L", g.mx(4) + 12, g.my(d.rhl) + (d.rhl > d.lhl ? -10 : 18), { color: C.s, weight: 700, mono: true, size: 11 });
      }
      if (p >= 2.8 && !d.limit_exists) {
        ctx.strokeStyle = C.a; ctx.lineWidth = 2.8;
        ctx.beginPath(); ctx.moveTo(g.mx(4) + 14, g.my(d.lhl)); ctx.lineTo(g.mx(4) + 14, g.my(d.rhl)); ctx.stroke();
        text(ctx, "jump +" + Math.abs(d.rhl - d.lhl).toFixed(0) + "L", g.mx(4) + 22, (g.my(d.lhl) + g.my(d.rhl)) / 2 + 4, { color: C.a, weight: 700, mono: true, size: 11.5 });
      }
    }
  }

  function updateTank(dt) {
    const T = S.tank;
    T.prevT = T.t;
    if (T.playing) { T.t += dt * 1.05; if (T.t >= 8) { T.t = 0; T.prevT = 0; } $("tankTimeSlider").value = T.t; }
    if (T.prevT < 4 && T.t >= 4) {
      if (T.mode === "jump") { T.impulse = 1; T.shake = 1; }
      if (T.mode === "removable") T.glitch = 1.0;
    }
    const flowTarget = T.t < 4 ? 10 : T.mode === "jump" ? 3 : 4;
    T.flow = damp(T.flow, flowTarget, 5, dt);
    T.flowShown = T.flow + T.impulse * 36;
    T.valve = damp(T.valve, (flowTarget / 10) * 1.3, 7, dt);
    T.level = damp(T.level, tankTrue(T.t, T.mode) / 90, 7, dt);
    T.impulse *= Math.exp(-3.0 * dt); T.shake *= Math.exp(-3.8 * dt);
    T.glitch = Math.max(0, T.glitch - dt);
    if (!reduced()) T.phase += dt * (1.7 + T.impulse * 12);
    if (T.test.running) { T.test.p += dt; if (T.test.p > 4.2) T.test.running = false; }
    $("tankTimeLabel").textContent = T.t.toFixed(2) + " min";
    updateChecks();
  }

  function updateChecks() {
    const T = S.tank, d = T.data, p = T.test.p;
    const defs = [
      { at: 1.1, ok: true, txt: () => `V approaches ${d.lhl.toFixed(1)} L` },
      { at: 2.2, ok: true, txt: () => `V approaches ${d.rhl.toFixed(1)} L` },
      { at: 2.8, ok: d && d.limit_exists, txt: () => d.limit_exists ? `Yes, limit = ${d.lhl.toFixed(1)} L` : `No (${d.lhl.toFixed(1)} L vs ${d.rhl.toFixed(1)} L)` },
      { at: 3.4, ok: d && d.is_continuous, txt: () => (d.is_continuous ? "Yes" : "No") + `, V(4) = ${d.value.toFixed(1)} L` },
    ];
    let active = -1;
    document.querySelectorAll("#contChecks li").forEach((li, i) => {
      const o = li.querySelector("output");
      if (!T.test.started || !d) { li.className = ""; o.textContent = "Waiting"; return; }
      if (p >= defs[i].at) { li.className = defs[i].ok ? "pass" : "fail"; o.textContent = defs[i].txt(); }
      else { li.className = ""; if (active < 0) active = i; o.textContent = i === active ? "Measuring..." : "Waiting"; }
    });
    const v = $("contVerdict");
    if (T.test.started && d && p >= 3.4) {
      v.textContent = d.verdict.charAt(0) + d.verdict.slice(1).toLowerCase();
      v.className = "verdict " + (d.is_continuous ? "pass" : "fail");
      $("contExplanation").textContent = d.explanation;
    } else if (T.test.running) {
      v.textContent = "Walking toward minute 4..."; v.className = "verdict";
    }
  }

  async function fetchContinuity(replayAnim) {
    try {
      const d = await api("/api/continuity", { mode: S.tank.mode, t_probe: 4 });
      S.tank.data = d; engine(true, "Python engine connected");
      if (replayAnim) S.tank.test = { started: true, running: true, p: 0 };
      else S.tank.test = { started: true, running: false, p: 4.5 };
      updateChecks();
    } catch (e) { engine(false, "Python engine offline"); showStatus(e.message, "error"); }
  }

  // ================================================================== 2. LIMITS
  function radarGeometry(w, h) {
    const wide = w >= 720;
    return {
      wide,
      road: wide ? { x: 32, y: h * 0.1, w: w * 0.62 - 32, h: h * 0.8 } : { x: 20, y: h * 0.05, w: w - 40, h: h * 0.48 },
      gauge: wide ? { cx: w * 0.81, cy: h * 0.66, r: Math.min(w * 0.135, h * 0.44) } : { cx: w / 2, cy: h * 0.84, r: Math.min(w * 0.28, h * 0.30) },
    };
  }

  function drawRadar(ctx, w, h) {
    const A = S.motion.analysis, R = S.radar;
    if (!A) return;
    const { t1, t2 } = A.params, t0 = R.t0, tB = Math.min(t2, t0 + R.dt);
    const G = radarGeometry(w, h);
    const sMin = A.range.min_s - 4, sMax = A.range.max_s + 4;
    const mapS = (s) => G.road.x + ((s - sMin) / (sMax - sMin)) * G.road.w;
    const roadY = G.road.y + G.road.h * 0.64, bandH = Math.min(56, G.road.h * 0.28);

    // Road deck + lane markings + metre ruler
    ctx.fillStyle = C.road; ctx.fillRect(G.road.x, roadY - bandH / 2, G.road.w, bandH);
    ctx.strokeStyle = "#f3f0e8"; ctx.lineWidth = 2; ctx.setLineDash([16, 14]);
    ctx.beginPath(); ctx.moveTo(G.road.x + 6, roadY); ctx.lineTo(G.road.x + G.road.w - 6, roadY); ctx.stroke(); ctx.setLineDash([]);
    niceTicks(sMin, sMax, 6).forEach((s) => {
      if (s < sMin || s > sMax) return;
      ctx.strokeStyle = C.muted; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(mapS(s), roadY + bandH / 2); ctx.lineTo(mapS(s), roadY + bandH / 2 + 6); ctx.stroke();
      text(ctx, s + " m", mapS(s), roadY + bandH / 2 + 20, { align: "center", size: 11, mono: true });
    });

    // Moving car passing through Gate A and Gate B
    const u = R.phase % 1;
    const tcar = clamp(lerp(Math.max(t1, t0 - 1.1), Math.min(t2, tB + 1.0), u), t1, t2);
    const carS = evalS(tcar), carX = mapS(carS), carV = evalV(tcar);
    const passedA = tcar >= t0, passedB = tcar >= tB;
    const merged = R.dt < 0.08;

    const xa = mapS(evalS(t0)), xb = mapS(evalS(tB));
    const topA = G.road.y + 18, topB = G.road.y + (merged ? 18 : 50);

    // Laser radar beam cone when merged
    if (merged) {
      ctx.fillStyle = hexA(C.v, 0.16);
      ctx.beginPath();
      ctx.moveTo(xa, topA + 22);
      ctx.lineTo(xa - 24, roadY + bandH / 2);
      ctx.lineTo(xa + 24, roadY + bandH / 2);
      ctx.closePath();
      ctx.fill();
    }

    // Overhead camera gantries + flash halo
    const drawGate = (x, label, col, lit, flash, top) => {
      if (flash > 0.05) {
        ctx.fillStyle = hexA(col, flash * 0.35);
        ctx.beginPath(); ctx.arc(x, top + 11, 20 + (1 - flash) * 18, 0, TAU); ctx.fill();
      }
      ctx.strokeStyle = col; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(x, roadY + bandH / 2); ctx.lineTo(x, top + 20); ctx.stroke();
      ctx.fillStyle = lit ? col : C.panel;
      ctx.beginPath(); ctx.roundRect(x - 28, top, 56, 22, 5); ctx.fill(); ctx.stroke();
      text(ctx, label, x, top + 15, { align: "center", color: lit ? "#ffffff" : col, weight: 700, size: 11.5 });
    };
    drawGate(xa, merged ? "RADAR" : "GATE A", C.v, passedA, R.flashA, topA);
    if (!merged) drawGate(xb, "GATE B", C.a, passedB, R.flashB, topB);

    text(ctx, `t₀ = ${t0.toFixed(2)}s`, xa, topA - 6, { align: "center", size: 11, mono: true, color: C.ink });
    if (!merged && Math.abs(xb - xa) > 58) {
      text(ctx, `t₀+Δt = ${tB.toFixed(2)}s`, xb, topB - 6, { align: "center", size: 11, mono: true, color: C.ink });
    }

    // Span bracket showing Δs and Δt between the two cameras
    if (!merged) {
      const by = roadY - bandH / 2 - 14;
      ctx.strokeStyle = C.ink; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(xa, by); ctx.lineTo(xb, by); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(xa, by - 4); ctx.lineTo(xa, by + 4); ctx.moveTo(xb, by - 4); ctx.lineTo(xb, by + 4); ctx.stroke();
      const spanTxt = `Δs = ${(evalS(tB) - evalS(t0)).toFixed(1)} m  /  Δt = ${(tB - t0).toFixed(2)} s`;
      ctx.font = `600 11px ${MONO}`;
      const tw = ctx.measureText(spanTxt).width + 12;
      const mx = (xa + xb) / 2;
      ctx.fillStyle = C.panel;
      ctx.fillRect(mx - tw / 2, by - 19, tw, 16);
      text(ctx, spanTxt, mx, by - 7, { align: "center", size: 11, weight: 600, color: C.ink, mono: true });
    }

    // Crisp animated car with rotating spoked wheels
    ctx.save();
    ctx.translate(carX, roadY - 2);
    if (carV < 0) ctx.scale(-1, 1);
    ctx.fillStyle = C.s; ctx.beginPath(); ctx.roundRect(-24, -10, 48, 20, 5); ctx.fill();
    ctx.fillStyle = "#e9e6dc"; ctx.beginPath(); ctx.roundRect(-10, -16, 22, 9, 3); ctx.fill();
    // Wheels with rotation
    [-14, 14].forEach((wx) => {
      ctx.save(); ctx.translate(wx, 11); ctx.rotate(carS * 0.9);
      ctx.fillStyle = "#141412"; ctx.beginPath(); ctx.arc(0, 0, 5.5, 0, TAU); ctx.fill();
      ctx.strokeStyle = "#f3f0e8"; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(-3.5, 0); ctx.lineTo(3.5, 0); ctx.moveTo(0, -3.5); ctx.lineTo(0, 3.5); ctx.stroke();
      ctx.restore();
    });
    ctx.restore();

    // Right side: Dual-needle Speedometer Gauge
    const vmax = Math.max(...A.samples.map((p) => p.speed)) * 3.6;
    const gmax = Math.max(60, Math.ceil(vmax / 10) * 10);
    const { cx, cy, r } = G.gauge;
    const ang = (kmh) => Math.PI + clamp(kmh / gmax, 0, 1) * Math.PI;

    ctx.lineWidth = 2; ctx.strokeStyle = C.rule;
    ctx.beginPath(); ctx.arc(cx, cy, r, Math.PI, TAU); ctx.stroke();
    niceTicks(0, gmax, 6).forEach((k) => {
      const a = ang(k);
      ctx.strokeStyle = C.muted; ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * (r - 9), cy + Math.sin(a) * (r - 9));
      ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r); ctx.stroke();
      text(ctx, String(k), cx + Math.cos(a) * (r - 23), cy + Math.sin(a) * (r - 23) + 4, { align: "center", size: 10.5, mono: true });
    });

    // Shaded error arc between the two needles
    const aAvg = ang(R.needleAvg), aEx = ang(R.needleExact);
    if (Math.abs(aAvg - aEx) > 0.01) {
      ctx.strokeStyle = hexA(C.a, 0.28); ctx.lineWidth = 12;
      ctx.beginPath(); ctx.arc(cx, cy, r - 35, Math.min(aAvg, aEx), Math.max(aAvg, aEx)); ctx.stroke();
    }

    const drawNeedle = (a, col, lw, len) => {
      ctx.strokeStyle = col; ctx.lineWidth = lw;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a) * len, cy + Math.sin(a) * len); ctx.stroke();
    };
    drawNeedle(aAvg, C.a, 3, r - 15);
    drawNeedle(aEx, C.v, 4.2, r - 8);
    ctx.fillStyle = C.ink; ctx.beginPath(); ctx.arc(cx, cy, 6.5, 0, TAU); ctx.fill();

    text(ctx, "km/h", cx, cy + 20, { align: "center", size: 11, mono: true });
    text(ctx, "orange: 2-camera average", cx, cy + 38, { align: "center", size: 11.5, color: C.a, weight: 600 });
    text(ctx, "green: true instant speed", cx, cy + 55, { align: "center", size: 11.5, color: C.v, weight: 600 });
  }

  function drawLimit(ctx, w, h) {
    const A = S.motion.analysis; if (!A) return;
    const { t1, t2 } = A.params, t0 = S.radar.t0, tB = Math.min(t2, t0 + S.radar.dt);
    const x = 52, y = 44, pw = w - x - 20, ph = h - y - 36;
    const sv = A.samples.map((p) => p.s);
    const lo = Math.min(...sv, 0) - 4, hi = Math.max(...sv, 1) + 8;

    // Clean top header bar (zero overlap with curves!)
    text(ctx, "Position s(t), metres", x, 16, { size: 12, weight: 600, color: C.ink });
    text(ctx, "green: tangent (true v)", x, 33, { size: 11, color: C.v, weight: 600 });
    text(ctx, "orange: secant (avg v)", x + pw, 33, { align: "right", size: 11, color: C.a, weight: 600 });

    const g = plot(ctx, x, y, pw, ph, t1, t2, lo, hi, { yt: 3, xlabels: true, xt: 4 });
    reveal(ctx, x, y, pw, ph, () => {
      ctx.strokeStyle = C.s; ctx.lineWidth = 3;
      ctx.beginPath(); A.samples.forEach((p, i) => (i ? ctx.lineTo(g.mx(p.t), g.my(p.s)) : ctx.moveTo(g.mx(p.t), g.my(p.s)))); ctx.stroke();
    });

    const s0 = evalS(t0), v0 = evalV(t0), sB = evalS(tB);

    // Shaded rise-over-run Δt / Δs right triangle under the secant!
    if (tB - t0 > 0.08) {
      ctx.fillStyle = hexA(C.a, 0.10);
      ctx.beginPath();
      ctx.moveTo(g.mx(t0), g.my(s0));
      ctx.lineTo(g.mx(tB), g.my(s0));
      ctx.lineTo(g.mx(tB), g.my(sB));
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = hexA(C.a, 0.55); ctx.lineWidth = 1.2;
      ctx.stroke();
      text(ctx, `Δt`, (g.mx(t0) + g.mx(tB)) / 2, g.my(s0) + 14, { align: "center", size: 11, mono: true, color: C.a, weight: 600 });
      text(ctx, `Δs`, g.mx(tB) + 8, (g.my(s0) + g.my(sB)) / 2 + 4, { size: 11, mono: true, color: C.a, weight: 600 });
    }

    // Clip tangent & secant lines cleanly inside plot box
    ctx.save();
    ctx.beginPath(); ctx.rect(x, y, pw, ph); ctx.clip();
    const ta = Math.max(t1, t0 - (t2 - t1) * 0.25), tb = Math.min(t2, t0 + (t2 - t1) * 0.30);
    ctx.strokeStyle = C.v; ctx.lineWidth = 2.8;
    ctx.beginPath(); ctx.moveTo(g.mx(ta), g.my(s0 + v0 * (ta - t0))); ctx.lineTo(g.mx(tb), g.my(s0 + v0 * (tb - t0))); ctx.stroke();
    if (tB - t0 > 1e-3) {
      const slope = (sB - s0) / (tB - t0);
      ctx.strokeStyle = C.a; ctx.lineWidth = 2.2; ctx.setLineDash([7, 5]);
      ctx.beginPath(); ctx.moveTo(g.mx(ta), g.my(s0 + slope * (ta - t0))); ctx.lineTo(g.mx(tb), g.my(s0 + slope * (tb - t0))); ctx.stroke(); ctx.setLineDash([]);
    }
    ctx.restore();

    ctx.fillStyle = C.v; ctx.beginPath(); ctx.arc(g.mx(t0), g.my(s0), 6, 0, TAU); ctx.fill();
    ctx.fillStyle = C.a; ctx.beginPath(); ctx.arc(g.mx(tB), g.my(sB), 5.5, 0, TAU); ctx.fill();
  }

  function updateRadar(dt) {
    const R = S.radar, A = S.motion.analysis;
    if (R.shrinking) {
      R.dt = Math.max(0.01, R.dt * Math.exp(-1.15 * dt));
      if (R.dt <= 0.0105) { R.dt = 0.01; R.shrinking = false; $("shrinkBtn").textContent = "Close the gap"; }
      $("radarDtSlider").value = R.dt;
    }
    if (!A) return;
    const { t1, t2 } = A.params, t0 = R.t0, tB = Math.min(t2, t0 + R.dt);
    R.phase += dt / (reduced() ? 1e9 : 3.4);
    const tcar = clamp(lerp(Math.max(t1, t0 - 1.1), Math.min(t2, tB + 1.0), R.phase % 1), t1, t2);
    if (R.prevCarT < t0 && tcar >= t0) R.flashA = 1;
    if (R.prevCarT < tB && tcar >= tB) R.flashB = 1;
    R.prevCarT = tcar;
    R.flashA *= Math.exp(-5 * dt); R.flashB *= Math.exp(-5 * dt);

    const span = Math.max(tB - t0, 1e-4);
    const avg = Math.abs((evalS(tB) - evalS(t0)) / span) * 3.6, ex = Math.abs(evalV(t0)) * 3.6;
    R.needleAvg = damp(R.needleAvg, avg, 7, dt); R.needleExact = damp(R.needleExact, ex, 7, dt);
    $("radar-avg").textContent = avg.toFixed(2) + " km/h";
    $("radar-exact").textContent = ex.toFixed(2) + " km/h";
    $("radar-err").textContent = Math.abs(avg - ex).toFixed(3) + " km/h";
    $("radarDtVal").textContent = R.dt.toFixed(2) + " s";
    const step = R.dt > 0.5 ? 0 : R.dt > 0.06 ? 1 : 2;
    document.querySelectorAll("#radarSteps li").forEach((li, i) => {
      if (i === step) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
  }

  // ================================================================== 3. DERIVATIVES (3D + 2D Fallback)
  const G3 = { ok: false };
  function initThree() {
    if (!window.THREE) { $("fallbackCanvas").hidden = false; return; }
    try {
      const host = $("threeContainer");
      const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true, powerPreference: "high-performance" });
      if (!renderer.getContext()) throw new Error("No WebGL context");
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.domElement.style.width = "100%";
      renderer.domElement.style.height = "100%";
      host.appendChild(renderer.domElement);

      const scene = new THREE.Scene();
      scene.background = new THREE.Color(C.paper || "#f3f0e8");
      scene.fog = new THREE.Fog(C.paper || 0xf3f0e8, 22, 62);
      const camera = new THREE.PerspectiveCamera(36, 2, 0.1, 140);
      camera.position.set(16, 5.2, 14.2);
      camera.lookAt(15, 1.1, 0);
      scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8678, 1.0));
      const sun = new THREE.DirectionalLight(0xffffff, 0.9); sun.position.set(10, 18, 12); scene.add(sun);

      const car = new THREE.Group(); const body = new THREE.Group(); car.add(body);
      const mat = (c, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.42, metalness: 0.18 }, o));
      const chassis = new THREE.Mesh(new THREE.BoxGeometry(3.1, 0.62, 1.55), mat(0x2447c4)); chassis.position.y = 0.72; body.add(chassis);
      const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.55, 0.52, 1.32), mat(0xedeae0, { roughness: 0.25 })); cabin.position.set(-0.12, 1.28, 0); body.add(cabin);
      const glass = new THREE.Mesh(new THREE.BoxGeometry(1.58, 0.30, 1.35), mat(0x1a1916, { roughness: 0.12 })); glass.position.set(-0.12, 1.30, 0); body.add(glass);
      const tail = new THREE.MeshBasicMaterial({ color: 0x4a1208 });
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.24, 1.24), tail); tl.position.set(-1.56, 0.80, 0); body.add(tl);
      const head = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.20, 1.12), new THREE.MeshBasicMaterial({ color: 0xfff1c9 })); head.position.set(1.56, 0.80, 0); body.add(head);
      const wheels = [];
      const wg = new THREE.CylinderGeometry(0.38, 0.38, 0.28, 24); wg.rotateX(Math.PI / 2);
      [[-0.98, 0.38, 0.82], [0.98, 0.38, 0.82], [-0.98, 0.38, -0.82], [0.98, 0.38, -0.82]].forEach((p) => {
        const wh = new THREE.Mesh(wg, mat(0x161714, { roughness: 0.88 })); wh.position.set(...p); car.add(wh); wheels.push(wh);
      });
      const shadow = new THREE.Mesh(new THREE.CircleGeometry(1.85, 28), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22 }));
      shadow.rotation.x = -Math.PI / 2; shadow.scale.set(1.18, 0.64, 1); shadow.position.y = 0.02; car.add(shadow);

      const velArrow = new THREE.ArrowHelper(new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 2.25, 0), 2, 0x0b7a55, 0.55, 0.36);
      const accArrow = new THREE.ArrowHelper(new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 2.95, 0), 2, 0xb83a18, 0.55, 0.36);
      car.add(velArrow); car.add(accArrow); scene.add(car);

      const track = new THREE.Group(); scene.add(track);
      Object.assign(G3, { ok: true, w: 0, h: 0, host, renderer, scene, camera, car, body, wheels, tail, velArrow, accArrow, track });
      new ResizeObserver(() => resizeThree()).observe(host); resizeThree();
    } catch {
      $("fallbackCanvas").hidden = false; G3.ok = false;
    }
  }

  function resizeThree() {
    if (!G3.ok) return;
    const w = G3.host.clientWidth, h = G3.host.clientHeight;
    if (!w || !h) return;
    if (G3.w === w && G3.h === h) return;
    G3.w = w; G3.h = h;
    G3.renderer.setSize(w, h, false);
    G3.camera.aspect = w / h;
    G3.camera.updateProjectionMatrix();
    G3.renderer.render(G3.scene, G3.camera);
  }

  function makeSignTexture(label) {
    const c = document.createElement("canvas");
    c.width = 128; c.height = 64;
    const ctx = c.getContext("2d");
    ctx.fillStyle = "#fbfaf6"; ctx.fillRect(0, 0, 128, 64);
    ctx.strokeStyle = "#1a1916"; ctx.lineWidth = 5; ctx.strokeRect(3, 3, 122, 58);
    ctx.fillStyle = "#1a1916"; ctx.font = "700 30px 'IBM Plex Mono', monospace";
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.fillText(label, 64, 34);
    const tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    return tex;
  }

  function buildTrack() {
    if (!G3.ok || !S.motion.analysis) return;
    const A = S.motion.analysis, lo = A.range.min_s - 45, hi = A.range.max_s + 45;
    while (G3.track.children.length) G3.track.remove(G3.track.children[0]);
    const light = document.documentElement.dataset.theme !== "dark";
    const cA = light ? 0x2d2f33 : 0x1a1b1d, cB = light ? 0x383b40 : 0x222426;
    const dashMat = new THREE.MeshBasicMaterial({ color: 0xf3f0e8 });
    const groundMat = new THREE.MeshStandardMaterial({ color: light ? 0xe7e2d5 : 0x161714, roughness: 0.95 });
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(hi - lo + 60, 48), groundMat);
    ground.rotation.x = -Math.PI / 2; ground.position.set((lo + hi) / 2, -0.22, 0);
    G3.track.add(ground);

    for (let x = Math.floor(lo / 5) * 5; x < hi; x += 5) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(5, 0.22, 4.8), new THREE.MeshStandardMaterial({ color: ((x / 5) & 1) ? cA : cB, roughness: 0.9 }));
      m.position.set(x + 2.5, -0.11, 0); G3.track.add(m);
      const d = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.03, 0.14), dashMat);
      d.position.set(x + 2.5, 0.015, 0); G3.track.add(d);
    }
    const post = new THREE.MeshStandardMaterial({ color: light ? 0xb83a18 : 0xff8a5c, roughness: 0.5 });
    for (let x = Math.ceil(lo / 10) * 10; x < hi; x += 10) {
      const p = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.35, 0.16), post); p.position.set(x, 0.68, -2.9); G3.track.add(p);
      if (x >= -10 && x <= 120) {
        const sign = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.85), new THREE.MeshBasicMaterial({ map: makeSignTexture(x + "m") }));
        sign.position.set(x, 1.75, -2.9); G3.track.add(sign);
      }
    }
    G3.scene.background = new THREE.Color(C.paper);
    G3.scene.fog.color = new THREE.Color(C.paper);
  }

  function updateMotion(dt) {
    const M = S.motion, A = M.analysis; if (!A) return;
    const { t1, t2 } = A.params;
    if (M.playing) {
      M.t += dt * 1.0; if (M.t >= t2) M.t = t1;
      $("timeScrubber").value = M.t;
    }
    const s = evalS(M.t), v = evalV(M.t), a = evalA(M.t);
    M.pitch = damp(M.pitch, clamp(a * 0.01, -0.12, 0.12), 6, dt);
    M.camX = damp(M.camX, s + v * 0.22, 5, dt);
    M.velLen = damp(M.velLen, clamp(Math.abs(v) * 0.15, 0, 5.2), 8, dt);
    M.accLen = damp(M.accLen, clamp(Math.abs(a) * 0.25, 0, 4.2), 8, dt);

    $("scrubberValue").textContent = M.t.toFixed(2) + " s";
    $("dash-speed").textContent = (Math.abs(v) * 3.6).toFixed(1) + " km/h";
    $("dash-v").textContent = (v >= 0 ? "+" : "") + v.toFixed(2) + " m/s";
    $("dash-a").textContent = (a >= 0 ? "+" : "") + a.toFixed(2) + " m/s²";
    const braking = v * a < -1e-3;
    const bo = $("dash-brake"); bo.textContent = braking ? "On" : "Off"; bo.className = braking ? "alert" : "";
    $("dash-gear").textContent = Math.abs(v) < 0.02 ? "Stopped" : v > 0 ? "Drive" : "Reverse";

    if (G3.ok) {
      if (!G3.w) resizeThree();
      G3.car.position.x = s;
      G3.body.rotation.z = M.pitch;
      G3.body.position.y = -Math.abs(M.pitch) * 0.1;
      G3.wheels.forEach((w) => { w.rotation.z = -s / 0.38; });
      G3.tail.color.setHex(braking ? 0xff2a12 : 0x4a1208);
      const setArrow = (arrow, val, len) => {
        arrow.visible = Math.abs(val) > 0.05 && len > 0.35;
        if (arrow.visible) { arrow.setDirection(new THREE.Vector3(val >= 0 ? 1 : -1, 0, 0)); arrow.setLength(len, 0.55, 0.36); }
      };
      setArrow(G3.velArrow, v, Math.max(M.velLen, 0.65));
      setArrow(G3.accArrow, a, Math.max(M.accLen, 0.65));
      G3.camera.position.set(M.camX + 2, 5.2, 14.2);
      G3.camera.lookAt(M.camX + 1, 1.1, 0);
    }
  }

  function drawFallbackRoad() {
    const A = S.motion.analysis, c = $("fallbackCanvas");
    if (c.hidden || !A) return;
    const w = c.parentElement.clientWidth, h = c.parentElement.clientHeight;
    if (!w || !h) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (c.width !== Math.round(w * dpr) || c.height !== Math.round(h * dpr)) {
      c.width = Math.round(w * dpr); c.height = Math.round(h * dpr);
    }
    const ctx = c.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = C.paper; ctx.fillRect(0, 0, w, h);

    const s = evalS(S.motion.t), v = evalV(S.motion.t), a = evalA(S.motion.t);
    const roadY = h * 0.68;
    ctx.fillStyle = C.road; ctx.fillRect(24, roadY, w - 48, 38);
    ctx.strokeStyle = "#f3f0e8"; ctx.lineWidth = 2; ctx.setLineDash([16, 14]);
    ctx.beginPath(); ctx.moveTo(32, roadY + 19); ctx.lineTo(w - 32, roadY + 19); ctx.stroke(); ctx.setLineDash([]);

    const sp = Math.max(A.range.max_s - A.range.min_s, 1);
    const cx = 80 + ((s - A.range.min_s) / sp) * (w - 160);

    // Car with pitching body & brake light
    ctx.save(); ctx.translate(cx, roadY);
    ctx.save(); ctx.rotate(-S.motion.pitch);
    ctx.fillStyle = C.s; ctx.beginPath(); ctx.roundRect(-42, -26, 84, 22, 6); ctx.fill();
    ctx.fillStyle = "#edeae0"; ctx.beginPath(); ctx.roundRect(-20, -42, 42, 18, 5); ctx.fill();
    if (v * a < -1e-3) { ctx.fillStyle = "#ff2a12"; ctx.fillRect(-44, -22, 6, 10); }
    ctx.restore();
    [-25, 25].forEach((wx) => {
      ctx.fillStyle = "#161714"; ctx.beginPath(); ctx.arc(wx, -2, 10, 0, TAU); ctx.fill();
    });
    // Velocity & acceleration vector arrows
    const arrow = (yOff, val, col, label) => {
      if (Math.abs(val) < 0.08) return;
      const len = clamp(val * 4.5, -120, 120);
      ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.moveTo(0, yOff); ctx.lineTo(len, yOff); ctx.stroke();
      const dir = Math.sign(len);
      ctx.beginPath(); ctx.moveTo(len, yOff); ctx.lineTo(len - dir * 9, yOff - 5); ctx.lineTo(len - dir * 9, yOff + 5); ctx.closePath(); ctx.fill();
      text(ctx, label, len + dir * 6, yOff + 4, { align: dir > 0 ? "left" : "right", size: 11, mono: true, weight: 700, color: col });
    };
    arrow(-62, v, C.v, `v = ${v.toFixed(1)} m/s`);
    arrow(-84, a, C.a, `a = ${a.toFixed(1)} m/s²`);
    ctx.restore();
  }

  function drawMotion(ctx, w, h) {
    const A = S.motion.analysis, M = S.motion; if (!A) return;
    const { t1, t2 } = A.params;
    const padL = 56, padR = 18, gap = 22, top0 = 22, ph = (h - top0 - gap * 2 - 28) / 3;
    M.hit = { x0: padL, x1: w - padR };
    const specs = [
      { k: "s", name: "Position s(t), metres", col: C.s, f: evalS, d: evalV, dcol: C.v, dtxt: (x) => `slope = v = ${x.toFixed(2)} m/s` },
      { k: "v", name: "Velocity v(t), m/s", col: C.v, f: evalV, d: evalA, dcol: C.a, dtxt: (x) => `slope = a = ${x.toFixed(2)} m/s²` },
      { k: "a", name: "Acceleration a(t), m/s²", col: C.a, f: evalA, d: null },
    ];
    specs.forEach((sp, i) => {
      const y = top0 + i * (ph + gap);
      const vals = A.samples.map((p) => p[sp.k]);
      let lo = Math.min(...vals, 0), hi = Math.max(...vals, 0);
      if (hi - lo < 1e-6) { lo -= 1; hi += 1; }
      const pad = (hi - lo) * 0.16; lo -= pad; hi += pad;
      text(ctx, sp.name, padL, y - 7, { size: 12, weight: 600, color: C.ink });
      const g = plot(ctx, padL, y, w - padL - padR, ph, t1, t2, lo, hi, { yt: 3, xlabels: i === 2, xt: 5 });
      reveal(ctx, padL, y, w - padL - padR, ph, () => {
        ctx.strokeStyle = sp.col; ctx.lineWidth = 3;
        ctx.beginPath(); A.samples.forEach((p, j) => (j ? ctx.lineTo(g.mx(p.t), g.my(p[sp.k])) : ctx.moveTo(g.mx(p.t), g.my(p[sp.k])))); ctx.stroke();
      });
      const t = M.t, val = sp.f(t);
      ctx.strokeStyle = C.ink; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(g.mx(t), y); ctx.lineTo(g.mx(t), y + ph); ctx.stroke();
      if (sp.d) {
        const slope = sp.d(t), half = (t2 - t1) * 0.11;
        ctx.save(); ctx.beginPath(); ctx.rect(padL, y, w - padL - padR, ph); ctx.clip();
        ctx.strokeStyle = sp.dcol; ctx.lineWidth = 3.2;
        ctx.beginPath(); ctx.moveTo(g.mx(t - half), g.my(val - slope * half)); ctx.lineTo(g.mx(t + half), g.my(val + slope * half)); ctx.stroke();
        ctx.restore();
        text(ctx, sp.dtxt(slope), w - padR, y - 7, { align: "right", size: 11.5, mono: true, weight: 600, color: sp.dcol });
      } else {
        text(ctx, `a = ${val.toFixed(2)} m/s²`, w - padR, y - 7, { align: "right", size: 11.5, mono: true, weight: 600, color: C.a });
      }
      ctx.fillStyle = sp.col; ctx.beginPath(); ctx.arc(g.mx(t), g.my(val), 6, 0, TAU); ctx.fill();
      ctx.strokeStyle = C.panel; ctx.lineWidth = 2; ctx.stroke();
    });
  }

  // ================================================================== 4. INTEGRATION
  function accDist(tEnd) {
    const A = S.motion.analysis, t1 = A.params.t1, n = 160;
    let prev = evalS(t1), sum = 0;
    for (let i = 1; i <= n; i++) { const s = evalS(t1 + ((tEnd - t1) * i) / n); sum += Math.abs(s - prev); prev = s; }
    return sum;
  }

  function drawRoute(ctx, w, h) {
    const A = S.motion.analysis, I = S.integ; if (!A) return;
    const { t1 } = A.params;
    const minS = A.range.min_s, maxS = A.range.max_s, span = Math.max(maxS - minS, 1);
    const x0 = 76, x1 = w - 76, mapS = (s) => x0 + ((s - minS) / span) * (x1 - x0);
    const roadY = h * 0.54, bandH = 30;

    ctx.fillStyle = C.road; ctx.fillRect(x0 - 42, roadY - bandH / 2, x1 - x0 + 84, bandH);
    ctx.strokeStyle = "#f3f0e8"; ctx.lineWidth = 2; ctx.setLineDash([14, 12]);
    ctx.beginPath(); ctx.moveTo(x0 - 38, roadY); ctx.lineTo(x1 + 38, roadY); ctx.stroke(); ctx.setLineDash([]);

    niceTicks(minS, maxS, 6).forEach((s) => {
      ctx.strokeStyle = C.muted; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(mapS(s), roadY + bandH / 2); ctx.lineTo(mapS(s), roadY + bandH / 2 + 6); ctx.stroke();
      text(ctx, s + " m", mapS(s), roadY + bandH / 2 + 19, { align: "center", size: 11, mono: true });
    });

    const sStart = evalS(t1);
    text(ctx, "Depot (0 m)", mapS(sStart), roadY - bandH / 2 - 44, { align: "center", size: 11.5, weight: 700, color: C.ink });
    ctx.strokeStyle = C.ink; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(mapS(sStart), roadY - bandH / 2); ctx.lineTo(mapS(sStart), roadY - bandH / 2 - 36); ctx.stroke();
    if (maxS - sStart > 1) {
      text(ctx, `Drop-off (${maxS.toFixed(0)} m)`, mapS(maxS), roadY - bandH / 2 - 44, { align: "center", size: 11.5, weight: 700, color: C.ink });
      ctx.beginPath(); ctx.moveTo(mapS(maxS), roadY - bandH / 2); ctx.lineTo(mapS(maxS), roadY - bandH / 2 - 36); ctx.stroke();
    }

    // Forward (green) & Reverse (orange) travel ribbons
    const tD = I.t, steps = 180;
    let prevS = sStart;
    for (let i = 1; i <= steps; i++) {
      const t = t1 + ((tD - t1) * i) / steps, s = evalS(t), fwd = evalV(t) >= 0;
      ctx.strokeStyle = fwd ? C.v : C.a; ctx.lineWidth = 3.5;
      const yy = roadY - bandH / 2 - (fwd ? 10 : 22);
      ctx.beginPath(); ctx.moveTo(mapS(prevS), yy); ctx.lineTo(mapS(s), yy); ctx.stroke();
      prevS = s;
    }

    const sCur = evalS(tD), xCur = mapS(sCur), dirFwd = evalV(tD) >= -1e-3;
    const by = roadY + bandH / 2 + 38;
    ctx.strokeStyle = C.s; ctx.lineWidth = 2.8;
    ctx.beginPath(); ctx.moveTo(mapS(sStart), by); ctx.lineTo(xCur, by); ctx.stroke();
    [mapS(sStart), xCur].forEach((x) => { ctx.beginPath(); ctx.moveTo(x, by - 5); ctx.lineTo(x, by + 5); ctx.stroke(); });
    text(ctx, `GPS net: ${(sCur - sStart).toFixed(1)} m from depot`, (mapS(sStart) + xCur) / 2, by + 18, {
      align: "center", size: 11.5, weight: 700, color: C.s, mono: true,
    });

    // Delivery Van
    ctx.save(); ctx.translate(xCur, roadY); if (!dirFwd) ctx.scale(-1, 1);
    ctx.fillStyle = C.v; ctx.beginPath(); ctx.roundRect(-26, -12, 52, 24, 5); ctx.fill();
    ctx.fillStyle = "#e9e6dc"; ctx.fillRect(8, -9, 14, 11);
    ctx.fillStyle = "#111"; ctx.beginPath(); ctx.arc(-14, 13, 4.8, 0, TAU); ctx.arc(14, 13, 4.8, 0, TAU); ctx.fill();
    ctx.restore();

    text(ctx, "green ribbon: forward (+54 m)", 24, 20, { size: 11.5, color: C.v, weight: 600 });
    text(ctx, "orange ribbon: reverse (-22 m)", 24, 37, { size: 11.5, color: C.a, weight: 600 });
  }

  function drawArea(ctx, w, h) {
    const A = S.motion.analysis, I = S.integ; if (!A) return;
    const { t1, t2 } = A.params, narrow = w < 580;
    const padL = 48, padR = 20, midGap = 62;
    const pw = narrow ? w - padL - padR : (w - padL - padR - midGap) / 2;
    const ph = narrow ? (h - 120) / 2 : h - 78;
    const panels = [
      { x: padL, y: 34, mode: "signed", title: "Signed area under v(t)" },
      { x: narrow ? padL : padL + pw + midGap, y: narrow ? 34 + ph + 56 : 34, mode: "speed", title: "Area under speed |v(t)|" },
    ];
    const tD = I.t, nn = clamp(Math.round(I.nShown), 2, 80);
    panels.forEach((p) => {
      const f = (t) => (p.mode === "signed" ? evalV(t) : Math.abs(evalV(t)));
      const vals = A.samples.map((s) => (p.mode === "signed" ? s.v : s.speed));
      let lo = Math.min(...vals, 0), hi = Math.max(...vals, 0);
      const pad = Math.max((hi - lo) * 0.14, 1); lo -= pad; hi += pad;
      const total = p.mode === "signed" ? evalS(tD) - evalS(t1) : accDist(tD);
      text(ctx, `${p.title}: ${total.toFixed(1)} m`, p.x, p.y - 12, { size: 12, weight: 600, color: C.ink });
      const g = plot(ctx, p.x, p.y, pw, ph, t1, t2, lo, hi, { yt: 3, xlabels: true, xt: 4 });
      const dtw = (tD - t1) / nn;
      for (let i = 0; i < nn; i++) {
        const tm = t1 + (i + 0.5) * dtw, val = f(tm);
        const xa = g.mx(t1 + i * dtw), xb = g.mx(t1 + (i + 1) * dtw);
        ctx.fillStyle = hexA(val >= 0 ? C.v : C.a, 0.34);
        ctx.fillRect(xa, Math.min(g.my(0), g.my(val)), xb - xa, Math.abs(g.my(val) - g.my(0)));
        ctx.strokeStyle = hexA(val >= 0 ? C.v : C.a, 0.78); ctx.lineWidth = 0.85;
        ctx.strokeRect(xa, Math.min(g.my(0), g.my(val)), xb - xa, Math.abs(g.my(val) - g.my(0)));
      }
      reveal(ctx, p.x, p.y, pw, ph, () => {
        ctx.strokeStyle = C.ink; ctx.lineWidth = 2.4;
        ctx.beginPath(); A.samples.forEach((s, j) => (j ? ctx.lineTo(g.mx(s.t), g.my(f(s.t))) : ctx.moveTo(g.mx(s.t), g.my(f(s.t))))); ctx.stroke();
      });
      ctx.strokeStyle = C.ink; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(g.mx(tD), p.y); ctx.lineTo(g.mx(tD), p.y + ph); ctx.stroke();
    });
  }

  function updateIntegration(dt) {
    const I = S.integ, A = S.motion.analysis; if (!A) return;
    const { t1, t2 } = A.params;
    if (I.playing) {
      I.t += dt * ((t2 - t1) / 6.0);
      if (I.t >= t2) { I.t = t2; I.playing = false; $("driveBtn").textContent = "Drive the route"; }
    }
    if (I.refining) {
      I.nShown = Math.min(240, I.nShown + dt * 55);
      if (I.nShown >= 240) { I.refining = false; $("refineBtn").textContent = "Refine the slices"; }
      $("slicesSlider").value = Math.min(500, Math.round(I.nShown)); $("slicesVal").textContent = Math.round(I.nShown);
    }
    const dispT = evalS(I.t) - evalS(t1), distT = accDist(I.t);
    I.disp = damp(I.disp, dispT, 14, dt); I.dist = damp(I.dist, distT, 14, dt);
    $("cnt-disp").textContent = I.disp.toFixed(1) + " m";
    $("cnt-dist").textContent = I.dist.toFixed(1) + " m";
  }

  // ================================================================== data sync
  async function fetchMotion() {
    try {
      const d = await api("/api/analyze", S.motion.params);
      S.motion.analysis = d; S.motion.params = { ...d.params };
      engine(true, "Python engine connected");
      onAnalysis();
    } catch (e) { engine(false, "Python engine offline"); showStatus(e.message, "error"); }
  }

  function onAnalysis() {
    const d = S.motion.analysis, { t1, t2, t0, n } = d.params;
    $("eq-s").textContent = d.formulas.s; $("eq-v").textContent = d.formulas.v; $("eq-a").textContent = d.formulas.a;
    const sc = $("timeScrubber"); sc.min = t1; sc.max = t2;
    if (S.motion.t < t1 || S.motion.t > t2) S.motion.t = t1 + (t2 - t1) * 0.25;
    sc.value = S.motion.t;
    const rs = $("radarT0Slider"); rs.min = (t1 + 0.5).toFixed(2); rs.max = Math.max(t1 + 1, t2 - 0.5).toFixed(2);
    S.radar.t0 = clamp(t0, +rs.min, +rs.max); rs.value = S.radar.t0; $("radarT0Val").textContent = S.radar.t0.toFixed(2) + " s";
    S.integ.n = n; S.integ.nShown = n; $("slicesSlider").value = n; $("slicesVal").textContent = n;
    S.integ.t = t2; S.integ.disp = d.integration.exact_displacement; S.integ.dist = d.integration.exact_distance;

    $("limitTableBody").innerHTML = d.limits.rows.map((r) => `<tr><td>${r.dt}</td><td>${r.avg_kmh.toFixed(2)}</td><td>${r.error.toFixed(6)}</td></tr>`).join("");
    $("phasesTableBody").innerHTML = d.derivatives.phases.map((p) => `<tr><td>${p.start} to ${p.end}</td><td>${p.v_sign}</td><td>${p.a_sign}</td><td>${p.direction}, ${p.trend.toLowerCase()}</td></tr>`).join("");
    const I = d.integration;
    $("integTableBody").innerHTML =
      `<tr><td>Displacement</td><td>${I.exact_displacement.toFixed(3)} m</td><td>${I.numerical_displacement.toFixed(3)} m</td><td>${I.displacement_error.toFixed(5)}</td></tr>` +
      `<tr><td>Distance</td><td>${I.exact_distance.toFixed(3)} m</td><td>${I.numerical_distance.toFixed(3)} m</td><td>${I.distance_error.toFixed(5)}</td></tr>`;
    $("segmentsBreakdown").innerHTML = I.segments.map((s) => `<li>${s.start} to ${s.end} s, ${s.direction.toLowerCase()}: ${s.displacement >= 0 ? "+" : ""}${s.displacement} m</li>`).join("");
    buildTrack();
    renderCurrent();
  }

  // ================================================================== main loop
  const stages = [];
  const sceneStages = { continuity: [], limits: [], derivatives: [], integration: [] };
  function addStage(scene, id, ratio, draw) { const st = new Stage(id, ratio, draw); stages.push(st); sceneStages[scene].push(st); }

  function renderCurrent() {
    sceneStages[S.scene].forEach((st) => { st.resize(); st.render(); });
    if (S.scene === "derivatives") {
      if (G3.ok) { resizeThree(); G3.renderer.render(G3.scene, G3.camera); }
      else drawFallbackRoad();
    }
  }

  let last = 0;
  function tick(ts) {
    const dt = clamp((ts - last) / 1000 || 0.016, 0.001, 0.05); last = ts;
    S.revealP = reduced() ? 1 : Math.min(1, S.revealP + dt / 0.55);
    S.revealE = easeOut(S.revealP);
    if (S.scene === "continuity") updateTank(dt);
    else if (S.scene === "limits") updateRadar(dt);
    else if (S.scene === "derivatives") { updateMotion(dt); if (G3.ok) G3.renderer.render(G3.scene, G3.camera); else drawFallbackRoad(); }
    else if (S.scene === "integration") updateIntegration(dt);
    sceneStages[S.scene].forEach((st) => st.render());
    requestAnimationFrame(tick);
  }

  // ================================================================== events
  function showScene(name, instant) {
    const apply = () => {
      S.scene = name; S.revealP = instant ? 1 : 0; S.revealE = instant ? 1 : 0;
      document.querySelectorAll(".chapter").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.scene === name)));
      document.querySelectorAll(".scene").forEach((s) => { s.hidden = s.id !== "scene-" + name; });
      history.replaceState(null, "", "#" + name);
      S.tank.playing = false; $("tankPlayBtn").textContent = "Fill the tank";
      S.motion.playing = false; $("playPauseBtn").textContent = "Drive";
      if (name === "derivatives") S.radar.shrinking = false;
      requestAnimationFrame(() => renderCurrent());
    };
    if (document.startViewTransition && !reduced() && !instant) document.startViewTransition(apply); else apply();
  }
  document.querySelectorAll(".chapter").forEach((b) => b.addEventListener("click", () => showScene(b.dataset.scene)));

  // chapter 1
  document.querySelectorAll("[data-tank-mode]").forEach((b) => b.addEventListener("click", () => {
    S.tank.mode = b.dataset.tankMode;
    document.querySelectorAll("[data-tank-mode]").forEach((x) => { x.classList.toggle("active", x === b); x.setAttribute("aria-pressed", String(x === b)); });
    $("tankModeNote").textContent = MODE_NOTES[S.tank.mode];
    S.tank.impulse = 0; S.tank.glitch = 0;
    fetchContinuity(true);
  }));
  $("tankTimeSlider").addEventListener("input", () => { S.tank.playing = false; $("tankPlayBtn").textContent = "Fill the tank"; S.tank.t = +$("tankTimeSlider").value; });
  $("tankPlayBtn").addEventListener("click", () => {
    const T = S.tank; T.playing = !T.playing; $("tankPlayBtn").textContent = T.playing ? "Pause" : "Fill the tank";
    if (T.playing && T.t >= 7.9) T.t = 0;
  });
  $("tankProbeBtn").addEventListener("click", () => {
    const T = S.tank;
    T.t = 3.2; T.prevT = 3.2; $("tankTimeSlider").value = 3.2;
    fetchContinuity(true);
    T.playing = true; $("tankPlayBtn").textContent = "Pause";
    clearTimeout(T._stop); T._stop = setTimeout(() => { T.playing = false; $("tankPlayBtn").textContent = "Fill the tank"; }, 1150);
  });

  // chapter 2
  $("radarDtSlider").addEventListener("input", () => { S.radar.shrinking = false; $("shrinkBtn").textContent = "Close the gap"; S.radar.dt = +$("radarDtSlider").value; });
  $("radarT0Slider").addEventListener("input", () => { S.radar.t0 = +$("radarT0Slider").value; $("radarT0Val").textContent = S.radar.t0.toFixed(2) + " s"; });
  $("radarT0Slider").addEventListener("change", () => { S.motion.params.t0 = S.radar.t0; fetchMotion(); });
  $("shrinkBtn").addEventListener("click", () => {
    const R = S.radar; if (R.shrinking) { R.shrinking = false; $("shrinkBtn").textContent = "Close the gap"; return; }
    if (R.dt <= 0.02) R.dt = 3;
    R.shrinking = true; $("shrinkBtn").textContent = "Pause";
  });
  $("resetGapBtn").addEventListener("click", () => { S.radar.shrinking = false; $("shrinkBtn").textContent = "Close the gap"; S.radar.dt = 2; $("radarDtSlider").value = 2; });

  // chapter 3
  function applyPreset(name) {
    const p = PRESETS[name]; if (!p) return;
    S.motion.params = { ...p };
    ["a", "b", "c", "d", "t1", "t2"].forEach((k) => { $("input-" + k).value = p[k]; });
    document.querySelectorAll("[data-preset]").forEach((b) => { b.classList.toggle("active", b.dataset.preset === name); b.setAttribute("aria-pressed", String(b.dataset.preset === name)); });
    fetchMotion();
  }
  document.querySelectorAll("[data-preset]").forEach((b) => b.addEventListener("click", () => applyPreset(b.dataset.preset)));
  $("resetModelBtn").addEventListener("click", () => applyPreset("city"));
  $("modelForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const P = S.motion.params;
    ["a", "b", "c", "d", "t1", "t2"].forEach((k) => { P[k] = parseFloat($("input-" + k).value); });
    document.querySelectorAll("[data-preset]").forEach((b) => { b.classList.remove("active"); b.setAttribute("aria-pressed", "false"); });
    fetchMotion();
  });
  $("timeScrubber").addEventListener("input", () => { S.motion.playing = false; $("playPauseBtn").textContent = "Drive"; S.motion.t = +$("timeScrubber").value; });
  $("playPauseBtn").addEventListener("click", () => { const M = S.motion; M.playing = !M.playing; $("playPauseBtn").textContent = M.playing ? "Pause" : "Drive"; });
  $("resetTimeBtn").addEventListener("click", () => { S.motion.playing = false; $("playPauseBtn").textContent = "Drive"; S.motion.t = S.motion.params.t1; $("timeScrubber").value = S.motion.t; });
  document.querySelectorAll(".jump-btn").forEach((b) => b.addEventListener("click", () => {
    const A = S.motion.analysis; if (!A) return;
    S.motion.playing = false; $("playPauseBtn").textContent = "Drive";
    if (b.dataset.jump === "peak" && A.derivatives.peak_velocity) S.motion.t = A.derivatives.peak_velocity.t;
    if (b.dataset.jump === "stop" && A.derivatives.turning_points.length) {
      const tp = A.derivatives.turning_points.find((x) => x.t > A.params.t1 + 0.05) || A.derivatives.turning_points[0];
      S.motion.t = tp.t;
    }
    $("timeScrubber").value = S.motion.t;
  }));
  let dragging = false;
  function scrub(e) {
    const c = $("motionCanvas"), r = c.getBoundingClientRect(), M = S.motion;
    if (!M.hit || !M.analysis) return;
    const x = e.clientX - r.left, f = clamp((x - M.hit.x0) / (M.hit.x1 - M.hit.x0), 0, 1);
    M.t = M.analysis.params.t1 + f * (M.analysis.params.t2 - M.analysis.params.t1); $("timeScrubber").value = M.t;
  }
  $("motionCanvas").addEventListener("pointerdown", (e) => { dragging = true; S.motion.playing = false; $("playPauseBtn").textContent = "Drive"; e.target.setPointerCapture(e.pointerId); scrub(e); });
  $("motionCanvas").addEventListener("pointermove", (e) => { if (dragging) scrub(e); });
  window.addEventListener("pointerup", () => { dragging = false; });

  // chapter 4
  $("slicesSlider").addEventListener("input", () => { S.integ.refining = false; S.integ.n = +$("slicesSlider").value; S.integ.nShown = S.integ.n; $("slicesVal").textContent = S.integ.n; });
  $("slicesSlider").addEventListener("change", () => { S.motion.params.n = S.integ.n; fetchMotion(); });
  $("driveBtn").addEventListener("click", () => {
    const I = S.integ, A = S.motion.analysis; if (!A) return;
    if (I.playing) { I.playing = false; $("driveBtn").textContent = "Drive the route"; return; }
    if (I.t >= A.params.t2 - 0.01) { I.t = A.params.t1; I.disp = 0; I.dist = 0; }
    I.playing = true; $("driveBtn").textContent = "Pause";
  });
  $("refineBtn").addEventListener("click", () => {
    const I = S.integ; if (I.refining) { I.refining = false; $("refineBtn").textContent = "Refine the slices"; return; }
    I.nShown = 4; I.refining = true; $("refineBtn").textContent = "Pause";
  });

  // global
  $("exportGraphsBtn").addEventListener("click", async () => {
    const b = $("exportGraphsBtn"); b.disabled = true; const old = b.textContent; b.textContent = "Exporting...";
    try { const d = await api("/api/export-graphs", S.motion.params); showStatus("Saved " + d.saved.length + " graphs to graphs/: " + d.saved.join(", "), "success"); }
    catch (e) { showStatus(e.message, "error"); } finally { b.disabled = false; b.textContent = old; }
  });
  $("themeToggle").addEventListener("click", () => {
    const root = document.documentElement, dark = root.dataset.theme === "dark";
    root.dataset.theme = dark ? "light" : "dark";
    $("themeToggle").setAttribute("aria-pressed", String(!dark)); $("themeLabel").textContent = dark ? "Switch to dark" : "Switch to light";
    readColors(); buildTrack(); renderCurrent();
  });

  // ------------------------------------------------------------------ boot
  readColors();
  $("tankModeNote").textContent = MODE_NOTES.continuous;
  addStage("continuity", "tankCanvas", (w) => (w < 640 ? 1.25 : 2.05), drawTank);
  addStage("limits", "radarCanvas", (w) => (w < 740 ? 1.25 : 2.35), drawRadar);
  addStage("limits", "limitCanvas", (w) => (w < 520 ? 1.3 : 1.65), drawLimit);
  addStage("derivatives", "motionCanvas", (w) => (w < 560 ? 0.95 : 1.45), drawMotion);
  addStage("integration", "routeCanvas", (w) => (w < 640 ? 2.0 : 3.7), drawRoute);
  addStage("integration", "areaCanvas", (w) => (w < 580 ? 0.9 : 2.15), drawArea);
  initThree();
  const start = (location.hash || "").replace("#", "");
  if (["continuity", "limits", "derivatives", "integration"].includes(start)) showScene(start, true);
  fetchContinuity(false);
  fetchMotion();
  requestAnimationFrame(tick);
})();
