(() => {
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const demo = document.querySelector('.demo');
  const options = [...demo.querySelectorAll('li')];
  const live = demo.querySelector('.demo-live');
  const buttons = [...live.querySelectorAll('.selectors button')];
  const text = live.querySelector('.query span');
  let current = 0, timer;
  function select(index) {
    clearInterval(timer);
    current = index;
    const item = options[index];
    const label = item.querySelector('b').textContent;
    const question = item.querySelector('span').textContent;
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
    live.querySelector('strong').textContent = label;
    live.querySelector('.spoken').textContent = label + '. ' + question;
    live.querySelector('.hints').replaceChildren(...[...item.querySelectorAll('i')].map(hint => {
      const chip = document.createElement('span');
      chip.textContent = hint.textContent;
      return chip;
    }));
    text.textContent = question;
    if (!motion.matches) {
      let i = 1;
      timer = setInterval(() => {
        text.textContent = question.slice(0, i++);
        if (i > question.length) clearInterval(timer);
      }, 32);
    }
  }
  buttons.forEach((button,i) => button.onclick = () => select(i));
  live.querySelector('.query button').onclick = () => select((current + 1) % options.length);
  demo.querySelector('ol').hidden = true;
  live.hidden = false;
  const pictures = document.querySelectorAll('.gallery img');
  document.querySelectorAll('.explore details').forEach((item, i) => {
    item.addEventListener('toggle', () => {
      if (item.open) pictures.forEach((pic,j) => pic.classList.toggle('active',i === j));
    });
  });
  function openLinkedService(){
    if(location.hash==='#technical-seo')document.getElementById('technical-seo').open=true;
  }
  openLinkedService();
  addEventListener('hashchange',openLinkedService);
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('visible');
      if (entry.target === demo) select(current);
      observer.unobserve(entry.target);
    }
  }, {threshold:.15});
  document.querySelectorAll('.demo,.ask,.trail').forEach(el => observer.observe(el));
  select(0);
})();
