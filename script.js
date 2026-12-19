(() => {
  const menu = document.querySelector('#menu-toggle');
  const nav = document.querySelector('#navigation');
  const dropdowns = [...nav.querySelectorAll('details')];
  function closeMenus() {
    dropdowns.forEach(d => d.open = false);
    menu.setAttribute('aria-expanded', 'false');
  }
  menu.onclick = () => {
    const open = menu.getAttribute('aria-expanded') === 'true';
    closeMenus();
    if (!open) menu.setAttribute('aria-expanded', 'true');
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
  const steps = document.querySelectorAll('.steps div');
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
  document.querySelectorAll('.cities button').forEach(button => {
    button.onclick = () => {
      title.textContent = button.classList.contains('city') ? button.textContent : document.querySelector('.places h2').textContent;
      content.replaceChildren();
      if (button.classList.contains('city')) {
        content.append(document.querySelector('.places p:last-child').cloneNode(true));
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
        content.append(document.querySelector('.places p:nth-of-type(3)').cloneNode(true));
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
