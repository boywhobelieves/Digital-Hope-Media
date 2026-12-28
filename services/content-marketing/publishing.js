(() => {
  const studio = document.querySelector('#publishing-studio');
  const bar = studio.querySelector('.format-bar');
  const buttons = [...bar.querySelectorAll('button')];
  const samples = buttons.map(button => document.getElementById(button.getAttribute('aria-controls')));
  const status = studio.querySelector('[role=status]');
  function choose(index) {
    samples.forEach((sample, i) => {
      sample.hidden = i !== index;
      buttons[i].setAttribute('aria-pressed', i === index);
    });
    status.textContent = samples[index].querySelector('h3').textContent;
  }
  buttons.forEach((button,i) => button.addEventListener('click', () => choose(i)));
  choose(0);
  bar.hidden = false;
  const print = studio.querySelector('[data-print-brief]');
  print.hidden = false;
  print.addEventListener('click', () => window.print());
})();
