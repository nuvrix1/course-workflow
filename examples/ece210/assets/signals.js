// Each drawing returns a labeled chart, three readings and a short interpretation.
window.signalDemos = (() => {
  'use strict';
  const V = window.Viz;
  const blue = '#006daa', teal = '#087665', orange = '#ad5012';
  const pi = Math.PI;
  const fmt = x => String(Number(x.toFixed(2))).replace('-', '−');
  const chart = (xmin, xmax, ymin, ymax, y = 40, h = 162) =>
    V.plot({x: 58, y, w: 354, h, xmin, xmax, ymin, ymax});
  const frame = (drawing, label, height = 268) => V.svg(445, height, drawing, label);
  const dot = (p, x, y) => V.circle(p.x(x), p.y(y), 5, {fill: orange, stroke: '#fff'});
  const trace = (p, points, color = blue, dashed = false) =>
    V.poly(points.map(([x,y]) => [p.x(x), p.y(y)]), {
      stroke: color, 'stroke-width': dashed ? 2 : 3, 'stroke-dasharray': dashed ? '5 4' : 'none'
    });

  function resonance(r) {
    const L = 0.2, C = 0.05;
    const current = w => w === 0 ? 0 : 3 / Math.hypot(r, w * L - 1 / (w * C));
    const width = r / L;
    const center = 1 / Math.sqrt(L * C);
    const upper = (Math.hypot(width, 2 * center) + width) / 2;
    const lower = upper - width;
    const threshold = current(center) / Math.SQRT2;
    const p = chart(0, 30, 0, 3.2);
    const drawing = p.rect(lower, upper, 0, threshold, teal, 0.12)
      + p.axes([0,5,10,15,20,25,30], [0,1,2,3], 'Angular frequency (rad/s)', 'Peak current (A)')
      + p.hline(threshold, teal) + p.curve(current, blue)
      + dot(p, lower, threshold) + dot(p, upper, threshold);
    return [frame(drawing, 'Series RLC current response with markers at the two half-power frequencies'),
      [['At 10 rad/s', fmt(current(center)) + ' A'], ['Lower edge', fmt(lower) + ' rad/s'], ['Upper edge', fmt(upper) + ' rad/s']],
      'A 3 V peak source drives 0.2 H and 0.05 F in series with R. At both dots the current is 1/√2 of its peak, so resistor power halves. The bandwidth is R/L = ' + fmt(width) + ' rad/s.'];
  }

  function fourier(terms) {
    // For the first N odd harmonics the first maximum occurs at t = T/(4N).
    function sum(t) {
      let value = 0;
      for (let k = 1; k < 2 * terms; k += 2) value += Math.sin(2 * pi * k * t) / k;
      return 4 * value / pi;
    }
    const time = 1 / (4 * terms);
    const peak = sum(time);
    const p = chart(0, 1, -1.4, 1.4);
    const drawing = p.axes([0,0.25,0.5,0.75,1], [-1,0,1], 'Time (s)', 'Voltage (V)')
      + trace(p, [[0,1],[0.5,1],[0.5,-1],[1,-1]], teal, true)
      + p.curve(sum, blue, 2.5, 0, 1, 800) + dot(p, time, peak);
    return [frame(drawing, 'One second of a bipolar square wave and its Fourier approximation. The dot marks the first peak.'),
      [['Highest tone', (2 * terms - 1) + ' Hz'], ['Peak', fmt(peak) + ' V'], ['At 0.5 s', '0 V']],
      'The dashed square wave alternates between +1 V and −1 V. Each odd harmonic contributes 4 sin(2πkt)/(πk) volts. As terms accumulate, the first peak moves toward the jump and approaches 1.18 V.'];
  }

  function transformations(index) {
    const [a, d] = [[1,0],[2,0],[2,1],[0.5,1]][index];
    const left = d - a / 2, right = d + a / 2;
    const magnitude = w => w === 0 ? a : Math.abs(2 * Math.sin(w * a / 2) / w);
    const p = chart(-2, 3, 0, 1.2, 38, 82);
    const spectrum = chart(-5 * pi, 5 * pi, 0, 2.2, 213, 107);
    const zero = 2 * pi / a;
    const ticks = [[-4*pi,'−4π'],[-2*pi,'−2π'],[0,'0'],[2*pi,'2π'],[4*pi,'4π']];
    const drawing = p.axes([-2,-1,0,1,2,3], [0,1], 'Time (s)', 'Pulse (V)')
      + trace(p, [[-2,0],[left,0],[left,1],[right,1],[right,0],[3,0]])
      + p.vline(d, teal)
      + spectrum.axes(ticks, [0,1,2], 'Angular frequency (rad/s)', 'Transform magnitude (V·s)')
      + spectrum.curve(magnitude, blue) + dot(spectrum, zero, 0);
    return [frame(drawing, 'Rectangular pulse above its spectral magnitude. The dot marks the first positive zero.', 386),
      [['Duration', fmt(a) + ' s'], ['Center', fmt(d) + ' s'], ['First zero', fmt(zero) + ' rad/s']],
      'A pulse of width a seconds has its first positive zero at 2π/a. Doubling the width halves that frequency. A 1 s delay adds −ω radians of phase while leaving the magnitude unchanged.'];
  }

  function bandwidth(b) {
    const density = w => Math.min(1, (6 - Math.abs(w)) / 4);
    // The plateau has area 4 and each shoulder has area 2.
    const area = b <= 2 ? 2 * b : 8 - (6 - b) ** 2 / 4;
    const p = chart(-6, 6, 0, 1.15);
    const drawing = p.area(density, -b, b, teal, 0, 0.25)
      + p.axes([-6,-4,-2,0,2,4,6], [0,0.5,1], 'Angular frequency (rad/s)', 'Normalized |X(ω)|²')
      + p.hline(0.5, teal) + trace(p, [[-6,0],[-2,1],[2,1],[6,0]])
      + p.vline(-b, orange) + p.vline(b, orange) + dot(p, b, density(b));
    return [frame(drawing, 'Trapezoidal spectral energy density with the interval from −b to b shaded underneath'),
      [['Edge height', fmt(density(b))], ['Energy inside', fmt(100 * area / 8) + '%'], ['3 dB edge', '4 rad/s']],
      'The half-height line crosses the positive shoulder at 4 rad/s. The shaded fraction of the total area gives the retained energy. At half height, that fraction is 87.5%.'];
  }

  function modulation(fc) {
    const triangle = f => Math.max(0, 1 - Math.abs(f) / 2);
    const output = f => (triangle(f - fc) + triangle(f + fc)) / 2;
    const p = chart(-12, 12, 0, 1.1);
    const drawing = p.axes([-12,-8,-4,0,4,8,12], [0,0.5,1], 'Frequency (kHz)', 'Normalized spectrum')
      + trace(p, [[-2,0],[0,1],[2,0]], teal, true)
      + p.area(output, -12, 12, blue) + p.curve(output, blue, 3, -12, 12, 480);
    const overlap = Math.max(0, 4 - 2 * fc);
    const note = overlap > 0 ? 'The two half-height copies add where they overlap.'
      : fc === 2 ? 'The two copies just meet at zero frequency.' : 'There is a gap between the two copies.';
    return [frame(drawing, 'Dashed triangular baseband and the solid spectrum after cosine modulation'),
      [['Right band start', fmt(fc - 2) + ' kHz'], ['Right band end', fmt(fc + 2) + ' kHz'], ['Overlap', fmt(overlap) + ' kHz']],
      'The dashed input spans −2 to 2 kHz. The solid curve sums copies centered at the positive and negative carrier frequencies. ' + note];
  }

  function convolution(time) {
    const overlap = left => Math.max(0, Math.min(left + 2, time) - Math.max(left, time - 2));
    const positive = overlap(0), negative = overlap(2);
    const p = chart(-2, 6, -1.3, 1.3, 38, 112);
    const result = chart(0, 6, -2.3, 2.3, 243, 112);
    let drawing = p.axes([-2,0,2,4,6], [-1,0,1], 'Integration variable τ (s)', 'Fixed signal f(τ)')
      + p.rect(time - 2, time, -1.3, 1.3, teal, 0.09)
      + p.vline(time - 2, teal) + p.vline(time, teal);
    if (positive) drawing += p.rect(Math.max(time - 2, 0), Math.min(time, 2), 0, 1, teal, 0.45);
    if (negative) drawing += p.rect(Math.max(time - 2, 2), Math.min(time, 4), -1, 0, orange, 0.45);
    drawing += trace(p, [[-2,0],[0,0],[0,1],[2,1],[2,-1],[4,-1],[4,0],[6,0]])
      + result.axes([0,1,2,3,4,5,6], [-2,0,2], 'Time t (s)', 'Signed area y(t) (s)')
      + trace(result, [[0,0],[2,2],[4,-2],[6,0]]) + dot(result, time, positive - negative);
    return [frame(drawing, 'Two-second integration window on a bipolar pulse. The lower graph tracks the signed area as the window moves.', 421),
      [['Positive area', fmt(positive) + ' s'], ['Negative area', fmt(-negative) + ' s'], ['Output', fmt(positive - negative) + ' s']],
      'The dashed edges mark the window from ' + fmt(time - 2) + ' s to ' + fmt(time) + ' s. '
        + (time === 3 ? 'Both shaded regions have unit area and cancel.' : 'Each part below the axis subtracts from the total.')];
  }

  function impulses(a) {
    const sample = 2 - Math.abs(a);
    const p = chart(-4, 4, 0, 2.3, 38, 105);
    const shifted = chart(-4, 4, 0, 2.3, 236, 105);
    const axes = (plot, text) => plot.axes([-4,-2,0,2,4], [0,1,2], 'Time (s)', text);
    let drawing = axes(p, 'Signal f(t) (V) and impulse weight (V)')
      + trace(p, [[-4,0],[-2,0],[0,2],[2,0],[4,0]], teal, true);
    const x = p.x(a), y = p.y(sample);
    if (sample > 0) {
      drawing += V.line(x, p.y(0), x, y, {stroke: orange, 'stroke-width': 3})
        + V.polygon([[x,y],[x - 6,y + 10],[x + 6,y + 10]], {fill: orange});
    } else {
      drawing += dot(p, a, 0);
    }
    drawing += axes(shifted, 'Convolution f(t − a) (V)')
      + trace(shifted, [[-4,0],[a - 2,0],[a,2],[a + 2,0],[4,0]]) + dot(shifted, a, 2);
    return [frame(drawing, 'Multiplication gives an impulse weighted by a point on the dashed triangle. Convolution shifts the entire triangle.', 407),
      [['Impulse time', fmt(a) + ' s'], ['Weight', fmt(sample) + ' V'], ['Shifted peak', '2 V']],
      (sample ? 'The arrow marks an impulse whose weight equals the sampled voltage.' : 'At the edge of the pulse the sample vanishes, so the product is zero.')
        + ' In the lower plot, convolution with a unit impulse moves the peak to t = ' + fmt(a) + ' s.'];
  }

  function sampling(rate) {
    const edge = 1.5;
    const p = chart(-8, 8, 0, 1.2, 38, 70);
    const wave = chart(0, 2, -1.25, 1.25, 201, 125);
    const sine = t => Math.sin(2 * pi * edge * t);
    let drawing = p.axes([-8,-4,0,4,8], [], 'Frequency (kHz)', 'Band locations')
      + p.rect(-edge, edge, 0, 1, blue, 0.4)
      + wave.axes([0,0.5,1,1.5,2], [-1,0,1], 'Time (ms)', 'Band-edge sine (V)')
      + wave.curve(sine, blue);
    for (const f of [-rate, rate]) drawing += p.rect(f - edge, f + edge, 0, 1, orange, 0.42);
    if (rate < 2 * edge) drawing += wave.curve(t => -Math.sin(2 * pi * (rate - edge) * t), teal, 2);
    for (let n = 0; n <= 2 * rate; n++) drawing += dot(wave, n / rate, sine(n / rate));
    const gap = rate - 2 * edge;
    const note = gap === 0 ? 'The bands touch. For this phase every sample lands at zero.'
      : gap < 0 ? 'The bands overlap. A lower-frequency inverted sine at ' + fmt(rate - edge) + ' kHz passes through the very same samples.'
      : 'A gap separates the bands. The sample rate exceeds twice the band edge.';
    return [frame(drawing, 'Baseband and its two nearest spectral copies above a sampled 1.5 kHz sine wave', 392),
      [['Band edge', '1.5 kHz'], ['Sample period', fmt(1 / rate) + ' ms'], [gap < 0 ? 'Overlap' : 'Gap', fmt(Math.abs(gap)) + ' kHz']],
      'The upper plot shows the baseband and the nearest copy on either side. ' + note];
  }

  return {
    resonance: {label: 'Series resistance', unit: 'Ω', min: 1, max: 4, step: 0.25, initial: 2, draw: resonance,
      presets: [[1,'1 Ω'], [2,'2 Ω'], [4,'4 Ω']]},
    fourier: {label: 'Odd harmonics', unit: '', min: 1, max: 12, step: 1, initial: 3, draw: fourier,
      presets: [[1,'Fundamental'], [3,'3 terms'], [12,'12 terms']]},
    transformations: {label: 'Pulse operation', draw: transformations, initial: 1,
      options: ['Original', 'Stretch ×2', 'Stretch ×2 and delay 1 s', 'Compress ×2 and delay 1 s']},
    bandwidth: {label: 'Window edge b', unit: 'rad/s', min: 0, max: 6, step: 0.1, initial: 4, draw: bandwidth,
      presets: [[2,'Plateau'], [4,'Half height'], [6,'Full spectrum']]},
    modulation: {label: 'Carrier frequency', unit: 'kHz', min: 0, max: 10, step: 0.25, initial: 10, draw: modulation,
      presets: [[1,'1 kHz'], [2,'2 kHz'], [10,'10 kHz']]},
    convolution: {label: 'Window end t', unit: 's', min: 0, max: 6, step: 0.1, initial: 3, draw: convolution,
      presets: [[2,'2 s'], [3,'3 s'], [4,'4 s']]},
    impulses: {label: 'Impulse time a', unit: 's', min: -2, max: 2, step: 0.25, initial: 1, draw: impulses,
      presets: [[-1,'Advance 1 s'], [0,'No shift'], [1,'Delay 1 s'], [2,'Delay 2 s']]},
    sampling: {label: 'Sample rate', unit: 'kHz', min: 2, max: 6, step: 0.25, initial: 3, draw: sampling,
      presets: [[2,'2 kHz'], [3,'3 kHz'], [5,'5 kHz']]}
  };
})();
