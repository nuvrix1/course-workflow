/* Shared drawing helpers for the authored ECE 210 visual lessons. */
window.Viz = (() => {
  const C = {blue:'#2563eb',teal:'#087f70',orange:'#c66a19',red:'#b94a48',ink:'#202a36',muted:'#64748b',grid:'#dbe1e7',light:'#e8eefc',paper:'#ffffff'};
  const esc = value => String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const attrs = o => Object.entries(o||{}).map(([k,v])=>`${k}="${esc(v)}"`).join(' ');
  const line = (x1,y1,x2,y2,o={}) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" ${attrs({stroke:C.ink,'stroke-width':2,...o})}/>`;
  const text = (x,y,s,o={}) => `<text x="${x}" y="${y}" ${attrs({fill:C.ink,'font-size':17,...o})}>${esc(s)}</text>`;
  const poly = (points,o={})=>`<polyline points="${points.map(p=>p.join(',')).join(' ')}" ${attrs({fill:'none',stroke:C.blue,'stroke-width':3,...o})}/>`;
  const polygon = (points,o={})=>`<polygon points="${points.map(p=>p.join(',')).join(' ')}" ${attrs({fill:C.light,stroke:'none',...o})}/>`;
  const circle = (x,y,r=5,o={})=>`<circle cx="${x}" cy="${y}" r="${r}" ${attrs({fill:C.blue,...o})}/>`;
  const svg = (w,h,content,label='Signal diagram')=>`<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(label)}" xmlns="http://www.w3.org/2000/svg"><style>text{font-family:Arial,sans-serif}path,line,polyline{vector-effect:non-scaling-stroke}</style>${content}</svg>`;
  function plot(o) {
    const {x=70,y=40,w=850,h=280,xmin=-1,xmax=1,ymin=0,ymax=1}=o;
    const px=v=>x+(v-xmin)/(xmax-xmin)*w,py=v=>y+h-(v-ymin)/(ymax-ymin)*h;
    const curve=(fn,color=C.blue,width=3,a=xmin,b=xmax,n=500)=>poly(Array.from({length:n+1},(_,i)=>{const u=a+(b-a)*i/n;return[px(u),py(fn(u))]}),{stroke:color,'stroke-width':width});
    const area=(fn,a,b,color=C.blue,base=0,opacity=.2,n=300)=>polygon([[px(a),py(base)],...Array.from({length:n+1},(_,i)=>{const u=a+(b-a)*i/n;return[px(u),py(fn(u))]}),[px(b),py(base)]],{fill:color,'fill-opacity':opacity});
    const axes=(xticks,yticks,xlabel,ylabel)=>{
      const title={'font-size':w>400?20:17,'font-weight':'bold'};
      let s=line(x,y,x,y+h,{stroke:C.muted,'stroke-width':1.3});
      for(const t of yticks){const [v,label]=Array.isArray(t)?t:[t,t];s+=line(x,py(v),x+w,py(v),{stroke:C.grid,'stroke-width':1})+text(x-12,py(v)+6,label,{'text-anchor':'end','font-size':15,fill:C.muted})}
      s+=line(x,py(Math.max(ymin,Math.min(ymax,0))),x+w,py(Math.max(ymin,Math.min(ymax,0))),{stroke:C.muted,'stroke-width':1.3});
      for(const t of xticks){const [v,label]=Array.isArray(t)?t:[t,t];s+=line(px(v),y+h,px(v),y+h+6,{stroke:C.muted})+text(px(v),y+h+26,label,{'text-anchor':'middle','font-size':15,fill:C.muted})}
      return s+text(x+w,y+h+53,xlabel,{...title,'data-axis':'x','text-anchor':'end'})
        +text(x,y-15,ylabel,{...title,'data-axis':'y'});
    };
    const vline=(v,color=C.orange,dash='5 5')=>line(px(v),y,px(v),y+h,{stroke:color,'stroke-dasharray':dash});
    const hline=(v,color=C.orange,dash='5 5')=>line(x,py(v),x+w,py(v),{stroke:color,'stroke-dasharray':dash});
    return {x:px,y:py,curve,area,axes,vline,hline,rect:(a,b,lo,hi,color=C.blue,opacity=.2)=>polygon([[px(a),py(lo)],[px(a),py(hi)],[px(b),py(hi)],[px(b),py(lo)]],{fill:color,'fill-opacity':opacity})};
  }
  const range=(id,label,min,max,step,value)=>`<label class="control" for="${id}"><span>${label}</span><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${value}"><output id="${id}-value"></output></label>`;
  const button=(id,label,cls='')=>`<button id="${id}" class="${cls}" type="button">${label}</button>`;
  const select=(id,label,options)=>`<label class="control" for="${id}"><span>${label}</span><select id="${id}">${options.map(([value,label])=>`<option value="${value}">${esc(label)}</option>`).join('')}</select></label>`;
  const $=(id)=>document.getElementById(id);
  function set(target,html){
    const e=typeof target==='string'?$(target):target;
    if(!e)return;
    e.innerHTML=html;
    // The SVG has an image role, so its text nodes are not read separately.
    const chart=e.querySelector('svg[role="img"]');
    if(!chart)return;
    const labels=Array.from(chart.querySelectorAll('[data-axis]'),node=>
      (node.dataset.axis==='x'?'Horizontal axis, ':'Vertical axis, ')+node.textContent);
    if(labels.length)chart.setAttribute('aria-description',labels.join('. '));
  }
  function animate(button,advance,period=40){let timer=null;const stop=()=>{clearInterval(timer);timer=null;button.textContent='Play'};button.addEventListener('click',()=>{if(timer)stop();else{button.textContent='Pause';timer=setInterval(()=>{if(advance()===false)stop()},period)}});document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});return stop;}
  return {C,esc,line,text,poly,polygon,circle,svg,plot,range,button,select,$,set,animate};
})();
