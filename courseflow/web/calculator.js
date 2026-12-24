/* Local practice arithmetic. Parse a closed grammar without evaluating code. */
(function (root) {
  'use strict';
  const bad = () => { throw new Error('Check the expression and parentheses.'); };
  const finite = ([x, y]) => Number.isFinite(x) && Number.isFinite(y) ? [x, y] : bad();
  const times = ([a, b], [c, d]) => finite([a*c-b*d, a*d+b*c]);
  const divide = ([a, b], [c, d]) => {
    const scale = c*c+d*d;
    if (!scale || !Number.isFinite(scale)) bad();
    return finite([(a*c+b*d)/scale, (b*c-a*d)/scale]);
  };
  function power([a, b], [c, d]) {
    if (d || Math.abs(c) > 10000) bad();
    if (!b && (a >= 0 || Number.isInteger(c))) return finite([a**c, 0]);
    const norm = Math.hypot(a,b)**c;
    const angle = Math.atan2(b,a)*c;
    return finite([norm*Math.cos(angle), norm*Math.sin(angle)]);
  }
  function call(fn, [x, y]) {
    if (fn === 'abs') return [Math.hypot(x,y),0];
    if (fn === 'sqrt') return power([x,y],[0.5,0]);
    if (!['exp','log','sin','cos','tan'].includes(fn) || y) bad();
    return finite([Math[fn](x),0]);
  }
  function parse(text, variables) {
    if (typeof text !== 'string' || text.length > 256) bad();
    let source = text.toLowerCase().replaceAll('−','-').replace(/[×·]/g,'*')
      .replaceAll('÷','/').replaceAll('π','pi').replaceAll('**','^');
    // Learners can write j2 for 2j. Lab formulas use named controls such as i1.
    if (!variables) source = source.replace(/([ij])(?=\d)/g,'$1 ');
    const tokens = source.match(/(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?|[a-z][a-z0-9]*|\S/g);
    if (!tokens || tokens.length > (variables ? 160 : 112)) bad();
    let i = 0;
    const next = () => tokens[i];
    const take = () => tokens[i++];
    const close = () => { if (take() !== ')') bad(); };
    function atom() {
      const token = take();
      if (token === '(') { const result = sum(); close(); return result; }
      if (!token) bad();
      if (/^[\d.]/.test(token)) return finite([Number(token),0]);
      if (['i','j'].includes(token)) return [0,1];
      if (token === 'pi') return [Math.PI,0];
      if (token === 'e') return [Math.E,0];
      if (variables && Object.hasOwn(variables, token)) return finite([variables[token],0]);
      if (take() !== '(') bad();
      const result = call(token, sum());
      close();
      return result;
    }
    function signed() {
      if (next() === '+') { take(); return signed(); }
      if (next() === '-') { take(); const [a,b] = signed(); return [-a, b ? -b : 0]; }
      const left = atom();
      if (next() !== '^') return left;
      take();
      return power(left, signed());
    }
    function product() {
      let x = signed();
      for (;;) {
        if (next() === '*') { take(); x = times(x,signed()); }
        else if (next() === '/') { take(); x = divide(x,signed()); }
        else if (next() && (/^[a-z(]/.test(next()) ||
                 (/^[0-9.]/.test(next()) && /^(i|j|\))$/.test(tokens[i-1])))) {
          x = times(x,signed());
        } else return x;
      }
    }
    function sum() {
      let x = product();
      while (next() === '+' || next() === '-') {
        const s = take() === '+' ? 1 : -1;
        const y = product();
        x = finite([x[0]+s*y[0], x[1]+s*y[1]]);
      }
      return x;
    }
    const value = finite(sum());
    if (i !== tokens.length) bad();
    return value;
  }

  function check(field, answer) {
    const kind = field.type;
    const empty = !answer || (typeof answer === 'string' && !answer.trim()) ||
      (kind === 'multi' && !answer.length) ||
      (kind === 'sketch' && !answer.text.trim() && !answer.lines.length);
    if (empty) return {state:'blank', message:''};
    if (kind === 'sketch' || kind === 'written') {
      return {state:'compare', message:field.rubric};
    }
    let correct = false, diagnostic;
    if (kind === 'number' || kind === 'complex') {
      try {
        const [x,y] = parse(answer);
        const [u,v] = kind === 'number' ? [field.key, 0] : field.key;
        const tolerance = Math.max(field.abs ?? 1e-6, (field.rel ?? 1e-6)*Math.hypot(u,v));
        const distance = Math.hypot(x-u,y-v);
        // Compensate for binary rounding at inclusive decimal endpoints.
        // Cap the allowance so a large key cannot swamp a tiny or zero tolerance.
        const scale = Math.max(Math.abs(x),Math.abs(y),Math.abs(u),Math.abs(v),tolerance);
        const allowance = Math.min(2*Number.EPSILON*scale,tolerance*1e-6);
        correct = Number.isFinite(tolerance) && distance-tolerance <= allowance;
      } catch {
        return {state:'invalid', message:'Check the expression. Put units outside the answer.'};
      }
    } else if (kind === 'short') {
      const norm = s => s.trim().replace(/\s+/g,' ').toLowerCase();
      correct = field.key.some(k => norm(k) === norm(answer));
    } else if (kind === 'multi') {
      correct = answer.length === field.key.length && field.key.every(v => answer.includes(v));
      diagnostic = answer.map(v => field.errors?.[v]).find(Boolean);
    } else {
      correct = field.key === answer;
      diagnostic = field.errors?.[answer];
    }
    return correct ? {state:'correct', message:''}
      : {state:'wrong', message:diagnostic || field.feedback || ''};
  }
  const api = {parse,check};
  if (typeof module !== 'undefined') module.exports = api;
  else root.CourseMath = api;
})(globalThis);
