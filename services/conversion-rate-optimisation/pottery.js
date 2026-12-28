(() => {
  const desk = document.querySelector('[data-workshop]');
  const checks = [...desk.querySelectorAll('input')];
  const status = desk.querySelector('[role=status]');
  function apply(check) {
    const [row, note] = check.getAttribute('aria-controls').split(' ').map(id => document.getElementById(id));
    row.firstElementChild.hidden = check.checked;
    row.lastElementChild.hidden = !check.checked;
    note.open = check.checked;
    return row.querySelector(':not([hidden])').innerText;
  }
  checks.forEach(check => {
    check.checked = false;
    check.addEventListener('change', () => {
      status.textContent = apply(check);
    });
  });
  function setAll(enabled) {
    checks.forEach(check => {
      check.checked = enabled;
      apply(check);
    });
    status.textContent = enabled ? 'All three changes shown.' : 'Original ticket restored.';
  }
  desk.querySelector('[data-all]').onclick = () => setAll(true);
  desk.querySelector('[data-reset]').onclick = () => setAll(false);
  desk.hidden = false;
})();
