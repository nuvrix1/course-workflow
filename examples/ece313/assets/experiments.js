// Each experiment takes one numerical setting or one of a fixed set of choices.
// The drawing and the text equivalent come from the same calculation.
(() => {
  'use strict';
  const experiments = {};
  function range(id, prompt, label, min, max, step, initial, render) {
    experiments[id] = {prompt, label, min, max, step, initial, render};
  }
  function menu(id, prompt, label, options, render) {
    experiments[id] = {prompt, label, options, initial:0, render};
  }

  const list = (length, callback) => Array.from({length}, (_, i) => callback(i));
  const repeat = (length, callback) => list(length, callback).join('');
  const sum = numbers => numbers.reduce((s, n) => s + n, 0);
  const round = number => Number(number.toFixed(6));
  function fmt(number) {
    if (typeof number !== 'number') return number;
    return String(Math.abs(number) < .001 && number !== 0 ? Number(number.toPrecision(3))
      : Number(number.toFixed(4))).replace('-', '−');
  }
  const text = value => String(fmt(value)).replaceAll('&', '&amp;').replaceAll('<', '&lt;');
  const blue = '#1769a0', light = '#d9ecff', teal = '#006b60', mint = '#c8eee6';
  const gray = '#e8eef2', ink = '#243b50', orange = '#b44513', dim = '#526b7d';
  const word = (x,y,value,color=ink,size=17) =>
    `<text x="${x}" y="${y}" fill="${color}" font-size="${size}">${text(value)}</text>`;
  const stroke = (x1,y1,x2,y2,color=dim,width=2) =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" stroke-width="${width}"/>`;
  const box = (x,y,w,h,fill) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}"/>`;
  const point = (x,y,color=orange,hollow=false) =>
    `<circle cx="${x}" cy="${y}" r="4" fill="${hollow?'white':color}" stroke="${color}" stroke-width="2"/>`;
  const shape = (pts, color, fill='none', width=3) =>
    `<polyline points="${pts.map(p => p.map(n => Number(n.toFixed(2))).join(',')).join(' ')}" fill="${fill}" stroke="${color}" stroke-width="${width}"/>`;
  const result = (drawing, height, values, caption) => ({drawing, height, values, caption});

  // Axes use the same units as the experiments. Only this layer uses pixels.
  function axis(x, ticks, y) {
    return stroke(x(ticks[0]),y,x(ticks.at(-1)),y) + ticks.map(t =>
      stroke(x(t),y,x(t),y+5) + word(x(t),y+24,t)).join('');
  }
  function chart(ticks, low, high) {
    const x = t => 42 + 382*(t-ticks[0])/(ticks.at(-1)-ticks[0]);
    const y = v => 180 - 150*(v-low)/(high-low);
    function curve(f, from=ticks[0], to=ticks.at(-1), fill=null) {
      const pts = list(161, i => {
        const t = from + (to-from)*i/160;
        return [x(t),y(f(t))];
      });
      return fill ? shape([[x(from),180],...pts,[x(to),180]],'none',fill) : shape(pts,blue);
    }
    const mark = (t, v) => stroke(x(t),180,x(t),y(v),orange) + point(x(t),y(v));
    const frame = axis(x,ticks,180) + stroke(42,30,42,180)
      + word(19,36,high,dim,14) + word(19,184,low,dim,14);
    return {x, y, frame, mark, curve};
  }
  function plot(ticks, low, high, f, at, values, caption) {
    const {frame, curve, mark} = chart(ticks,low,high);
    return result(frame + curve(f) + mark(at,f(at)), 216, values, caption);
  }
  function bars(names, values, unit, baseline=140, color=blue) {
    const width = 416 / names.length;
    return stroke(16,baseline,432,baseline) + values.map((value,i) => {
      const x = 16 + width*(i+.5), h = unit*value;
      const tint = value < 0 ? orange : color;
      return box(x-25,baseline-Math.max(h,0),50,Math.abs(h),tint)
        + word(x,baseline-h+(h<0?19:-8),value,tint)
        + word(x,baseline+27,names[i]);
    }).join('');
  }

  const density = z => Math.exp(-z*z/2) / Math.sqrt(2*Math.PI);
  // Use the same tail function as the answer fields, even far from the mean.
  const normal = z => window.courseNormalTail(-z);
  function quantile(p) {
    if (!(p>0 && p<1)) return NaN;
    if (p===.5) return 0;
    // Invert the smaller tail directly. Subtracting a tiny area from one loses it.
    const area = Math.min(p,1-p);
    let low = 0, high = 39;
    for (let i=0; i<60; i++) {
      const middle = (low+high)/2;
      if (normal(-middle)>area) low = middle;
      else high = middle;
    }
    return (p<.5 ? -1 : 1)*(low+high)/2;
  }
  function bell(z, tails, values, caption) {
    const c = chart([-4,-3,-2,-1,0,1,2,3,4],0,.4);
    const visible = Math.max(-4,Math.min(4,z));
    const shade = c.curve(density,-4,tails?-visible:visible,mint) + (tails?c.curve(density,visible,4,mint):'');
    const bounds = Math.abs(z)>4 ? '' : c.mark(z,density(z)) + (tails?c.mark(-z,density(-z)):'');
    return result(shade + c.frame + c.curve(density) + bounds,216,values,caption);
  }

  // Two independent dice. Labels in each cell keep the events legible without color.
  function dice(cutoff, joint) {
    let count = 0, union = 0, bCount = 0;
    const cells = repeat(4,i => repeat(4,j => {
      const u = i+1, v = 4-j;
      const a = joint ? u <= cutoff : u%2 === 0;
      const b = joint ? v <= 3 : u+v <= cutoff;
      if (a && b) count++;
      if (a || b) union++;
      if (b) bCount++;
      const x = 134+i*64, y = 48+j*43;
      const color = a && b ? teal : a ? light : b ? mint : gray;
      return box(x-30,y-19,60,39,color)
        + word(x,y+6,joint ? '('+u+', '+v+')' : a && b ? 'A ∩ B' : a ? 'A' : b ? 'B' : '–',
          a && b ? 'white' : ink,16);
    }));
    const grid = word(229,19,'First die') + word(41,104,'Second') + word(41,132,'die')
      + repeat(4,i => word(134+i*64,226,i+1) + word(88,54+i*43,4-i)) + cells;
    return joint
      ? result(grid,236,{'P(U ≤ t)':cutoff/4,'P(V ≤ 3)':.75,'F(t, 3)':count/16},
          'Both inequalities hold in '+count+' of the 16 equally likely cells.')
      : result(grid,236,{'P(A)':'8/16','P(B)':bCount+'/16','P(A ∩ B)':count+'/16'},
          'Adding the counts includes '+count+' '+(count===1?'outcome':'outcomes')+' twice. The union contains '+union+' of the 16 rolls.');
  }
  range('events','Roll two independent fair four-sided dice. A means the first die is even. B means the sum is at most the cutoff.',
    'Sum cutoff',2,8,1,5,t => dice(t,false));
  range('jointcdf','Let U and V be independent fair four-sided dice. The dark cells meet both conditions, U ≤ t and V ≤ 3.',
    'First die cutoff t',0,4,1,2,t => dice(t,true));

  function shift(b, asymmetric) {
    const offsets = [-2,0,asymmetric?1:2], probs = asymmetric?[.25,.25,.5]:[.25,.5,.25];
    const x = n => 224+39*n;
    const art = axis(x,list(11,i => i-5),164) + repeat(3,i => {
      const cx = x(b+offsets[i]), top = 164-200*probs[i];
      return box(cx-11,top,22,164-top,blue) + word(cx,top-10,probs[i],blue,16);
    }) + stroke(x(b),26,x(b),164,orange,3) + word(x(b),19,'Mean',orange);
    return result(art,201,{'Mean':b,'Variance':asymmetric?1.5:2,'Standard deviation':Math.sqrt(asymmetric?1.5:2)},
      'The values are '+offsets.map(d => fmt(d+b)).join(', ')+'. Subtracting their mean gives '+offsets.map(fmt).join(', ')+'.');
  }
  range('variance','The numbers above the bars give the probabilities. Add b to each possible value and follow the mean.',
    'Shift b',-3,3,1,0,b => shift(b,false));
  range('guide-offset','Each pulse gets the same offset. The bar labels show how often each amplitude occurs.',
    'Offset',-3,3,.5,0,b => shift(b,true));

  const patterns = list(8,i => i.toString(2).padStart(3,'0'));
  const ones = s => s.replaceAll('0','').length;
  function bits(kept, highlight) {
    return patterns.map((s,i) => {
      const x = 62 + i%4*108, y = 37 + Math.floor(i/4)*67;
      const keep = kept.includes(s), on = keep && highlight(s);
      return box(x-50,y-28,100,56,on?teal:keep?light:gray) + word(x,y+7,s,on?'white':ink,22)
        + (keep ? '' : stroke(x-37,y+17,x+37,y-17,dim));
    }).join('');
  }
  menu('given','Send three independent fair bits. Cross out words excluded by the report. Dark cells begin with 1.',
    'Report',['No restriction','At least one 1','Exactly one 1','At least two 1s','Exactly two 1s','Three 1s','Four 1s'],i => {
      const kept = patterns.filter(s => {
        const n = ones(s);
        return [true,n>=1,n===1,n>=2,n===2,n===3,n===4][i];
      });
      const starts = s => s[0] === '1', n = kept.filter(starts).length;
      return result(bits(kept,starts),140,{'Possible words':kept.length,'Start with 1':n,'Conditional chance':kept.length?n/kept.length:'Undefined'},
        kept.length?'Divide the count starting with 1 by the number of words left.':'This report has zero probability, so conditioning on it would divide by zero.');
    });
  range('tree','A warning occurs on half of tunnel trips and a quarter of hill trips. Which route is more likely given a warning?',
    'Tunnel share (%)',0,100,1,20,pct => {
      const p = pct/100, t = p/2, h = (1-p)/4;
      const branch = (y,name,p,w) => stroke(20,111,102,y) + box(100,y-28,113,56,light)
        + word(156,y-5,name) + word(156,y+19,p,blue)
        + repeat(2,i => {
          const y2 = y+(i?23:-23);
          return stroke(213,y,293,y2) + box(293,y2-19,145,38,i?gray:mint)
            + word(365,y2+6,(i?'Clear ':'Warn ')+fmt(p*(i?1-w:w)),i?dim:teal,16);
        });
      const art = branch(58,'Tunnel',p,.5) + branch(164,'Hill',1-p,.25) + point(20,111,ink);
      return result(art,222,{'P(tunnel, warn)':t,'P(hill, warn)':h,'P(tunnel | warn)':t/(t+h)},
        'Each endpoint gives a joint probability. Warnings occur on '+fmt(100*(t+h))+'% of trips.');
    });
  menu('mutual','Sample one of the uncrossed patterns uniformly. A, B and C mean the corresponding bit is 1.',
    'Allowed patterns',['Even number of ones','Odd number of ones','All patterns'],i => {
      const kept = patterns.filter(s => i===2 || ones(s)%2===i);
      const pair = s => s.startsWith('11');
      return result(bits(kept,pair),140,{'P(A ∩ B)':kept.filter(pair).length/kept.length,
        'P(A ∩ B ∩ C)':Number(kept.includes('111'))/kept.length,'P(A)P(B)P(C)':.125},
      'Each bit is fair and every pair is independent. '+(i===2?'The triple also factors.':'The parity rule determines the third bit once two are known.'));
    });

  range('likelihood','A Poisson counter reports exactly three arrivals. Compare the probabilities of that fixed count for different means.',
    'Mean λ',0,9,.1,1,m => {
      const f = x => Math.exp(-x)*x**3/6;
      return plot([0,1,2,3,4,5,6,7,8,9],0,.25,f,m,{'P(X = 3)':f(m),'Peak mean':3,'Peak probability':f(3)},
        'The horizontal axis varies λ while the observation stays at 3.');
    });

  function staircase(first, weights, active, at) {
    const x = t => 48+380*(t-first+.5)/weights.length, y = p => 234-206*p;
    let total = 0;
    const steps = weights.map((mass,i) => {
      const v = first+i, p = total;
      total = round(total + mass);
      return stroke(x(v),y(p),x(v),y(total),active(v)?teal:gray,5)
        + stroke(x(v),y(total),x(v+(i===weights.length-1 ? .5 : 1)),y(total),blue,3)
        + point(x(v),y(p),blue,true) + point(x(v),y(total),blue)
        + word(x(v),258,v) + word(21,y(total)+5,total,dim,14);
    }).join('');
    const value = sum(weights.map((w,i) => active(first+i)?w:0));
    const marker = at===undefined ? '' : stroke(x(at),10,x(at),y(0),orange) + point(x(at),y(value),orange);
    return {value, drawing:stroke(48,y(0),428,y(0))+stroke(48,28,48,y(0))+word(21,y(0)+5,0)
      + stroke(48,y(0),x(first),y(0),blue,3)+steps+marker};
  }
  range('jumps','X takes values 0, 1 and 2 with probabilities 0.2, 0.5 and 0.3. The filled endpoint gives F(t) at each jump.',
    'Threshold t',-.5,2.5,.25,1,t => {
      const {drawing,value} = staircase(0,[.2,.5,.3],x => x<=t,t);
      const jump = [.2,.5,.3][t] || 0;
      return result(drawing,270,{'P(X < t)':round(value-jump),'P(X = t)':jump,'F(t)':value},
        jump?'At the threshold the CDF includes the entire jump.':'There is no probability mass at this threshold.');
    });

  // Avoid rounding a probability just below 1 to the invalid inverse input 1.
  const decimal = n => String(n<1 && n>.999999999 ? n : Number(n.toPrecision(9)));
  range('normal','The shaded area is Φ(z). Enter a cutoff or either probability to find the other values.',
    'Cutoff z',-4,4,.01,1,z => bell(z,false,{'P(Z ≤ z)':decimal(normal(z)),'P(Z > z)':decimal(normal(-z)),
      'Density φ(z)':density(z).toFixed(5)},Math.abs(z)>4 ? 'The cutoff lies outside the plotted range of −4 to 4.'
      : 'The right tail at z equals the left tail at '+decimal(-z)+' by symmetry.'));

  range('clt','Standardize the number of heads in n independent fair tosses. Each bar has area equal to its probability. The curve is the standard normal density.',
    'Tosses n',2,60,2,6,n => {
      const c = chart([-4,-3,-2,-1,0,1,2,3,4],0,.5);
      const gap = 2/Math.sqrt(n);
      let probability = 2**(-n);
      const mass = repeat(n+1,j => {
        const z = (j-n/2)*gap;
        const left = Math.max(-4,z-gap/2), right = Math.min(4,z+gap/2);
        const top = c.y(probability/gap);
        probability *= (n-j)/(j+1);
        return right>left ? box(c.x(left),top,c.x(right)-c.x(left),180-top,mint) : '';
      });
      return result(mass+c.frame+c.curve(density),216,{'Mean count':n/2,'Count SD':Math.sqrt(n)/2,'Standardized gap':gap},
        'The spacing between neighboring standardized counts is 2/√n. Only the interval from −4 to 4 is shown.');
    });

  function uniformSum(s, width) {
    const left = Math.max(0,s-1), right = Math.min(width,s);
    const scale = width===1?203:178, x = u => 224+(u-width/2)*scale, y = v => 24+(1-v)*scale;
    const a = [x(left),y(s-left)], b = [x(right),y(s-right)];
    const vertices = [[x(0),y(0)],[x(0),y(Math.min(s,1))],a,b,[x(right),y(0)],[x(0),y(0)]];
    const drawing = box(x(0),y(1),width*scale,scale,gray) + shape(vertices,'none',mint)
      + axis(x,list(width+1,i=>i),y(0)) + stroke(x(0),y(1),x(0),y(0))
      + word(x(0)-18,y(1)+6,1) + word(x(0)-17,y(.5),'y') + word(x(width)+20,y(0)+6,'x')
      + stroke(a[0],a[1],b[0],b[1],teal,4) + stroke(x(left),y(0),x(right),y(0),orange,5)
      + point(...a,teal) + point(...b,teal);
    const area = s<=1?s*s/2:s<=width?s-.5:width-(width+1-s)**2/2;
    const values = width===1?{'P(X + Y ≤ s)':area,'Density at s':round(right-left)}
      : {'Left x':round(left),'Right x':right,'Projected width':round(right-left)};
    return result(drawing,y(0)+35,values,'The segment x + y = s runs from ('+fmt(round(left))+', '+fmt(round(s-left))+') to ('+
      fmt(right)+', '+fmt(round(s-right))+'). Orange marks its projection onto the x-axis.');
  }
  range('sums','X and Y are independent uniforms on [0, 1]. The shaded region has x + y ≤ s.',
    'Sum cutoff s',0,2,.05,.5,s => uniformSum(s,1));
  range('linear','The observation X is a signal Y plus independent noise. Both have mean zero and variance one. Estimate Y with aX.',
    'Gain a',0,1,.025,1,a => {
      const mse = x => (1-x)**2 + x*x;
      return plot([0,.25,.5,.75,1],.5,1,mse,a,{'Signal error':(1-a)**2,'Noise error':a*a,'Total MSE':mse(a)},
        'The curve adds the error caused by shrinking the signal to the noise passed through by the gain.');
    });
  range('regression','X and Y are jointly Gaussian with standard normal marginals. The gray curve is the density of Y and the blue curve conditions on X = 1.',
    'Correlation ρ',-.9,.9,.1,0,rho => {
      const sd = Math.sqrt(1-rho*rho), f = v => density((v-rho)/sd)/sd;
      const c = chart([-4,-3,-2,-1,0,1,2,3,4],0,1);
      return result(c.curve(density,-4,4,gray)+c.frame+c.curve(f)+c.mark(rho,f(rho)),216,
        {'Conditional mean':rho,'Conditional variance':sd*sd,'Conditional SD':sd},
        'Reversing the sign of ρ reflects the conditional density without changing its spread.');
    });

  // Guided practice. These miniature examples have no access to answers or scores.
  range('guide-seats','Ari chooses a seat first. Where can Bo sit directly beside Ari?',
    'Ari’s seat',1,5,1,1,n => {
      const nearby = [n-1,n+1].filter(i => i>=1 && i<=5);
      const row = repeat(5,i => {
        const x = 52+86*i, selected = n===i+1, next = nearby.includes(i+1);
        return box(x-36,14,72,57,selected?blue:next?mint:gray)
          + word(x,49,selected?'Ari':next?'Bo':'–',selected?'white':ink,19) + word(x,96,i+1);
      });
      return result(row,108,{'Adjacent seats':nearby.length},'Bo can choose '+(nearby.length>1?'seat '+nearby.join(' or '):'seat '+nearby[0])+'.');
    });
  range('guide-weights','A small van carries 0, 2 or 3 crates. Set the weight at 3 while keeping the total weight at 1 and the mean at 1.2.',
    'Weight at 3',0,.6,.05,.2,r => {
      const q = round((1.2-3*r)/2), p = round(1-q-r);
      const labels = ['0 crates','2 crates','3 crates'];
      const art = bars(['','',''],[p,q,r],145) + repeat(3,i=> word(85+i*139,232,labels[i]));
      return result(art,245,{'Weight at 0':p,'Weight at 2':q,'Weight at 3':r},
        q<0?'A negative bar means the proposed weights cannot be probabilities.':'All three weights are nonnegative.');
    });

  function matrix(columns, rows, cell) {
    const w = 344/columns.length;
    return repeat(columns.length,j => word(94+(j+.5)*w,23,columns[j])) +
      repeat(rows.length,i => word(44,66+i*52,rows[i],ink,16)+repeat(columns.length,j => {
        const [value,active] = cell(i,j), x = 94+j*w, y = 38+i*52;
        return box(x,y,w-5,46,active?teal:gray)+word(x+w/2-2,y+29,value,active?'white':dim,18);
      }));
  }
  const routes = ['A','B','C','D'];
  menu('guide-reports','Follow a trip through three counters. A counter adds one when the route is in its pair.',
    'Route',routes,i => {
      const pairs = ['AB','BC','AC'];
      const [a,b,c] = pairs.map(pair=>Number(pair.includes(routes[i])));
      const grid = matrix(routes,pairs,(r,s)=>[Number(pairs[r].includes(routes[s])),i===s]);
      return result(grid,201,{'AB + BC':a+b,'AC':c,'Net count':a+b-c},
        'Route '+routes[i]+' contributes '+a+' + '+b+' − '+c+' to the combined count.');
    });
  const symbols = ['Circle','Square','Triangle'];
  menu('guide-shapes','A message carries a shape and a color. Each cell gives the bit sent by that combination.',
    'Reported shape',['Any',...symbols],i=>{
      const art = matrix(symbols,['Red','Blue'],(r,c)=>[(r+c)%2,!i||i===c+1]);
      return result(art,150,{'Possible messages':i?2:6,'Possible colors':2},
        i?'Red carries '+((i-1)%2)+' and blue carries '+(i%2)+' for this shape.':'All six combinations are possible.');
    });
  range('guide-runners','Three runners qualify independently. A and B each have a 50% chance. The bars show who qualifies alone.',
    'Chance for C',.1,.9,.1,.5,q=>{
      const odds = [(1-q)/4,(1-q)/4,q/4];
      return result(bars(['A only','B only','C only'],odds,460),176,{'Exactly one':sum(odds),'C given one':q/4/sum(odds)},
        'The three disjoint cases have probabilities '+odds.map(fmt).join(', ')+'.');
    });
  range('guide-precision','Each independent reading has variance 9. Use Chebyshev’s inequality to bound the chance of exceeding the tolerance by 0.05.',
    'Tolerance',.5,3,.25,3,t=>{
      const requirement = x=>180/(x*x), n = Math.ceil(requirement(t));
      return plot([.5,1,1.5,2,2.5,3],0,750,requirement,t,{'Readings needed':n,'At tolerance 3':20},
        'Divide 9 by the product of 0.05 and the squared tolerance, then round up.');
    });
  range('guide-quiet','A Poisson process produces three calls in the first minute and none over the extra time. The curve gives likelihood relative to its peak.',
    'Extra minutes',0,4,.5,0,t=>{
      const rate = 3/(1+t);
      const relative = x => (x/rate)**3*Math.exp((1+t)*(rate-x));
      return plot([0,1,2,3,4,5,6],0,1,relative,rate,{'Observation time (min)':1+t,'Peak rate (per min)':rate},
        'The estimate divides three calls by the full observation time.');
    });

  range('guide-clicks','A receiver clicks on 20% of H₀ transmissions and 80% of H₁ transmissions. Compare expected clicks from each source per 100 transmissions.',
    'Prior P(H₁)',0,1,.05,.1,p=>{
      const h0 = 20*(1-p), h1 = 80*p;
      return result(bars(['From H₀','From H₁'],[h0,h1],1.3),176,{'P(H₀ | click)':h0/(h0+h1),'P(H₁ | click)':h1/(h0+h1)},
        'Divide both expected counts by the same total of '+fmt(h0+h1)+' clicks.');
    });
  menu('guide-endpoints','The fee is 2, 3, 4 or 5 dollars. The highlighted jumps contribute to the probability of a rebate.',
    'Rebate interval',['[2, 5]','(2, 5]','[2, 5)','(2, 5)'],i=>{
      const inside = n => !(n===2 && i%2===1 || n===5 && i>=2);
      const {drawing,value} = staircase(2,[.3,.1,.2,.4],inside);
      return result(drawing,270,{'Fees included':[2,3,4,5].filter(inside).join(', '),'Rebate chance':value},
        'Only the heights of the included jumps count toward this probability.');
    });
  range('guide-survival','A sensor lifetime is uniform from 0 to 2 hours. Given survival to the selected age, compare the remaining range with another half hour.',
    'Age (hours)',0,1.95,.05,1,t=>{
      const x = u => 36+150*u;
      const drawing = axis(x,[0,.5,1,1.5,2,2.5],134) + box(x(0),75,300,45,gray)
        + box(x(t),75,150*(2-t),45,mint) + stroke(x(t),46,x(t+.5),46,orange,5)
        + word(x(t+.25),30,'0.5 h',orange) + stroke(x(t),46,x(t),134,teal)
        + stroke(x(t+.5),46,x(t+.5),134,orange);
      return result(drawing,171,{'Remaining span (h)':2-t,'Chance of another 0.5 h':Math.max(0,1-.5/(2-t))},
        'Given survival, the lifetime lies between '+fmt(t)+' and 2 hours. The new target age is '+fmt(t+.5)+' hours.');
    });
  range('guide-reversal','A temperature sensor uses Y = 18 − 2X. The alarm sounds for Y > 12. Follow the reading as voltage X changes.',
    'Voltage X',0,5,.25,3,x=>{
      const f = u => 18-2*u, c = chart([0,1,2,3,4,5],8,18);
      return result(c.frame+stroke(c.x(0),c.y(12),c.x(5),c.y(12),teal)+c.curve(f)+c.mark(x,f(x)),
        216,{'Temperature Y':f(x),'Alarm':f(x)>12?'On':'Off'},'The horizontal line marks 12 degrees. Equality leaves the alarm off.');
    });
  range('guide-cut','Divide a strip of length 10 cm. The two lengths add to the same total at every cut.',
    'Cut (cm)',0,10,.25,3,x=>{
      const pos = v=>34+38*v;
      const art = axis(pos,list(11,i=>i),121)+box(34,46,38*x,60,light)+box(pos(x),46,38*(10-x),60,mint)
        + stroke(pos(x),35,pos(x),116,orange,4) + word(97,24,'Left piece',blue)+word(353,24,'Right piece',teal);
      return result(art,158,{'Left (cm)':x,'Right (cm)':10-x,'Longer (cm)':Math.max(x,10-x)},
        x===5?'The pieces have equal length.':(x<5?'The right':'The left')+' piece is longer.');
    });

  range('guide-roots','X lies in [−1, 2]. Which inputs satisfy X² ≤ r²? Compare the symmetric interval with the input support.',
    'Root magnitude r',.1,2,.1,.5,r=>{
      const x = n => 224+95*n;
      const art = axis(x,[-2,-1,0,1,2],150)+box(x(-1),88,285,42,light)+word(270,114,'Support of X',blue)
        + stroke(x(-r),56,x(r),56,teal,6) + repeat(2,i=>{
          const v = x(i?r:-r);
          return stroke(v,56,v,150,dim,1)+point(v,56,teal);
        }) + word(224,28,'−r ≤ X ≤ r',teal);
      return result(art,185,{'Output cutoff':r*r,'Allowed inputs':'['+fmt(Math.max(-1,-r))+', '+fmt(r)+']'},
        'Keep the intersection of the two intervals.');
    });
  menu('guide-bins','For a continuous approximation to an integer count, each integer represents an interval of width one.',
    'Count event',['X > 8','X ≥ 8','X < 8','X ≤ 8'],i=>{
      const edge = [8.5,7.5,7.5,8.5][i], right = i<2;
      const x = v => 224+72*(v-8);
      const art = repeat(5,j=>{
        const n = j+6, active = right?n>edge:n<edge;
        return box(x(n)-35,36,70,57,active?teal:gray) + word(x(n),71,n,active?'white':ink,19);
      }) + stroke(x(edge),15,x(edge),119,orange,4) + word(x(edge),140,edge,orange);
      return result(art,154,{'Area':right?'Right tail':'Left tail','Boundary':edge},
        'The event '+(right?'begins':'ends')+' at the edge of the selected cells. The view shows counts from 6 to 10.');
    });
  range('guide-windows','One arrival can affect two counters. Each time window includes its right endpoint and excludes its left endpoint.',
    'Arrival minute',0,3,.25,.75,t=>{
      const x = v=>37+124*v;
      const included = [Number(t>0 && t<=2),Number(t>1 && t<=3)];
      const art = axis(x,[0,1,2,3],158)+stroke(x(t),12,x(t),158,orange)
        + repeat(2,i=>{
          const y = 42+i*73, color = i?teal:blue;
          return stroke(x(i),y,x(i+2),y,color,4) + point(x(i),y,color,true) + point(x(i+2),y,color)
            + word(x(i ? .5 : 2.5),y+6,included[i]?'Counted':'Missed',color,16)
            + (included[i]?point(x(t),y):'');
        });
      return result(art,192,{'(0, 2]':included[0],'(1, 3]':included[1],'Total':sum(included)},
        'An arrival at minute '+fmt(t)+' contributes '+sum(included)+' to the sum of the reports.');
    });
  range('guide-fit','A zero-mean Gaussian meter gives a reading of 2. Compare the density at that same reading across candidate variances.',
    'Variance',.25,9,.25,1,v=>{
      const sd = Math.sqrt(v), f = x => density(x/sd)/sd;
      return plot([-6,-4,-2,0,2,4,6],0,.8,f,2,{'Standard deviation':sd,'Density at 2':f(2)},
        'The marker follows the height of the curve at 2 while its width changes.');
    });

  range('guide-priors','Readings run from 0 to 1. The healthy density is 1 and the fault density is 2x. Compare their prior-weighted heights.',
    'Fault prior',.1,.9,.05,.5,p=>{
      const c = chart([0,.25,.5,.75,1],0,2), cross = (1-p)/(2*p);
      const art = c.frame+c.curve(x=>2*p*x)+stroke(c.x(0),c.y(1-p),c.x(1),c.y(1-p),teal,3)
        +(cross<=1?c.mark(cross,1-p):'');
      return result(art,215,{'Healthy height':1-p,'Fault at x = 1':2*p,'Flagged readings':cross>=1?'None':'x > '+fmt(cross)},
        'Flag a reading only where the rising fault line is higher than the horizontal healthy line.');
    });
  menu('guide-cells','Select a corner in a two-by-two table. The joint CDF adds every cell where both coordinates satisfy their cutoffs.',
    'Cutoffs',['F(0, 0)','F(0, 1)','F(1, 0)','F(1, 1)'],i=>{
      const cells = [];
      const art = matrix(['Y = 0','Y = 1'],['X = 0','X = 1'],(r,c)=>{
        const on = r<=Math.floor(i/2) && c<=i%2, pair = '('+r+', '+c+')';
        if (on) cells.push(pair);
        return [pair,on];
      });
      return result(art,154,{'Included cells':cells.length},'Sum the probability masses at '+cells.join(', ')+'.');
    });

  range('guide-slice','The possible pairs satisfy 0 ≤ x ≤ 2 and 0 ≤ y ≤ 1. Trace the segment inside that rectangle for each total s.',
    'Total s',0,3,.05,1.5,s=>uniformSum(s,2));
  range('guide-reflect','Row A has probabilities 0.2, 0.6 and 0.2 at 1, 2 and 3. In row B share the mass outside the center equally between the ends.',
    'Center mass in row B',0,1,.1,.6,q=>{
      const other = (1-q)/2;
      const art = bars(['1','2','3'],[.2,.6,.2],81,113) + word(224,20,'Row A',blue)
        + bars(['1','2','3'],[other,q,other],81,300,teal) + word(224,169,'Row B',teal);
      return result(art,340,{'Mean of A':2,'Mean of B':2,'Variance of B':1-q},
        'The probabilities in B are '+[other,q,other].map(fmt).join(', ')+'.');
    });
  menu('guide-splits','Independent links A and B each retry until success. Each bar gives the probability of one way to use five trials in total.',
    'Chances for A and B',['0.5 and 0.75','0.5 and 0.5','0.75 and 0.5'],i=>{
      const p = i===2 ? .75 : .5, q = i===0 ? .75 : .5;
      const probabilities = list(4,j=>p*q*(1-p)**j*(1-q)**(3-j));
      return result(bars(['1 + 4','2 + 3','3 + 2','4 + 1'],probabilities,1980),178,
        {'P(total = 5)':round(sum(probabilities))},'The left number counts trials at A and the right number counts trials at B.');
    });
  menu('guide-sort','Draw twice with replacement from a box containing a 1 and a 3. Find the original orders that give the selected sorted pair.',
    'Sorted pair',['(1, 1)','(1, 3)','(3, 3)'],i=>{
      const kept = [];
      const art = matrix(['Second 1','Second 3'],['First 1','First 3'],(r,c)=>{
        const pair = '('+(1+2*r)+', '+(1+2*c)+')';
        if (r+c===i) kept.push(pair);
        return [pair,r+c===i];
      });
      return result(art,156,{'Orders':kept.length,'Probability':kept.length/4},'Matching draws are '+kept.join(' and ')+'.');
    });
  range('guide-noise','X equals a signal Y plus independent noise. The signal has variance 3. Compare covariance with total observation variance.',
    'Noise variance',0,6,.5,1,v=>{
      const art = bars(['Cov(X, Y)','Var(X)'],[3,3+v],12)+box(303,140-12*(3+v),50,12*v,teal);
      return result(art,181,{'Signal variance':3,'Observation variance':3+v,'Optimal gain':3/(3+v)},
        'The noise adds '+fmt(v)+' to Var(X) and contributes zero to Cov(X, Y).');
    });
  range('guide-center','Three trips take 3, 6 and 9 minutes. Each bar gives a signed difference from the proposed center.',
    'Center (min)',3,9,.5,4,t=>{
      const diffs = [3-t,6-t,9-t];
      const art = bars(['','',''],diffs,15,126) + repeat(3,i=>word(85+139*i,267,(i*3+3)+' min'));
      return result(art,280,{'Sum of differences':sum(diffs),'Sum of squares':sum(diffs.map(d=>d*d))},
        'The three differences are '+diffs.map(fmt).join(', ')+' minutes.');
    });
  menu('guide-times','Two signals arrive in five seconds. The horizontal coordinate is the later time and the vertical coordinate is the earlier time. One time is known to be 2.',
    'Known time',['Later time','Earlier time'],i=>{
      const x = v=>114+44*v, y = v=>242-44*v;
      const segment = i?[x(2),y(2),x(5),y(2)]:[x(2),y(0),x(2),y(2)];
      const art = shape([[x(0),y(0)],[x(5),y(5)],[x(5),y(0)],[x(0),y(0)]],blue,light)
        + axis(x,[0,1,2,3,4,5],y(0))+stroke(x(0),y(0),x(0),y(5))+repeat(5,j=>word(94,y(j+1)+6,j+1))
        + word(39,130,'Earlier')+word(224,295,'Later')+stroke(...segment,orange,5);
      return result(art,306,{'Other time (s)':i?'2 to 5':'0 to 2','Interval length (s)':i?3:2},
        'The orange segment contains the possible pairs after observing the '+(i?'earlier':'later')+' time.');
    });

  range('guide-residual','Let Var(X) = 4, Var(Y) = 9 and Cov(X, Y) = 3. Use the slope a to form the residual R = Y − aX.',
    'Slope a',0,1.5,.05,0,a=>{
      const v = t => 9-6*t+4*t*t;
      return plot([0,.25,.5,.75,1,1.25,1.5],6,9,v,a,{'Var(R)':v(a),'Cov(R, X)':round(3-4*a)},
        'The curve traces residual variance as the trial slope changes.');
    });
  menu('guide-margin','Average independent Gaussian fills with a standard deviation of 4 mL per fill. Shade errors exceeding 2 mL in either direction.',
    'Number of fills',['1','4','9','16','25'],i=>{
      const sd = 4/(i+1), z = 2/sd;
      return bell(z,true,{'Standard error (mL)':sd,'Margin in SEs':z,'Two tails':2*normal(-z)},
        'The shaded tails begin at '+fmt(-z)+' and '+fmt(z)+' standard errors.');
    });

  // The table is built on first use. One tab stop covers all 400 cells.
  function normalTable(figure, control, update) {
    const panel = document.createElement('details');
    panel.innerHTML = '<summary>Standard normal table</summary>'+
      '<div class="prob-table"><table><caption>Φ(z) for z ≥ 0. Add the column to the row. For negative z, use Φ(−z) = 1 − Φ(z).</caption></table></div>';
    figure.append(panel);
    let cells, cutoff;
    function mark(z) {
      cutoff = z;
      if (!cells) return;
      const index = Math.round(Math.abs(z)*100);
      const selected = Math.min(399,index);
      for (let i=0; i<cells.length; i++) {
        cells[i].tabIndex = i===selected ? 0 : -1;
        cells[i].setAttribute('aria-pressed',String(i/100===z));
      }
    }
    panel.ontoggle = () => {
      if (!panel.open || cells) return;
      const table = panel.querySelector('table');
      table.insertAdjacentHTML('beforeend','<thead><tr><th scope="col">z</th>'+
        repeat(10,i=>'<th scope="col">'+(i/100).toFixed(2)+'</th>')+'</tr></thead><tbody>'+
        repeat(40,r=>'<tr><th scope="row">'+(r/10).toFixed(1)+'</th>'+repeat(10,c=>{
          const z = (r*10+c)/100;
          return '<td><button type="button" aria-label="Φ('+z.toFixed(2)+') = '+normal(z).toFixed(4)+'">'+
            normal(z).toFixed(4)+'</button></td>';
        })+'</tr>')+'</tbody>');
      cells = Array.from(table.querySelectorAll('button'));
      mark(cutoff);
      cells.forEach((button,index)=>{
        button.onclick = () => {
          control.value = index/100;
          update();
        };
        button.onkeydown = e=>{
          const delta = {ArrowLeft:-1, ArrowRight:1, ArrowDown:10, ArrowUp:-10}[e.key];
          if (!delta) return;
          e.preventDefault();
          const next = cells[index+delta];
          if (next) {
            next.focus();
            next.click();
          }
        };
      });
    };
    return mark;
  }

  function normalFields(figure, control, readout, values, update) {
    const mark = normalTable(figure,control,update);
    // Keep the inputs mounted so that an update cannot move focus or the caret.
    values.innerHTML = '<div><dt>Cumulative P(Z ≤ z)</dt><dd><input></dd></div>'+
      '<div><dt>Upper tail P(Z > z)</dt><dd><input></dd></div>'+
      '<div><dt>Density φ(z)</dt><dd></dd></div>';
    const [left,right] = values.querySelectorAll('input');
    const height = values.querySelector(':scope > div:last-child dd');
    const error = document.createElement('div');
    error.id = control.id+'-error';
    error.className = 'prob-error';
    error.setAttribute('role','alert');
    error.hidden = true;
    values.after(error);
    for (const field of [readout,left,right]) {
      Object.assign(field,{type:'number',step:'any'});
      field.setAttribute('form','');
      field.setAttribute('aria-label',field===readout?'Cutoff z':field.closest('dd').previousElementSibling.textContent);
      field.setAttribute('aria-describedby',error.id);
      field.onkeydown = event => {
        if (event.key==='Enter') event.preventDefault();
      };
      field.oninput = () => {
        const n = field.valueAsNumber;
        const z = field===readout ? n : field===left ? quantile(n) : -quantile(n);
        if (!Number.isFinite(z)) {
          field.setAttribute('aria-invalid','true');
          error.textContent = field===readout ? 'Enter a finite cutoff.' : 'Enter a probability greater than 0 and less than 1.';
          error.hidden = false;
          return;
        }
        // The slider has a 0.01 grid. Plot and report the unrounded cutoff.
        control.value = z;
        update(z,field);
      };
    }
    return (z, out, editing) => {
      error.hidden = true;
      for (const field of [readout,left,right]) field.removeAttribute('aria-invalid');
      if (editing!==readout) readout.value = decimal(z);
      if (editing!==left) left.value = out['P(Z ≤ z)'];
      if (editing!==right) right.value = out['P(Z > z)'];
      height.textContent = out['Density φ(z)'];
      mark(z);
    };
  }

  function mount(host, index) {
    const id = host.dataset.experiment;
    const spec = experiments[id];
    const figure = document.createElement('figure');
    const prompt = document.createElement('div');
    prompt.className = 'prob-prompt';
    prompt.textContent = spec.prompt;
    const bar = document.createElement('div');
    bar.className = 'prob-controls';
    const label = document.createElement('label');
    label.textContent = spec.label;
    const control = document.createElement(spec.options?'select':'input');
    if (spec.options) spec.options.forEach((s,i)=>control.add(new Option(s,i)));
    else Object.assign(control,{type:'range',min:spec.min,max:spec.max,step:spec.step,value:spec.initial});
    // Even when embedded in a guided check, controls must never submit its form.
    control.setAttribute('form','');
    control.id = 'experiment-'+index;
    label.htmlFor = control.id;
    const readout = document.createElement(id==='normal'?'input':'span');
    if (id!=='normal') readout.className = spec.options ? 'prob-selection' : 'prob-value';
    bar.append(label,control,readout);
    const visual = document.createElement('div');
    const values = document.createElement('dl');
    const caption = document.createElement('figcaption');
    caption.id = control.id+'-description';
    control.setAttribute('aria-describedby',caption.id);
    figure.append(prompt,bar,visual,values,caption);
    host.append(figure);
    const fields = id==='normal' ? normalFields(figure,control,readout,values,update) : null;
    function update(key=Number(control.value), editing) {
      const {drawing, height, values:out, caption:words} = spec.render(key);
      const name = spec.options ? spec.options[key] : fields ? decimal(key) : fmt(key);
      if (fields) fields(key,out,editing);
      else readout.textContent = name;
      visual.innerHTML = '<svg role="img" viewBox="0 0 448 '+height+'" text-anchor="middle">'+drawing+'</svg>';
      visual.firstChild.setAttribute('aria-label',spec.label+' '+name+'. '+words);
      if (!fields) values.innerHTML = Object.entries(out).map(([label,value]) =>
        '<div><dt>'+text(label)+'</dt><dd>'+text(value)+'</dd></div>').join('');
      caption.textContent = words;
    }
    control.oninput = () => update();
    update();
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = {experiments,normal,quantile};
  else document.querySelectorAll('[data-experiment]').forEach(mount);
})();
