(() => {
  const day = document.getElementById('day-in-business');
  const group = day.querySelector('[role=group]');
  const choices = [...group.querySelectorAll('button')];
  function show(choice, announce) {
    day.dataset.hour = choice.getAttribute('aria-controls');
    for (const button of choices) {
      const active = button === choice;
      button.setAttribute('aria-pressed', String(active));
      const story = document.getElementById(button.getAttribute('aria-controls'));
      story.hidden = !active;
      if (active && announce) day.querySelector('[role=status]').textContent = story.querySelector('h3').textContent;
    }
  }
  choices.forEach(button => button.addEventListener('click', () => show(button, true)));
  show(choices[0], false);
  group.hidden = false;
  day.querySelector('.day-lead [hidden]').hidden = false;
})();
