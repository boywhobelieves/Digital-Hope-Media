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
