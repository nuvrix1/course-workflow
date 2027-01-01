/* Navigation is ordinary HTML first. Enhance it with in-place slides and local work. */
(function () {
  'use strict';
  const {course, edition, activity} = document.body.dataset;
  const prefix = ['courseflow', course, edition, ''].join(':');
  const part = activity + ':';
  const q = (s, node = document) => node.querySelector(s);
  const all = (s, node = document) => [...node.querySelectorAll(s)];
  const valid = v => /^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/.test(v || '');
  const params = new URLSearchParams(location.search);
  const error = () => { q('#storage-error').hidden = false; };
  // Keep controls usable in this page even when a browser blocks storage.
  const transient = new Map();
  const read = (key, fallback) => {
    if (transient.has(key)) return transient.get(key);
    try { return JSON.parse(localStorage.getItem(prefix+key)) ?? fallback; }
    catch { error(); return fallback; }
  };
  const write = (key, value) => {
    try {
      localStorage.setItem(prefix+key, JSON.stringify(value));
      transient.delete(key);
    } catch {
      error();
      transient.set(key,structuredClone(value));
    }
  };
  function versions(key) {
    const found = new Set([...transient.keys()].filter(k => k.startsWith(key)));
    try {
      for (let i=0; i<localStorage.length; i++) {
        const name = localStorage.key(i);
        if (name?.startsWith(prefix+key)) found.add(name.slice(prefix.length));
      }
    } catch { error(); }
    return [...found];
  }
  // Supplementary notes and linked help must keep the original homework return point.
  const supplementary = Boolean(q('.heading .role.notes, .layout[data-stage="notes"]')) ||
    (valid(params.get('back')) && valid(params.get('part')));
  function remember(where, ms=0) {
    if (supplementary || !activity || !where || document.visibilityState !== 'visible') return;
    write('position', {activity, anchor:where.id, ms:Math.round(ms)});
  }
  const zoom = (level, save=false) => {
    const value = Math.min(2.5, Math.max(.65, Number(level) || 1));
    document.documentElement.style.setProperty('--zoom', value);
    document.body.style.zoom = value;
    if (save) write('zoom', value);
  };
  zoom(read('zoom',1));
  const adjust = step => zoom(step ? Math.round((read('zoom',1)+step)*10)/10 : 1, true);
  addEventListener('keydown', event => {
    if (event.defaultPrevented || !(event.metaKey || event.ctrlKey) || event.altKey) return;
    if (['+','=','-','0'].includes(event.key)) {
      event.preventDefault();
      adjust(event.key === '0' ? 0 : event.key === '-' ? -.1 : .1);
    }
  });
  addEventListener('wheel', event => {
    if (event.ctrlKey || event.metaKey) {
      event.preventDefault();
      adjust(event.deltaY < 0 ? .1 : -.1);
    }
  }, {passive:false});
  addEventListener('storage', event => {
    if (event.key === prefix+'zoom') zoom(read('zoom',1));
  });

  window.Course = {q, all, read, write, versions, prefix, part, remember, params};
  if (document.body.dataset.layout === 'engineering') {
    // Only long equations need a keyboard stop for horizontal scrolling.
    const equations = new ResizeObserver(entries => {
      for (const {target} of entries) {
        const wide = target.scrollWidth > target.clientWidth;
        target.classList.toggle('math-fits', !wide);
        if (wide) target.tabIndex = 0;
        else target.removeAttribute('tabindex');
      }
    });
    const prose = '.problem-base-question > p, .solution p, .answer p, .question-prompt, .hint > div, .diagnostic';
    for (const element of all(prose)) equations.observe(element);
  }
  if (q('.paper')) {
    const print = q('#print');
    if (print) {
      print.onclick = () => window.print();
      const from = params.get('from');
      if (valid(from) && document.getElementById(from)?.matches('[data-slide]')) {
        q('#return').hash = from;
      }
    }
    return;
  }
  if (!activity) {
    const sections = all('details.section');
    const catalog = q('#catalog');
    const closeUnits = root => all('details.unit',root).forEach(unit => { unit.open = false; });
    for (const section of sections) {
      q('summary',section).addEventListener('click', () => closeUnits(catalog || section));
    }
    q('[data-expand]').onclick = () => sections.forEach(s => { s.open = true; });
    q('[data-collapse]').onclick = () => {
      closeUnits(document);
      sections.forEach(s => { s.open = false; });
    };
    const openUnit = () => {
      const unit = location.hash && document.getElementById(location.hash.slice(1));
      if (!unit || !unit.classList.contains('unit')) return;
      closeUnits(document);
      for (const section of sections) section.open = section.contains(unit);
      unit.open = true;
      unit.scrollIntoView({block:'nearest'});
    };
    openUnit();
    addEventListener('hashchange',openUnit);
    return;
  }

  const engineering = document.body.dataset.layout === 'engineering';
  const stacked = engineering && Boolean(q('.layout[data-notes]'));
  const picker = q('.switcher');
  picker.addEventListener('toggle', () => {
    if (!picker.open) return;
    const content = q('div',picker);
    if (engineering) {
      // The assignment links are already present in the engineering layout.
      content.scrollTop = 0;
      return;
    }
    if (picker.dataset.filled) return;
    for (const [i,[unit,title]] of CourseUnits.units.entries()) {
      const item = document.createElement('a');
      item.href = '../index.html#unit-'+unit;
      item.textContent = 'Unit '+(i+1)+' · '+title;
      content.append(item);
    }
    picker.dataset.filled='1';
  });
  const menu = q('#slides');
  const trigger = q('[data-menu]');
  const dismiss = q('[data-close]',menu);
  const compact = () => trigger.getClientRects().length > 0;
  const background = engineering ? all('body > :not(main), #main > .content') : [];
  const slides = all('[data-slide]');
  const rows = all('[data-row]');
  const alias = new Map();
  for (const node of all('[data-aliases]')) {
    const type = node.matches('[data-slide]') ? 'slide-' : 'part-';
    for (const name of JSON.parse(node.dataset.aliases)) alias.set(type+name,node);
  }
  const activeRow = () => q('[aria-current="step"]',menu);
  const showMenu = (open, focus=true) => {
    if (engineering && open && !compact()) return;
    menu.classList.toggle('open',open);
    trigger.setAttribute('aria-expanded', String(open));
    if (engineering) {
      for (const element of background) element.inert = open;
      if (open) {
        picker.open = false;
        menu.setAttribute('role','dialog');
        menu.setAttribute('aria-modal','true');
        menu.scrollTop = 0;
      } else {
        menu.setAttribute('role','navigation');
        menu.removeAttribute('aria-modal');
      }
    }
    if (open) {
      (engineering ? dismiss : activeRow())?.focus({preventScroll:true});
      activeRow()?.scrollIntoView({block:'nearest'});
    } else if (focus) trigger.focus({preventScroll:true});
  };
  trigger.onclick = () => showMenu(true);
  dismiss.onclick = () => showMenu(false);
  if (engineering) {
    picker.addEventListener('focusout', e => {
      if (e.relatedTarget && !picker.contains(e.relatedTarget)) picker.open = false;
    });
    picker.addEventListener('click', e => {
      if (e.target.closest('a')) picker.open = false;
    });
    menu.addEventListener('click', e => {
      if (menu.classList.contains('open') && e.target.closest('a')) {
        showMenu(false,e.ctrlKey || e.metaKey || e.shiftKey || e.altKey);
      }
    });
    // The same breakpoint applies to viewport changes and in-course zoom.
    let wasCompact = compact();
    // Some browsers blur controls hidden by the new layout before this callback.
    let lastFocus;
    document.addEventListener('focusin', e => { lastFocus = e.target; });
    new ResizeObserver(() => {
      const narrow = compact();
      if (wasCompact === narrow) return;
      wasCompact = narrow;
      const focused = document.activeElement === document.body ? lastFocus : document.activeElement;
      showMenu(false,false);
      if (narrow && menu.contains(focused)) trigger.focus();
      else if (!narrow && (focused === dismiss || focused === trigger)) activeRow()?.focus();
    }).observe(trigger);
  }
  addEventListener('keydown',e => {
    if (engineering && e.key === 'Escape' && picker.open) {
      picker.open = false;
      q('summary',picker).focus({preventScroll:true});
      return;
    }
    if (!menu.classList.contains('open')) return;
    if (e.key === 'Escape') showMenu(false);
    if (engineering && e.key === 'Tab') {
      const controls = all('button:enabled, a[href]',menu).filter(node => node.getClientRects().length);
      const first = controls[0], last = controls.at(-1);
      if (document.activeElement === (e.shiftKey ? first : last)) {
        e.preventDefault();
        (e.shiftKey ? last : first).focus();
      }
    }
  });
  document.addEventListener('click', e => {
    if (!picker.contains(e.target)) picker.open = false;
    if (menu.classList.contains('open') && !menu.contains(e.target) && !trigger.contains(e.target)) {
      showMenu(false,engineering);
    }
  });

  const back = params.get('back'), pid = params.get('part');
  if (valid(back) && valid(pid)) {
    const link = q('.back');
    link.hidden = false;
    link.href = back+'.html#part-'+pid;
  }
  let current;
  function navigate(initial=false) {
    const key = location.hash.slice(1);
    const target = key ? document.getElementById(key) || alias.get(key) : null;
    const slide = target?.closest('[data-slide]') || slides.find(s => !s.hasAttribute('data-practice'));
    const form = target?.matches('[data-question]') && target.closest('[data-slide]') === slide ? target : null;
    if (current && slide !== current) {
      current.dispatchEvent(new Event('leave'));
      if (document.fullscreenElement && current.contains(document.fullscreenElement)) {
        document.exitFullscreen().catch(() => {});
      }
    }
    current = slide;
    if (engineering) {
      for (const link of all('.print-link')) link.search = '?from='+slide.id;
    }
    for (const node of slides) node.hidden = !stacked && node !== slide;
    for (const row of rows) {
      const active = row.dataset.row === slide.id.slice(6);
      row.classList.toggle('active',active);
      const link = q('.step',row);
      if (active) link.setAttribute('aria-current','step');
      else link.removeAttribute('aria-current');
    }
    showMenu(false,false);
    if (form && form.hidden) form.dispatchEvent(new Event('unfold'));
    const at = initial ? Number(params.get('at')) : 0;
    const ms = Number.isFinite(at) ? Math.max(0,at*1000) : 0;
    remember(form || slide,ms);
    slide.dispatchEvent(new CustomEvent('enter',{detail:{ms, initial}}));
    if (!initial || form || key) {
      (form || slide).focus({preventScroll:true});
      if (form || (stacked && target)) (form || slide).scrollIntoView({block:'start'});
      else window.scrollTo({top:0, behavior:'instant'});
    }
    if (!stacked && !initial && q('.step[aria-current]',menu)) {
      const active = activeRow();
      const box = active.getBoundingClientRect(), bounds = menu.getBoundingClientRect();
      if (box.top < bounds.top || box.bottom > bounds.bottom) {
        menu.scrollTop += box.top - bounds.top - bounds.height/2;
      }
    }
  }
  document.addEventListener('click', e => {
    const link = e.target.closest('a[href^="#"]');
    if (!link || e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    if (!/^#(part|slide)-/.test(link.hash)) return;
    e.preventDefault();
    if (link.hash !== location.hash) {
      const query = new URLSearchParams(location.search);
      query.delete('at');
      query.delete('cue');
      history.pushState(null,'',location.pathname+(query.size?'?'+query:'')+link.hash);
    }
    navigate();
  });
  addEventListener('hashchange',() => navigate());
  addEventListener('DOMContentLoaded',() => navigate(true));
  addEventListener('pagehide',() => current?.dispatchEvent(new Event('leave')));
  const dialog = q('dialog.zoom');
  const close = q('button',dialog);
  for (const btn of all('.enlarge')) {
    btn.addEventListener('click', () => {
      const copy = btn.firstElementChild.cloneNode(true);
      q('div',dialog).replaceChildren(copy);
      dialog.showModal();
      close.focus();
    });
  }
  close.onclick = () => dialog.close();
  dialog.addEventListener('click',e => { if (e.target === dialog) dialog.close(); });
})();
