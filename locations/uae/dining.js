(() => {
  const demo = document.getElementById('table-demo');
  const controls = demo.querySelector('.choices-dining');
  const buttons = [...controls.querySelectorAll('button')];
  const status = demo.querySelector('[role=status]');
  let stage = buttons[0];

  function update(announce) {
    const guests = controls.querySelector('input:checked').value;
    const id = stage.getAttribute('aria-controls');
    demo.dataset.scene = id.slice('venue-'.length);
    for (const button of buttons) {
      const current = button === stage;
      button.setAttribute('aria-pressed', String(current));
      document.getElementById(button.getAttribute('aria-controls')).hidden = !current;
    }
    for (const row of demo.querySelectorAll('[data-party]')) {
      row.hidden = row.dataset.party !== guests;
    }
    if (announce) {
      const summary = demo.querySelector('.price-slip [data-party]:not([hidden])');
      status.textContent = stage.textContent + '. ' + (id === 'venue-ad'
        ? guests + ' guests selected.' : summary.firstElementChild.textContent + '. ' + summary.lastChild.textContent);
    }
  }
  buttons.forEach(button => button.addEventListener('click', () => {
    stage = button;
    update(true);
  }));
  controls.addEventListener('change', () => update(true));
  update(false);
  controls.hidden = false;
})();
