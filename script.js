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

  const brief = document.querySelector('#brief');
  const idea = document.querySelector('#idea');
  const save = document.querySelector('#save-idea');
  document.querySelector('#brief-open').onclick = () => {
    brief.showModal();
    idea.focus();
  };
  idea.oninput = () => save.disabled = !idea.value.trim();
  save.onclick = () => {
    const download = document.createElement('a');
    download.href = URL.createObjectURL(new Blob([idea.value], { type: 'text/plain' }));
    download.download = 'digital-hope-brief.txt';
    download.click();
    setTimeout(() => URL.revokeObjectURL(download.href), 1000);
  };
})();

// Local previews for routes that don't have a published page yet.
(() => {
  const preview = document.querySelector('#explore');
  const title = document.querySelector('#explore-title');
  const content = document.querySelector('#explore-copy');
  const brief = document.querySelector('#brief');
  const briefTitle = document.querySelector('#brief-title');
  const defaultTitle = briefTitle.textContent;
  const questions = document.querySelectorAll('.questions details');
  const steps = document.querySelectorAll('.timeline article');
  const topics = [[2,6],[3,4],[1,6],[0,6],[4,6],[0,1],[1,2]];
  document.querySelectorAll('.offers .text-link').forEach((button,index) => {
    button.onclick = () => {
      title.textContent = button.closest('article').querySelector('h3').textContent;
      content.replaceChildren();
      for (const i of topics[index]) {
        const item = questions[i].cloneNode(true);
        item.open = false;
        content.append(item);
      }
      preview.showModal();
    };
  });
  document.querySelectorAll('.cities :is(button,a)').forEach(button => {
    button.onclick = event => {
      event.preventDefault();
      title.textContent = button.classList.contains('city') ? button.textContent : document.querySelector('.places h2').textContent;
      content.replaceChildren();
      if (button.classList.contains('city')) {
        content.append(document.querySelector('.local-copy p:last-child').cloneNode(true));
        const list = document.createElement('ul');
        for (const step of steps) {
          const li = document.createElement('li');
          li.textContent = step.querySelector('h3').textContent;
          list.append(li);
        }
        content.append(list);
      } else {
        for (const city of document.querySelectorAll('.city')) {
          const p = document.createElement('p');
          p.textContent = city.textContent;
          content.append(p);
        }
        content.append(document.querySelector('.local-copy p:nth-of-type(3)').cloneNode(true));
      }
      preview.showModal();
    };
  });
  document.querySelector('#talk').onclick = () => {
    preview.close();
    briefTitle.textContent = title.textContent;
    brief.showModal();
    document.querySelector('#idea').focus();
  };
  brief.onclose = () => briefTitle.textContent = defaultTitle;
})();

(() => {
  const rail = document.querySelector('#service-list');
  const cards = [...rail.children];
  const count = document.querySelector('#service-count');
  const previous = document.querySelector('#previous-service');
  const next = document.querySelector('#next-service');
  const step = () => cards[1].offsetLeft - cards[0].offsetLeft;
  const current = () => Math.round(rail.scrollLeft / step());
  const last = () => Math.ceil((rail.scrollWidth - rail.clientWidth - 1) / step());
  function updateRail() {
    const end = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 1;
    previous.disabled = rail.scrollLeft < 1;
    next.disabled = end;
    const first = end ? last() : current();
    const visible = Math.max(1,Math.floor((rail.clientWidth+18)/step()));
    const label = visible === 1 ? first+1 : (first+1)+'–'+Math.min(first+visible,cards.length);
    const text = label+' of '+cards.length;
    if (count.textContent !== text) count.textContent = text;
  }
  function select(index, focus = false) {
    const card = cards[Math.min(cards.length-1,Math.max(0,index))];
    if (focus) card.focus({preventScroll:true});
    rail.scrollTo({left:card.offsetLeft - cards[0].offsetLeft});
  }
  previous.onclick = () => select((next.disabled ? last() : current())-1);
  next.onclick = () => select(current()+1);
  rail.onkeydown = e => {
    const keys = {ArrowLeft:-1, ArrowRight:1, Home:-cards.length, End:cards.length};
    if (!Object.hasOwn(keys,e.key)) return;
    e.preventDefault();
    const item = e.target.closest('article');
    select((item ? cards.indexOf(item) : current())+keys[e.key],true);
  };
  rail.addEventListener('scroll',updateRail,{passive:true});
  new ResizeObserver(updateRail).observe(rail);
  // Touch uses native scrolling. Mouse drags temporarily suspend snapping.
  let drag;
  rail.onpointerdown = e => {
    if (e.pointerType !== 'mouse' || e.button || e.target.closest('button')) return;
    drag = {x:e.clientX, left:rail.scrollLeft};
    rail.setPointerCapture(e.pointerId);
  };
  rail.onpointermove = e => {
    if (!drag) return;
    rail.classList.add('dragging');
    rail.scrollLeft = drag.left + drag.x - e.clientX;
  };
  rail.onlostpointercapture = () => {
    drag = null;
    rail.classList.remove('dragging');
  };
  const dialog = document.querySelector('#explore');
  const content = document.querySelector('#explore-copy');
  const all = document.querySelector('#all-services');
  all.onclick = () => {
    document.querySelector('#explore-title').textContent = all.textContent;
    content.replaceChildren();
    for (const card of cards) {
      const link = document.createElement('a');
      link.className = 'service-choice';
      link.href = '#' + card.id;
      link.append(card.querySelector('h3').textContent, all.querySelector('svg').cloneNode(true));
      content.append(link);
    }
    dialog.showModal();
  };
  function openService(hash) {
    const index = cards.findIndex(card => '#'+card.id === hash);
    if (index < 0) return;
    if (dialog.open) dialog.close();
    select(index,true);
    rail.scrollIntoView({block:'center'});
  }
  document.addEventListener('click',e => {
    const link = e.target.closest('a');
    if (!link || !cards.some(card => '#'+card.id === link.hash) || e.ctrlKey || e.metaKey) return;
    e.preventDefault();
    if (location.hash !== link.hash) history.pushState(null,'',link.hash);
    openService(link.hash);
  });
  addEventListener('hashchange',()=>openService(location.hash));
  updateRail();
  openService(location.hash);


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
  const chat = document.querySelector('.chat');
  const stories = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add('playing');
      stories.unobserve(entry.target);
    }
  },{threshold:.15});
  document.querySelectorAll('.chat,.factory,.planet').forEach(el=>stories.observe(el));
  document.querySelector('#again').onclick = () => {
    chat.classList.remove('playing');
    void chat.offsetWidth;
    chat.classList.add('playing');
  };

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
  for (const slot of document.querySelectorAll('.pending-film')) {
    const {video:src, captions, poster} = slot.dataset;
    if (!src || !poster) continue;
    const button = document.createElement('button');
    const thumbnail = document.createElement('img');
    Object.assign(thumbnail, {src:poster, loading:'lazy', alt:''});
    const play = document.createElement('span');
    play.textContent = '▶';
    button.append(thumbnail,play);
    button.setAttribute('aria-label','Play video from '+slot.nextElementSibling.textContent);
    button.setAttribute('aria-haspopup','dialog');
    slot.replaceWith(button);
    button.onclick = () => {
      player.querySelector('h2').textContent = button.nextElementSibling.textContent;
      player.querySelector('p').hidden = !!src;
      video.hidden = !src;
      if (src) {
        video.src = src;
        if (captions) {
          const track = document.createElement('track');
          Object.assign(track,{kind:'captions',src:captions,srclang:'en',label:'English'});
          video.append(track);
        }
      }
      player.showModal();
    };
  }
  player.onclose = () => {
    video.pause();
    video.removeAttribute('src');
    video.replaceChildren();
    video.load();
  };

  const audit = document.querySelector('#audit');
  const form = audit.querySelector('#request');
  const status = audit.querySelector('[role=status]');
  const endpoint = form.dataset.endpoint;
  document.querySelector('#audit-open').onclick = () => audit.showModal();
  if (!endpoint) status.textContent = 'Preview only. This form isn’t connected yet.';
  form.onsubmit = async event => {
    event.preventDefault();
    if (!endpoint) {
      status.textContent = 'Nothing was sent. Audit requests aren’t connected in this preview.';
      return;
    }
    const submit = form.querySelector('button');
    submit.disabled = true;
    status.textContent = 'Sending your request…';
    try {
      const response = await fetch(endpoint,{method:'POST',body:new FormData(form),signal:AbortSignal.timeout(15000)});
      if (!response.ok || (await response.json()).received !== true) throw Error();
      form.reset();
      form.hidden = true;
      status.textContent = 'You’re on our radar! ☀️ We’ve received your request and will be in touch with the next steps.';
      status.tabIndex = -1;
      status.focus();
    } catch {
      status.textContent = 'We couldn’t confirm your request. Please try again.';
    } finally {
      submit.disabled = false;
    }
  };
})();

// Keep a full set on each side so native swipes can cross either end.
(() => {
  const windowEl = document.querySelector('.quote-window');
  const track = windowEl.firstElementChild;
  const cards = [...track.children];
  const [prev,toggle,next] = document.querySelectorAll('.review-controls button');
  for (const card of [...cards,...cards]) {
    const copy = card.cloneNode(true);
    copy.setAttribute('aria-hidden','true');
    track.append(copy);
  }
  const motionOff = () => document.body.classList.contains('motion-off');
  let paused = false, visible = false, last = 0, fraction = 0, manualUntil = 0, frame;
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
  toggle.onclick = () => {
    paused = !paused;
    toggle.textContent = paused ? 'Resume testimonials' : 'Pause testimonials';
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
    if (!paused && !motionOff() && now > manualUntil && !windowEl.matches(':hover,:focus-within,:active')) {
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
