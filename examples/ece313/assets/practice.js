(() => {
  'use strict';
  const prefix = document.body.dataset.unit + '.';
  const read = key => window.CourseStorage.read(prefix + key);
  const save = (key, value) => window.CourseStorage.save(prefix + key, value);
  const dateFormat = new Intl.DateTimeFormat('en-US', {
    weekday:'long', month:'long', day:'numeric', hour:'numeric', minute:'2-digit'
  });

  // A part link can jump ahead. Keep the earlier steps available for review.
  function reveal(target) {
    const form = target?.closest('article[id^="guided-"] .exercise');
    if (!form) return;
    const guide = form.closest('article');
    const steps = [...guide.querySelectorAll('.exercise')];
    const last = steps.indexOf(form);
    if (form.hidden) save(guide.id+'.depth', last + 1);
    steps.slice(0, last + 1).forEach(step => { step.hidden = false; });
  }

  function grade(form, attempt) {
    form.classList.toggle('correct', Boolean(attempt?.correct));
    const article = form.closest('article');
    const topic = document.querySelector('#topics a[href="#' + article.id + '"]');
    topic?.classList.toggle('complete', !article.querySelector('.exercise:not(.correct)'));
    const link = article.querySelector('.parts a[href="#' + form.id + '"]');
    if (link) {
      const part = form.id.split('-').at(-1);
      const status = attempt ? (attempt.correct ? 'correct' : 'incorrect') : '';
      link.dataset.grade = status;
      link.textContent = attempt ? (attempt.correct ? '✓' : '✗') : part;
      link.setAttribute('aria-label', 'Part ' + part + (status ? ', ' + status : ''));
    }
    if (attempt?.correct) reveal(form.nextElementSibling);
  }

  function setup(form) {
    const find = selector => form.querySelector(selector);
    const inputs = [...form.querySelectorAll('input[name=answer]')];
    const choice = inputs[0].type === 'radio';
    const value = () => choice ? find('input:checked')?.value ?? '' : inputs[0].value.trim();
    const hint = find('.hint'), help = find('[data-hint]');
    const result = find('.feedback'), error = find('.invalid'), records = find('.attempts');
    const tabs = find('[role=tablist]'), panel = find('[role=tabpanel]');
    const solution = find('.solution'), toggle = find('[data-solution]');
    const history = read(form.id) || {answer:'', attempts:[]};

    function persist(attempt) {
      // A second tab may have submitted since this form opened. Merge the
      // attempts without replacing the draft that the learner is editing.
      const saved = read(form.id)?.attempts || [];
      const byId = new Map();
      for (const list of [saved, history.attempts]) {
        list.forEach((item, index) => {
          // Older editions stored a newest-first list with no identifiers.
          item.id ??= 'legacy-' + item.time + '-' + index;
          byId.set(item.id, item);
        });
      }
      const attempts = [...byId.values()].sort((a,b) => b.time - a.time);
      if (attempt) {
        attempt.id = crypto.getRandomValues(new Uint32Array(3)).join('-');
        attempts.unshift(attempt);
      }
      history.attempts = attempts.slice(0, 20);
      history.answer = value();
      history.checked = Boolean(attempt);
      save(form.id, history);
    }

    function showHint(show) {
      hint.hidden = !show;
      help.textContent = show ? 'Hide hint' : 'Hint';
      help.setAttribute('aria-expanded', String(show));
    }
    function showSolution(show) {
      solution.hidden = !show;
      toggle.textContent = show ? 'Hide solution' : 'Show solution';
      toggle.setAttribute('aria-expanded', String(show));
    }
    help.addEventListener('click', () => showHint(hint.hidden));
    toggle.addEventListener('click', () => {
      showSolution(solution.hidden);
      if (!solution.hidden) reveal(form.nextElementSibling);
    });

    // Changing submission tabs only changes the feedback being read.
    function select(tab) {
      const {answer, correct, time} = history.attempts[tab.dataset.index];
      for (const item of tabs.children) {
        item.setAttribute('aria-selected', String(item === tab));
        item.tabIndex = item === tab ? 0 : -1;
      }
      panel.setAttribute('aria-labelledby', tab.id);
      find('.submitted').hidden = !time;
      if (time) {
        const stamp = find('time');
        stamp.dateTime = new Date(time).toISOString();
        stamp.textContent = dateFormat.format(time);
      }
      find('.incorrect').hidden = correct;
      const mistake = find('.mistake');
      mistake.replaceChildren();
      if (!correct && choice) {
        const entry = find('template[data-error="' + CSS.escape(answer) + '"]');
        if (entry) mistake.append(entry.content.cloneNode(true));
      } else if (!correct) {
        const value = window.courseNumber(answer);
        const match = [...form.querySelectorAll('template[data-value]')].find(t =>
          window.courseNear(value, Number(t.dataset.value), Number(t.dataset.radius)));
        find('.guidance').replaceChildren((match || find('.retry')).content.cloneNode(true));
      }
      showSolution(correct);
    }

    function showRecords() {
      tabs.replaceChildren();
      history.attempts.forEach(({answer, correct}, index) => {
        const tab = document.createElement('button');
        const label = choice ? String.fromCharCode(65 + Number(answer)) : answer;
        tab.type = 'button';
        tab.id = form.id + '-submission-' + index;
        tab.dataset.index = index;
        tab.dataset.grade = correct ? 'correct' : 'incorrect';
        tab.setAttribute('role', 'tab');
        tab.setAttribute('aria-label', label + ', ' + tab.dataset.grade);
        tab.setAttribute('aria-controls', panel.id);
        tab.textContent = label;
        tab.addEventListener('click', () => select(tab));
        tabs.append(tab);
      });
      select(tabs.firstElementChild);
      error.hidden = true;
      records.open = true;
      result.hidden = records.hidden = false;
    }
    tabs.addEventListener('keydown', event => {
      const n = tabs.childElementCount;
      const i = Number(event.target.dataset.index);
      let index;
      switch (event.key) {
        case 'Home': index = 0; break;
        case 'End': index = n - 1; break;
        case 'ArrowLeft': index = (i + n - 1) % n; break;
        case 'ArrowRight': index = (i + 1) % n; break;
        default: return;
      }
      event.preventDefault();
      select(tabs.children[index]);
      tabs.children[index].focus();
    });

    if (choice) inputs.forEach(input => { input.checked = input.value === history.answer; });
    else inputs[0].value = history.answer;
    if (history.answer || history.attempts.length) reveal(form);
    if (history.checked && history.attempts.length) {
      grade(form, history.attempts[0]);
      showRecords();
    }
    form.addEventListener('input', event => {
      if (!inputs.includes(event.target)) return;
      result.hidden = records.hidden = true;
      grade(form, null);
      persist();
    });
    form.addEventListener('submit', event => {
      event.preventDefault();
      const answer = value();
      const number = choice ? Number(answer) : window.courseNumber(answer);
      if (!Number.isFinite(number)) {
        records.hidden = true;
        result.hidden = error.hidden = false;
        error.textContent = 'Enter a number or expression such as 3/4 or sqrt(2). Leave out any units.';
        return;
      }
      const target = Number(form.dataset.correct);
      const correct = choice ? number === target :
        window.courseNear(number, target, Number(form.dataset.tolerance));
      persist({answer, correct, time: Date.now()});
      showHint(false);
      grade(form, history.attempts[0]);
      showRecords();
    });
  }

  function init() {
    document.querySelectorAll('article[id^="guided-"]').forEach(guide => {
      const depth = read(guide.id+'.depth') || 1;
      guide.querySelectorAll('.exercise').forEach((form,index) => { form.hidden = index >= depth; });
    });
    document.querySelectorAll('.probe').forEach(group => {
      const options = group.querySelectorAll(':scope > .options > button');
      const replies = group.querySelectorAll(':scope > .reply');
      options.forEach((option,index) => {
        option.onclick = () => {
          options.forEach((o,i) => o.setAttribute('aria-pressed',i===index ? 'true' : 'false'));
          replies.forEach((row,i) => { row.hidden = i!==index; });
        };
      });
    });
    document.querySelectorAll('.exercise').forEach(setup);
  }
  window.CoursePractice = {init, reveal};
})();
