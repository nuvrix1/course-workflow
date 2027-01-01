/* Keep drafts, submitted snapshots and judgement tasks separate. */
(function () {
  'use strict';
  const {q, all, part, read, write, versions, remember, prefix} = Course;
  const labels = {correct:'Correct', wrong:'Incorrect', invalid:'Check input', compare:'Self-check'};
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  function text(parent, tag, value, className='') {
    const node = document.createElement(tag);
    node.textContent = value;
    node.className = className;
    parent.append(node);
    return node;
  }
  function draw(canvas, lines) {
    const pen = canvas.getContext('2d');
    pen.clearRect(0,0,canvas.width,canvas.height);
    pen.lineWidth = 3;
    pen.lineCap = pen.lineJoin = 'round';
    pen.strokeStyle = '#183252';
    for (const path of lines) {
      pen.beginPath();
      pen.moveTo(...path[0]);
      for (const point of path) pen.lineTo(...point);
      pen.stroke();
    }
  }
  function sketch(box, update) {
    const canvas = q('canvas',box);
    let lines = [], active;
    const plot = e => {
      const {left,top,width,height} = canvas.getBoundingClientRect();
      return [Math.round((e.clientX-left)*canvas.width/width),
              Math.round((e.clientY-top)*canvas.height/height)];
    };
    const undo = q('[data-undo]',box);
    const refresh = () => { draw(canvas, lines); undo.disabled = !lines.length; };
    canvas.onpointerdown = e => {
      if (e.button !== 0 || active != null) return;
      canvas.setPointerCapture(e.pointerId);
      active = e.pointerId;
      lines.push([plot(e)]);
    };
    canvas.onpointermove = e => {
      if (e.pointerId !== active) return;
      const current = lines.at(-1);
      const next = plot(e);
      const [x,y] = current.at(-1);
      if (Math.hypot(x-next[0],y-next[1]) >= 2) {
        current.push(next);
        refresh();
      }
    };
    const end = e => {
      if (e.pointerId !== active) return;
      active = null;
      if (lines.at(-1).length === 1) {
        const [x,y] = lines.at(-1)[0];
        lines.at(-1).push([x+1,y]);
      }
      refresh();
      update();
    };
    canvas.onpointerup = canvas.onpointercancel = canvas.onlostpointercapture = end;
    undo.onclick = () => {
      if (active == null) { lines.pop(); refresh(); update(); }
    };
    return {get:() => lines, set:v => { lines = v || []; refresh(); }};
  }

  function fieldEditor(node, f, update) {
    const options = all('input[type=radio],input[type=checkbox]',node);
    const input = q('input,textarea,select',node);
    const pad = f.type === 'sketch' ? sketch(node,update) : null;
    return {
      set(value) {
        if (options.length) {
          for (const option of options) option.checked = f.type === 'multi'
            ? (value || []).includes(option.value) : value === option.value;
        } else if (pad) {
          input.value = value?.text || '';
          pad.set(value?.lines);
        } else input.value = value || '';
      },
      get() {
        if (options.length) {
          const checked = options.filter(x => x.checked).map(x => x.value);
          return f.type === 'multi' ? checked : checked[0] || '';
        }
        return pad ? {lines:pad.get(),text:input.value} : input.value;
      },
      verdict(result) {
        const state = result?.state || 'blank';
        node.dataset.result = state;
        q('.verdict',node).textContent = labels[state] || '';
        input.setAttribute('aria-invalid',String(['wrong','invalid'].includes(state)));
      },
    };
  }

  // Only the compiler produces MathML. Never parse a stored response as markup.
  function authored(node, value, templates) {
    node.append(templates.get(value)?.cloneNode(true) ?? String(value));
  }
  function describe(root, answer, f, templates) {
    if (f?.choices) {
      const choices = Array.isArray(answer) ? answer : [answer];
      const list = text(root,'span','');
      choices.forEach((key,i) => {
        if (i) list.append(', ');
        if (Object.hasOwn(f.choices,key)) authored(list,f.choices[key],templates);
        else list.append(String(key));
      });
    } else if (Array.isArray(answer?.lines)) {
      if (answer.lines.length) {
        const canvas = document.createElement('canvas');
        canvas.width = 800;
        canvas.height = 360;
        canvas.setAttribute('aria-label','Submitted sketch');
        draw(canvas,answer.lines);
        root.append(canvas);
      }
      if (answer.text) text(root,'span',answer.text);
    } else {
      const value = text(root,'span',String(answer));
      if (f?.unit) {
        value.append(' ');
        authored(value,f.unit,templates);
      }
    }
  }

  for (const form of all('form[data-question]')) {
    const fields = JSON.parse(form.dataset.fields);
    const templates = new Map(all('template[data-history-text]',form)
      .map(node => [node.dataset.historyText,node.content]));
    const root = part+form.id+':';
    const key = root+form.dataset.version;
    const editors = all('[data-field]',form).map((node,i) => fieldEditor(node,fields[i],update));
    const note = q('.note textarea',form), history = q('.history',form);
    const tabs = q('[role=tablist]',form), panel = q('[role=tabpanel]',form);
    const reveal = q('.reveal',form), solution = q('.solution',form);
    const partLink = q('.part-links a[href="#'+form.id+'"]');
    const slide = form.closest('article');
    const collect = () => Object.fromEntries(fields.map((f,i) => [f.id,editors[i].get()]));
    let attempts = [], explicit = false, active = 0;
    const newest = () => attempts.at(-1);

    function persist() {
      write(key,{answers:collect(), note:note?.value || '', attempts, explicit});
    }
    function showSolution(yes) {
      solution.hidden = !yes;
      reveal.setAttribute('aria-expanded',String(yes));
      reveal.textContent = yes ? 'Hide solution' : 'Show solution';
      if (yes && slide.hasAttribute('data-guided')) {
        const next = form.nextElementSibling;
        if (next?.matches('form')) next.hidden = false;
      }
    }
    function gradeView() {
      const latest = newest();
      const answers = collect();
      const matched = latest && same(answers,latest.answers);
      editors.forEach((editor,i) => {
        const fid = fields[i].id;
        editor.verdict(latest && same(answers[fid],latest.answers[fid]) ? latest.results[i] : null);
      });
      const complete = matched && latest.results.every(r => r.state === 'correct');
      const failed = matched && latest.results.some(r => ['wrong','invalid'].includes(r.state));
      form.dataset.grade = complete ? 'correct' : failed ? 'wrong' : '';
      if (partLink) partLink.dataset.grade = form.dataset.grade;
      showSolution(explicit || complete);
    }
    function update(event) {
      remember(form);
      if (event?.target !== note) { explicit = false; gradeView(); }
      persist();
    }
    function select(index, focus=false) {
      const attempt = attempts[index];
      if (!attempt) return;
      active = index;
      for (const button of tabs.children) {
        const chosen = Number(button.dataset.index) === index;
        button.setAttribute('aria-selected',String(chosen));
        button.tabIndex = chosen ? 0 : -1;
        if (chosen) {
          panel.setAttribute('aria-labelledby',button.id);
          if (focus) button.focus();
        }
      }
      panel.replaceChildren();
      attempt.results.forEach((r,i) => {
        if (r.state === 'blank') return;
        const f = fields[i], row = document.createElement('div');
        row.className = 'submitted';
        row.dataset.result = r.state;
        authored(text(row,'strong',''),f.label,templates);
        describe(row,attempt.answers[f.id],f,templates);
        text(row,'b',labels[r.state],'mark');
        if (r.message) authored(text(row,'div','','diagnostic'),r.message,templates);
        panel.append(row);
      });
      if (attempt.note) text(panel,'p',attempt.note);
    }
    function showAttempts() {
      tabs.replaceChildren();
      history.hidden = !attempts.length;
      panel.id = form.id+'-answers';
      for (let i=attempts.length-1; i>=0; --i) {
        const tab = text(tabs,'button',String(i+1));
        tab.id = form.id+'-attempt-'+i;
        tab.type = 'button';
        tab.dataset.index = i;
        tab.setAttribute('role','tab');
        tab.setAttribute('aria-label','Attempt '+(i+1));
        tab.setAttribute('aria-controls',panel.id);
        tab.onclick = () => select(i);
      }
      if (attempts.length) select(attempts.length-1);
    }
    tabs.onkeydown = e => {
      const count = attempts.length;
      const to = {ArrowLeft:(active+1)%count, ArrowRight:(active+count-1)%count, Home:count-1, End:0};
      if (Object.hasOwn(to,e.key)) { e.preventDefault(); select(to[e.key],true); }
    };
    reveal.onclick = () => {
      explicit = solution.hidden;
      showSolution(explicit);
      persist();
    };
    form.onsubmit = e => {
      e.preventDefault();
      const answers = collect();
      const results = fields.map(f => CourseMath.check(f,answers[f.id]));
      if (results.every(r => r.state === 'blank')) {
        q('input,select,textarea',form).focus();
        return;
      }
      attempts.push(structuredClone({answers,results,note:note?.value || ''}));
      explicit = false;
      remember(form);
      persist();
      showAttempts();
      history.open = true;
      gradeView();
    };
    form.addEventListener('input',update);
    form.addEventListener('focusin',() => remember(form));
    form.addEventListener('unfold',() => { form.hidden = false; });
    function restore() {
      const saved = read(key,{});
      fields.forEach((f,i) => editors[i].set(saved.answers?.[f.id]));
      if (note) note.value = saved.note || '';
      attempts = saved.attempts || [];
      explicit = Boolean(saved.explicit);
      showAttempts();
      gradeView();
    }
    if (slide.hasAttribute('data-guided') && form !== q('form',slide)) {
      form.hidden = form.previousElementSibling?.querySelector('.solution')?.hidden ?? true;
    }
    restore();
    const earlier = q('.previous',form);
    for (const old of versions(root).filter(k => k !== key)) {
      const saved = read(old,{});
      if (!saved.answers) continue;
      earlier.hidden = false;
      for (const [label, answer] of Object.entries(saved.answers)) {
        const line = text(q('div',earlier),'p',label+' · ');
        describe(line,answer);
      }
      if (saved.note) text(q('div',earlier),'p',saved.note);
    }
    addEventListener('storage',e => {
      if (e.key === prefix+key && !form.contains(document.activeElement)) restore();
    });
  }
})();
