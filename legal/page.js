(() => {
  const toc = document.querySelector('.toc');
  const summary = toc.querySelector('summary');
  const mobile = matchMedia('(max-width: 900px)');
  const links = [...toc.querySelectorAll('a')];
  const sections = links.map(link => document.getElementById(link.hash.slice(1)));
  function layout() {
    toc.open = !mobile.matches;
    summary.tabIndex = mobile.matches ? 0 : -1;
  }
  layout();
  mobile.addEventListener('change',layout);
  summary.onclick = e => { if (!mobile.matches) e.preventDefault(); };
  links.forEach((link,i) => {
    sections[i].tabIndex = -1;
    link.onclick = () => {
      if (mobile.matches) toc.open = false;
      sections[i].focus({preventScroll:true});
    };
  });
  let active;
  function highlight() {
    const index = Math.max(0,sections.findLastIndex(el => el.getBoundingClientRect().top <= 145));
    if (active === links[index]) return;
    active?.removeAttribute('aria-current');
    active = links[index];
    active.setAttribute('aria-current','location');
  }
  addEventListener('scroll',highlight,{passive:true});
  addEventListener('resize',highlight);
  highlight();
})();
