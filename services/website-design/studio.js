(() => {
  const bench = document.querySelector('.bench');
  const get = selector => bench.querySelector(selector);
  const stages = [...bench.querySelectorAll('.stages button')];
  const sizes = [...bench.querySelectorAll('[data-size]')];
  const finishes = [...bench.querySelectorAll('[data-finish]')];
  const views = [...bench.querySelectorAll('[data-screen]')];
  const status = get('[role=status]');
  const state = bench.dataset;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  function draw() {
    const index = Number(state.stage);
    const launch = index === 3;
    const rectangle = state.shape === 'rectangle';
    const measure = rectangle ? '160 × 85 cm · 6 chairs' : '110 cm across · 4 chairs';
    stages.forEach((button,i) => {
      button.setAttribute('aria-pressed', i === index);
      get('#'+button.getAttribute('aria-controls')).hidden = i !== index;
    });
    sizes.forEach(button => {
      button.disabled = index < 2;
      button.setAttribute('aria-pressed',button.dataset.size === state.shape);
    });
    views.forEach(button => button.setAttribute('aria-pressed',button.dataset.screen === state.view));
    get('.swatches').hidden = index !== 1;
    get('.screens').hidden = !launch;
    get('.delivery-label').hidden = launch;
    get('details').hidden = !launch;
    get('.measure').textContent = measure;
    const scene = index === 0 ? 'Product image placeholder, overhead line drawing.' :
      'Overhead view of a '+(rectangle?'rectangular':'round')+' oak table on a woven rug with '+get('.swatches [aria-pressed=true]').dataset.finish+' chairs.';
    get('.floor').setAttribute('aria-label',scene+' '+measure);
    status.textContent = get('#plan-'+index+' h3').textContent+'. '+(launch?state.view+' layout. ':'')+measure;
  }
  function reveal(element) {
    if (reduced.matches) return;
    element.getAnimations().filter(a=>!a.transitionProperty).forEach(a=>a.cancel());
    element.animate([{opacity:.45,transform:'translateY(9px)'},{opacity:1,transform:'translateY(0)'}],
      {duration:360,easing:'ease-out'});
  }
  stages.forEach((button,i)=>button.addEventListener('click',()=>{
    state.stage = i;
    draw();
    reveal(get('.annotations'));
  }));
  finishes.forEach(button=>button.addEventListener('click',()=>{
    finishes.forEach(item=>item.setAttribute('aria-pressed',item === button));
    state.colour = button.dataset.finish;
    draw();
    status.textContent = button.getAttribute('aria-label')+' chairs selected.';
  }));
  sizes.forEach(button=>button.addEventListener('click',()=>{
    state.shape = button.dataset.size;
    draw();
  }));
  views.forEach(button=>button.addEventListener('click',()=>{
    state.view = button.dataset.screen;
    draw();
    reveal(get('.shop'));
  }));
  draw();
  get('.stages').hidden = false;
})();
