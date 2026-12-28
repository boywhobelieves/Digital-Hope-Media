(() => {
  const desk = document.querySelector('.tea-desk');
  const stage = desk.querySelector('.tea-stage');
  const line = stage.querySelector('.tea-line');
  const choices = ['palette','type','tone','surface'];
  const group = key => [...desk.querySelectorAll('button[data-'+key+']')];
  const initial = {palette:0,type:0,tone:0,surface:0,covered:false};
  const state = {...initial};
  const cover = desk.querySelector('[data-cover]');
  const status = desk.querySelector('[role=status]');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  function draw() {
    const preset = state.palette === state.type && state.type === state.tone ? state.palette : -1;
    const name = group('preset')[preset]?.textContent || 'Custom mix';
    for (const key of ['preset', ...choices]) {
      const value = key === 'preset' ? preset : state[key];
      group(key).forEach((item,i)=>item.setAttribute('aria-pressed',i===value));
    }
    stage.dataset.palette = state.palette;
    stage.dataset.type = state.type;
    stage.dataset.surface = state.surface;
    stage.classList.toggle('covered', state.covered);
    cover.setAttribute('aria-pressed', state.covered);
    desk.querySelector('.mix-label').textContent = name;
    line.textContent = state.tone ? desk.dataset.bright : desk.dataset.slow;
    line.hidden = state.surface === 2;
    const labels = choices.map(key=>group(key)[state[key]].textContent);
    status.textContent = [name, ...labels, state.covered?'Name covered':'Name visible',
      line.hidden?'Campaign line omitted on shelf label':line.textContent].join('. ');
  }

  desk.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button) return;
    const data = button.dataset;
    if ('reset' in data) Object.assign(state,initial);
    if ('cover' in data) state.covered = !state.covered;
    if ('preset' in data) state.palette = state.type = state.tone = Number(data.preset);
    for (const key of choices) if (key in data) state[key] = Number(data[key]);
    draw();
    if (!reduced.matches && !('cover' in data)) {
      const proof = stage.querySelector('.tea-print');
      proof.getAnimations().filter(a=>a.id==='proof').forEach(a=>a.cancel());
      proof.animate([{translate:'0 6px',rotate:'-1deg'},{translate:'0',rotate:'0deg'}],
        {duration:340,easing:'cubic-bezier(.2,.7,.3,1)',id:'proof'});
    }
  });
  draw();
  desk.hidden = false;
})();
