(() => {
  const sheet = document.querySelector('.lightbox');
  const picker = sheet.querySelector('.picker');
  const buttons = Array.from(picker.querySelectorAll('button'));
  const frames = sheet.querySelectorAll('.exposure');
  const stories = sheet.querySelectorAll('article');
  // The static page pairs each image with its story, in reading order.
  const negatives = document.createElement('div');
  const narrative = document.createElement('div');
  negatives.className = 'negatives';
  narrative.className = 'narrative';
  narrative.setAttribute('aria-live', 'polite');
  negatives.append(...frames);
  narrative.append(...stories);
  sheet.prepend(negatives);
  sheet.append(narrative);
  function select(index) {
    buttons.forEach((button, i) => {
      button.setAttribute('aria-pressed', String(i === index));
      frames[i].classList.toggle('active', i === index);
      stories[i].classList.toggle('active', i === index);
    });
  }
  buttons.forEach((button, i) => {
    button.onclick = () => select(i);
    button.onkeydown = event => {
      const count = buttons.length;
      const index = {ArrowRight:(i+1)%count, ArrowLeft:(i+count-1)%count, Home:0, End:count-1}[event.key];
      if (index === undefined) return;
      event.preventDefault();
      buttons[index].focus();
      select(index);
    };
  });
  select(0);
  sheet.classList.add('ready');
  picker.hidden = false;

  function choose(channel) {
    const label = {google:'Google Ads',meta:'Meta Ads'}[channel];
    if (typeof label !== 'string') return;
    document.querySelectorAll('.dhm-form select[name=channel]').forEach(field => {
      field.value = label;
    });
  }
  document.querySelectorAll('[data-channel]').forEach(link => {
    link.addEventListener('click', () => choose(link.dataset.channel));
  });
  choose(new URLSearchParams(location.search).get('channel'));
})();
