(() => {
  const library = document.getElementById('library');
  const find = selector => library.querySelector(selector);
  const input = find('#find');
  const clear = find('.lookup button');
  const topics = [...find('.topics').children];
  const status = find('[role=status]');
  const reset = find('.response button');
  const pages = find('.pages');
  const extra = find('template');
  if (extra) {
    for (const note of extra.content.children) {
      note.hidden = true;
      note.dataset.extra = '';
    }
    extra.replaceWith(extra.content);
  }
  const normalize = text => text.toLowerCase().replace(/\s+/g, ' ').trim();
  const index = [...library.querySelectorAll('.note')].map(note => ({
    note,
    category: note.querySelector('.topic').textContent,
    text: normalize([note.dataset.tags, ...Array.from(note.querySelectorAll('h3,em,.prose'), el => el.textContent)].join(' '))
  }));
  let topic = topics[0];

  function filter() {
    const query = normalize(input.value);
    const active = !!query || topic !== topics[0];
    library.classList.toggle('filtered', active);
    if (pages) pages.hidden = active;
    clear.hidden = !input.value;
    reset.hidden = !active;
    for (const button of topics) button.setAttribute('aria-pressed', String(topic === button));
    let count = 0;
    for (const {note, category, text} of index) {
      note.hidden = active ? (topic !== topics[0] && category !== topic.textContent) || !text.includes(query)
                           : note.hasAttribute('data-extra');
      if (!note.hidden) count++;
    }
    find('.empty').hidden = count !== 0;
    status.textContent = count + (count === 1 ? ' result' : ' results');
  }
  input.addEventListener('input', filter);
  topics.forEach(button => button.addEventListener('click', () => {
    topic = button;
    filter();
  }));
  function clearSearch() {
    input.value = '';
    filter();
    input.focus({preventScroll:true});
  }
  clear.addEventListener('click', clearSearch);
  reset.addEventListener('click', () => {
    topic = topics[0];
    clearSearch();
  });
  for (const selector of ['.lookup','.topics','.response']) find(selector).hidden = false;
  filter();

  function reveal() {
    const note = document.getElementById(location.hash.slice(1));
    if (!note?.matches('.note:not([data-extra])')) return;
    if (note.hidden) {
      topic = topics[0];
      input.value = '';
      filter();
    }
    const details = note.querySelector('details');
    if (details) details.open = true;
    note.focus({preventScroll:true});
    note.scrollIntoView({block:'start',behavior:'instant'});
  }
  window.addEventListener('hashchange', reveal);
  if (location.hash) document.fonts.ready.then(reveal);
})();
