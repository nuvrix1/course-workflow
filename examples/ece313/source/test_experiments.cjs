/* Run from any directory with node source/test_experiments.cjs. */
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
global.window = {};
require('../assets/numbers.js');
const {experiments, normal, quantile} = require('../assets/experiments.js');

// Check all controls at every legal setting, including impossible reports.
let total = 0;
for (const [id, spec] of Object.entries(experiments)) {
    const count = spec.options?.length ?? 1 + Math.round((spec.max-spec.min)/spec.step);
    for (let i=0; i<count; i++) {
        const value = spec.options ? i : Number((spec.min+i*spec.step).toFixed(6));
        const {drawing, height, values, caption} = spec.render(value);
        const message = id + ' at ' + value;
        assert.ok(height>0 && drawing && caption && Object.keys(values).length, message);
        assert.doesNotMatch(drawing+caption, /NaN|Infinity|undefined|(?:height|width)="-/, message);
        for (const v of Object.values(values)) {
            assert.ok(typeof v==='string' && v.length>0 || Number.isFinite(v),message);
        }
        total++;
    }
}

const pages = path.resolve(__dirname,'../pages');
const ids = new Set();
for (const file of fs.readdirSync(pages).filter(f => f.endsWith('.html'))) {
    const page = fs.readFileSync(path.join(pages,file),'utf8');
    for (const match of page.matchAll(/data-experiment="([^"]+)"/g)) ids.add(match[1]);
}
assert.deepEqual([...ids].sort(),Object.keys(experiments).sort());
assert.equal(ids.size,41);
const at = (id,x) => experiments[id].render(x).values;
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-12, a+' ≠ '+b);
for (const [z,p] of [[0,.5],[1,.841344746068543],[1.96,.97500210485178],[4,.999968328758167]]) {
    near(normal(z),p);
    near(normal(-z),1-p);
}
for (const [p,z] of [[.5,0],[.90,1.2815515655446004],[.94,1.5547735945968535],
    [.99,2.3263478740408408],[1e-10,-6.361340902404056]]) {
    near(quantile(p),z);
    near(normal(quantile(p)),p);
}
for (const p of [0, 1, -1, 1.01, NaN]) assert.ok(Number.isNaN(quantile(p)));
for (const p of [.1,.06,.01,1e-25]) {
    const z = -quantile(p);
    near(normal(-z)/p,1);
    assert.equal(Number(at('normal',z)['P(Z > z)']),p);
}
for (let k=-399; k<=400; k++) assert.ok(normal(k/100)>normal((k-1)/100));
for (let cutoff=2;cutoff<=8;cutoff++) {
    let hits = 0;
    for (const a of [2,4]) for (const b of [1,2,3,4]) hits += a+b<=cutoff;
    assert.equal(at('events',cutoff)['P(A ∩ B)'],hits+'/16');
}
assert.equal(at('variance',3).Variance,2);
assert.equal(at('given',6)['Conditional chance'],'Undefined');
assert.equal(at('given',2)['Conditional chance'],1/3);
assert.equal(at('mutual',2)['P(A ∩ B ∩ C)'],1/8);
assert.equal(at('tree',100)['P(tunnel | warn)'],1);
assert.equal(at('tree',0)['P(tunnel | warn)'],0);
near(at('likelihood',3)['P(X = 3)'],4.5*Math.exp(-3));
assert.equal(at('jumps',1)['F(t)'],.7);
assert.equal(at('jumps',1)['P(X < t)'],.2);
assert.equal(at('clt',16)['Standardized gap'],.5);
assert.equal(at('jointcdf',2)['F(t, 3)'],6/16);
for (let i=0;i<=20;i++) {
    const s = i/20;
    near(at('sums',s)['P(X + Y ≤ s)'],s*s/2);
    near(at('sums',2-s)['P(X + Y ≤ s)'],1-s*s/2);
}
assert.equal(at('linear',.5)['Total MSE'],.5);
near(at('regression',-.8)['Conditional variance'],.36);
assert.equal(at('guide-seats',2)['Adjacent seats'],2);
assert.ok(at('guide-weights',.45)['Weight at 2']<0);
assert.equal(at('guide-precision',1)['Readings needed'],180);
assert.equal(at('guide-windows',1).Total,1);
assert.equal(at('guide-windows',2).Total,2);
assert.equal(at('guide-slice',1.5)['Projected width'],1);
assert.equal(at('guide-residual',.75)['Cov(R, X)'],0);
assert.equal(at('guide-margin',3)['Margin in SEs'],2);
console.log('Checked '+ids.size+' interactive experiments at '+total+' settings.');
