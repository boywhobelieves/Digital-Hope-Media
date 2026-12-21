(() => {
  for (const group of document.querySelectorAll('[data-local]')) {
    const bar = group.querySelector('.local-choices');
    const buttons = [...bar.querySelectorAll('button')];
    const panels = group.querySelectorAll('article');
    const status = group.querySelector('[role=status]');
    function choose(index) {
      group.dataset.step = index;
      buttons.forEach((button, i) => {
        button.setAttribute('aria-pressed', i === index);
        panels[i].hidden = i !== index;
      });
      status.textContent = buttons[index].textContent;
    }
    buttons.forEach((button,i) => {
      button.addEventListener('click', () => choose(i));
      button.addEventListener('keydown', e => {
        const last = buttons.length - 1;
        const next = {Home:0, End:last, ArrowLeft:i ? i-1 : last, ArrowRight:i===last ? 0 : i+1}[e.key];
        if (typeof next !== 'number') return;
        e.preventDefault();
        buttons[next].focus({preventScroll:true});
        choose(next);
      });
    });
    choose(0);
    bar.hidden = false;
  }
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('in-view');
      observer.disconnect();
    }, {threshold:.18});
    observer.observe(document.querySelector('.discovery'));
  }
})();
