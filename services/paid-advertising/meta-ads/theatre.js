(() => {
  const studio = document.querySelector('#creative-studio');
  const stage = studio.querySelector('.lamp-frame');
  const opening = studio.querySelector('.opening');
  const notes = studio.querySelector('.director');
  const status = studio.querySelector('.combination');
  const selected = {};
  const motion = matchMedia('(prefers-reduced-motion: no-preference)');

  for (const group of studio.querySelectorAll('[data-options]')) {
    const key = group.dataset.options;
    const controls = group.querySelector('[role=group]');
    const options = [...controls.children];
    const list = group.querySelector('ul');
    function select(index) {
      if (selected[key] === options[index].textContent) return;
      selected[key] = options[index].textContent;
      options.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
      const [line, reason] = list.children[index].querySelectorAll('p');
      if (key === 'hook') {
        opening.textContent = line.textContent;
        notes.firstElementChild.textContent = reason.textContent;
        if (!opening.hidden && motion.matches) {
          opening.animate([{opacity:.4, transform:'translateY(5px)'}, {opacity:1, transform:'none'}], {duration:260});
        }
      } else {
        stage.classList.toggle('close-shot', index === 1);
        stage.querySelector('img').alt = line.textContent;
        notes.lastElementChild.textContent = line.textContent + ' ' + reason.textContent;
      }
      if (selected.shot) status.textContent = selected.hook + ' · ' + selected.shot;
    }
    options.forEach((button, i) => button.addEventListener('click', () => select(i)));
    select(0);
    list.hidden = true;
    controls.hidden = false;
  }
  studio.classList.add('interactive');
  opening.hidden = notes.hidden = false;
})();
