(function () {
  'use strict';
  const svg = 'http://www.w3.org/2000/svg';
  const format = x => Math.abs(x) < 1e-10 ? '0' : Number(x.toPrecision(5)).toString();
  const evaluate = (expr, args) => {
    try {
      const [x,y] = CourseMath.parse(expr, args);
      return Math.abs(y) < 1e-9 ? x : null;
    } catch { return null; }
  };
  for (const lab of document.querySelectorAll('[data-lab]')) {
    const spec = JSON.parse(lab.dataset.lab);
    const [xLabel, start, end] = spec.x;
    const [, low, high] = spec.y;
    const inputs = [...lab.querySelectorAll('input')];
    const plots = lab.querySelector('.curves');
    const table = lab.querySelector('table');
    const series = spec.curves.map((c, i) => {
      const path = document.createElementNS(svg,'path');
      path.setAttribute('class','series-'+(i%4));
      plots.append(path);
      return path;
    });
    function update() {
      const args = Object.create(null);
      inputs.forEach((input,i) => {
        const c = spec.controls[i];
        args[c.id] = input.valueAsNumber;
        input.parentNode.querySelector('output').value = (input.value+' '+(c.unit || '')).trim();
      });
      lab.querySelectorAll('[data-reading]').forEach((node,i) => {
        const c = spec.readings[i];
        const value = evaluate(c.expr, args);
        node.textContent = value === null ? 'Undefined' : (format(value)+' '+(c.unit || '')).trim();
      });
      const xs = Array.from({length:201}, (_,j) => start+j*(end-start)/200);
      const values = spec.curves.map((curve,i) => {
        const ys = [];
        let path = '', command = 'M';
        xs.forEach((x,j) => {
          const y = evaluate(curve.expr, {...args,x});
          ys.push(y);
          if (y === null || y < low-1e-9 || y > high+1e-9) { command='M'; return; }
          path += command+(135+730*j/200).toFixed(2)+' '+(48+445*(high-y)/(high-low)).toFixed(2);
          command = 'L';
        });
        series[i].setAttribute('d', path);
        return ys;
      });
      table.replaceChildren();
      const row = (items, tag) => {
        const tr = table.insertRow();
        for (const item of items) {
          const cell = document.createElement(tag);
          cell.textContent = item;
          tr.append(cell);
        }
      };
      row([xLabel, ...spec.curves.map(c => c.label)],'th');
      for (let j=0; j<=200; j+=20) {
        row([format(xs[j]), ...values.map(ys => ys[j] === null ? '—' : format(ys[j]))],'td');
      }
    }
    lab.addEventListener('input',update);
    update();
  }
})();
