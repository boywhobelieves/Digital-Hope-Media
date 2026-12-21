(() => {
  const hero = document.querySelector('.journey');
  const stage = hero.querySelector('.hero-stage');
  const world = hero.querySelector('.dhm-world');
  const copy = hero.querySelector('.hero-copy');
  const door = hero.querySelector('.dhm-door');
  const light = hero.querySelector('.dhm-bloom');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = n => Math.max(0, Math.min(1, n));
  function smooth(start, end, p) {
    const t = clamp((p-start)/(end-start));
    return t*t*(3-2*t);
  }
  let frame, overflow, travel, dx, dy, zoom, last;
  function paint() {
    frame = 0;
    if (reduced.matches) return;
    const p = clamp((-hero.getBoundingClientRect().top-overflow)/travel);
    if (p === last) return;
    last = p;
    const approach = smooth(.04,.88,p);
    copy.style.opacity = 1-smooth(.02,.23,p);
    copy.inert = p >= .23;
    copy.style.transform = 'translateY('+(-smooth(0,.25,p)*44)+'px)';
    world.style.transform = 'translate('+dx*approach+'px,'+dy*approach+'px) scale('+(1+zoom*approach)+')';
    door.style.transform = 'rotateY('+(-103*smooth(.56,.83,p))+'deg)';
    light.style.transform = 'translateY('+overflow/2+'px) scale('+(.04+2*smooth(.72,1,p))+')';
    light.style.opacity = smooth(.66,.83,p);
    stage.style.opacity = 1-smooth(.82,1,p);
    hero.style.pointerEvents = p >= .94 ? 'none' : '';
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(paint);
  }
  function measure() {
    const off = reduced.matches;
    document.body.classList.toggle('motion-off',off);
    hero.classList.toggle('has-trip',!off);
    for (const el of [copy,world,door,light]) el.removeAttribute('style');
    copy.inert = false;
    stage.style.opacity = '';
    hero.style.pointerEvents = '';
    last = null;
    overflow = Math.max(0,stage.offsetHeight-innerHeight);
    stage.style.top = off ? '' : -overflow+'px';
    if (off) return;
    travel = Math.max(1,hero.offsetHeight-stage.offsetHeight);
    const box = stage.getBoundingClientRect();
    const target = door.getBoundingClientRect();
    const x = target.left-box.left+target.width/2;
    const y = target.top-box.top+target.height/2;
    world.style.transformOrigin = x+'px '+y+'px';
    // Keep the ground below the doorway in frame even on tall phones.
    zoom = Math.max(2.45, innerHeight / (2 * (box.height-y))) - 1;
    dx = box.width/2-x;
    dy = (box.height+overflow)/2-y;
    schedule();
  }
  reduced.addEventListener('change',measure);
  addEventListener('scroll',schedule,{passive:true});
  addEventListener('resize',measure);
  new ResizeObserver(measure).observe(stage);
  measure();
})();
