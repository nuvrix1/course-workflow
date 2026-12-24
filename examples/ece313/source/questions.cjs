/* Static exercise markup, shared by the reader and printable worksheets. */
module.exports = ({escape, rich, review, art, experiment}) => {
    // A hint can lead to a shorter follow-up that depends on the student's choice.
    function probe(p) {
        const choices = p.options.map(([option]) =>
            `<button type="button" aria-pressed="false">${rich(option)}</button>`);
        const replies = p.options.map(([,response],i) =>
            `<div class="reply" hidden>${rich(response)}${p.details?.[i] ? probe(p.details[i]) : ''}</div>`);
        const body = `<div class="probe">${p.demo ? experiment(p.demo) : ''}${art(p.diagram)}
<p>${rich(p.prompt)}</p><div class="options">${choices.join('')}</div>${replies.join('')}</div>`;
        return p.title ? `<details class="explore"><summary>${escape(p.title)}</summary>${body}</details>` : body;
    }

    function question(q, key, part=0) {
        const choice = Array.isArray(q.choices);
        const tolerance = q.tolerance ?? 0;
        const label = rich(q.unit || '');
        const numeric = Number(q.answer.toPrecision(10));
        const answer = choice ? rich(q.choices[q.answer]) : !label ? numeric :
            key.startsWith('try-') ? numeric+' '+label : label+' = '+numeric;
        const explanation = rich(choice ? q.feedback[q.answer] : q.feedback);
        const reasoning = q.reasoning ? `<details class="reasoning"><summary>Reasoning (optional)</summary>
<label>${rich(q.reasoning)}<textarea rows="3" id="reason-${key}" maxlength="3000"></textarea></label></details>` : '';
        const guidance = (q.mistakes || []).map(m =>
            `<template data-value="${m.value}" data-radius="${m.radius}">${rich(m.prompt)}</template>`).join('');
        const help = [q.probe, ...(q.checks || [])].filter(Boolean).map(probe).join('\n');
        const fields = choice ? q.choices.map((c,i) => `<label class="choice">
<input type="radio" name="answer" value="${i}" required><span>${rich(c)}</span></label>
<template data-error="${i}">${rich(q.feedback[i])}</template>`).join('\n') :
            `<label class="number"><input aria-labelledby="p-${key} label-${key}" name="answer" type="text" required maxlength="512" autocomplete="off" autocapitalize="off" spellcheck="false">
<span id="label-${key}">${label}</span></label>`;
        return `<form class="exercise${part ? ' part' : ''}" id="${key}" tabindex="-1" data-correct="${q.answer}" data-tolerance="${tolerance}">
<fieldset><legend id="p-${key}">${part ? part+') ' : ''}${rich(q.prompt)}</legend>
${art(q.diagram)}${fields}</fieldset>
${reasoning}${guidance}<template class="retry">${rich(q.retry || "Incorrect. Try again.")}</template>
<div class="actions"><button type="submit">Submit</button>
<button type="button" data-hint aria-controls="hint-${key}" aria-expanded="false">Hint</button></div>
<div class="hint" id="hint-${key}" hidden>${rich(q.hint)}${review(q.review)}${help}</div>
<div class="feedback" hidden>
<div class="invalid" role="alert" hidden></div>
<details open class="attempts" hidden>
<summary><span>Your submissions</span></summary>
<div class="records">
<div class="tabs"><b>Your submissions:</b> <div role="tablist" aria-label="Your submissions"></div></div>
<div role="tabpanel" tabindex="0" id="record-${key}">
<div class="submitted"><b>Submitted:</b> <time></time></div>
<div class="response"><b>Feedback:</b> <div>
<div class="incorrect"><span class="guidance">Incorrect. Try again.</span> <button type="button" data-solution aria-controls="solution-${key}" aria-expanded="false">Show solution</button></div>
<div class="solution" id="solution-${key}" hidden><div class="mistake"></div><b>${answer}</b>${explanation}</div>
</div></div></div></div></details></div>
<div class="answer-key" hidden><b>${answer}</b> ${explanation}</div></form>`;
    }

    function scenario(s, key) {
        const links = s.parts.map((_,i) =>
            `<a href="#${key}-${i+1}" aria-label="Part ${i+1}">${i+1}</a>`).join('');
        const questions = s.parts.map((q,i) => question(q, key+'-'+(i+1), i+1));
        const table = s.normal_table ? `<details class="explore"><summary>Standard normal probabilities</summary>
${experiment('normal')}</details>` : '';
        return `<nav class="parts" aria-label="Question parts">${links}</nav>
<p class="scenario">${rich(s.prompt)}</p>${art(s.diagram)}${table}${questions.join('\n')}`;
    }
    return {question, scenario};
};
