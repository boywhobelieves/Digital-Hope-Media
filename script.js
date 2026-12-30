(() => {
  const menu = document.querySelector('#menu-toggle');
  const nav = document.querySelector('#navigation');
  const dropdowns = [...nav.querySelectorAll('.dropdown')];
  function compactGroups(query, selector) {
    const media = matchMedia(query);
    function sync() {
      for (const group of document.querySelectorAll(selector)) {
        group.open = !media.matches;
        const summary = group.querySelector('summary');
        summary.tabIndex = media.matches ? 0 : -1;
        summary.onclick = event => {
          if (!media.matches) event.preventDefault();
        };
      }
    }
    media.addEventListener('change',sync);
    sync();
  }
  compactGroups('(max-width:960px)', '.family, .foot-grid details');
  compactGroups('(max-width:700px)', '.sectors details');
  function closeMenus() {
    dropdowns.forEach(d => d.open = false);
    menu.setAttribute('aria-expanded', 'false');
    menu.setAttribute('aria-label','Menu');
    menu.querySelector('use').setAttribute('href','#menu');
  }
  menu.onclick = () => {
    const open = menu.getAttribute('aria-expanded') === 'true';
    closeMenus();
    if (!open) {
      menu.setAttribute('aria-expanded', 'true');
      menu.setAttribute('aria-label','Close menu');
      menu.querySelector('use').setAttribute('href','#close');
    }
  };
  for (const d of dropdowns) {
    d.ontoggle = () => {
      if (d.open) dropdowns.forEach(other => { if (other !== d) other.open = false; });
    };
  }
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const current = dropdowns.find(d => d.open);
    if (current) {
      current.open = false;
      current.querySelector('summary').focus();
    } else if (menu.getAttribute('aria-expanded') === 'true') {
      closeMenus();
      menu.focus();
    }
  });
  document.addEventListener('click', e => {
    if ((!nav.contains(e.target) && !menu.contains(e.target)) || e.target.closest('a')) closeMenus();
  });
  document.addEventListener('focusin', e => {
    if (!nav.contains(e.target) && e.target !== menu) closeMenus();
    dropdowns.forEach(d => { if (!d.contains(e.target)) d.open = false; });
  });
  document.querySelector('#year').textContent = new Date().getFullYear();

})();

// Local previews and homepage-only interactions follow the shared menu.
(() => {
  const stack = document.getElementById('service-list');
  const cards = [...stack.children];
  const motion = matchMedia('(prefers-reduced-motion: no-preference) and (min-height: 520px)');
  const positions = [];
  let step, pin, frame, active = false;

  // Equal grid rows keep the original scroll positions available even when
  // multiple articles have stuck to the top of the viewport.
  function measure() {
    stack.classList.toggle('layered',motion.matches);
    if (!motion.matches) return;
    const cardHeight = cards[0].offsetHeight;
    step = (stack.getBoundingClientRect().height - cardHeight) / (cards.length - 1);
    const compact = innerWidth <= 960;
    const space = innerHeight - cardHeight;
    // If text zoom makes a card taller than the viewport, let its top scroll
    // away so that its action can still clear the fixed mobile contact bar.
    const bottom = compact ? 82 : 28;
    pin = Math.min(space - bottom, Math.max(compact ? 108 : 134, space / 2 + 22));
    stack.style.setProperty('--pin',pin + 'px');
    queue();
  }

  function paint() {
    frame = 0;
    if (!active || !motion.matches) return;
    const progress = (pin - stack.getBoundingClientRect().top) / step;
    for (const [index, card] of cards.entries()) {
      const position = Math.max(-1, Math.min(4, cards.length - 1 - index, progress - index));
      if (positions[index] === position) continue;
      positions[index] = position;
      const depth = Math.max(0, position);
      const enter = Math.max(0, -position);
      card.style.setProperty('--size', 1 - depth * .047);
      card.style.setProperty('--dim', depth * .065);
      card.style.setProperty('--lift', -depth * 9 + 'px');
      card.style.setProperty('--zoom', 1 + .24 * enter);
    }
  }
  const queue = () => {
    if (active && motion.matches && !frame) frame = requestAnimationFrame(paint);
  };
  new IntersectionObserver(([entry]) => {
    active = entry.isIntersecting;
    if (active && !frame) paint();
  }, {rootMargin:'150px'}).observe(stack);
  new ResizeObserver(measure).observe(stack);
  addEventListener('scroll',queue,{passive:true});
  addEventListener('resize',measure);
  motion.addEventListener('change',measure);
  measure();

  function show(index, behavior = 'auto') {
    const card = cards[index];
    if (!card) return;
    card.focus({preventScroll:true});
    if (!motion.matches) {
      card.scrollIntoView({block:'start',behavior:'instant'});
      return;
    }
    const top = window.scrollY + stack.getBoundingClientRect().top + index * step - Math.max(pin, 96);
    window.scrollTo({top,behavior});
  }
  for (const [index,card] of cards.entries()) {
    const actions = card.querySelector('.service-actions');
    for (const dir of [-1,1]) {
      const target = cards[index + dir];
      if (!target) continue;
      const button = document.createElement('button');
      button.type = 'button';
      button.className = dir < 0 ? 'service-up' : 'service-down';
      button.setAttribute('aria-label', (dir < 0 ? 'Previous service, ' : 'Next service, ') + target.querySelector('h3').textContent);
      button.setAttribute('aria-controls',target.id);
      button.append(card.querySelector('.service-link svg').cloneNode(true));
      button.onclick = () => show(index + dir);
      actions.append(button);
    }
    card.addEventListener('keydown',e => {
      if (e.altKey || e.metaKey || e.ctrlKey || e.shiftKey) return;
      const target = {ArrowLeft:index-1,ArrowRight:index+1,Home:0,End:cards.length-1}[e.key];
      if (cards[target]) {
        e.preventDefault();
        show(target);
      }
    });
    // Tabbing backwards must uncover the focused link, even if its card is pinned.
    card.addEventListener('focusin',e => {
      if (e.target === card || !e.target.matches(':focus-visible') || !motion.matches) return;
      const distance = stack.getBoundingClientRect().top + index * step - pin;
      if (Math.abs(distance) > 20) {
        window.scrollBy({top:distance,behavior:'instant'});
        e.target.scrollIntoView({block:'nearest',behavior:'instant'});
      }
    });
  }
  function openService() {
    const index = cards.findIndex(card => '#' + card.id === location.hash);
    if (index >= 0) show(index, 'instant');
  }
  addEventListener('hashchange',openService);
  document.fonts.ready.then(openService);
})();

(() => {
  const reveal = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.remove('waiting');
      reveal.unobserve(entry.target);
    }
  });
  document.querySelectorAll('mark').forEach(mark => {
    mark.classList.add('waiting');
    reveal.observe(mark);
  });
})();

(() => {
  const stories = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('playing');
      stories.unobserve(entry.target);
    }
  },{threshold:.15});
  document.querySelectorAll('.chat,.factory,.planet').forEach(el=>stories.observe(el));
  const timeline = document.querySelector('.timeline');
  const observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    timeline.classList.add('running');
    observer.disconnect();
  }, {rootMargin:'0px 0px -12%'});
  observer.observe(timeline);

  // Keep the sheet inside the visual viewport when an on-screen keyboard opens.
  const viewport = window.visualViewport;
  function sizeSheet() {
    if (!viewport) return;
    document.documentElement.style.setProperty('--keyboard-height',viewport.height+'px');
    document.documentElement.style.setProperty('--viewport-top',viewport.offsetTop+'px');
  }
  viewport?.addEventListener('resize',sizeSheet);
  viewport?.addEventListener('scroll',sizeSheet);
  sizeSheet();
  const player = document.querySelector('#player');
  const video = player.querySelector('video');
  const videoError = player.querySelector('[role=status]');
  video.onerror = () => {
    if (player.open) videoError.hidden = false;
  };
  for (const link of document.querySelectorAll('.film')) {
    link.setAttribute('aria-haspopup','dialog');
    link.onclick = () => window.requestTestimonial(() => {
      player.querySelector('h2').textContent = link.nextElementSibling.textContent;
      videoError.hidden = true;
      videoError.querySelector('a').href = link.dataset.film;
      video.poster = link.querySelector('img').dataset.poster;
      video.src = link.dataset.film;
      player.showModal();
    });
  }
  function unloadVideo() {
    video.pause();
    video.removeAttribute('src');
    video.removeAttribute('poster');
    videoError.querySelector('a').removeAttribute('href');
    video.load();
  }
  player.onclose = unloadVideo;
  document.addEventListener('media-withdrawn', () => {
    if (player.open) player.close();
    if (video.hasAttribute('src')) unloadVideo();
  });

})();

// Keep a full set on each side so native swipes can cross either end.
(() => {
  const windowEl = document.querySelector('.quote-window');
  const track = windowEl.firstElementChild;
  const cards = [...track.children];
  const [prev,next] = document.querySelectorAll('.review-controls button');
  for (const card of [...cards,...cards]) {
    const copy = card.cloneNode(true);
    copy.setAttribute('aria-hidden','true');
    track.append(copy);
  }
  const motionOff = () => document.body.classList.contains('motion-off');
  let visible = false, last = 0, fraction = 0, manualUntil = 0, frame;
  const narrow = matchMedia('(max-width:700px)');
  let period, advanceAt = 0;
  new ResizeObserver(() => {
    period = track.getBoundingClientRect().width / 3;
    windowEl.scrollLeft = period;
  }).observe(track);
  function wrap() {
    if (windowEl.scrollLeft < period / 2) windowEl.scrollLeft += period;
    else if (windowEl.scrollLeft > period * 1.5) windowEl.scrollLeft -= period;
  }
  windowEl.addEventListener('scrollend',wrap);
  function move(direction) {
    manualUntil = performance.now()+3000;
    advanceAt = performance.now()+8000;
    wrap();
    const step = period/cards.length;
    windowEl.scrollTo({left:(Math.round(windowEl.scrollLeft/step)+direction)*step,behavior:motionOff()?'instant':'smooth'});
  }
  prev.onclick = () => move(-1);
  next.onclick = () => move(1);
  windowEl.onkeydown = e => {
    if (!['ArrowLeft','ArrowRight'].includes(e.key)) return;
    e.preventDefault();
    move(e.key === 'ArrowLeft' ? -1 : 1);
  };
  windowEl.onpointerdown = e => {
    windowEl.setPointerCapture(e.pointerId);
    manualUntil = Infinity;
  };
  for (const type of ['pointerup','pointercancel','scrollend']) {
    windowEl.addEventListener(type, () => {
      if (manualUntil === Infinity) manualUntil = performance.now()+5000;
    });
  }
  function tick(now) {
    if (!visible) return;
    if (!motionOff() && now > manualUntil && !windowEl.matches(':hover,:focus-within,:active')) {
      // On a phone, let the reader see a whole review between transitions.
      if (narrow.matches) {
        if (now > advanceAt) {
          advanceAt = now + 8000;
          move(1);
        }
      } else {
        fraction += Math.min(now-last,50)*.022;
        if (fraction >= 1) {
          windowEl.scrollLeft += Math.floor(fraction);
          fraction %= 1;
          wrap();
        }
      }
    }
    last = now;
    frame = requestAnimationFrame(tick);
  }
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    advanceAt = performance.now()+8000;
    cancelAnimationFrame(frame);
    if (visible) frame = requestAnimationFrame(tick);
  }).observe(windowEl);
})();
