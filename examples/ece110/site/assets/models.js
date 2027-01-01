/* Introduction to Electronics contributors. Software under MIT, teaching materials under CC BY 4.0. */
(() => {
  'use strict';
  const host = document.querySelector('[data-model-unit]');
  if (!host || host.childElementCount) return;
  const unit = Number(host.dataset.modelUnit);
  if (!Number.isInteger(unit) || unit < 1 || unit > 14) return;

  // All drawing labels come from the model itself or its numeric inputs.
  const ink = '#111111',
    blue = '#2857b9',
    green = '#00703c',
    red = '#cd151c';
  const axis = '#272727',
    grid = '#d7d7d7',
    gray = '#626262';
  const fmt = (n, digits = 3) => String(+n.toFixed(digits)).replace('-', '−');
  const label = (x, y, text, color = ink, anchor = 'middle', size = 17) =>
    `<text x="${x}" y="${y}" font-size="${size}" text-anchor="${anchor}" fill="${color}">${text}</text>`;
  const stroke = (d, color = ink, width = 2.5, dash = '', fill = 'none') =>
    `<path d="${d}" stroke="${color}" stroke-width="${width}" stroke-linejoin="round" stroke-dasharray="${dash}" fill="${fill}"/>`;
  const path = (points, ...styles) => stroke('M' + points.map(p => p.join(' ')).join('L'), ...styles);
  const line = (x, y, u, v, ...styles) => path([
    [x, y],
    [u, v]
  ], ...styles);
  const circle = (x, y, r, color, fill) =>
    `<circle cx="${x}" cy="${y}" r="${r}" stroke="${color}" stroke-width="2" fill="${fill}"/>`;
  const node = (x, y, color = ink, r = 4, fill = color) => circle(x, y, r, color, fill);
  const marker = (x, y, color = red, r = 5.5) => circle(x, y, r, 'white', color);

  function axes(top, bottom, xName, yName, xTicks, yTicks) {
    const left = 54,
      right = 380;
    const X = v => left + (right - left) * (v - xTicks[0]) / (xTicks.at(-1) - xTicks[0]);
    const Y = v => bottom - (bottom - top) * (v - yTicks[0]) / (yTicks.at(-1) - yTicks[0]);
    let art = label(left, top - 14, yName, ink, 'start');
    for (const v of xTicks) {
      const x = X(v);
      art += line(x, top, x, bottom, v === 0 ? axis : grid, v === 0 ? 1.7 : 1);
      art += label(x, bottom + 21, fmt(v), axis);
    }
    for (const v of yTicks) {
      const y = Y(v);
      art += line(left, y, right, y, v === 0 ? axis : grid, v === 0 ? 1.7 : 1);
      art += label(left - 10, y + 6, fmt(v), axis, 'end');
    }
    art += label((left + right) / 2, bottom + 45, xName);
    const trace = (fn, color, dash = '') => path(Array.from({
      length: 241
    }, (_, j) => {
      const v = xTicks[0] + (xTicks.at(-1) - xTicks[0]) * j / 240;
      return [X(v), Y(fn(v))];
    }), color, 3.4, dash);
    return {
      art,
      X,
      Y,
      trace
    };
  }

  const verticalArrow = (x, y, end, color) => {
    const sign = Math.sign(end - y);
    return line(x, y, x, end - sign * 6, color, 3) + stroke("M" + x + " " + end + "l-5 " + (-sign * 10) +
      "h10Z", color, 1, "", color);
  };
  const resistor = (x, y) => stroke("M" + x + " " + y + "v14l8 4-16 8 16 8-16 8 16 8-16 8 8 4v14");
  const supply = volts => line(72, 46, 72, 246) + node(72, 146, ink, 23, "white") +
    label(72, 141, "+", ink, "middle", 16) + label(72, 162, "−", ink, "middle", 16) +
    label(42, 152, volts + " V", ink, "end", 17);

  function arrow(x, y, right, color = ink) {
    const s = right ? 1 : -1;
    return line(x - 15 * s, y, x + 15 * s, y, color) + path([
      [x + 6 * s, y - 6],
      [x + 15 * s, y],
      [x + 6 * s, y + 6]
    ], color);
  }

  function resistance(x, y, vertical, color = ink) {
    const offsets = [
      [-34, 0],
      [-29, -9],
      [-19, 9],
      [-9, -9],
      [1, 9],
      [11, -9],
      [21, 9],
      [30, -9],
      [35, 0]
    ];
    return path(offsets.map(([a, b]) => vertical ? [x + b, y + a] : [x + a, y + b]), color);
  }

  function source(x, y) {
    return circle(x, y, 22, blue, "white") + line(x - 6, y - 9, x + 6, y - 9, blue) +
      line(x, y - 15, x, y - 3, blue) + line(x - 6, y + 9, x + 6, y + 9, blue);
  }

  function pulse([percent, low]) {
    const duty = percent / 100,
      split = 4 * duty;
    const mean = 4 * duty + low * (1 - duty);
    const ms = 16 * duty + low * low * (1 - duty);

    function panel(g, hi, lo, avg, color, shade) {
      const {
        X,
        Y
      } = g;
      const a = X(0),
        b = X(split),
        c = X(4);
      const level = [];
      if (percent > 0) level.push([a, Y(hi)], [b, Y(hi)]);
      if (percent < 100) level.push([b, Y(lo)], [c, Y(lo)]);
      return g.art +
        path([
          [a, Y(0)], ...level, [c, Y(0)]
        ], "none", 0, "", shade) +
        path(level, color, 3.5) +
        line(a, Y(avg), c, Y(avg), "white", 3.6, "7 5") +
        line(a, Y(avg), c, Y(avg), ink, 2.3, "7 5");
    }
    const art = panel(axes(36, 144, "Time (s)", "Voltage (V)", [0, 1, 2, 3, 4], [-4, 0, 4]),
        4, low, mean, blue, "#d7e9f7") +
      panel(axes(236, 344, "Time (s)", "Resistor power (W)", [0, 1, 2, 3, 4], [0, 4, 8]),
        8, low * low / 2, ms / 2, green, "#d9eee5");
    return {
      art,
      height: 402,
      readings: [
        ["Mean voltage", fmt(mean) + " V", blue],
        ["RMS voltage", fmt(Math.sqrt(ms)) + " V"],
        ["Mean power", fmt(ms / 2) + " W", green],
        ["Energy per cycle", fmt(2 * ms) + " J"]
      ],
      description: "For " + fmt(split) + " s the input is 4 V. For the remaining " + fmt(4 - split) +
        " s it is " + fmt(low) + " V. Power equals voltage squared divided by 2 Ω."
    };
  }

  function charger([v, reversed]) {
    const inbound = x => (6 - x) / 4;
    const current = x => reversed ? -inbound(x) : inbound(x);
    const power = x => x * inbound(x);
    const g = axes(36, 151, "Cell voltage (V)", "Reference current (A)", [-2, 0, 2, 4, 6, 8], [-2, -1, 0, 1, 2]);
    const h = axes(243, 358, "Cell voltage (V)", "Cell power absorbed (W)", [-2, 0, 2, 4, 6, 8], [-4, -2, 0, 2,
      4]);
    const marked = (a, f, color) => a.art + a.trace(f, color) +
      line(a.X(v), a.Y(0), a.X(v), a.Y(f(v)), red, 2, "4 3") + marker(a.X(v), a.Y(f(v)));
    const art = marked(g, current, blue) + marked(h, power, green);
    return {
      art,
      height: 415,
      readings: [
        ["Current I", fmt(current(v)) + " A", blue],
        [reversed ? "Absorbed power −VI" : "Absorbed power VI", fmt(power(v)) + " W", green]
      ],
      description: "Current " + (reversed ? "out of" : "into") + " the positive terminal has slope " +
        (reversed ? "positive" : "negative") +
        " 0.25 A per volt. The absorbed power curve crosses zero at 0 V and 6 V."
    };
  }

  function load([r, rt, vt, both]) {
    const amps = x => vt / (rt + x);
    const watts = x => x * amps(x) ** 2;
    const supply = x => vt * amps(x);
    // Keep scale fixed throughout a sweep of the load. The source power
    // reaches its maximum at zero load resistance, unlike the load power.
    const high = both ? supply(0) : watts(rt);
    const ceiling = [.2, .4, .8, 1, 2, 4, 6, 8, 10, 12, 16, 20, 24, 32, 40, 60, 80].find(n => n >= high);
    const g = axes(170, 336, "Load resistance (Ω)", both ? "Power (W)" : "Load power (W)",
      [0, 4, 8, 12, 16, 20, 24], [0, ceiling / 4, ceiling / 2, 3 * ceiling / 4, ceiling]);
    const main = path([
        [74, 39],
        [74, 117],
        [289, 117]
      ], ink) +
      line(74, 39, 126, 39) + resistance(160, 39, false) + line(195, 39, 289, 39) +
      source(74, 78) + label(48, 84, vt + " V", blue, "end") +
      label(160, 22, rt + " Ω") + arrow(244, 39, true, green) + label(244, 22, "I", green) +
      (r ? line(289, 39, 289, 44, blue) + resistance(289, 78, true, blue) + line(289, 113, 289, 117, blue) :
        line(289, 39, 289, 117, blue)) +
      label(312, 84, r + " Ω", blue, "start");
    let art = main + g.art;
    if (both) art += g.trace(supply, red, "8 5") +
      circle(g.X(r), g.Y(supply(r)), 5, red, "white");
    art += g.trace(watts, blue) +
      line(g.X(r), g.Y(0), g.X(r), g.Y(watts(r)), axis, 2, "4 4") +
      circle(g.X(r), g.Y(watts(r)), 6, "white", blue);
    const readings = [
      ["Load power", fmt(watts(r)) + " W", blue],
      ["Ideal source output", fmt(supply(r)) + " W", red],
      ["Loss in series resistor", fmt(rt * amps(r) ** 2) + " W"],
      ["Load voltage", fmt(r * amps(r)) + " V"],
      ["Current", fmt(amps(r)) + " A"]
    ];
    return {
      art,
      height: 398,
      readings,
      description: vt + " V source, " + rt + " Ω in series with " +
        r + " Ω. The solid curve shows load power." + (both ?
          " The dashed curve shows power supplied by the ideal voltage source." : "")
    };
  }

  function supernode([e, branch]) {
    const r = [Infinity, 2, 4, 8][branch];
    // Currents leaving the dashed boundary sum to zero:
    // (b − 10) / 2 + b / r + c / 4 = 0, with b − c = e.
    const b = (20 + e) / (3 + 4 / r),
      c = b - e;
    const i1 = (10 - b) / 2,
      i2 = b / r,
      i3 = c / 4;
    const art = '<rect x="137" y="48" width="173" height="105" rx="12" stroke="' + green +
      '" stroke-width="2" stroke-dasharray="7 5" fill="#ecf6f1"/>' +
      label(221, 28, "Supernode", green) +
      line(36, 101, 50, 101) + resistance(84, 101, false) + line(119, 101, 268, 101) +
      label(84, 74, "2 Ω") + arrow(84, 135, true) + label(84, 159, "I₁") +
      line(36, 101, 36, 282) + source(36, 204) + label(68, 210, "10 V", blue, "start") +
      line(36, 282, 268, 282) +
      circle(176, 101, 4, ink, ink) + circle(268, 101, 4, ink, ink) +
      label(176, 80, "b", green) + label(268, 80, "c", green) +
      circle(222, 101, 23, blue, "white") + label(211, 107, "+", blue) + label(233, 107, "−", blue) +
      label(222, 146, fmt(e) + " V", blue) +
      line(268, 101, 268, 179) + resistance(268, 213, true) + line(268, 248, 268, 282) +
      label(288, 219, "4 Ω", ink, "start") +
      line(176, 101, 176, 179) + line(176, 248, 176, 282) +
      (branch ? resistance(176, 213, true) : circle(176, 179, 4, ink, "white") + circle(176, 248, 4, ink,
        "white")) +
      label(155, 219, branch ? r + " Ω" : "Open", ink, "end") +
      line(176, 282, 176, 298) + line(156, 298, 196, 298) + line(163, 305, 189, 305) + line(170, 312, 182, 312) +
      label(213, 307, "0 V", axis) + circle(176, 282, 3, ink, ink) + [215, 344].map((x, j) => line(x, 189, x,
          237) + path([
          [x - 6, 228],
          [x, 237],
          [x + 6, 228]
        ]) +
        label(x + 15, 218, j ? "I₃" : "I₂")).join("") +
      label(200, 353, "I₁ = I₂ + I₃", green, "middle", 20);
    return {
      art,
      height: 370,
      readings: [
        ["Voltage at b", fmt(b) + " V", green],
        ["Voltage at c", fmt(c) + " V", green],
        ["I₁ into b", fmt(i1) + " A"],
        ["I₂ to ground", fmt(i2) + " A"],
        ["I₃ to ground", fmt(i3) + " A"]
      ],
      description: "A 10 V source feeds b through 2 Ω. The floating source fixes b minus c at " +
        fmt(e) + " V. Node b " + (branch ? "connects through " + r + " Ω to ground" : "has an open shunt") +
        ". Node c connects through 4 Ω to ground. The dashed boundary encloses both nodes. I₁ equals I₂ plus I₃."
    };
  }

  // V, kΩ and mA make the current laws dimensionally consistent.
  function mosfet([gate, resistance]) {
    const u = gate - 1.5;
    const r = resistance / 1000;
    const plateau = 2 * Math.max(0, u) ** 2;
    const trial = 10 - r * plateau;
    const active = trial + 1e-10 >= u;
    const v = active ? trial : 10 / (1 + 2 * r * u);
    const i = (10 - v) / r;
    const state = u <= 0 ? "Cutoff" : Math.abs(u - v) < 1e-9 ? "Active at the knee" : active ? "Active" :
      "Ohmic";
    const {
      art: body,
      X: x,
      Y: y
    } = axes(45, 232, "Drain voltage (V)", "Drain current (mA)", [0, 2, 4, 6, 8, 10], [0, 5, 10, 15, 20]);
    let scene = body + line(x(0), y(10 / r), x(10), y(0), red, 3, "6 5");
    scene += path([
      [x(0), y(0)],
      [x(Math.max(0, u)), y(plateau)],
      [x(10), y(plateau)]
    ], blue, 3.5);
    if (u > 0) {
      scene += line(x(u), y(0), x(u), y(plateau), gray, 1.5, "6 5");
      scene += marker(x(u), y(plateau), blue, 4.5);
    }
    scene += marker(x(v), y(i), green, 7);
    const readings = [
      ["Region", state],
      ["Drain voltage", fmt(v, 2) + " V"],
      ["Drain current", fmt(i, 2) + " mA"]
    ];
    const reason = u <= 0 ? "The gate is at or below threshold. No voltage drops across the resistor." :
      `Overdrive is ${fmt(u)} V. The plateau would leave ${fmt(trial)} V at the drain, ${Math.abs(u - v) < 1e-9 ? "exactly at" : active ? "above" : "below"} the knee.`;
    return {
      art: scene,
      readings,
      caption: reason,
      description: `Drain current versus drain voltage. The solid transistor curve and dashed load line meet at ${fmt(v)} volts and ${fmt(i)} milliamps.`
    };
  }

  function logic([A, B, C]) {
    const high = !((A || B) && C);
    const up = high ? green : gray,
      down = high ? gray : green;
    // Off switches have a visible gap. Input labels follow the same order in both networks.
    function contact(x, y, name, input, upper) {
      const on = upper ? !input : Boolean(input);
      const color = on ? green : gray;
      return line(x, y - 24, x, y - 14, color) + line(x, y + 14, x, y + 24, color) +
        line(x, y + 14, x + (on ? 0 : 19), y - 14, color, 3.5) +
        marker(x, y - 14, color, 4.5) + marker(x, y + 14, color, 4.5) +
        label(x - 14, y + 5, name + "=" + input, color, "end", 17);
    }
    const scene = label(183, 19, "Supply", ink) + line(176, 27, 190, 27) +
      line(183, 27, 183, 35, up) + line(103, 35, 263, 35, up) +
      contact(103, 59, "A", A, true) + contact(103, 107, "B", B, true) +
      line(263, 35, 263, 59, up) + contact(263, 83, "C", C, true) +
      line(263, 107, 263, 131, up) + line(103, 131, 263, 131, up) +
      line(183, 131, 183, 148, up) + line(183, 148, 294, 148, blue, 3) +
      marker(183, 148, blue, 4.5) + label(301, 154, "Z=" + Number(high), blue, "start", 19) +
      line(183, 148, 183, 165, down) + line(103, 165, 263, 165, down) +
      contact(103, 189, "A", A, false) + contact(263, 189, "B", B, false) +
      line(103, 213, 263, 213, down) + contact(183, 237, "C", C, false) +
      line(167, 261, 199, 261) + line(172, 266, 194, 266) + line(177, 271, 189, 271) +
      label(215, 267, "0 V", ink, "start") +
      label(309, 59, "pMOS", ink, "start", 16) + label(309, 202, "nMOS", ink, "start", 16);
    const readings = [
      ["ABC", `${A}${B}${C}`],
      ["Output Z", Number(high)]
    ];
    const reason = C === 0 ?
      "The pMOS at C connects the supply to Z. The nMOS at C blocks both routes to ground." :
      high ? "The pMOS pair A and B conducts in series. Both parallel nMOS branches are open." :
      `The nMOS ${A && B ? "branches A and B connect" : "branch " + (A ? "A" : "B") + " connects"} through C to ground. Neither upper path is complete.`;
    return {
      art: scene,
      readings,
      caption: reason,
      description: "A and B are in series above Z and parallel below Z. C bypasses the upper pair and is in series with the lower pair. " +
        reason
    };
  }

  // Concave characteristic through (0 mV, 60 µA) and (400 mV, 0 µA), with peak power at 360 mV.
  function photovoltaic([voltage]) {
    const peak = 0.9,
      fraction = 5 / 6;

    function current(mV) {
      const q = mV / 400;
      if (q <= peak) return 60 * (1 - (1 - fraction) * (q / peak) ** 5);
      const h = (q - peak) / (1 - peak);
      return 60 * fraction * (1 - h) * (1 + h * (2 - 1 / peak));
    }
    const i = current(voltage);
    const power = voltage * i / 1000;
    const {
      art: body,
      X: x,
      Y: y
    } = axes(45, 232, "Terminal voltage (mV)", "Load current (µA)", [0, 100, 200, 300, 400], [0, 15, 30, 45, 60]);
    let scene = body +
      `<rect x="${x(0)}" y="${y(i)}" width="${x(voltage)-x(0)}" height="${y(0)-y(i)}" fill="${green}" opacity=".18"/>`;
    scene += line(x(0), y(i), x(voltage), y(i), green, 2.5) +
      line(x(voltage), y(i), x(voltage), y(0), green, 2.5) +
      path(Array.from({
        length: 201
      }, (_, j) => [x(2 * j), y(current(2 * j))]), blue) +
      marker(x(voltage), y(i), red, 7);
    const readings = [
      ["Load current", fmt(i, 2) + " µA"],
      ["Power", fmt(power) + " µW"],
      ["Fraction of full box", fmt(power / 24 * 100, 2) + "%"]
    ];
    const reason = voltage === 0 ? "A short circuit has current but no voltage." :
      voltage === 400 ? "An open circuit has voltage but no current." :
      `At ${fmt(voltage / i,2)} kΩ the shaded rectangle spans ${fmt(voltage)} mV by ${fmt(i)} µA. ` +
      (voltage === 360 ? "This is the maximum-power point." : "Its area gives power at this load.");
    return {
      art: scene,
      readings,
      caption: reason,
      description: `Load current decreases as terminal voltage rises. At ${voltage} millivolts and ${fmt(i)} microamps, the load takes ${fmt(power,3)} microwatts.`
    };
  }

  // Parameters specify a label, units, min, max, step and initial value, or the available choices.
  const models = {

    1: {
      explanation: "Set the final current to −4 mA. Equal areas on opposite sides of zero cancel. Halving the duration halves both areas, so the net charge stays zero.",
      title: "Net charge under a current ramp",
      task: "Current starts at 4 mA and changes linearly. Find a final current that transfers zero net charge in 6 ms. Will it still work in 3 ms?",
      params: [
        ["Final current", "mA", -8, 8, 1, -2],
        ["Duration", "ms", 1, 8, 1, 6]
      ],
      render([last, t]) {
        const {
          X,
          Y,
          art
        } = axes(41, 237, "Time (ms)", "Current (mA)", [0, 2, 4, 6, 8], [-8, -4, 0, 4, 8]);
        const zero = last < 0 ? 4 * t / (4 - last) : t;
        const positive = zero * (4 + Math.max(0, last)) / 2;
        const negative = last < 0 ? (t - zero) * last / 2 : 0;
        const p = (x, y) => X(x) + " " + Y(y);
        let trace = stroke("M" + p(0, 0) + "L" + p(0, 4) + "L" + p(zero, Math.max(0, last)) + "L" + p(zero,
          0) + "Z", green, 1, "", "#d9eee5");
        if (last < 0) trace += stroke("M" + p(zero, 0) + "L" + p(t, last) + "L" + p(t, 0) + "Z", red, 1, "",
          "#f9d9da");
        trace += line(X(t), Y(last), X(t), Y(0), ink, 1.6, "4 3") + line(X(0), Y(4), X(t), Y(last), blue, 3.5);
        trace += node(X(0), Y(4), blue) + node(X(t), Y(last), blue);
        return {
          art: art + trace,
          description: "Straight ramp from 4 mA at 0 ms to " + fmt(last) + " mA at " + t +
            " ms. Shading above and below zero gives opposite signs.",
          readings: [
            ["Above zero", fmt(positive) + " µC", green],
            ["Below zero", fmt(negative) + " µC", red],
            ["Net charge", fmt(t * (4 + last) / 2) + " µC", ink]
          ]
        };
      }
    },
    2: {
      explanation: "At 3 nF and 3 V, the capacitor stores 13.5 nJ. Raising the voltage to 6 V doubles the height and base of the triangle, giving 54 nJ. Doubling only the capacitance doubles the base and gives 27 nJ.",
      title: "Energy under the capacitor’s voltage–charge line",
      task: "Start at 3 nF and 3 V. Compare doubling just the voltage with doubling just the capacitance. Which change stores more energy?",
      params: [
        ["Capacitance", "nF", 1, 6, 1, 3],
        ["Final voltage", "V", 0, 6, 0.5, 3]
      ],
      render([c, v]) {
        const {
          X,
          Y,
          art
        } = axes(41, 237, "Charge (nC)", "Voltage (V)", [0, 6, 12, 18, 24, 30, 36], [0, 1, 2, 3, 4, 5, 6]);
        const q = c * v,
          e = q * v / 2;
        let plot = line(X(0), Y(0), X(6 * c), Y(6), blue, 2, "6 4");
        if (v) {
          plot += stroke("M" + X(0) + " " + Y(0) + "L" + X(q) + " " + Y(v) + "V" + Y(0) + "Z", green, 1, "",
            "#d9eee5");
          plot += line(X(0), Y(v), X(q), Y(v), ink, 1.3, "4 3") + line(X(0), Y(0), X(q), Y(v), blue, 3);
        }
        plot += node(X(q), Y(v), blue, 5);
        return {
          art: art + plot,
          description: "Voltage rises linearly from zero to " + fmt(v) + " V at " + fmt(q) +
            " nC. The area swept out below the line is stored energy.",
          readings: [
            ["Plate charge", fmt(q) + " nC", blue],
            ["Stored energy", fmt(e) + " nJ", green],
            ["Energy units", "1 V × 1 nC = 1 nJ"]
          ]
        };
      }
    },
    3: {
      explanation: "The resistor draws 2 mA and dissipates 12 mW at 6 V. Above 2 mA the excess current enters the positive terminal of the voltage source, which then absorbs power.",
      title: "Current reversal in an ideal voltage source",
      task: "With the resistor at 3 kΩ, raise the current source until the 6 V source absorbs power. Does the resistor dissipate more power?",
      params: [
        ["Resistance", "kΩ", 1, 6, 1, 3],
        ["Source current", "mA", 0, 8, 0.5, 1]
      ],
      render([r, i]) {
        const ir = 6 / r,
          supplyOut = ir - i;
        const direction = supplyOut > 0 ? "up" : supplyOut < 0 ? "down" : "";
        const current = fmt(Math.abs(supplyOut)) + " mA";
        const signedCurrent = current + (direction ? " " + direction : "");
        let art = stroke("M72 46H320V246H72") + supply(6) + node(196, 46) + node(196, 246);
        art += line(196, 46, 196, 108) + resistor(196, 108) + line(196, 184, 196, 246);
        art += label(216, 152, r + " kΩ", ink, "start") + node(320, 146, ink, 23, "white") + verticalArrow(320,
          161, 131, blue);
        art += label(320, 29, fmt(i) + " mA", blue) + label(196, 29, fmt(ir) + " mA", green) + verticalArrow(
          181, 63, 98, green);
        art += label(72, 29, current, red);
        if (supplyOut) art += verticalArrow(57, supplyOut > 0 ? 105 : 62, supplyOut > 0 ? 62 : 105, red);
        art += label(196, 281, "Common return", ink);
        return {
          art,
          description: "The 6 V source, resistor and upward current source are in parallel. The voltage source carries " +
            signedCurrent + ".",
          readings: [
            ["6 V source current", signedCurrent, red],
            ["Its absorbed power", fmt(-6 * supplyOut) + " mW", red],
            ["Resistor power", fmt(6 * ir) + " mW", green]
          ]
        };
      }
    },
    4: {
      explanation: "A 10 kΩ meter in parallel with a 10 kΩ resistor gives 5 kΩ. The divider puts 4 V across that pair. Swapping leads changes the reading to −4 V and leaves the supply current at 0.8 mA.",
      title: "Meter loading and lead polarity",
      task: "An ideal meter reads 6 V across the lower resistor. Find a meter that reduces the reading to 4 V. Reverse the leads. Does the supply current change?",
      params: [
        ["Meter resistance", ["Ideal (open circuit)", "1 MΩ", "100 kΩ", "10 kΩ", "1 kΩ"]],
        ["Red lead", ["Junction A", "Bottom node B"]]
      ],
      render([meter, swap]) {
        const rm = [Infinity, 1000, 100, 10, 1][meter];
        const lower = 1 / (1 / 10 + 1 / rm);
        const total = 12 / (10 + lower);
        const v = total * lower;
        const reading = swap ? -v : v;
        const hi = swap ? ink : red,
          lo = swap ? red : ink;
        let art = stroke("M72 46H172M172 246H72") + supply(12);
        art += line(172, 46, 172, 56) + resistor(172, 56) + line(172, 132, 172, 160) + resistor(172, 160) +
          line(172, 236, 172, 246);
        art += label(192, 100, "10 kΩ", ink, "start") + label(145, 203, "10 kΩ", ink, "end");
        art += line(172, 146, 312, 146, hi, 3) + line(312, 146, 312, 171, hi, 3);
        art += line(172, 246, 312, 246, lo, 3) + line(312, 246, 312, 221, lo, 3);
        art += node(172, 146) + node(172, 246) + label(155, 152, "A") + label(172, 272, "B");
        art += node(312, 196, blue, 25, "white") + label(312, 203, "V", blue, "middle", 22);
        art += label(331, 168, swap ? "−" : "+", hi) + label(331, 238, swap ? "+" : "−", lo);
        art += label(306, 109, fmt(reading) + " V", blue, "middle", 21);
        return {
          art,
          description: "A 12 V source drives two 10 kΩ resistors. The voltmeter spans the lower resistor from A to B with its red lead at " +
            (swap ? "B" : "A") + ".",
          readings: [
            ["Meter reading", fmt(reading) + " V", blue],
            ["Supply current", fmt(total) + " mA", ink],
            ["Meter current magnitude", fmt(v / rm) + " mA", ink]
          ]
        };
      }
    },

    5: {
      title: "A pulsed voltage across 2 Ω",
      task: "For one 4 s cycle, the input starts at +4 V and then switches to a second level. Find a setting with zero mean voltage and nonzero heating. The dashed lines mark the means.",
      params: [
        ["First interval", "%", 0, 100, 5, 50],
        ["Second level", "V", -4, 4, .5, 0]
      ],
      explanation: "Set the first interval to 50% and the second level to −4 V. The positive and negative voltage areas cancel. Squaring the voltage gives 16 V² throughout, so the resistor takes 8 W in both intervals.",
      render: pulse
    },
    6: {
      title: "Current direction and power at a cell",
      task: "A charger supplies (6 − V) / 4 amperes into the cell at V volts. Find both voltages where power vanishes. Reverse the current reference. Which curve changes?",
      params: [
        ["Cell voltage", "V", -2, 8, .25, 4],
        ["Current reference", ["Into the + terminal", "Out of the + terminal"]]
      ],
      explanation: "At 0 V the voltage factor vanishes. At 6 V the current factor vanishes. Reversing the current reference flips the I–V line and changes the power formula from VI to −VI. The two sign changes leave absorbed power unchanged.",
      render: charger
    },
    7: {
      title: "Power delivered by a Thévenin source",
      task: "Keep the series resistance at 4 Ω. Find the load that absorbs the most power. Compare 2 Ω with 8 Ω. Which wastes less power inside the source?",
      params: [
        ["Load resistance", "Ω", 0, 24, .5, 12],
        ["Series resistance", "Ω", 2, 8, 1, 4],
        ["Open-circuit voltage", "V", 2, 12, 1, 6],
        ["Power curves", ["Load only", "Load + dashed source curve"]]
      ],
      explanation: "The load absorbs the most power at 4 Ω. With a 6 V source, both 2 Ω and 8 Ω loads absorb 2 W. The 8 Ω load halves the current from 1 A to 0.5 A, so the series loss falls from 4 W to 1 W. That loss is the gap between the two curves.",
      render: load
    },
    8: {
      title: "Current balance at a floating voltage source",
      task: "Connect a 2 Ω branch from b to ground. Adjust the floating source until I₃ vanishes. Increase the voltage by 1 V. Which way does current flow through 4 Ω?",
      params: [
        ["Floating voltage b − c", "V", -6, 8, .5, 4],
        ["Branch from b to ground", ["Open", "2 Ω", "4 Ω", "8 Ω"]]
      ],
      explanation: "When I₃ is zero, c is at ground. The two 2 Ω resistors split 10 V equally, so b − c is 5 V. Raising it to 6 V gives b = 5.2 V and c = −0.8 V. The current through 4 Ω is now 0.2 A upward, from ground to c.",
      render: supernode
    },

    9: {
      title: 'Diode conduction in a loaded divider',
      task: 'A 1 kΩ series resistor feeds a red LED (2 V forward drop) and a parallel resistor to ground. The LED anode is at the junction. At 5 V, how small can the parallel resistance get before the LED loses all forward current?',
      params: [
        ['Supply', 'V', 0, 6, 0.1, 5],
        ['Parallel resistance', 'Ω', 100, 3000, 50, 1000]
      ],
      explanation: 'At the corner the LED has 2 V across it and draws zero current. At a 5 V supply, the series resistor delivers 3 mA. The parallel resistor must take all of it. Its boundary value is 2 V divided by 3 mA, about 667 Ω. Compare 650 Ω and 700 Ω.',
      render([vs, rp]) {
        // Volts and kilohms give milliamps.
        const slope = 1 + 1000 / rp,
          open = vs / slope,
          vd = Math.min(2, open);
        const id = Math.max(0, vs - slope * vd);
        const state = Math.abs(open - 2) < 1e-9 ? 'At the corner' : open < 2 ? 'Off' : 'Forward conduction';
        const {
          X: x,
          Y: y,
          art: frame
        } = axes(36, 228, 'Diode voltage (V)', 'Diode current (mA)', [0, 1, 2, 3, 4, 4.5], [0, 2, 4, 6]);
        const desc = state + '. The diode has ' + fmt(vd) + ' V across it and carries ' + fmt(id) + ' mA.';
        const fig = frame + path([
            [x(0), y(0)],
            [x(2), y(0)],
            [x(2), y(6)]
          ], green) +
          line(x(0), y(vs), x(open), y(0), blue, 3.4, '8 4') + marker(x(vd), y(id));
        return {
          art: fig,
          description: desc,
          readings: [
            ['LED', state],
            ['Diode drop', fmt(vd) + ' V'],
            ['LED current', fmt(id) + ' mA'],
            ['Parallel current', fmt(1000 * vd / rp) + ' mA']
          ],
          caption: 'The dashed line gives the current available after the parallel branch takes its share. Its intersection with the 2 V LED model sets the operating point.'
        };
      }
    },
    10: {
      title: 'Base drive and the saturation boundary',
      task: 'An NPN transistor has a grounded emitter, an 8.2 V collector supply, a 0.2 V saturation drop and β = 80. Find the first base current that saturates the circuit. Then double the collector resistance.',
      params: [
        ['Base current', 'μA', 0, 150, 1, 50],
        ['Collector resistance', 'kΩ', 0.75, 2.5, 0.05, 1]
      ],
      explanation: 'With 1 kΩ the collector ceiling is (8.2 − 0.2) V divided by 1 kΩ, or 8 mA. Divide by 80 to find the edge at 100 μA. Doubling the resistance halves the ceiling and moves the edge to 50 μA.',
      render([ib, rc]) {
        const request = 80 * ib / 1000,
          cap = 8 / rc;
        const ic = Math.min(request, cap),
          vce = 8.2 - ic * rc;
        const state = !ib ? 'Cutoff' : Math.abs(request - cap) < 1e-9 ? 'Saturation boundary' : request < cap ?
          'Active' : 'Saturated';
        const {
          X: x,
          Y: y,
          art: frame
        } = axes(36, 228, 'Collector to emitter voltage (V)', 'Collector current (mA)', [0, 2, 4, 6, 8, 9], [0,
          3, 6, 9, 12
        ]);
        const fig = frame + path([
            [x(.2), y(0)],
            [x(.2), y(request)],
            [x(9), y(request)]
          ], green) +
          line(x(0), y(8.2 / rc), x(8.2), y(0), blue, 3.4, '8 4') + marker(x(vce), y(ic));
        return {
          art: fig,
          description: state + '. Operating point at ' + fmt(vce) + ' V and ' + fmt(ic) + ' mA.',
          readings: [
            ['Transistor', state],
            ['Active prediction', fmt(request) + ' mA'],
            ['Collector limit', fmt(cap) + ' mA'],
            ['Collector current', fmt(ic) + ' mA'],
            ['Collector voltage', fmt(vce) + ' V']
          ],
          caption: 'The dashed load line meets the solid transistor curve at the operating point. The vertical branch at 0.2 V represents saturation.'
        };
      }
    },
    11: {
      title: 'Bias, signal amplitude and clipping',
      task: 'A 1 kHz cosine drives an inverter. Its active input range is 0.7 to 2.7 V and its output falls from 8.2 to 0.2 V. At a peak amplitude of 0.9 V, which biases avoid clipping?',
      params: [
        ['Input bias', 'V', 0.7, 2.7, 0.05, 1.4],
        ['Peak amplitude', 'V', 0, 1.5, 0.05, 0.5]
      ],
      explanation: 'Leave at least 0.9 V on either side of the bias. Add 0.9 V to the lower input corner and subtract 0.9 V from the upper one. Biases from 1.6 through 1.8 V fit. At the endpoints one peak just touches a corner.',
      render([bias, amp]) {
        const {
          X: x,
          Y: yy,
          art: fr
        } = axes(36, 228, 'Time (ms)', 'Voltage (V)', [0, 0.5, 1, 1.5, 2], [-1, 0, 2, 4, 6, 8, 9]);
        const output = v => Math.max(.2, Math.min(8.2, 8.2 - 4 * (v - .7)));
        const input = [],
          out = [];
        for (let j = 0; j <= 400; j++) {
          const ms = j / 200,
            vi = bias + amp * Math.cos(2 * Math.PI * ms);
          input.push([x(ms), yy(vi)]);
          out.push([x(ms), yy(output(vi))]);
        }
        const low = bias - amp < .7 - 1e-9,
          high = bias + amp > 2.7 + 1e-9;
        const state = low && high ? 'Both output extremes clip' : low ? 'Output peaks clip' : high ?
          'Output troughs clip' : 'Unclipped';
        const vi = fmt(bias - amp) + ' to ' + fmt(bias + amp) + ' V',
          vo = fmt(output(bias + amp)) + ' to ' + fmt(output(bias - amp)) + ' V';
        const fig = fr + path(out, green, 3.2) + path(input, blue, 2.8, '7 4');
        return {
          art: fig,
          description: state + '. Input spans ' + vi + '. Output spans ' + vo + '.',
          readings: [
            ['Waveform', state],
            ['Input', vi],
            ['Output', vo],
            ['Peak amplitude limit', fmt(Math.min(bias - .7, 2.7 - bias)) + ' V']
          ],
          caption: 'The dashed input and solid output share a voltage scale. Crossing the lower input corner sends the output to its high plateau. Crossing the upper corner sends it to its low plateau.'
        };
      }
    },

    12: {
      title: "Gate bias and the nMOS load line",
      explanation: "At a gate voltage of 3.5 V the overdrive is 2 V. The plateau current of 8 mA leaves 2 V across the device with 1000 Ω. Increasing resistance rotates the dashed load line about the 10 V intercept. The solid transistor curve stays fixed.",
      task: "With a 10 V supply, a 1.5 V threshold and k = 2 mA/V², set the resistor to 1000 Ω. Find the gate voltage that puts the operating point at the knee. Which curve moves if you then increase resistance?",
      params: [
        ["Gate voltage", "V", 0.5, 4.5, 0.1, 3.5],
        ["Drain resistor", "Ω", 500, 1500, 50, 500]
      ],
      render: mosfet
    },
    13: {
      title: "Conducting paths for three logic inputs",
      explanation: "With C high, the only route to the supply uses both upper switches A and B. Each needs a low input. Lower C and the upper bypass conducts for every pair A and B.",
      task: "Hold C high. Which pair of inputs A and B connects Z to the supply? Then lower C alone. The upper switches close at 0 and the lower switches close at 1.",
      params: [
        ["A", "bit", 1],
        ["B", "bit", 0],
        ["C", "bit", 1]
      ],
      render: logic
    },
    14: {
      title: "Load voltage and the power rectangle",
      explanation: "At 360 mV the cell delivers 50 µA, giving 18 µW. The full box represents 24 µW, so the fill factor is 75%. At each endpoint one side of the rectangle shrinks to zero.",
      task: "Change the load to find the largest shaded rectangle. What fraction of the 60 µA by 400 mV box does it fill? Compare with the two endpoints under the same illumination.",
      params: [
        ["Terminal voltage", "mV", 0, 400, 5, 200]
      ],
      render: photovoltaic
    }

  };
  const model = models[unit];
  host.innerHTML = `
  <div class="tabline"><h2></h2></div>
  <p class="model-task"></p>
  <div class="model-layout">
    <button type="button" class="model-plot" aria-haspopup="dialog"></button>
    <div class="model-controls"></div>
  </div>
  <details><summary>Check your reasoning</summary><p></p></details>
  <dialog>
    <button type="button" autofocus>Close</button>
    <div class="model-layout"><div class="model-zoom" role="img" tabindex="0"></div></div>
  </dialog>`;
  const get = selector => host.querySelector(selector);
  get('h2').textContent = model.title;
  get('.model-task').textContent = model.task;
  get('details p').textContent = model.explanation;
  const plot = get('.model-plot'),
    controls = get('.model-controls');
  const zoom = get('.model-zoom'),
    dialog = get('dialog');
  dialog.setAttribute('aria-label', model.title);
  const readings = document.createElement('dl');
  const caption = document.createElement('p');

  const values = model.params.map(([name, units, min, max, step, value]) => {
    if (units === 'bit') {
      const button = document.createElement('button');
      button.type = 'button';
      button.setAttribute('aria-label', 'Input ' + name);
      let state = min;
      button.onclick = () => {
        state = 1 - state;
        refresh();
      };
      controls.append(button);
      return () => {
        button.textContent = name + ' = ' + state;
        button.setAttribute('aria-pressed', String(Boolean(state)));
        return state;
      };
    }
    const row = document.createElement('label');
    const select = Array.isArray(units);
    const el = document.createElement(select ? 'select' : 'input');
    const amount = document.createElement('b');
    row.textContent = name;
    if (select) units.forEach((option, i) => el.add(new Option(option, String(i))));
    else {
      Object.assign(el, {
        type: 'range',
        min,
        max,
        step,
        value
      });
      amount.setAttribute('aria-hidden', 'true');
      row.append(amount);
    }
    row.append(el);
    controls.append(row);
    el.addEventListener('input', refresh);
    return () => {
      if (!select) {
        amount.textContent = fmt(el.valueAsNumber) + ' ' + units;
        el.setAttribute('aria-valuetext', amount.textContent);
      }
      return Number(el.value);
    };
  });
  controls.append(readings, caption);

  function refresh() {
    const result = model.render(values.map(read => read()));
    const drawing = `<svg viewBox="0 0 400 ${result.height || 300}" aria-hidden="true">${result.art}</svg>`;
    plot.innerHTML = drawing;
    plot.setAttribute('aria-label', 'Enlarge diagram. ' + result.description);
    if (dialog.open) {
      zoom.innerHTML = drawing;
      zoom.setAttribute('aria-label', result.description);
    }
    readings.replaceChildren();
    for (const [name, value, color = ink] of result.readings) {
      const dt = document.createElement('dt'),
        dd = document.createElement('dd');
      dt.textContent = name;
      dd.textContent = value;
      dd.style.color = color;
      readings.append(dt, dd);
    }
    caption.textContent = result.caption || '';
  }

  // Move the controls so edits made in the enlarged view persist when it closes.
  plot.onclick = () => {
    get('dialog .model-layout').append(controls);
    dialog.showModal();
    refresh();
  };
  get('dialog button').onclick = () => dialog.close();
  dialog.addEventListener('close', () => {
    plot.after(controls);
    zoom.replaceChildren();
    plot.focus({
      preventScroll: true
    });
  });
  refresh();
})();
