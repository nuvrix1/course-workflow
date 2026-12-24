/* Static exercise markup, shared by the reader and printable worksheets. */
const assert = require('node:assert/strict');

module.exports = ({ escape, rich, review }) => {
    function question(n, q, key, ref, illustration='', part=0, reasoning='') {
        const choice = Array.isArray(q.choices);
        const tolerance = q.tolerance ?? Math.max(.001, Math.abs(q.answer)*.005);
        const answer = choice ? rich(q.choices[q.answer]) :
            escape((Number(q.answer.toPrecision(7)) + ' ' + q.unit).trim());
        const explanation = rich(choice ? q.feedback[q.answer] : q.feedback);
        const retry = rich(q.retry || 'Incorrect. Try again.');
        const prompts = (q.mistakes || []).map(({value, prompt}) => {
            assert(Number.isFinite(value) && prompt, 'Invalid retry prompt in ' + key);
            if (choice) assert(Number.isInteger(value) && q.choices[value], 'Unknown choice in ' + key);
            assert(Math.abs(value - q.answer) > (choice ? 0 : 2*tolerance), 'Retry overlaps answer in ' + key);
            return `<template data-retry="${value}">${rich(prompt)}</template>`;
        }).join('');
        const guidance = prompts ?
            `<span class="guidance"></span><template class="retry">${retry}</template>${prompts}` : retry;
        const fields = choice ? q.choices.map((c,i) => `<label class="choice">
<input type="radio" name="answer" value="${i}" required><span>${rich(c)}</span></label>
<template data-error="${i}">${rich(q.feedback[i])}</template>`).join('\n') :
            `<label class="number"><input aria-labelledby="p-${key} label-${key}" name="answer" type="text" required maxlength="512" autocomplete="off" autocapitalize="off" spellcheck="false">
<span id="label-${key}">${escape(q.unit)}</span></label>`;
        return `<form class="exercise${part || key==='try' ? ' part' : ''}" id="${key}" tabindex="-1" data-correct="${q.answer}" data-tolerance="${tolerance}">
<fieldset><legend id="p-${key}">${part ? part+') ' : ''}${rich(q.prompt)}</legend>
${illustration}${fields}</fieldset>
${reasoning}
<div class="actions"><button type="submit">Submit</button>
<button type="button" data-hint aria-controls="hint-${key}" aria-expanded="false">Hint</button></div>
<div class="hint" id="hint-${key}" hidden>${rich(q.hint)}${review(n,ref)}</div>
<div class="feedback" hidden>
<div class="invalid" role="alert" hidden></div>
<details open class="attempts" hidden>
<summary><span>Your submissions</span></summary>
<div class="records">
<div class="tabs"><b>Your submissions:</b> <div role="tablist" aria-label="Your submissions"></div></div>
<div role="tabpanel" tabindex="0" id="record-${key}">
<div class="submitted"><b>Submitted:</b> <time></time></div>
<div class="response"><b>Feedback:</b> <div>
<div class="incorrect">${guidance} <button type="button" data-solution aria-controls="solution-${key}" aria-expanded="false">Show solution</button></div>
<div class="solution" id="solution-${key}" hidden><div class="mistake"></div><b>${answer}</b>${explanation}</div>
</div></div></div></div></details></div>
<div class="answer-key" hidden><b>${answer}</b> ${explanation}</div></form>`;
    }

    function scenario(n, s, key, fig) {
        const reasoning = s.reasoning ? `<details class="reasoning"><summary>Reasoning (optional)</summary>
<label>${rich(s.reasoning)}<textarea rows="3" id="reason-${key}" maxlength="3000"></textarea></label></details>` : '';
        const links = s.parts.map((_,i) =>
            `<a href="#${key}-${i+1}" aria-label="Part ${i+1}">${i+1}</a>`).join('');
        const questions = s.parts.map((q,i) => question(n, q, key+'-'+(i+1),
            Array.isArray(s.slide) ? s.slide[i] : s.slide, '', i+1, i ? '' : reasoning));
        return `<nav class="parts" aria-label="Question parts">${links}</nav>
<p class="scenario">${rich(s.prompt)}</p>${fig}${questions.join('\n')}`;
    }

    return {question, scenario};
};
