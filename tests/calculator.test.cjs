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
