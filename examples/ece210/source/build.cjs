/* Regenerate static pages from the editable lessons, diagrams and captions. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const katex = require('katex');
const root = path.join(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name), 'utf8');
const data = name => JSON.parse(read('source/' + name + '.json'));
const write = (name, html) => fs.writeFileSync(path.join(root, name), html + '\n');
const units = data('units'), films = data('films'), boards = data('boards/formulas');
const equations = data('equations');
const groups = [
    ['Circuit Analysis', 1, 3], ['Circuit Dynamics and AC', 4, 7],
    ['Fourier Analysis and Signals', 8, 10], ['Linear Systems and Sampling', 11, 12],
    ['Laplace Analysis and Feedback', 13, 14]
];
const two = n => String(n).padStart(2, '0');
const uid = n => 'u' + two(n);
const stamp = ms => Math.floor(ms/60000) + ':' + two(Math.floor(ms/1000)%60);
const escape = s => String(s).replace(/[&<>"']/g, c => ({
    '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'
})[c]);
const tex = expr => katex.renderToString(expr, {output:'mathml', trust:false, throwOnError:true});
function formula(label, map) {
    if (!map[label]) return escape(label);
    return map[label].split('\\qquad').map(part => tex('\\displaystyle ' + part.trim())).join(' ');
}
function rich(text) {
    const bits = text.split('$');
    assert(bits.length % 2, 'Unclosed math expression in ' + text);
    return bits.map((s, i) => i%2 ? tex(s) : escape(s)).join('');
}

function page(unit, body) {
    const prefix = unit ? '../' : '';
    const title = unit ? escape(unit.title) + ' · ECE 210' : 'ECE 210 · Circuits and Signals';
    const scripts = unit ? ['numbers', 'viz', 'signals', 'demonstrations', 'player', 'practice', 'reader'] : ['reader'];
    const styles = unit ? ['course','demos','player','practice'] : ['course'];
    return `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
${styles.map(name => `<link rel="stylesheet" href="${prefix}assets/${name}.css">`).join('\n')}
${scripts.map(name => `<script defer src="${prefix}assets/${name}.js"></script>`).join('\n')}
</head><body data-unit="${unit ? uid(unit.number) : ''}">
<a class="skip" href="#main">Skip to content</a>
${body}
<footer class="wrap"><span><a href="${prefix}index.html">ECE 210 · Circuits and Signals</a> · Independent study edition</span>
<span>No university affiliation or endorsement</span>
<span><a href="${prefix}LICENSE-content.txt">Lessons · CC BY 4.0</a> &nbsp; <a href="${prefix}LICENSE">Code · MIT</a></span></footer>
</body></html>`;
}

const recordings = new Set();
function clipKey(n, id) {
    const suffix = {'1':'-overview','3':'','5':'-summary'}[id] ?? '-' + id;
    return uid(n) + suffix;
}
function clip(n, id) {
    const key = clipKey(n, id);
    assert(!recordings.has(key), 'Repeated clip ' + key);
    recordings.add(key);
    const {title,cues} = films[key];
    const {duration_ms,stages} = data('timings/' + key);
    assert.equal(stages.length, cues.length);
    assert(fs.statSync(path.join(root,'media',key+'.mp4')).size > 0);
    const captions = read('media/' + key + '.vtt');
    assert(captions.startsWith('WEBVTT'));
    const transcript = cues.map((cue, i) => {
        const t = stages[i];
        return `<li data-ms="${t.start_ms}" data-stop="${t.end_ms-650}">
<button class="seek" type="button" aria-label="Seek to ${stamp(t.start_ms)}, ${escape(cue.label)}">${stamp(t.start_ms)}</button>
<div><strong>${escape(cue.label)}</strong><div class="math">${formula(cue.board,boards)}</div>
<p>${escape(cue.lines.join(' '))}</p></div></li>`;
    }).join('\n');
    const notes = units[n-1].topics[id];
    return {id:'slide-'+id, key, title, body:`
<div class="film">
<video controls playsinline preload="none" width="960" height="720" data-file="../media/${key}.mp4" poster="../assets/boards/${key}-start.webp" aria-label="${escape(title)}"></video>
<template class="vtt">${escape(captions)}</template>
</div>
<img class="board" src="../assets/boards/${key}-end.webp" width="960" height="720" alt="${escape(title)}" loading="lazy">`,
        tools:`<div class="tools"><label><input type="checkbox" class="pause"> Pause after each idea</label></div>
<details class="transcript"><summary>Transcript</summary>
${notes ? `<a href="#topic-${notes}">Related notes</a>` : ''}
<ol>${transcript}</ol></details>`};
}

function review(n, ref) {
    if (!ref) return '';
    const target = typeof ref === 'string' ? ref : ref.slide;
    let id = target;
    if (target.includes('/')) {
        const [other, slide] = target.split('/');
        n = Number(other);
        id = slide;
    }
    const key = clipKey(n,id);
    const {title,cues} = films[key];
    let ms = 0;
    if (ref.cue) {
        const matches = cues.map(c => c.label).filter(label => label === ref.cue);
        assert.equal(matches.length, 1, key+' / '+ref.cue);
        ms = data('timings/'+key).stages[cues.findIndex(c => c.label === ref.cue)].start_ms;
    }
    const url = uid(n) + '.html';
    return `<div class="reviews"><a href="${url}?at=${ms/1000}#slide-${id}">${stamp(ms)} · ${escape(ref.cue || title)}</a>
<a href="${url}#topic-${units[n-1].topics[id]}">Unit ${n} notes</a></div>`;
}

function art(name, optional=false) {
    const file = 'assets/figures/' + name + '.svg';
    if (optional && !fs.existsSync(path.join(root,file))) return '';
    const description = read(file).match(/<desc[^>]*>([^<]+)<\/desc>/)[1];
    return `<img class="figure" src="../${file}" alt="${description.replaceAll('"','&quot;')}" loading="lazy">`;
}
const {question, scenario} = require('./questions.cjs')({escape, rich, review});

const stages = {notes:'topic-1', prelecture:'slide-start', checkpoint:'check-1', homework:'challenge'};
const label = key => key[0].toUpperCase() + key.slice(1);
function stageLinks(path, names) {
    return names.map(k => `<a data-to="${k}" href="${path}#${stages[k]}">${label(k)}</a>`);
}
const activities = ['prelecture','checkpoint','homework'];

function switcher(n) {
    const jump = groups.map(([name,first,last]) => {
        const rows = units.slice(first-1,last).map(u => {
            const path = n === u.number ? '' : uid(u.number)+'.html';
            return `<div><b>Unit ${u.number}</b> ${stageLinks(path,activities).join(' / ')}</div>`;
        });
        return `<section><h2>${name}</h2>${rows.join('\n')}</section>`;
    });
    return `<div class="top">
<nav class="switch" aria-label="Unit activities">
<div class="stages"><a class="outline" href="../index.html#${uid(n)}">Unit ${n}</a>
${stageLinks('',Object.keys(stages)).join(' / ')}</div>
<button type="button" aria-label="Assignments" aria-expanded="false" aria-controls="assignments"></button>
<div id="assignments" hidden><a href="../index.html">Home</a>
<a class="print-link" href="#print-prelecture">Print Assignment View</a>
${jump.join('\n')}</div>
</nav>
<button class="menu" type="button" aria-expanded="false" aria-controls="topics">Menu</button></div>`;
}

function sequence(n, stage, slides, i) {
    if (stage === 'notes') return '';
    const challenge = slides[i].id==='challenge';
    if (stage === 'homework' && !challenge) {
        const links = ['Worked example','Guided practice','Challenge'].map((name,j) =>
            i === j ? '' : `<a href="#${slides[j].id}">${name}</a>`);
        return `<nav class="practice-links" aria-label="Practice">${links.join('')}</nav>`;
    }
    const lesson = stage==='prelecture';
    const nextStage = lesson ? 'checkpoint' : 'homework';
    let href = '#' + (slides[i+1]?.id || stages[nextStage]);
    let text = slides[i+1] ? 'Next' : label(nextStage);
    if (challenge) {
        href = n<units.length ? uid(n+1)+'.html' : '../index.html';
        text = n<units.length ? 'Unit '+(n+1) : 'Home';
    }
    const position = challenge ? 'Challenge' : (lesson ? 'Slide ' : 'Problem ') + (i+1);
    return `<nav class="step" aria-label="Sequence">
<span>${position} <b>${escape(slides[i].name)}</b></span>
${i && !challenge ? `<a class="prev" href="#${slides[i-1].id}">Prev</a>` : '<button type="button" class="prev" disabled>Prev</button>'}
<a class="next" href="${href}">${text}</a></nav>` + (challenge ?
        `<nav class="worksheet" aria-label="Print problem"><a id="worksheet" href="#worksheet">Worksheet</a> · <a id="worked-solution" href="#worked-solution">Worked solution</a></nav>` : '');
}

function contents(stage, slides) {
    const list = stage === 'prelecture';
    const items = slides.map((s,i) => {
        let lead;
        if (list) {
            const mark = s.key ? `<img width="50" height="38" src="../assets/boards/${s.key}-start.webp" alt="">` :
                '<span class="question-mark" aria-hidden="true">Q</span>';
            lead = `<span class="thumb">${mark}</span>`;
        } else {
            const tag = stage === 'checkpoint' ? 'Problem '+(i+1) : ['Worked Example','Guided Practice','Challenge'][i];
            lead = `<span>${tag}</span>`;
        }
        return `<a href="#${s.id}">${lead}<b>${escape(s.name)}</b></a>`;
    });
    return `<div data-list="${stage}">
${list ? '' : `<a class="print-link" href="#print-${stage}">Print Assignment View</a>`}
<div class="items">${items.join('\n')}</div></div>`;
}

function unitPage(u) {
    const n = u.number;
    let quiz = 0;
    const lessons = u.order.map(id => {
        const q = u.questions[id];
        if (!q) return clip(n, id);
        const title = 'Question ' + (++quiz);
        return {id:'slide-'+id, title, body:question(n,q,'q-'+id,q.review,art(uid(n)+'-question-'+id,true))};
    });
    const checks = u.checks.map((s, i) => {
        const id = 'check-' + (i+1);
        const pict = art('cp'+two(n)+(i ? '-'+(i+1) : ''));
        return {id, title:s.title, body:scenario(n,s,id,pict)};
    });
    const practice = [clip(n,'worked'),
        {id:'guided',title:u.guided.title,body:scenario(n,u.guided,'step',art(uid(n)+'-question-guided',true))},
        {id:'challenge',title:u.challenge.title,body:question(n,u.challenge,'try',u.challenge.review)}];
    const notes = u.notes.map((s,i) => ({
        id:'topic-'+(i+1),title:s.title, body:`<p>${rich(s.body)}</p>
${s.formula ? `<div class="math note">${formula(s.formula,equations)}</div>` : ''}
${s.example ? `<p class="example">${rich(s.example)}</p>` : ''}
${s.demo ? `<div data-demonstration="${s.demo}"></div>` : ''}`
    }));
    const sections = {prelecture:lessons, checkpoint:checks, homework:practice, notes};
    const content = Object.entries(sections).map(([stage,slides]) => {
        const entries = slides.map((s,i) => {
            s.name = s.id==='slide-start' ? 'Overview' : s.id==='slide-recap' ? 'Summary' : s.title;
            const question = stage==='prelecture' && !s.key;
            const step = sequence(n,stage,slides,i);
            return `<article id="${s.id}" tabindex="-1" data-stage="${stage}" data-title="${escape(s.title)}">
<h2><span>${question ? 'Question' : escape(s.name)}</span></h2>
${s.body}
${stage==='homework' ? (s.tools || '') + step : step + (s.tools || '')}</article>`;
        });
        return `<div id="print-${stage}" class="activity">${entries.join('\n')}</div>`;
    });
    const nav = activities.map(k => contents(k,sections[k])).join('\n');
    return page(u,`<div class="reader wrap"><main id="main" tabindex="-1">
${switcher(n)}
<div id="print-tools" hidden><a id="return" href="#slide-start">Return to activity</a>
<label><input type="checkbox" id="answers"> Include answers</label><button type="button" id="print">Print</button></div>
<h1><span class="badge">Prelecture</span><i>${escape(u.title)}</i></h1>
<a id="back" href="#slide-start" hidden>Back to prelecture</a>
<a id="review-return" hidden>Return to question</a>
${content.join('\n')}</main>
<nav id="topics" aria-labelledby="topics-title"><div class="heading">
<h2 id="topics-title">List of Slides</h2><button class="dismiss" type="button" aria-label="Close menu">×</button></div>
${nav}</nav></div>
<dialog id="zoom" aria-label="Enlarged diagram"><button class="dismiss" type="button" aria-label="Close diagram">×</button>
<img alt=""></dialog>`);
}

function home() {
    const descriptions = {
        prelecture: 'Watch the animations and make predictions',
        checkpoint: 'Test your reasoning and review feedback',
        homework: 'Solve a challenge with optional hints',
        notes: 'Review formulas and examples'
    };
    const contents = groups.map(([name,first,last]) => {
        const rows = units.slice(first-1,last).map(u => {
            const id=uid(u.number), link='pages/'+id+'.html';
            const choices = Object.entries(descriptions).map(([key, text]) =>
                `<a data-to="${key}" href="${link}#${stages[key]}"><strong>${label(key)}</strong> <span>${text}</span></a>`);
            return `<details id="${id}"${u.number===1?' open':''}>
<summary class="unit">${u.number}. ${escape(u.title)}</summary>
<nav aria-label="Unit ${u.number}">${choices.join('\n')}</nav></details>`;
        }).join('\n');
        return `<details${first===1?' open':''}><summary>${name}</summary><div>${rows}</div></details>`;
    }).join('\n');
    return page(null,`<main class="wrap home" id="main" tabindex="-1">
<h1>ECE 210 · Circuits and Signals</h1>
<p class="study-notice">An independently authored study resource for ECE 210 at the University of Illinois Urbana-Champaign (UIUC).</p>
<div class="toolbar"><button type="button" id="expand">Expand sections</button><button type="button" id="close">Collapse sections</button>
<a class="continue" hidden></a></div>
<div id="catalog">${contents}</div></main>`);
}

fs.mkdirSync(path.join(root, 'pages'), {recursive:true});
units.forEach((u,i) => {
    assert.equal(u.number,i+1);
    write('pages/'+uid(u.number)+'.html',unitPage(u));
});
assert.equal(recordings.size,Object.keys(films).length);
write('index.html',home());
console.log(`Built ${units.length} units with ${recordings.size} board animations.`);
