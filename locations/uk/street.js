(() => {
  const section = document.getElementById('biscuit-tin');
  const picker = section.querySelector('[role=group]');
  const buttons = [...picker.querySelectorAll('button')];
  const status = section.querySelector('[role=status]');
  function select(current, announce) {
    section.dataset.journey = current.getAttribute('aria-controls');
    for (const button of buttons) {
      const active = button === current;
      button.setAttribute('aria-pressed', String(active));
      document.getElementById(button.getAttribute('aria-controls')).hidden = !active;
    }
    if (announce) status.textContent = current.textContent + ' — ' +
      document.getElementById(section.dataset.journey).querySelector('blockquote').textContent;
  }
  buttons.forEach(button => button.addEventListener('click', () => select(button, true)));
  select(buttons[0], false);
  picker.hidden = false;
})();
