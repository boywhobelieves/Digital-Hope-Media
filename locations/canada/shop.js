(() => {
  const demo = document.getElementById('pickup-demo');
  const steps = [...demo.querySelectorAll('.steps button')];
  const languages = [...demo.querySelectorAll('.languages button')];
  const status = demo.querySelector('[role=status]');
  let stage = steps[0];
  let language = languages[0];

  function render(announce) {
    const id = stage.getAttribute('aria-controls');
    demo.dataset.stage = id.slice('sample-'.length);
    for (const step of steps) {
      step.setAttribute('aria-pressed', String(step === stage));
      document.getElementById(step.getAttribute('aria-controls')).hidden = step !== stage;
    }
    for (const option of languages) {
      option.setAttribute('aria-pressed', String(option === language));
    }
    demo.querySelectorAll('blockquote').forEach(sample => {
      sample.hidden = sample.lang !== language.lang;
    });
    if (announce) {
      const chosen = document.createElement('span');
      chosen.lang = language.lang;
      chosen.textContent = language.textContent;
      status.replaceChildren(stage.textContent + ' · ', chosen);
    }
  }
  steps.forEach(button => button.addEventListener('click', () => {
    stage = button;
    render(true);
  }));
  languages.forEach(button => button.addEventListener('click', () => {
    language = button;
    render(true);
  }));
  render(false);
  demo.querySelector('.shop-tools').hidden = false;
  demo.querySelector('.shop-intro [hidden]').hidden = false;
})();
