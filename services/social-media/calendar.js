(() => {
  const calendar = document.querySelector('.bloom-week');
  const status = calendar.querySelector('[role=status]');
  const days = [...calendar.querySelectorAll('.days button')];
  const panels = days.map(button => document.getElementById(button.getAttribute('aria-controls')));
  const frames = [...calendar.querySelectorAll('.reel figure')];
  const [before, after, replay] = calendar.querySelectorAll('.frame-tools button');
  const slides = [...calendar.querySelectorAll('.folio li')];
  const [back, next] = calendar.querySelectorAll('.slide-tools button');
  const vases = [...calendar.querySelectorAll('.vase-picker button')];
  const replies = [...calendar.querySelectorAll('.replies li')];
  const motion = matchMedia('(prefers-reduced-motion: no-preference)');
  let timer;
  let current = 0;

  function display(items, active) {
    items.forEach((el,i) => { el.hidden = i !== active; });
  }
  function select(buttons, active) {
    buttons.forEach((el,i) => el.setAttribute('aria-pressed', i === active));
  }
  function frame(index) {
    clearTimeout(timer);
    select([before,after],index);
    display(frames,index);
    status.textContent = frames[index].textContent;
  }
  function run() {
    frame(0);
    if (motion.matches) timer = setTimeout(() => frame(1), 1550);
    else frame(1);
  }
  before.onclick = () => frame(0);
  after.onclick = () => frame(1);
  replay.onclick = run;
  function slide(index) {
    if (index < 0 || index >= slides.length) return;
    current = index;
    display(slides,index);
    back.setAttribute('aria-disabled',index === 0);
    next.setAttribute('aria-disabled',index === slides.length - 1);
    const count = (index+1)+' of '+slides.length;
    calendar.querySelector('.slide-tools span').textContent = count;
    status.textContent = count + '. ' + slides[index].textContent;
  }
  back.onclick = () => slide(current-1);
  next.onclick = () => slide(current+1);
  vases.forEach((button,i) => {
    button.onclick = () => {
      select(vases,i);
      display(replies,i);
      calendar.querySelectorAll('.option-art').forEach((el,j) => el.classList.toggle('picked',i===j));
      status.textContent = button.textContent + '. ' + replies[i].lastChild.textContent;
    };
  });
  function day(i) {
    clearTimeout(timer);
    select(days,i);
    display(panels,i);
    status.textContent = panels[i].querySelector('h3').textContent + '. ' + panels[i].querySelector('blockquote').textContent;
  }
  days.forEach((button,i) => {
    button.onclick = () => {
      day(i);
      if (i===0) run();
    };
  });
  display(replies,-1);
  slide(0);
  frame(0);
  day(0);
  calendar.querySelectorAll('.days,.frame-tools,.slide-tools,.vase-picker').forEach(el => el.hidden=false);
  calendar.classList.add('ready');
  // Run the first cut once, only when the visitor can see the Reel.
  if (motion.matches && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.intersectionRatio >= .6)) {
        observer.disconnect();
        if (!panels[0].hidden) run();
      }
    },{threshold:0.6});
    observer.observe(calendar.querySelector('.reel'));
    calendar.addEventListener('click',()=>observer.disconnect(),{once:true});
  }
})();
