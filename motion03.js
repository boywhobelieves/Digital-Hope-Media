(() => {
  const hero = document.querySelector('.journey');
  const stage = hero.querySelector('.hero-stage');
  const scene = hero.querySelector('.hero-landscape');
  const portal = hero.querySelector('.journey-portal');
  const copy = hero.querySelector('.hero-copy');
  const clouds = [...hero.querySelectorAll('.cloud')];
  const wash = hero.querySelector('.journey-wash');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = n => Math.max(0, Math.min(1, n));
  function smooth(start, end, progress) {
    const t = clamp((progress - start) / (end - start));
    return t*t*(3-2*t);
  }
  let frame = 0, travel = 1, overflow = 0;
  function draw() {
    frame = 0;
    if (reduced.matches) return;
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
    stage.style.top = reduced.matches ? '' : -overflow + 'px';
    travel = Math.max(1, hero.offsetHeight - stage.offsetHeight);
    schedule();
  }
  function update() {
    const off = reduced.matches;
    document.body.classList.toggle('motion-off',off);
    if (off) {
      copy.inert = false;
      [scene,portal,copy,wash,...clouds].forEach(el => el.removeAttribute('style'));
    }
    measure();
  }
  reduced.addEventListener('change',update);
  addEventListener('scroll',schedule,{passive:true});
  const size = new ResizeObserver(measure);
  size.observe(stage);
  addEventListener('resize',measure);
  update();
})();
