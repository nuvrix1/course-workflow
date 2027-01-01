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

  // The optional engineering layout uses the same icons and caption choices as
  // the independent courses. Its time source remains the SVG lesson clock.
  const icons = {
    Play: 'M6 3v14l13-7z',
    Pause: 'M4 3h4v14H4zM12 3h4v14h-4z',
    Captions: 'M1 2h18v16H1zM4 7h5v2H6v2h3v2H4zM11 7h5v2h-3v2h3v2h-5z',
    'Enter fullscreen': 'M3 3h5v2H5v3H3zM12 3h5v5h-2V5h-3zM3 12h2v3h3v2H3zM15 12h2v5h-5v-2h3z',
    'Exit fullscreen': 'M3 6h3V3h2v5H3zM12 3h2v3h3v2h-5zM3 12h5v5H6v-3H3zM12 12h5v2h-3v3h-2z'
  };
  function icon(button, name) {
    if (button.title === name) return;
    button.title = name;
    button.setAttribute('aria-label', name);
    button.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true">' +
      '<path fill="currentColor" fill-rule="evenodd" d="' + icons[name] + '"/></svg>';
  }

  const colors = {White:'#fff', Black:'#000', Red:'#f00', Green:'#0f0', Blue:'#00f',
    Yellow:'#ff0', Magenta:'#f0f', Cyan:'#0ff'};
  const opacity = ['Opaque', 'Semi-transparent'];
  const edges = {None:'none', Raised:'1px 1px #000', Depressed:'-1px -1px #333',
    Uniform:'1px 1px #000, -1px -1px #000, 1px -1px #000, -1px 1px #000', 'Drop shadow':'2px 2px 3px #000'};
  const fonts = {'Proportional Sans-Serif':'Arial, sans-serif', 'Monospace Sans-Serif':'monospace',
    'Proportional Serif':'Georgia, serif', 'Monospace Serif':'"Courier New", monospace',
    Casual:'"Comic Sans MS", cursive', Script:'cursive'};
  const fields = [
    ['Text color', Object.keys(colors)], ['Text opacity', opacity],
    ['Background color', Object.keys(colors), 1], ['Background opacity', [...opacity, 'Transparent']],
    ['Font size', ['50%', '75%', '100%', '125%', '150%', '175%', '200%', '300%', '400%'], 2],
    ['Text edge style', Object.keys(edges)], ['Font family', Object.keys(fonts)]
  ];

  function captionSettings(player, captions) {
    const dialog = document.createElement('dialog');
    dialog.className = 'caption-settings';
    dialog.setAttribute('aria-label', 'Caption settings');
    const inputs = fields.map(([name, choices]) => {
      const label = document.createElement('label');
      const select = document.createElement('select');
      for (const choice of choices) select.add(new Option(choice));
      label.append(name, select);
      dialog.append(label);
      return select;
    });
    const actions = document.createElement('div');
    actions.innerHTML = '<button type="button">Reset</button><button type="button">Done</button>';
    dialog.append(actions);
    player.append(dialog);
    // Fit a large selected size to the current cue and the available board.
    const picture = q('.screen',player);
    function fit() {
      let size = parseInt(inputs[4].value, 10);
      captions.style.fontSize = size + '%';
      if (!captions.textContent || size <= 100 || !picture.clientHeight) return;
      const limit = picture.clientHeight * .89;
      while (size > 100 && captions.parentElement.clientHeight > limit) {
        size = Math.max(100, size - 25);
        captions.style.fontSize = size + '%';
      }
    }
    new ResizeObserver(fit).observe(picture);
    function apply() {
      const [text, alpha, bg, opacity, , edge, family] = inputs.map(input => input.value);
      const ink = (color, level) => colors[color] + (level === 'Opaque' ? 'f' : level === 'Transparent' ? '0' : '8');
      captions.style.color = ink(text, alpha);
      captions.style.backgroundColor = ink(bg, opacity);
      captions.style.textShadow = edges[edge];
      captions.style.fontFamily = fonts[family];
      fit();
    }
    function load(values) {
      inputs.forEach((input, i) => {
        const choice = values?.[i];
        input.selectedIndex = fields[i][1].includes(choice) ? fields[i][1].indexOf(choice) : fields[i][2] || 0;
      });
      apply();
    }
    function update() {
      apply();
      write('captionStyle', inputs.map(input => input.value));
    }
    dialog.addEventListener('change', update);
    actions.firstChild.onclick = () => { load(null); update(); };
    actions.lastChild.onclick = () => dialog.close();
    return {dialog, load, fit};
  }

  // Tapping speed advances one step. Tapping CC exposes the caption settings.
  // Keyboard users can step through either list with the up and down arrows.
  function choices(button, labels, select, cycle, touchMenu=false) {
    const container = document.createElement('div'), panel = document.createElement('div');
    container.className = 'player-options';
    button.setAttribute('aria-keyshortcuts','ArrowUp ArrowDown');
    button.replaceWith(container);
    container.append(button,panel);
    const show = open => {
      panel.hidden = !open;
      button.setAttribute('aria-expanded',String(open));
    };
    show(false);
    const items = labels.map(label => {
      const item = document.createElement('button');
      item.type = 'button';
      item.textContent = label;
      item.onclick = () => {
        show(false);
        button.focus({preventScroll:true});
        select(label);
      };
      panel.append(item);
      return item;
    });
    let touch = false;
    button.onpointerdown = e => { touch = e.pointerType === 'touch'; };
    button.onclick = e => {
      if (touchMenu && touch && e.detail) show(panel.hidden);
      else cycle();
    };
    container.onpointerenter = e => { if (e.pointerType === 'mouse') show(true); };
    container.onpointerleave = e => {
      if (e.pointerType === 'mouse' && !panel.contains(document.activeElement)) show(false);
    };
    document.addEventListener('pointerdown', e => {
      if (!panel.hidden && !container.contains(e.target)) show(false);
    });
    container.onfocusout = e => { if (!container.contains(e.relatedTarget)) show(false); };
    container.onkeydown = e => {
      if (e.key === 'Escape' && !panel.hidden) {
        show(false);
        button.focus({preventScroll:true});
      } else if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
        show(true);
        const current = items.indexOf(e.target), step = e.key === 'ArrowUp' ? -1 : 1;
        const next = current < 0 ? (step < 0 ? items.length-1 : 0) : current + step;
        items[(next+items.length)%items.length].focus();
      } else return;
      e.preventDefault();
      e.stopPropagation();
    };
    return {
      close() { show(false); },
      mark(selected) {
        for (const option of items) {
          if (option.textContent !== 'captions settings') {
            option.setAttribute('aria-pressed',String(option.textContent === selected));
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
    const pauseIdea = q('.pause-idea',wrap), links = all('.transcript [data-cue]',wrap);
    const {duration, cues, events, captions} = JSON.parse(wrap.dataset.film);
    const paint = inkPainter(q('.board',player), events);
    const engineering = wrap.hasAttribute('data-engineering');
    const language = document.documentElement.lang;
    const track = /^en(-|$)/.test(language) ? 'English' : language;
    let rateMenu, ccMenu, settings, idle;
    let time = 0, rate, showCC, playing = false, lastFrame, frame, previous = -1;
    let lastSave = -1, stopAt, token = 0;

    function preferences() {
      rate = Number(read('rate',1));
      if (!(rate >= 0.5 && rate <= 2 && (rate*4)%1 === 0)) rate = 1;
      speed.textContent = rate+(engineering ? 'x' : '×');
      rateMenu?.mark(speed.textContent);
      if (audio) {
        audio.playbackRate = rate;
        audio.defaultPlaybackRate = rate;
        audio.muted = Boolean(read('muted',false));
        sound.setAttribute('aria-label',audio.muted ? 'Unmute' : 'Mute');
      }
      showCC = Boolean(read('cc',true));
      cc.setAttribute('aria-pressed',String(showCC));
      ccMenu?.mark(showCC ? track : 'captions off');
      settings?.load(read('captionStyle'));
      pauseIdea.checked = Boolean(read('ideas',false));
    }
    function display(ms) {
      time = clamp(ms/duration)*duration;
      paint(time);
      const current = captions.find(c => c[0] <= time && time < c[1]);
      const line = showCC && current ? current[2] : '';
      if (caption.textContent !== line) {
        caption.textContent = line;
        settings?.fit();
      }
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
    function reveal() {
      clearTimeout(idle);
      player.classList.remove('idle');
      if (playing) idle = setTimeout(() => player.classList.add('idle'),2100);
    }
    function state(running) {
      playing = running;
      const label = running ? 'Pause' : 'Play';
      if (engineering) {
        icon(play,label);
        reveal();
      } else play.setAttribute('aria-label',label);
      player.classList.toggle('playing',running);
      start.hidden = engineering || running || time > 0;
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
    const setRate = value => { write('rate',value); preferences(); };
    const cycleRate = () => setRate(rate === 2 ? .5 : rate+.25);
    const setCC = value => { write('cc',value); preferences(); display(time); };
    const toggleCC = () => setCC(!showCC);
    if (engineering) {
      screen.tabIndex = 0;
      player.setAttribute('aria-keyshortcuts','Space ArrowLeft ArrowRight C F');
      player.onpointermove = player.onfocusin = reveal;
      icon(play,'Play');
      icon(cc,'Captions');
      icon(full,'Enter fullscreen');
      speed.title = 'Playback speed';
      settings = captionSettings(player,caption);
      rateMenu = choices(speed,['2x','1.75x','1.5x','1.25x','1x','0.75x','0.5x'],
        value => setRate(parseFloat(value)),cycleRate);
      ccMenu = choices(cc,['captions settings','captions off',track],choice => {
        if (choice === 'captions settings') {
          pause();
          settings.dialog.showModal();
        } else setCC(choice === track);
      },toggleCC,true);
      player.onkeydown = e => {
        if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || settings.dialog.open) return;
        switch (e.key.toLowerCase()) {
          case 'c': toggleCC(); break;
          case 'f': if (!full.hidden) full.click(); break;
          case ' ':
            if (e.target.closest('button')) return;
            toggle();
            break;
          case 'arrowleft': jump(time-5000); break;
          case 'arrowright': jump(time+5000); break;
          default: return;
        }
        reveal();
        e.preventDefault();
        e.stopPropagation();
      };
    } else {
      speed.onclick = cycleRate;
      cc.onclick = toggleCC;
    }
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
      const active = document.fullscreenElement === player;
      if (engineering) icon(full,active ? 'Exit fullscreen' : 'Enter fullscreen');
      else full.setAttribute('aria-label',active ? 'Exit fullscreen' : 'Fullscreen');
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
    slide.addEventListener('leave',() => {
      pause(false);
      settings?.dialog.close();
      rateMenu?.close();
      ccMenu?.close();
    });
    addEventListener('storage',e => {
      if (['cc','ideas','muted','rate','captionStyle'].some(k => e.key === Course.prefix+k)) {
        preferences();
        display(time);
      }
    });
    preferences();
    display(0);
  }
})();
