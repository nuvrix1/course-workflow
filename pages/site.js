// The two lists are personal bookmarks. Course progress lives in the players.
(() => {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  const list = document.getElementById('list');
  const table = list.querySelector('table');
  const rows = [...table.tBodies[0].rows];
  const storageKey = row => 'course-workflow.inactive.' + row.querySelector('a').getAttribute('href');
  const inactive = new Set();
  for (const row of rows) {
    try {
      if (localStorage.getItem(storageKey(row)) === '1') inactive.add(row);
    } catch { /* Keep the list in memory when storage is blocked. */ }
  }

  let showingInactive = history.state?.tab === 'inactive';
  function render() {
    const selected = showingInactive ? 'inactive' : 'active';
    for (const tab of tabs) {
      tab.setAttribute('aria-selected', tab.id === selected);
      tab.tabIndex = tab.id === selected ? 0 : -1;
    }
    list.setAttribute('aria-labelledby', selected);
    const action = showingInactive ? 'Make active' : 'Make inactive';
    for (const row of rows) {
      row.hidden = inactive.has(row) !== showingInactive;
      const button = row.querySelector('button');
      button.textContent = action;
      button.setAttribute('aria-label', action + ' · ' + row.querySelector('a').textContent);
    }
    table.hidden = rows.every(row => row.hidden);
    list.tabIndex = table.hidden ? 0 : -1;
    document.getElementById('empty-active').hidden = !table.hidden || showingInactive;
    document.getElementById('empty-inactive').hidden = !table.hidden || !showingInactive;
  }

  for (const tab of tabs) {
    tab.onclick = () => {
      showingInactive = tab.id === 'inactive';
      history.replaceState({tab: tab.id}, '');
      render();
    };
    tab.onkeydown = event => {
      let target;
      switch (event.key) {
        case 'Home': target = tabs[0]; break;
        case 'End': target = tabs[1]; break;
        case 'ArrowRight':
        case 'ArrowLeft': target = tabs.find(other => other !== tab); break;
        default: return;
      }
      event.preventDefault();
      target.focus();
      target.click();
    };
  }

  for (const row of rows) {
    row.querySelector('button').onclick = () => {
      if (inactive.has(row)) inactive.delete(row);
      else inactive.add(row);
      try {
        if (inactive.has(row)) localStorage.setItem(storageKey(row), '1');
        else localStorage.removeItem(storageKey(row));
      } catch {
        document.getElementById('storage-error').hidden = false;
      }
      render();
      document.querySelector('[aria-selected="true"]').focus();
    };
  }
  document.querySelector('[role="tablist"]').hidden = false;
  list.setAttribute('role', 'tabpanel');
  table.querySelectorAll('[hidden]').forEach(cell => { cell.hidden = false; });
  // Preserve the selected list when returning from a lesson or reloading a demo.
  window.addEventListener('hashchange', () => {
    history.replaceState({tab: showingInactive ? 'inactive' : 'active'}, '');
  });
  render();
})();

// A short, silent adaptation of the pilot. Resolve every frame from the playhead
// so the feedback loop always closes before the load is connected.
(() => {
  const panel = document.getElementById('follower');
  const find = selector => panel.querySelector(selector);
  const play = find('.play');
  const seek = find('input');
  const feedback = find('.feedback');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const duration = Number(seek.max);
  const frames = [
    [0, 'direct', 'Connect the meter directly. What will it read?', '?'],
    [4, 'direct', 'Equal resistances split the 2 V evenly. The meter reads 1 V.', '1 V'],
    [8, 'input', 'The + input draws no current, so it gets the full 2 V.'],
    [12, 'feedback', 'Connect the output to the − input. The output follows the + input.'],
    [16, 'buffer', 'The amplifier supplies 0.2 mA. The meter now reads 2 V.', '2 V'],
  ];
  const stamp = t => '0:' + String(Math.floor(t)).padStart(2, '0');
  let origin, animation, current;

  function draw(t) {
    const frame = frames.filter(([start]) => start <= t).pop();
    if (frame !== current) {
      const [, stage, text, reading] = frame;
      panel.dataset.stage = stage;
      find('#caption').textContent = text;
      find('.reading').textContent = reading || '';
      current = frame;
    }
    const progress = motion.matches ? 1 : Math.min(1, Math.max(0, (t - 12) / 1.2));
    feedback.setAttribute('stroke-dasharray', '1');
    feedback.setAttribute('stroke-dashoffset', 1 - progress);
    seek.value = t;
    seek.setAttribute('aria-valuetext', stamp(t) + ' of 0:20');
    find('#elapsed').textContent = stamp(t);
  }

  function playing(active) {
    play.setAttribute('aria-label', (active ? 'Pause' : 'Play') + ' voltage follower animation');
    play.querySelector('path').setAttribute('d', active ? 'M4 3h4v14H4zM12 3h4v14h-4z' : 'M5 2.5v15l13-7.5z');
  }
  function pause() {
    cancelAnimationFrame(animation);
    animation = null;
    playing(false);
  }
  function tick(now) {
    const t = Math.min(duration, Math.max(0, (now - origin) / 1000));
    draw(t);
    if (t === duration) pause();
    else animation = requestAnimationFrame(tick);
  }
  function start(t) {
    cancelAnimationFrame(animation);
    origin = performance.now() - 1000 * t;
    playing(true);
    tick(performance.now());
  }
  play.addEventListener('click', () => {
    if (animation) pause();
    else start(seek.valueAsNumber === duration ? 0 : seek.valueAsNumber);
  });
  find('.replay').addEventListener('click', () => start(0));
  seek.addEventListener('input', () => {
    const t = seek.valueAsNumber;
    origin = performance.now() - 1000 * t;
    draw(t);
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause();
  });
  window.addEventListener('hashchange', () => {
    if (!panel.matches(':target')) pause();
  });
  find('.transport').hidden = false;
})();
