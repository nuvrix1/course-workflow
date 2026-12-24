(() => {
  'use strict';
  const unit = document.body.dataset.unit;
  const $ = (s, el=document) => el.querySelector(s);
  const all = (s, el=document) => Array.from(el.querySelectorAll(s));
  const key = 'engineering-probability.v1.';
  const unsaved = new Map();
  function read(name) {
    if (unsaved.has(name)) return structuredClone(unsaved.get(name));
    try { return JSON.parse(localStorage.getItem(key+name)); }
    catch { return null; }
  }
  function save(name, value) {
    try {
      localStorage.setItem(key+name, JSON.stringify(value));
      unsaved.delete(name);
    } catch {
      unsaved.set(name, structuredClone(value));
      if (!$('#storage-error')) {
        const notice = document.createElement('p');
        notice.id = 'storage-error';
        notice.setAttribute('role','alert');
        notice.textContent = 'Progress could not be saved. Copy your work before leaving or reloading this page.';
        $('#main').prepend(notice);
      }
    }
    if (!unsaved.size) $('#storage-error')?.remove();
  }

  window.CourseStorage = {read, save};

  function outline() {
    const groups = all('#catalog > details');
    for (const group of groups) {
      group.addEventListener('toggle', () => {
        if (!group.open) all('details',group).forEach(d => { d.open = false; });
      });
    }
    $('#expand').onclick = () => groups.forEach(g => { g.open = true; });
    $('#close').onclick = () => groups.forEach(g => { g.open = false; });
    function expandTarget() {
      const item = document.getElementById(location.hash.slice(1));
      if (!item?.matches('#catalog details[id]')) return;
      const group = item.parentElement.closest('details');
      groups.forEach(g => { g.open = g===group; });
      all('details',group).forEach(d => { d.open = d===item; });
      item.scrollIntoView({block:'nearest'});
    }
    expandTarget();
    window.addEventListener('hashchange',expandTarget);

    const resume = $('.continue');
    function lastTopic() {
      resume.hidden = true;
      const place = read('last');
      if (!place || !/^u(0[1-9]|1[01])$/.test(place.unit) || !/^[a-z0-9-]+$/.test(place.slide)) return;
      const seconds = read(place.unit+'.'+place.slide+'.seconds');
      const at = Number.isFinite(seconds) ? '?at='+seconds : '';
      resume.textContent = 'Continue · ' + place.unit.slice(1) + ' · ' + place.title;
      resume.href = 'pages/'+place.unit+'.html'+at+'#'+place.slide;
      resume.hidden = false;
    }
    window.addEventListener('pageshow', lastTopic);
  }

  function assignments() {
    const panel = $('#assignments'), button = $('.switch button');
    function toggle(open) {
      panel.hidden = !open;
      button.setAttribute('aria-expanded',String(open));
      if (open) panel.scrollTop = 0;
    }
    button.onclick = () => toggle(panel.hidden);
    document.addEventListener('keydown',event => {
      if (event.key==='Escape' && !panel.hidden) {
        toggle(false);
        button.focus();
      }
    });
    document.addEventListener('click',event => {
      if (event.target !== button) toggle(false);
    });
    document.addEventListener('focusin', event => {
      if (!event.target.closest('.switch')) toggle(false);
    });
  }

  function mobileMenu() {
    const menu = $('.menu'), nav = $('#topics'), dismiss = $('.dismiss',nav);
    const small = matchMedia('(max-width:575.98px)');
    function toggle(open) {
      const wasOpen = nav.classList.contains('open');
      menu.setAttribute('aria-expanded',String(open));
      nav.classList.toggle('open',open);
      $('#main').inert = $('footer').inert = $('.skip').inert = open;
      if (open) {
        nav.setAttribute('role','dialog');
        nav.setAttribute('aria-modal','true');
        dismiss.focus({preventScroll:true});
        nav.scrollTop = 0;
        $('[aria-current]',nav)?.scrollIntoView({block:'nearest'});
      } else {
        nav.removeAttribute('role');
        nav.removeAttribute('aria-modal');
        if (wasOpen && small.matches) menu.focus({preventScroll:true});
      }
    }
    menu.onclick = () => toggle(true);
    dismiss.onclick = () => toggle(false);
    nav.addEventListener('click',e => { if (e.target.closest('a')) toggle(false); });
    document.addEventListener('keydown',event => {
      if (!nav.classList.contains('open')) return;
      if (event.key==='Escape') toggle(false);
      if (event.key!=='Tab') return;
      const last = all('a',nav).filter(a => a.getClientRects().length).at(-1);
      if (document.activeElement === (event.shiftKey ? dismiss : last)) {
        event.preventDefault();
        (event.shiftKey ? last : dismiss).focus();
      }
    });
    small.addEventListener('change',() => toggle(false));
    return () => toggle(false);
  }

  function enlarge() {
    const dialog = $('#zoom');
    $('.dismiss',dialog).onclick = () => dialog.close();
    dialog.addEventListener('click',e => { if (e.target===dialog) dialog.close(); });
    all('img.figure').forEach(figure => {
      figure.tabIndex = 0;
      figure.setAttribute('role','button');
      figure.setAttribute('aria-label','Enlarge diagram. '+figure.alt);
      figure.setAttribute('aria-haspopup','dialog');
      figure.onclick = () => {
        const preview = $('img',dialog);
        preview.alt = figure.alt;
        preview.src = figure.src;
        dialog.showModal();
      };
      figure.onkeydown = event => {
        if (event.key==='Enter' || event.key===' ') {
          event.preventDefault();
          figure.click();
        }
      };
    });
  }

  // Retain only local question IDs when crossing pages to review a concept.
  function reviewLinks() {
    const back = $('#review-return');
    let localReview;
    for (const link of all('.reviews a')) {
      link.addEventListener('click',event => {
        const id = link.closest('form').id;
        // A query-string navigation reloads the document and loses unsaved drafts.
        if (unsaved.size && link.pathname===location.pathname &&
            !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
          event.preventDefault();
          localReview = {target:link.hash, from:'#'+id, at:new URLSearchParams(link.search).get('at')};
          location.hash = link.hash;
          return;
        }
        const from = unit+'.html#'+id;
        try { sessionStorage.setItem('review',JSON.stringify([link.href,from])); }
        catch { /* Browser history is also available. */ }
      });
    }
    return () => {
      back.hidden = true;
      const review = localReview;
      localReview = null;
      if (review?.target===location.hash) {
        back.href = review.from;
        back.hidden = false;
        return review.at;
      }
      try {
        const [url,from] = JSON.parse(sessionStorage.getItem('review')) || [];
        if (url===location.href && /^u\d\d\.html#[a-z0-9-]+$/.test(from)) {
          back.href = from;
          back.hidden = false;
        }
      } catch { /* Storage is optional. */ }
    };
  }

  function lesson() {
    const articles = all('article'), body = document.body;
    const closeMenu = mobileMenu();
    assignments();
    enlarge();
    const showReturn = reviewLinks();
    window.CoursePractice.init();
    all('textarea').forEach(el => {
      const name = unit+'.'+el.id;
      el.value = read(name) || '';
      el.addEventListener('input', () => save(name,el.value));
    });

    $('#print').onclick = () => window.print();
    $('#answers').onchange = e => body.classList.toggle('answers',e.target.checked);
    const defaults = {prelecture:'slide-overview',checkpoint:'check-1',homework:'challenge',notes:'topic-1'};
    const visited = {...defaults};
    let current;
    function open() {
      const item = document.getElementById(location.hash.slice(1));
      if (item?.id==='main' && current) return;
      const worksheet = item?.id==='worksheet' || item?.id==='worked-solution';
      const full = item?.classList.contains('activity') || false;
      const printing = full || worksheet;
      const target = (full ? $('article',item) : item?.closest('article')) || articles[0];
      const stage = target.dataset.stage;
      const notes = stage==='notes';
      const focus = item?.closest('form');
      if (current) {
        if ($('video',current)) window.CoursePlayer.deactivate(current);
        if (location.search) {
          // A review timestamp applies only to the link that requested it.
          try { history.replaceState(null, '', location.pathname + location.hash); }
          catch { /* Local file history can be restricted. */ }
        }
      }
      closeMenu();
      const reviewAt = showReturn();
      body.dataset.stage = stage;
      body.classList.toggle('printing',printing);
      $('#answers').checked = item?.id==='worked-solution';
      body.classList.toggle('answers',$('#answers').checked);
      $('#print-tools').hidden = !printing;
      $('#answers').parentElement.hidden = notes;
      $('#return').href = '#'+visited[stage];
      $('#back').hidden = !notes || printing;
      $('#back').href = '#'+visited.prelecture;
      $('.badge').textContent = stage[0].toUpperCase()+stage.slice(1);
      $('#assignments .print-link').href = '#print-'+stage;
      $('#topics').hidden = $('.menu').hidden = notes || printing;
      $('#topics-title').textContent = stage==='prelecture' ? 'List of Slides' : 'Problems';
      all('[data-list]').forEach(group => { group.hidden = group.dataset.list!==stage; });
      for (const link of all('.stages a[data-to]')) {
        const name = link.dataset.to;
        if (stage===name && !printing) link.setAttribute('aria-current','page');
        else link.removeAttribute('aria-current');
        link.href = '#'+(name===stage || name==='notes' ? defaults[name] : visited[name]);
      }
      for (const link of all('#topics .items a')) {
        if (link.hash==='#'+target.id && !printing) link.setAttribute('aria-current','page');
        else link.removeAttribute('aria-current');
      }
      all('.activity').forEach(section => { section.hidden = !section.contains(target); });
      articles.forEach(a => { a.hidden = a!==target && !((notes || full) && a.dataset.stage===stage); });
      if (printing) {
        all('img',item).forEach(img => { img.loading = 'eager'; });
      }
      for (const details of all('.transcript')) {
        if (printing && !details.open) {
          details.open = true;
          details.dataset.print = '';
        } else if (!printing && details.hasAttribute('data-print')) {
          details.open = false;
          delete details.dataset.print;
        }
      }
      if (!printing) {
        window.CoursePractice.reveal(focus);
        if ($('video',target)) {
          const at = current ? reviewAt : new URLSearchParams(location.search).get('at');
          const seek = at!=null && Number.isFinite(Number(at)) && Number(at)>=0;
          window.CoursePlayer.activate(target,seek ? Number(at) : null);
        }
        visited[stage] = target.id;
        save('last',{unit,slide:target.id,title:target.dataset.title});
      }
      if (current) (focus || (printing ? $('#main') : target)).focus({preventScroll:true});
      current = target;
      const jump = focus || (notes && target.id!=='topic-1' && !printing ? target : null);
      if (jump) jump.scrollIntoView({block:'start'});
      else window.scrollTo(0,0);
    }
    window.addEventListener('hashchange',open);
    document.addEventListener('click',event => {
      const link = event.target.closest('a');
      if (link?.getAttribute('href')===location.hash && !event.ctrlKey && !event.metaKey) {
        event.preventDefault();
        open();
      }
    });
    open();
  }
  if (unit) lesson(); else outline();
})();
