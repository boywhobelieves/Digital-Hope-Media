(() => {
  const lab = document.querySelector('#reach');
  const buttons = [...lab.querySelectorAll('button[data-scene]')];
  const panels = [...lab.querySelectorAll('[data-example]')];
  function choose(key, announce) {
    lab.dataset.mode = key;
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.scene === key)));
    panels.forEach(panel => {
      panel.hidden = panel.dataset.example !== key;
      if (!panel.hidden && announce) lab.querySelector('[role=status]').textContent = panel.querySelector('h3').textContent;
    });
  }
  buttons.forEach(button => button.addEventListener('click', () => choose(button.dataset.scene, true)));
  choose('city', false);
  lab.querySelector('[role=group]').hidden = false;
})();
