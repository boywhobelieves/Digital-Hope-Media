(() => {
  const hero = document.querySelector('.journey');
  const stage = hero.querySelector('.hero-stage');
  const scene = hero.querySelector('.hero-landscape');
  const portal = hero.querySelector('.journey-portal');
  const copy = hero.querySelector('.hero-copy');
  const clouds = [...hero.querySelectorAll('.cloud')];
  const wash = hero.querySelector('.journey-wash');
  const toggle = document.querySelector('#motion-toggle');
  const logos = document.querySelector('#logos');
  const logoButton = document.querySelector('#logos-toggle');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = n => Math.max(0, Math.min(1, n));
  function smooth(start, end, progress) {
    const t = clamp((progress - start) / (end - start));
    return t*t*(3-2*t);
  }
  let paused = false, logoPaused = false, frame = 0, travel = 1, overflow = 0;
  function draw() {
    frame = 0;
    if (paused || reduced.matches) return;
    const p = clamp((-hero.getBoundingClientRect().top - overflow) / travel);
    const camera = Math.pow(clamp((p-.035)/.77),1.16);
    scene.style.transform = 'translateY('+camera*11+'%) scale('+(1+camera*1.42)+')';
    portal.style.transform = 'translate(-50%,'+(-camera*innerHeight*.24)+'px) scale('+Math.exp(camera*2.74)+')';
    portal.style.opacity = 1-smooth(.8,1,camera);
    copy.style.opacity = 1-smooth(.015,.16,p);
    copy.inert = p >= .16;
    copy.style.transform = 'translateY('+(-smooth(0,.23,p)*55)+'px)';
    clouds.forEach((cloud,i) => {
      const depth = i === 2 ? .15 : 1;
      const dx = (i === 0 ? -1 : 1)*camera*52*depth;
      cloud.style.transform = 'translate('+dx+'vw,'+(-camera*19*depth)+'vh) scale('+(1+camera*.65*depth)+')';
    });
    wash.style.opacity = smooth(.83,1,p);
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(draw);
  }
  function measure() {
    // On short screens scroll the entire introduction into view before zooming.
    overflow = Math.max(0, stage.offsetHeight - innerHeight);
    stage.style.top = paused || reduced.matches ? '' : -overflow + 'px';
    travel = Math.max(1, hero.offsetHeight - stage.offsetHeight);
    schedule();
  }
  function update() {
    const off = paused || reduced.matches;
    document.body.classList.toggle('motion-off',off);
    toggle.hidden = reduced.matches;
    toggle.setAttribute('aria-pressed', String(off));
    toggle.title = off ? 'Resume motion' : 'Pause motion';
    toggle.setAttribute('aria-label',toggle.title);
    toggle.querySelector('use').setAttribute('href',off ? '#play' : '#pause');
    logoButton.hidden = off;
    logos.classList.toggle('stopped',logoPaused);
    logoButton.textContent = logoPaused ? 'Resume logos' : 'Pause logos';
    if (off) {
      copy.inert = false;
      [scene,portal,copy,wash,...clouds].forEach(el => el.removeAttribute('style'));
    }
    measure();
  }
  toggle.onclick = () => { paused = !paused; update(); };
  logoButton.onclick = () => { logoPaused = !logoPaused; update(); };
  reduced.addEventListener('change',update);
  addEventListener('scroll',schedule,{passive:true});
  const size = new ResizeObserver(measure);
  size.observe(stage);
  addEventListener('resize',measure);
  update();
})();

// Keep the mobile controls outside the reading area.
(() => {
  const controls = document.querySelector('.motion-controls');
  const mobile = matchMedia('(max-width: 960px)');
  function placeControls() {
    const target = mobile.matches ? document.querySelector('#mobile-motion') : document.body;
    target.append(controls);
  }
  mobile.addEventListener('change',placeControls);
  placeControls();
})();
