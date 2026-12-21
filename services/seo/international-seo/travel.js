(() => {
  const lab = document.querySelector('#luggage-lab');
  const group = lab.querySelector('[role=group]');
  const buttons = Array.from(group.querySelectorAll('button'));
  const tag = lab.querySelector('.suitcase b');
  const status = lab.querySelector('[role=status]');

  function choose(button) {
    lab.dataset.market = button.dataset.code;
    tag.textContent = button.dataset.code;
    for (const control of buttons) {
      control.setAttribute('aria-pressed', String(control === button));
      document.getElementById(control.getAttribute('aria-controls')).classList.toggle('current', control === button);
    }
    status.textContent = button.textContent;
  }

  buttons.forEach((button, i) => {
    button.addEventListener('click', () => choose(button));
    button.addEventListener('keydown', event => {
      const count = buttons.length;
      const next = { Home: 0, End: count - 1, ArrowLeft: (i + count - 1) % count, ArrowRight: (i + 1) % count }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      buttons[next].focus();
      choose(buttons[next]);
    });
  });
  choose(buttons[0]);
  group.hidden = false;
})();
