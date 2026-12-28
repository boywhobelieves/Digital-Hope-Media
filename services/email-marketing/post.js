(() => {
  const desk = document.querySelector('#post-office');
  const controls = desk.querySelector('.slots');
  const buttons = [...controls.querySelectorAll('button')];
  const order = desk.querySelector('.purchase input');
  const status = desk.querySelector('[role=status]');
  const motion = matchMedia('(prefers-reduced-motion: no-preference)');
  const cart = desk.querySelector('#mail-cart');

  function route(button) {
    const panel = document.getElementById(button.getAttribute('aria-controls'));
    const stopped = panel === cart && order.checked;
    buttons.forEach(item => {
      document.getElementById(item.getAttribute('aria-controls')).hidden = item !== button;
      item.setAttribute('aria-pressed', item === button);
      item.classList.toggle('stopped', item === button && stopped);
    });
    cart.querySelector('.held').hidden = !stopped;
    cart.querySelector('.mail-copy').hidden = stopped;
    cart.querySelector('.timing').hidden = stopped;
    status.textContent = stopped ? cart.querySelector('.held').textContent :
      panel.querySelector('h3').textContent + '. ' + panel.querySelector('h4').innerText;
    if (!motion.matches) return;
    const mail = button.querySelector('i');
    const paper = panel.querySelector('.stationery');
    for (const element of [mail, paper]) element.getAnimations().forEach(animation => animation.cancel());
    mail.animate([
      {transform:'translate(-68%, -48%) rotate(-20deg)',opacity:0},
      {transform:'translate(-12%, -65%) rotate(6deg)',opacity:1,offset:.4},
      {transform:stopped?'translateY(-60%) rotate(-10deg)':'translateY(12%)',offset:.8},
      {transform:getComputedStyle(mail).transform}
    ], {duration:700,easing:'ease-out'});
    paper.animate([
      {transform:'perspective(900px) rotateX(-24deg) translateY(-10px)',opacity:.45},
      {transform:'perspective(900px) rotateX(0)',opacity:1}
    ], {duration:500,easing:'cubic-bezier(.18,.7,.28,1)'});
  }
  order.checked = false;
  order.parentElement.hidden = false;
  controls.hidden = false;
  buttons.forEach(button => button.addEventListener('click', () => route(button)));
  order.addEventListener('change', () => route(controls.querySelector('[aria-controls="mail-cart"]')));
  route(buttons[0]);
})();
