(() => {
  const layout = document.querySelector('.story-layout');
  const controls = layout.querySelector('.shop-controls');
  const buttons = [...controls.querySelectorAll('button')];
  const chapters = layout.querySelectorAll('article');
  const scenes = layout.querySelectorAll('.scene');
  const status = layout.querySelector('[role=status]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  function select(index, announce = true) {
    layout.dataset.stage = index;
    buttons.forEach((button, i) => {
      button.setAttribute('aria-pressed', i === index);
      chapters[i].hidden = scenes[i].hidden = i !== index;
    });
    if (announce) {
      const caption = scenes[index].innerText;
      status.textContent = chapters[index].querySelector('.shop-query').textContent + ' ' + caption;
      if (!reduced.matches && scenes[index].animate) {
        scenes[index].animate([
          {opacity:0, transform:'translateY(6px) scale(.96)'},
          {opacity:1, transform:'none'}
        ], {duration:400, easing:'cubic-bezier(.23,1,.32,1)'});
      }
    }
  }
  buttons.forEach((button, i) => {
    button.addEventListener('click', () => select(i));
    button.addEventListener('keydown', event => {
      const next = {Home:0, End:2, ArrowRight:(i+1)%3, ArrowLeft:(i+2)%3}[event.key];
      if (typeof next !== 'number') return;
      event.preventDefault();
      buttons[next].focus({preventScroll:true});
      select(next);
    });
  });
  select(0, false);
  controls.hidden = false;
})();
