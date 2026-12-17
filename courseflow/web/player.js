/* Resolve every frame from absolute time. Seeking never queues stale animations. */
(function () {
  'use strict';
  const {q, all, read, write, remember, params} = Course;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = x => Math.min(1,Math.max(0,x));
  const smooth = x => x*x*(3-2*x);
  const stamp = t => Math.floor(t/60000)+':'+String(Math.floor(t/1000)%60).padStart(2,'0');
  const svg = 'http://www.w3.org/2000/svg';
  function inkPainter(board, events) {
    const groups = all('[data-ink]',board).map(node => {
      const keys = events.filter(e => e.id === node.dataset.ink);
      const line = keys.some(k => k.op === 'trace') ? node.firstElementChild : null;
      if (line) line.setAttribute('pathLength','1');
      let mark;
      if (keys.some(k => k.op === 'mark')) {
        mark = document.createElementNS(svg,'line');
        mark.setAttribute('stroke','#b72331');
        mark.setAttribute('stroke-width','5');
        mark.setAttribute('pathLength','1');
        mark.setAttribute('stroke-dasharray','1');
        mark.setAttribute('opacity','0');
        node.append(mark);
      }
      const box = keys.some(k => k.op === 'frame') ? node.querySelector('rect') : null;
      const initial = box && ['x','y','width','height'].map(k => Number(box.getAttribute(k)));
      return {node, keys, line, mark, box, initial, start: Number(node.dataset.start)};
    });
    return (ms) => {
      for (const {node, keys, line, mark, box, initial, start} of groups) {
        let opacity = start, x = 0, y = 0, amount = 1, underline = 0, focused = false, rect = initial;
        for (const event of keys) {
          if (ms < event.t) break;
          const progress = clamp((ms-event.t)/event.ms);
          const a = reduced.matches ? 1 : smooth(progress);
          switch (event.op) {
            case 'show': opacity = a; amount = 1; break;
            case 'hide': opacity = 1-a; break;
            case 'trace': opacity = 1; amount = a; break;
            case 'frame':
              rect = rect.map((v,i) => v+(event.to[i]-v)*(reduced.matches ? 1 : progress));
              break;
            case 'focus': focused = progress < 1; break;
            case 'move':
              x += (event.to[0]-x)*a;
              y += (event.to[1]-y)*a;
              break;
            case 'mark':
              underline = progress < 1 ? (reduced.matches ? 1 : clamp(progress*3)) : 0;
              break;
          }
        }
        const state = [opacity,x,y,amount,underline,focused,rect].join(',');
        if (node.dataset.state === state) continue;
        node.dataset.state = state;
        node.classList.toggle('emphasis',focused);
        if (box) ['x','y','width','height'].forEach((a,i) => box.setAttribute(a,rect[i]));
        node.setAttribute('opacity',opacity);
        node.setAttribute('transform','translate('+x+' '+y+')');
        if (line) {
          line.style.strokeDasharray = amount < 1 ? '1' : '';
          line.style.strokeDashoffset = amount < 1 ? 1-amount : '';
        }
        if (mark) {
          mark.setAttribute('opacity',underline ? 1 : 0);
          if (underline) {
            const item = node.firstElementChild;
            let b = item.getBBox();
            const math = item.querySelector('math');
            if (math) {
              const m = math.getBoundingClientRect(), p = item.getBoundingClientRect();
              if (p.width) b = {x:b.x+(m.left-p.left)*960/p.width, width:m.width*960/p.width,
                y:b.y+(m.top-p.top)*150/p.height, height:m.height*150/p.height};
            }
            mark.setAttribute('x1',b.x);
            mark.setAttribute('x2',b.x+b.width);
            mark.setAttribute('y1',b.y+b.height+7);
            mark.setAttribute('y2',b.y+b.height+7);
            mark.setAttribute('stroke-dashoffset',1-underline);
          }
        }
      }
    };
  }

  for (const wrap of all('.film')) {
    const slide = wrap.closest('article'), player = q('.player',wrap);
    const screen = q('.screen',player), start = q('.start',player), audio = q('audio',player);
    const play = q('.play',player), sound = q('.sound',player), seek = q('.seek',player);
    const speed = q('.speed',player), cc = q('.cc',player), full = q('.full',player);
    const caption = q('.caption span',player), clock = q('.clock span',player);
    const pauseIdea = q('.pause-idea',wrap), links = all('.transcript a',wrap);
    const {duration, cues, events, captions} = JSON.parse(wrap.dataset.film);
    const paint = inkPainter(q('.board',player), events);
    let time = 0, rate, showCC, playing = false, lastFrame, frame, previous = -1;
    let lastSave = -1, stopAt, token = 0;

    function preferences() {
      rate = Number(read('rate',1));
      if (!(rate >= 0.5 && rate <= 2 && (rate*4)%1 === 0)) rate = 1;
      speed.textContent = rate+'×';
      if (audio) {
        audio.playbackRate = rate;
        audio.defaultPlaybackRate = rate;
        audio.muted = Boolean(read('muted',false));
        sound.setAttribute('aria-label',audio.muted ? 'Unmute' : 'Mute');
      }
      showCC = Boolean(read('cc',true));
      cc.setAttribute('aria-pressed',String(showCC));
      pauseIdea.checked = Boolean(read('ideas',false));
    }
    function display(ms) {
      time = clamp(ms/duration)*duration;
      paint(time);
      const current = captions.find(c => c[0] <= time && time < c[1]);
      const line = showCC && current ? current[2] : '';
      if (caption.textContent !== line) caption.textContent = line;
      const index = Math.max(0,cues.findLastIndex(c => c.t <= time));
      if (previous !== index) {
        links[previous]?.removeAttribute('aria-current');
        links[index].setAttribute('aria-current','time');
        previous = index;
      }
      seek.value = Math.round(time);
      seek.setAttribute('aria-valuetext',stamp(time)+' of '+stamp(duration));
      seek.style.setProperty('--done',100*time/duration+'%');
      clock.textContent = stamp(time);
      if (playing && Math.abs(time-lastSave) >= 500) {
        remember(slide,time);
        lastSave = time;
      }
    }
    function state(running) {
      playing = running;
      play.setAttribute('aria-label',running ? 'Pause' : 'Play');
      player.classList.toggle('playing',running);
      start.hidden = running || time > 0;
    }
    function pause(save=true) {
      token++;
      cancelAnimationFrame(frame);
      if (audio) audio.pause();
      state(false);
      if (save) remember(slide,time);
    }
    function holdAt() {
      stopAt = cues.find(c => c.end > time+1)?.end ?? duration;
    }
    function jump(ms, save=true) {
      display(Math.max(0, Math.min(ms,duration)));
      if (audio && (time || audio.readyState)) audio.currentTime = time/1000;
      lastFrame = performance.now();
      holdAt();
      state(playing);
      if (save) remember(slide,time);
    }
    function tick(now) {
      if (!playing) return;
      const at = audio ? audio.currentTime*1000 : time+(now-lastFrame)*rate;
      lastFrame = now;
      if (pauseIdea.checked && at >= stopAt && stopAt < duration) {
        pause(false);
        jump(stopAt-1);
        return;
      }
      display(at);
      if (at >= duration) pause();
      else frame = requestAnimationFrame(tick);
    }
    function failed() {
      pause(false);
      q('.media-error',player).hidden = false;
      if (audio) audio.controls = true;
    }
    function toggle() {
      if (playing) { pause(); return; }
      if (time >= duration-1) jump(0);
      const request = ++token;
      holdAt();
      state(true);
      // Audio time may advance before the play promise resolves after a seek.
      // Start observing the clock now and reject stale failures after a pause.
      if (audio) audio.play().catch(() => {
        if (request === token) failed();
      });
      lastFrame = performance.now();
      frame = requestAnimationFrame(tick);
    }
    if (audio) {
      audio.controls = false;
      audio.addEventListener('error',failed);
      audio.addEventListener('timeupdate',() => {
        if (playing && pauseIdea.checked && audio.currentTime*1000 >= stopAt && stopAt < duration) {
          pause(false);
          jump(stopAt-1);
        }
      });
      audio.addEventListener('ended',() => {
        display(duration);
        pause(!slide.hidden);
      });
      audio.addEventListener('seeked',() => {
        if (!playing && !slide.hidden) display(audio.currentTime*1000);
      });
      audio.addEventListener('loadedmetadata',() => { audio.playbackRate = rate; });
    }
    play.onclick = toggle;
    screen.onclick = () => {
      if (!start.hidden) play.focus({preventScroll:true});
      toggle();
    };
    if (sound) sound.onclick = () => { write('muted',!audio.muted); preferences(); };
    speed.onclick = () => { write('rate',rate === 2 ? .5 : rate+.25); preferences(); };
    cc.onclick = () => { write('cc',!showCC); preferences(); display(time); };
    pauseIdea.onchange = () => { write('ideas',pauseIdea.checked); holdAt(); };
    seek.oninput = () => jump(Number(seek.value));
    seek.addEventListener('keydown',e => {
      if (['ArrowLeft','ArrowRight'].includes(e.key)) {
        e.preventDefault();
        jump(time+(e.key === 'ArrowLeft' ? -5000 : 5000));
      }
    });
    if (!document.fullscreenEnabled) full.hidden = true;
    full.onclick = async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else await player.requestFullscreen();
      } catch { full.hidden = true; }
    };
    document.addEventListener('fullscreenchange',() => {
      full.setAttribute('aria-label', document.fullscreenElement === player ? 'Exit fullscreen' : 'Fullscreen');
    });
    links.forEach((link,i) => link.addEventListener('click',e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      jump(cues[i].t);
      player.scrollIntoView({block:'center'});
      play.focus({preventScroll:true});
    }));
    slide.addEventListener('enter',({detail}) => {
      preferences();
      const cue = detail.initial && cues.find(c => params.get('cue') === c.id);
      jump(cue ? cue.t : (detail.ms || time));
    });
    slide.addEventListener('leave',() => pause(false));
    addEventListener('storage',e => {
      if (['cc','ideas','muted','rate'].some(k => e.key === Course.prefix+k)) {
        preferences();
        display(time);
      }
    });
    preferences();
    display(0);
  }
})();
