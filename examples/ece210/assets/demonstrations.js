(() => {
  'use strict';

  const V = window.Viz;
  const ink = '#344a59';
  const blue = '#006daa';
  const teal = '#117968';
  const orange = '#ac5910';

  function number(value, digits = 2) {
    return Number(value.toFixed(digits)).toString().replace('-', '−');
  }

  function label(x, y, words, color = ink, anchor = 'middle', size = 17) {
    return V.text(x, y, words, {fill: color, 'text-anchor': anchor, 'font-size': size});
  }

  function wire(x1, y1, x2, y2) {
    return V.line(x1, y1, x2, y2, {stroke: ink, 'stroke-width': 2});
  }

  function arrow(x1, y1, x2, y2, color, head = 8) {
    const length = Math.hypot(x2 - x1, y2 - y1);
    if (length < 0.1) return '';
    const dx = (x2 - x1) / length;
    const dy = (y2 - y1) / length;
    const edge = Math.min(length, head);
    const baseX = x2 - edge * dx;
    const baseY = y2 - edge * dy;
    return V.line(x1, y1, baseX, baseY, {stroke: color, 'stroke-width': 3})
      + V.polygon([[x2, y2], [baseX + edge * dy / 2, baseY - edge * dx / 2],
        [baseX - edge * dy / 2, baseY + edge * dx / 2]], {fill: color});
  }

  function ground(x, y) {
    return wire(x, y, x, y + 8) + wire(x - 12, y + 8, x + 12, y + 8)
      + wire(x - 8, y + 13, x + 8, y + 13) + wire(x - 4, y + 18, x + 4, y + 18);
  }

  function resistor(x, y, name, vertical = false) {
    const rotation = vertical ? ' rotate(90)' : '';
    const points = [[0,0], [4,-7], [12,7], [20,-7], [28,7], [36,-7], [44,7], [48,0]];
    const symbol = V.poly(points, {stroke: ink, 'stroke-width': 2});
    return '<g transform="translate(' + x + ' ' + y + ')' + rotation + '">' + symbol + '</g>'
      + (vertical ? label(x + 18, y + 29, name, ink, 'start') : label(x + 24, y - 14, name));
  }

  // Series source/resistor and shunt load; the optional right branch injects
  // current upward so its sign agrees with the nodal equation on the slide.
  function divider({source, series, load, node, current, injection}) {
    let graphic = wire(85, 50, 157, 50) + resistor(157, 50, series) + wire(205, 50, 280, 50)
      + wire(85, 50, 85, 94) + V.circle(85, 116, 22, {stroke: ink, fill: '#fff', 'stroke-width': 2})
      + label(85, 112, '+', ink, 'middle', 16) + label(85, 132, '−', ink, 'middle', 17)
      + label(57, 122, source, ink, 'end', 15) + wire(85, 138, 85, 179)
      + wire(85, 179, 280, 179) + ground(192, 179)
      + wire(280, 50, 280, 84) + resistor(280, 84, load, true) + wire(280, 132, 280, 179)
      + V.circle(280, 50, 4, {fill: blue}) + label(280, 30, node, blue)
      + arrow(224, 70, 252, 70, teal) + label(210, 90, current, teal);
    if (injection !== undefined) {
      graphic += wire(280, 50, 396, 50) + wire(396, 50, 396, 95)
        + V.circle(396, 117, 22, {stroke: ink, fill: '#fff', 'stroke-width': 2})
        + arrow(396, 131, 396, 104, orange) + wire(396, 139, 396, 179)
        + wire(280, 179, 396, 179) + label(386, 84, injection, orange, 'end', 16);
    }
    return graphic;
  }

  function dot(plot, x, y) {
    return V.circle(plot.x(x), plot.y(y), 5, {fill: orange, stroke: '#fff', 'stroke-width': 1});
  }

  function chart(xmax, ymax, xmin = 0, ymin = 0) {
    return V.plot({x: 56, y: 40, w: 354, h: 146, xmin, xmax, ymin, ymax});
  }

  // Draw guides from the selected point to the axes, leaving the rest of the curve clear.
  function cursor(plot, x, y, xmin = 0) {
    const guide = {stroke: orange, 'stroke-width': 1.8, 'stroke-dasharray': '4 4'};
    return V.line(plot.x(x), plot.y(0), plot.x(x), plot.y(y), guide)
      + V.line(plot.x(xmin), plot.y(y), plot.x(x), plot.y(y), guide) + dot(plot, x, y);
  }

  function cross(x, y) {
    const mark = {stroke: orange, 'stroke-width': 3};
    return V.line(x-6, y-6, x+6, y+6, mark) + V.line(x-6, y+6, x+6, y-6, mark);
  }

  function voltageDivider(source) {
    const node = source * 4 / 6;
    const current = source / 6;
    const graphic = divider({
      source: number(source) + ' V', series: '2 kΩ', load: '4 kΩ',
      node: number(node) + ' V', current: number(current) + ' mA'
    });
    const caption = source === 0 ? 'With no voltage across the series pair, both the current and the power vanish.'
      : (source < 0 ? 'Current flows against the arrow. ' : 'Current flows along the arrow. ')
        + 'Reversing the source reverses both the junction voltage and the current. Their product stays positive.';
    return [V.svg(367, 212, graphic, 'A 2 kΩ series resistor feeds a grounded 4 kΩ load. Current is referenced toward the junction.'),
      [['Junction', number(node) + ' V'], ['Current', number(current) + ' mA'],
        ['Load power', number(4 * current ** 2, 3) + ' mW']], caption];
  }

  function injectedCurrent(current) {
    const node = 6 + 1.2 * current;
    const sourceBranch = (10 - node) / 2;
    const groundBranch = node / 3;
    const graphic = divider({source: '10 V', series: '2 kΩ', load: '3 kΩ',
      node: number(node) + ' V', current: number(sourceBranch) + ' mA', injection: number(current) + ' mA'});
    const caption = sourceBranch < 0
      ? 'Above 10 V, current runs back toward the voltage source. The injected ' + number(current)
        + ' mA splits into ' + number(-sourceBranch) + ' mA to the left and ' + number(groundBranch) + ' mA to ground.'
      : 'The two currents entering the node supply the grounded resistor. '
        + number(sourceBranch) + ' mA + ' + number(current) + ' mA = ' + number(groundBranch) + ' mA.';
    return [V.svg(445, 212, graphic, 'A 10 V source feeds the node through 2 kΩ. An upward current source is in parallel with the grounded 3 kΩ load.'),
      [['Junction', number(node) + ' V'], ['From 10 V', number(sourceBranch) + ' mA'],
        ['To ground', number(groundBranch) + ' mA']], caption];
  }

  function loadPower(load) {
    const power = r => 144 * r / (3 + r) ** 2;
    const plot = chart(12, 14);
    const graphic = plot.axes([0,3,6,9,12], [0,4,8,12], 'Load resistance (kΩ)', 'Load power (mW)')
      + plot.vline(3, teal) + plot.curve(power, blue, 3) + cursor(plot, load, power(load));
    const current = 12 / (3 + load);
    const caption = load === 0 ? 'The short circuit draws the largest current. Its voltage is zero, so all the power goes to the series resistor.'
      : load === 3 ? 'At the peak, the load and source resistances match. Each gets half the source voltage and dissipates 12 mW.'
      : load < 3 ? 'Increasing the load toward 3 kΩ raises its voltage enough to outweigh the loss of current.'
      : 'Beyond 3 kΩ, the load voltage continues to rise. Current falls quickly enough that their product decreases.';
    return [V.svg(445, 252, graphic, 'A 12 V source with 3 kΩ series resistance delivers maximum load power at 3 kΩ.'),
      [['Load voltage', number(current * load) + ' V'], ['Current', number(current) + ' mA'],
        ['Load power', number(power(load)) + ' mW']], caption];
  }

  function charging(time) {
    const voltage = t => 10 - 8 * Math.exp(-t / 0.2);
    const plot = chart(1, 10);
    const gap = 10 - voltage(time);
    const graphic = plot.axes([0,0.2,0.4,0.6,0.8,1], [0,2,4,6,8,10], 'Time (s)', 'Capacitor voltage (V)')
      + plot.hline(10, teal) + plot.curve(voltage, blue, 3)
      + V.line(plot.x(time), plot.y(10), plot.x(time), plot.y(voltage(time)), {stroke:teal, 'stroke-width':4})
      + cursor(plot, time, voltage(time));
    const caption = 'At ' + number(time / 0.2) + 'τ, ' + number(gap / 8 * 100, 1)
      + '% of the initial 8 V gap remains. That gap is the voltage across 2 kΩ, so the charging current falls in the same proportion.';
    return [V.svg(445, 252, graphic, 'A 100 µF capacitor charges from 2 V toward 10 V through 2 kΩ. The solid vertical segment shows the remaining gap.'),
      [['Capacitor', number(voltage(time)) + ' V'], ['Gap to 10 V', number(gap) + ' V'],
        ['Current', number(gap / 2, 3) + ' mA']], caption];
  }

  function phasors(degrees) {
    const angle = degrees * Math.PI / 180;
    const real = 3 + 4 * Math.cos(angle);
    const imaginary = 4 * Math.sin(angle);
    const x = value => 159 + 25 * value;
    const y = value => 155 - 25 * value;
    // Place tick labels outside the path of the moving tip.
    let graphic = V.circle(x(3), y(0), 100, {fill: 'none', stroke:'#96aeba', 'stroke-dasharray':'3 4'})
      + wire(x(-4), y(0), x(8), y(0)) + wire(x(0), y(-4.6), x(0), y(4.6));
    for (const value of [-4,-2,0,2,4,6,8]) {
      graphic += wire(x(value), y(0)-3, x(value), y(0)+3)
        + V.line(x(value), y(-4.6), x(value), y(4.6), {stroke: '#d7e2e8', 'stroke-width': value === 0 ? 0 : 1})
        + label(x(value), 289, number(value), ink, 'middle', 15);
    }
    for (const value of [-4,-2,2,4]) {
      graphic += V.line(x(-4), y(value), x(8), y(value), {stroke: '#d7e2e8', 'stroke-width':1})
        + wire(x(0)-3, y(value), x(0)+3, y(value)) + label(49, y(value)+5, number(value), ink, 'end', 15);
    }
    graphic += label(58, 24, 'Imaginary (V)', ink, 'start') + label(401, 289, 'Real (V)')
      + arrow(x(0), y(0), x(3), y(0), blue)
      + arrow(x(3), y(0), x(real), y(imaginary), orange)
      + V.line(x(0), y(0), x(real), y(imaginary), {stroke: teal, 'stroke-width': 3, 'stroke-dasharray':'6 4'})
      + V.circle(x(real), y(imaginary), 4, {fill: teal});
    const magnitude = Math.hypot(real, imaginary);
    const phase = Math.atan2(imaginary, real) * 180 / Math.PI;
    const components = number(real) + (imaginary < -1e-10 ? ' − j' : ' + j') + number(Math.abs(imaginary));
    const caption = 'The 4 V phasor pivots about the tip of the fixed 3 V phasor. The dashed sum reaches the moving tip. '
      + (degrees === 0 ? 'Aligned phasors add to 7 V.' : Math.abs(degrees) === 180 ? 'Opposing phasors leave 1 V along the negative real axis.'
        : Math.abs(degrees) === 90 ? 'The perpendicular components form a 3–4–5 triangle.'
        : 'The distance from the origin gives the peak voltage.');
    return [V.svg(445, 304, graphic, 'Head-to-tail phasor addition on the complex voltage plane'),
      [['Sum (V)', components], ['Peak', number(magnitude) + ' V'], ['Phase', number(phase, 1) + '°']], caption];
  }

  function resonance(omega) {
    const reactance = frequency => 0.01 * frequency - 1 / (0.0001 * frequency);
    const peakCurrent = frequency => 8 / Math.hypot(4, reactance(frequency));
    const plot = chart(2500, 2.2, 250);
    const current = peakCurrent(omega);
    const graphic = plot.axes([250,1000,1750,2500], [0,0.5,1,1.5,2], 'Angular frequency (rad/s)', 'Peak current (A)')
      + plot.vline(1000, teal) + plot.curve(peakCurrent, blue, 3) + cursor(plot, omega, current, 250);
    const caption = omega === 1000 ? 'At resonance the reactances cancel. Both reactive elements have 20 V peak across them, with opposite phases.'
      : 'The net reactance is ' + number(reactance(omega)) + ' Ω. The current '
        + (omega < 1000 ? 'leads' : 'lags') + ' the source voltage by '
        + number(Math.atan(Math.abs(reactance(omega)) / 4) * 180 / Math.PI, 1) + '°.';
    return [V.svg(445, 252, graphic, 'Peak current through a 4 Ω, 10 mH, 100 µF series RLC circuit with an 8 V peak source'),
      [['Inductive', number(0.01 * omega) + ' Ω'], ['Capacitive', number(-1 / (0.0001 * omega)) + ' Ω'],
        ['Peak current', number(current) + ' A']], caption];
  }

  function convergence(region) {
    const plot = chart(5, 3, -4, -3);
    const bounds = [[-4,-2], [-2,3], [3,5]][region];
    let graphic = plot.rect(bounds[0], bounds[1], -3, 3, blue, 0.16)
      + plot.axes([-4,-2,0,3,5], [[-3,'−j3'],[0,'0'],[3,'j3']], 'Real part σ (s⁻¹)', 'Imaginary axis jω (s⁻¹)')
      + V.line(plot.x(0), plot.y(-3), plot.x(0), plot.y(3), {stroke:teal, 'stroke-width':3});
    for (const pole of [-2,3]) {
      graphic += plot.vline(pole, orange) + cross(plot.x(pole), plot.y(0));
    }
    const captions = [
      'Both modes are left-sided. The term from the pole at −2 grows toward negative time. The shaded region excludes the imaginary axis, so the system is BIBO unstable.',
      'The −2 mode decays toward positive time. The +3 mode decays toward negative time. The shaded strip includes the entire imaginary axis, so the two-sided system is BIBO stable.',
      'Both modes are right-sided. The term from the pole at +3 grows toward positive time. The shaded region excludes the imaginary axis, so the causal system is BIBO unstable.'
    ];
    return [V.svg(445, 252, graphic, 'Complex plane showing poles at −2 and +3, the selected open region in blue, and the imaginary axis in green'),
      [['−2 mode', region === 0 ? 'Left-sided' : 'Right-sided'], ['+3 mode', region === 2 ? 'Right-sided' : 'Left-sided'],
        ['BIBO', region === 1 ? 'Stable' : 'Unstable']], captions[region]];
  }

  function feedback(gain) {
    const pole = 2 * gain - 2;
    // expm1 preserves precision as the pole approaches zero.
    const response = time => pole === 0 ? 2 * time : 2 * Math.expm1(pole * time) / pole;
    const ymax = 4;
    const lastTime = response(2) > ymax ? (pole === 0 ? ymax / 2 : Math.log1p(ymax * pole / 2) / pole) : 2;
    const plot = chart(2, ymax);
    let graphic = plot.axes([0,0.5,1,1.5,2], [0,1,2,3,4], 'Time (s)', 'Unit-step response y(t)')
      + plot.curve(response, blue, 3, 0, lastTime);
    let text;
    if (pole < 0) {
      text = 'The response settles to ' + number(-2 / pole) + '.';
    } else if (pole === 0) {
      text = 'The feedback produces an integrator. The response grows as 2t.';
    } else {
      text = 'The response grows exponentially.';
    }
    if (lastTime < 2) {
      graphic += dot(plot, lastTime, ymax);
      text += ' It crosses the top of the plotted range at ' + number(lastTime) + ' s.';
    }
    // The pole moves along the real axis. Keep the time and amplitude axes fixed.
    const x = value => 56 + 354 * (value + 6) / 8;
    graphic += label(56, 274, 'Real pole (s⁻¹)', ink, 'start')
      + wire(x(-6), 300, x(2), 300) + wire(x(0), 278, x(0), 307);
    for (const tick of [-6, -4, -2, 0, 2]) {
      graphic += wire(x(tick), 297, x(tick), 304) + label(x(tick), 324, number(tick), ink, 'middle', 15);
    }
    graphic += cross(x(pole), 300);
    return [V.svg(445, 338, graphic, 'Unit-step response above the pole location on the real axis. The stability boundary is at zero.'),
      [['Pole', number(pole) + ' s⁻¹'], ['At 2 s', number(response(2))], ['BIBO', pole < 0 ? 'Stable' : 'Unstable']], text];
  }

  const demos = {
    ...window.signalDemos,
    u01: {label: 'Source voltage', unit: 'V', min: -12, max: 12, step: 0.5, initial: 12, draw: voltageDivider,
      presets: [[-12, 'Reverse'], [0, 'Zero'], [12, 'Forward']]},
    u02: {label: 'Injected current', unit: 'mA', min: 0, max: 5, step: 0.1, initial: 1, draw: injectedCurrent,
      presets: [[0, '0 mA'], [1, '1 mA'], [5, '5 mA']]},
    u03: {label: 'Load resistance', unit: 'kΩ', min: 0, max: 12, step: 0.25, initial: 3, draw: loadPower,
      presets: [[0, 'Short'], [1, '1 kΩ'], [3, 'Matched'], [9, '9 kΩ']]},
    u04: {label: 'Time since switching', unit: 's', min: 0, max: 1, step: 0.01, initial: 0.2, draw: charging,
      presets: [[0, 'At switching'], [0.2, '1τ'], [0.6, '3τ'], [1, '5τ']]},
    u05: {label: 'Second phasor angle', unit: '°', min: -180, max: 180, step: 5, initial: -90, draw: phasors,
      presets: [[-90, '−90°'], [0, '0°'], [90, '90°'], [180, '180°']]},
    u06: {label: 'Angular frequency', unit: 'rad/s', min: 250, max: 2500, step: 25, initial: 1000, draw: resonance,
      presets: [[500, 'ω₀ / 2'], [1000, 'Resonance'], [2000, '2ω₀']]},
    u13: {label: 'Region of convergence', options: ['σ < −2', '−2 < σ < 3', 'σ > 3'], initial: 1, draw: convergence},
    u14: {label: 'Signed feedback gain K', unit: '', min: -2, max: 2, step: 0.25, initial: -2, draw: feedback,
      presets: [[-2, 'K = −2'], [0, 'Open loop'], [1, 'K = 1'], [2, 'K = 2']]}
  };

  document.querySelectorAll('[data-demonstration]').forEach((host, index) => {
    const demo = demos[host.dataset.demonstration];
    if (!demo) return;
    const id = 'ece-demo-control-' + index;
    const control = demo.options
      ? V.select(id, demo.label, demo.options.map((name, i) => [i, name]))
      : V.range(id, demo.label, demo.min, demo.max, demo.step, demo.initial);
    const presets = (demo.presets || []).map(([value, label]) =>
      `<button type="button" data-value="${value}">${V.esc(label)}</button>`).join('');
    host.innerHTML = `<figure class="demo-figure">
      <div class="demo-control">${control}<div class="demo-presets">${presets}</div></div>
      <div class="demo-diagram"></div><dl class="demo-readings" id="${id}-results"></dl>
      <figcaption></figcaption></figure>`;
    const input = host.querySelector('select, input');
    const output = host.querySelector('output') || document.createElement('output');
    // Keep changing values out of the control's accessible name.
    output.setAttribute('for', id);
    output.setAttribute('aria-live', 'off');
    if (demo.options) output.className = 'demo-selection';
    input.parentElement.after(output);
    const diagram = host.querySelector('.demo-diagram');
    const readings = host.querySelector('.demo-readings');
    const caption = host.querySelector('figcaption');
    const buttons = host.querySelectorAll('[data-value]');
    input.setAttribute('aria-controls', readings.id);
    input.value = String(demo.initial);

    function redraw() {
      const value = Number(input.value);
      if (demo.options) {
        output.textContent = demo.options[value];
      } else {
        const unit = demo.unit && demo.unit !== '°' ? ' ' + demo.unit : demo.unit;
        output.textContent = number(value) + unit;
        input.setAttribute('aria-valuetext', output.textContent);
      }
      for (const button of buttons) {
        button.setAttribute('aria-pressed', String(Number(button.dataset.value) === value));
      }
      const [svg, fields, explanation] = demo.draw(value);
      V.set(diagram, svg);
      readings.innerHTML = fields.map(([label, result]) =>
        `<div><dt>${V.esc(label)}</dt><dd>${V.esc(result)}</dd></div>`).join('');
      caption.textContent = explanation;
    }
    buttons.forEach(button => button.addEventListener('click', () => {
      input.value = button.dataset.value;
      redraw();
    }));
    input.addEventListener(demo.options ? 'change' : 'input', redraw);
    redraw();
  });
})();
