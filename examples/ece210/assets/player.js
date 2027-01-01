// Silent lesson clips. Only attach a source and controls to a slide once visited.
(() => {
  'use strict';
  const players = new WeakMap();
  const rates = [2, 1.75, 1.5, 1.25, 1, .75, .5];
  const stamp = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0');
  const icons = {
    Play: 'M6 3v14l13-7z',
    Pause: 'M4 3h4v14H4zM12 3h4v14h-4z',
    Captions: 'M1 2h18v16H1zM4 7h5v2H6v2h3v2H4zM11 7h5v2h-3v2h3v2h-5z',
    'Picture-in-Picture': 'M0 2h20v16H0zM2 4v12h16V4zM9 9h7v5H9z',
    'Exit Picture-in-Picture': 'M0 2h20v16H0zM2 4v12h16V4zM4 6h7v5H4z',
    'Enter fullscreen': 'M3 3h5v2H5v3H3zM12 3h5v5h-2V5h-3zM3 12h2v3h3v2H3zM15 12h2v5h-5v-2h3z',
    'Exit fullscreen': 'M3 6h3V3h2v5H3zM12 3h2v3h3v2h-5zM3 12h5v5H6v-3H3zM12 12h5v2h-3v3h-2z'
  };
  function icon(button, name) {
    button.title = name;
    button.setAttribute('aria-label', name);
    button.innerHTML = '<svg viewBox="0 0 20 20" aria-hidden="true">' +
      '<path fill="currentColor" fill-rule="evenodd" d="' + icons[name] + '"/></svg>';
  }

  // Embed timed text so file:// playback works without cross-file VTT requests.
  function addTrack(video, vtt) {
    const track = video.addTextTrack('captions', 'English', 'en');
    const seconds = time => time.split(':').reduce((sum, part) => 60 * sum + Number(part), 0);
    for (const cue of vtt.trim().split(/\r?\n\r?\n/).slice(1)) {
      const [timing, ...lines] = cue.split(/\r?\n/);
      const [start, end] = timing.split(' --> ').map(seconds);
      track.addCue(new VTTCue(start, end, lines.join('\n')));
    }
    return track;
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

  function captionSettings(player, captions, save) {
    const dialog = document.createElement('dialog');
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
    const picture = player.querySelector('.picture');
    function fit() {
      let size = parseInt(inputs[4].value, 10);
      captions.style.fontSize = size + '%';
      if (!captions.textContent || size <= 150) return;
      const limit = picture.clientHeight * .89;
      while (size > 150 && captions.parentElement.clientHeight > limit) {
        size = Math.max(150, size - 25);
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
      save('captionStyle', inputs.map(input => input.value));
    }
    dialog.addEventListener('change', update);
    actions.firstChild.onclick = () => { load(null); update(); };
    actions.lastChild.onclick = () => dialog.close();
    return {dialog, load, fit};
  }

  // Each popup is a disclosure of ordinary buttons, usable with touch, hover or keyboard.
  function popup(container, choices, select, cycle) {
    const button = container.querySelector('button');
    button.setAttribute('aria-keyshortcuts', 'ArrowUp ArrowDown');
    const panel = document.createElement('div');
    let clicked = false;
    container.append(panel);
    function show(open) {
      panel.hidden = !open;
      if (!open) clicked = false;
      button.setAttribute('aria-expanded', String(open));
    }
    show(false);
    const options = choices.map(choice => {
      const item = document.createElement('button');
      item.type = 'button';
      item.textContent = choice;
      item.onclick = () => {
        show(false);
        button.focus({preventScroll:true});
        select(choice);
      };
      panel.append(item);
      return item;
    });
    button.onclick = () => {
      if (cycle) return cycle();
      clicked = !clicked;
      show(clicked);
    };
    container.onpointerenter = event => { if (event.pointerType === 'mouse') show(true); };
    container.onpointerleave = event => {
      if (event.pointerType === 'mouse' && !panel.contains(document.activeElement)) show(false);
    };
    container.onfocusout = event => { if (!container.contains(event.relatedTarget)) show(false); };
    container.onkeydown = event => {
      const index = options.indexOf(event.target);
      if (event.key === 'Escape' && !panel.hidden) {
        show(false);
        button.focus();
      } else if (event.key === 'ArrowUp' || event.key === 'ArrowDown') {
        show(true);
        const step = event.key === 'ArrowUp' ? -1 : 1;
        const next = index < 0 ? (step < 0 ? options.length-1 : 0) : (index+step+options.length) % options.length;
        options[next].focus();
      } else return;
      event.preventDefault();
      event.stopPropagation();
    };
    return {
      close() { show(false); },
      mark(choice) {
        for (const row of options) {
          if (row.textContent !== 'captions settings') row.setAttribute('aria-pressed', String(row.textContent === choice));
        }
      }
    };
  }

  function mount(article, video) {
    const {read, save} = window.CourseStorage;
    const player = document.createElement('div');
    player.className = 'player';
    player.setAttribute('aria-keyshortcuts', 'Space ArrowLeft ArrowRight C F');
    player.innerHTML = `
      <div class="picture"><div class="captions"><span></span></div></div>
      <div class="playbar">
        <input type="range" aria-label="Seek" min="0" max="0" step="0.01" value="0">
        <button type="button" class="play"></button>
        <span class="times"><span>0:00</span> / <span>0:00</span></span>
        <div class="rate"><button type="button" aria-label="Playback Rate" title="Playback Rate"></button></div>
        <div class="cc"><button type="button"></button></div>
        <button type="button" class="pip"></button>
        <button type="button" class="expand"></button>
      </div>`;
    const get = selector => player.querySelector(selector);
    video.replaceWith(player);
    video.controls = false;
    video.tabIndex = 0;
    get('.picture').prepend(video);
    const play = get('.play'), seek = get('input'), times = get('.times');
    const pip = get('.pip'), expand = get('.expand'), rate = get('.rate button');
    const pause = article.querySelector('.pause');
    const captions = get('.captions span');
    const track = addTrack(video, article.querySelector('template.vtt').content.textContent);
    const settings = captionSettings(player, captions, save);
    const position = document.body.dataset.unit + '.' + article.id + '.seconds';
    const snippets = Array.from(article.querySelectorAll('li[data-ms]'));
    const stops = snippets.slice(0, -1).map(li => Number(li.dataset.stop));
    let previous = 0, stored = -1, idle, enabled;

    function reveal() {
      clearTimeout(idle);
      player.classList.remove('idle');
      if (!video.paused) idle = setTimeout(() => player.classList.add('idle'), 2100);
    }
    function toggle() {
      if (video.paused) video.play().catch(() => reveal());
      else video.pause();
    }
    play.onclick = toggle;
    video.onclick = toggle;
    player.onpointermove = player.onfocusin = reveal;
    icon(play, 'Play');
    video.onplay = () => { icon(play, 'Pause'); reveal(); };
    video.onpause = () => { icon(play, 'Play'); reveal(); };
    const rateMenu = popup(get('.rate'), rates.map(n => n + 'x'), choice => {
      video.playbackRate = parseFloat(choice);
    }, () => {
      video.playbackRate = rates.slice().reverse().find(n => n > video.playbackRate) || rates.at(-1);
    });
    function displayRate() {
      rate.textContent = video.playbackRate + 'x';
      rateMenu.mark(rate.textContent);
    }
    video.onratechange = () => {
      displayRate();
      if (!article.hidden) save('rate', video.playbackRate);
    };

    icon(get('.cc button'), 'Captions');
    const ccMenu = popup(get('.cc'), ['captions settings', 'captions off', 'English'], choice => {
      if (choice === 'captions settings') {
        video.pause();
        settings.dialog.showModal();
      } else setCaptions(choice === 'English');
    });
    function setCaptions(value) {
      enabled = value;
      save('captions', enabled);
      displayCaptions();
    }
    function displayCaptions() {
      const native = document.pictureInPictureElement === video || video.webkitDisplayingFullscreen;
      // Let the browser keep cue timing, and use its renderer in native video windows.
      const mode = enabled && native ? 'showing' : 'hidden';
      if (track.mode !== mode) track.mode = mode;
      captions.textContent = enabled && !native ? track.activeCues?.[0]?.text || '' : '';
      settings.fit();
      ccMenu.mark(enabled ? 'English' : 'captions off');
      get('.cc').classList.toggle('off', !enabled);
    }
    track.oncuechange = displayCaptions;
    function updateWindow() {
      icon(pip, document.pictureInPictureElement === video ? 'Exit Picture-in-Picture' : 'Picture-in-Picture');
      icon(expand, document.fullscreenElement === player ? 'Exit fullscreen' : 'Enter fullscreen');
      displayCaptions();
    }
    pip.hidden = !document.pictureInPictureEnabled || !video.requestPictureInPicture;
    expand.hidden = !(document.fullscreenEnabled && player.requestFullscreen || video.webkitEnterFullscreen);
    pip.onclick = async () => {
      try {
        if (document.pictureInPictureElement === video) await document.exitPictureInPicture();
        else await video.requestPictureInPicture();
      } catch { pip.hidden = true; }
    };
    expand.onclick = async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen();
        else if (document.fullscreenEnabled) await player.requestFullscreen();
        else video.webkitEnterFullscreen();
      } catch { expand.hidden = true; }
    };
    player.onfullscreenchange = updateWindow;
    for (const event of ['enterpictureinpicture', 'leavepictureinpicture', 'webkitbeginfullscreen', 'webkitendfullscreen']) {
      video.addEventListener(event, updateWindow);
    }
    player.onkeydown = event => {
      if (event.altKey || event.ctrlKey || event.metaKey || settings.dialog.open) return;
      switch (event.key.toLowerCase()) {
        case 'c': setCaptions(!enabled); break;
        case 'f': if (!expand.hidden) expand.click(); break;
        case ' ':
          if (event.target.closest('button')) return;
          toggle();
          break;
        case 'arrowleft': case 'arrowright':
          video.currentTime = Math.max(0, video.currentTime + (event.key === 'ArrowLeft' ? -5 : 5));
          break;
        default: return;
      }
      reveal();
      event.preventDefault();
      event.stopPropagation();
    };

    video.ondurationchange = () => {
      if (!Number.isFinite(video.duration)) return;
      seek.max = video.duration;
      times.lastElementChild.textContent = stamp(video.duration);
    };
    seek.oninput = () => { video.currentTime = seek.valueAsNumber; };
    video.onseeked = () => { previous = video.currentTime * 1000; };
    video.ontimeupdate = () => {
      const time = video.currentTime, ms = time * 1000;
      const now = video.ended ? 0 : Math.floor(time);
      seek.value = time;
      seek.style.setProperty('--played', (time / video.duration * 100 || 0) + '%');
      seek.setAttribute('aria-valuetext', stamp(time) + ' of ' + times.lastElementChild.textContent);
      times.firstElementChild.textContent = stamp(time);
      if (!article.hidden && now !== stored) {
        save(position, now);
        stored = now;
      }
      const row = snippets.filter(li => Number(li.dataset.ms) <= ms).at(-1);
      snippets.forEach(li => li.classList.toggle('current', li === row));
      if (pause.checked && !video.paused && !video.seeking && ms - previous < 1000 &&
          stops.some(stop => previous < stop && stop <= ms)) video.pause();
      previous = ms;
    };
    video.onended = () => save(position, 0);
    pause.onchange = () => save('pause', pause.checked);
    for (const li of snippets) {
      li.querySelector('.seek').onclick = () => {
        video.currentTime = Number(li.dataset.ms) / 1000;
        player.scrollIntoView({block:'center'});
        play.focus({preventScroll:true});
      };
    }
    video.onerror = () => {
      const note = document.createElement('p');
      note.textContent = 'This browser could not play the H.264 clip. Read the transcript below or try another browser.';
      player.replaceWith(note);
      pause.disabled = true;
      snippets.forEach(li => { li.querySelector('.seek').disabled = true; });
      article.querySelector('.transcript').open = true;
    };
    video.preload = 'metadata';
    video.src = video.dataset.file;
    return {
      activate(at) {
        const speed = read('rate');
        video.playbackRate = rates.includes(speed) ? speed : 1;
        displayRate();
        pause.checked = Boolean(read('pause'));
        settings.load(read('captionStyle'));
        enabled = read('captions') !== false;
        updateWindow();
        if (Number.isFinite(at) && at >= 0) video.currentTime = at;
      },
      deactivate() {
        video.pause();
        clearTimeout(idle);
        settings.dialog.close();
        rateMenu.close();
        ccMenu.close();
        if (document.pictureInPictureElement === video) document.exitPictureInPicture().catch(() => {});
      }
    };
  }

  window.CoursePlayer = {
    activate(article, at) {
      const video = article.querySelector('.film video[data-file]');
      if (!video) return;
      if (!players.has(article)) players.set(article, mount(article, video));
      players.get(article).activate(at);
    },
    deactivate(article) { players.get(article)?.deactivate(); }
  };
})();
