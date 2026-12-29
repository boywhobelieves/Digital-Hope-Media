(() => {
  const desk = document.getElementById('estimate-desk');
  const controls = [...desk.querySelectorAll('.request button')];
  const replies = [...desk.querySelectorAll('article')];
  const waiting = desk.querySelector('.waiting');
  const status = desk.querySelector('[role=status]');
  const ledger = desk.querySelector('.ledger');
  function route(index, pointer) {
    waiting.hidden = true;
    controls.forEach((button, i) => {
      button.setAttribute('aria-pressed', String(i === index));
      replies[i].hidden = i !== index;
    });
    ledger.style.setProperty('--slot',index);
    ledger.dataset.destination = index;
    status.textContent = replies[index].querySelector('h3').textContent + '. Friday estimate unconfirmed.';
    if (pointer && matchMedia('(max-width: 900px)').matches && ledger.getBoundingClientRect().bottom > innerHeight) {
      ledger.scrollIntoView({block:'nearest',behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});
    }
  }
  controls.forEach((button,i) => {
    button.hidden = false;
    button.addEventListener('click', event => route(i, event.detail > 0));
    replies[i].hidden = true;
  });
  waiting.hidden = false;
  desk.querySelector('.pick-request').hidden = false;
})();
