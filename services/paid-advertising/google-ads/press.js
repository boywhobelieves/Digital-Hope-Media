(() => {
  const game = document.querySelector('.press-game');
  const papers = [...game.querySelectorAll('article')];
  const choices = game.querySelector('.pick-search');
  const pager = game.querySelector('.pager');
  const status = game.querySelector('.press-status');
  const picks = new Map();
  let index = 0;

  function show(announce) {
    const paper = papers[index];
    const answer = picks.get(index);
    const progress = (index + 1) + ' of ' + papers.length;
    pager.querySelector('strong').textContent = progress;
    papers.forEach(item => { item.hidden = item !== paper; });
    // Keep one set of controls in the reading order, before the explanation.
    if (choices.parentElement !== paper) paper.querySelector('.press-proof').after(choices);
    choices.querySelectorAll('[aria-pressed]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.decision === answer));
    });
    paper.querySelector('.your-pick').textContent = 'Your choice — ' + (answer === 'reveal' ? 'Skipped' : answer || '');
    paper.querySelector('.reason').hidden = !answer;
    paper.querySelector('.imprint').hidden = !answer;
    if (announce) {
      status.textContent = progress + '. ' + paper.querySelector('h3').textContent +
        (answer ? '. ' + paper.querySelector('.reason').innerText : '');
    }
  }
  pager.querySelectorAll('button').forEach(button => {
    button.onclick = () => {
      index = (index + Number(button.dataset.step) + papers.length) % papers.length;
      show(true);
    };
  });
  choices.querySelectorAll('button').forEach(button => {
    button.onclick = () => {
      if (button.dataset.decision !== 'reveal' || !picks.has(index)) {
        picks.set(index, button.dataset.decision);
      }
      show(true);
    };
  });
  show(false);
  choices.hidden = pager.hidden = false;
})();
