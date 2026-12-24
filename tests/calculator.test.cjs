const test = require('node:test');
const assert = require('node:assert/strict');
const {parse,check} = require('../courseflow/web/calculator.js');

test('fractions, powers and unary signs', () => {
  for (const [expr,x] of [['3/4',.75],['-2^2',-4],['2^3^2',512],['(-2)^2',4],
    ['1e-5',.00001], ['−π',-Math.PI], ['2(1+3)',8], ['sqrt(49)',7]]) {
    assert.equal(parse(expr)[0],x);
  }
});
test('a single complex result', () => {
  const question = {type:'complex',key:[.5,-.5]};
  for (const candidate of ['.5-.5j','(1-i)/2','1/2-j0.5','(-2j)/(2-2j)']) {
    assert.equal(check(question,candidate).state,'correct');
  }
  assert.equal(check(question,'1+i').state,'wrong');
});
test('zero, tolerance and invalid values', () => {
  const question = {type:'number',key:0,abs:.125};
  for (const [x,s] of [['0','correct'],['-.125','correct'],['.1251','wrong'],
     ['','blank'],['   ','blank'],['1/0','invalid']]) assert.equal(check(question,x).state,s);
});
test('decimal tolerance includes both boundaries, with zero kept exact', () => {
  const current = {type:'number',key:.575};
  for (const answer of ['.574999','.575001']) assert.equal(check(current,answer).state,'correct');
  for (const answer of ['.57499899','.57500101']) assert.equal(check(current,answer).state,'wrong');
  const phasor = {type:'complex',key:[1,-1],abs:.005,rel:0};
  for (const answer of ['.995-j','1-1.005j','1.003-.996j']) {
    assert.equal(check(phasor,answer).state,'correct');
  }
  assert.equal(check(phasor,'1.005-.995j').state,'wrong');
  assert.equal(check(phasor,'1e308+1e308j').state,'wrong');
  assert.equal(check({...phasor,abs:0},'1.0000000000000002-j').state,'wrong');
  assert.equal(check({type:'number',key:1e16,abs:1,rel:0},'1e16+2').state,'wrong');
  const tiny = {type:'number',key:1e-24,abs:0,rel:.001};
  assert.equal(check(tiny,'9.99e-25').state,'correct');
  assert.equal(check(tiny,'1.001e-24').state,'correct');
  assert.equal(check(tiny,'0').state,'wrong');
});
test('lab controls beginning with i or j stay distinct from imaginary coefficients', () => {
  assert.deepEqual(parse('i1*x+j2',{i1:4,x:2,j2:3}),[11,0]);
  assert.deepEqual(parse('3*i1',{i1:2}),[6,0]);
  assert.deepEqual(parse('0.75/(1+1/j1)',{j1:2}),[.5,0]);
  assert.deepEqual(parse('j2+i1'),[0,3]);
  assert.deepEqual(parse('j2e-3'),[0,.002]);
  assert.deepEqual(parse('1+'.repeat(79)+'x',{x:1}),[80,0]);
});
test('no property access, unbounded input, code or stray tokens', () => {
  for (const expr of ['globalThis', 'foo.constructor','1 + alert(1)','5 5','2;3',
    'sqrt(-1)(', '1e999', '1+2)', '9^90001', Array(300).fill('1').join('+')]) {
    assert.throws(() => parse(expr));
  }
});
test('individual decisions and self-comparison', () => {
  const items = {type:'multi',key:['x','y'],errors:{z:'Check the time.'}};
  assert.equal(check(items,[]).state,'blank');
  assert.equal(check(items,['y','x']).state,'correct');
  assert.equal(check(items,['x','z']).message,'Check the time.');
  assert.equal(check({type:'sketch'}, {text:'',lines:[]}).state,'blank');
  assert.equal(check({type:'written',rubric:'Two claims'},'text').state,'compare');
});
