(() => {
  const goals = document.querySelector('.goals');
  const worlds = document.querySelectorAll('.solar a');
  function highlight() {
    const destinations = new Set([...goals.querySelectorAll('details[open] a')].map(link => link.hash));
    for (const world of worlds) {
      world.classList.toggle('recommended', destinations.has(world.hash));
    }
  }
  goals.addEventListener('toggle', highlight, true);
  highlight();
  const service = document.querySelector('#discuss-project select');
  for (const link of document.querySelectorAll('[data-interest]')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      service.value = link.dataset.interest;
    });
  }
})();
