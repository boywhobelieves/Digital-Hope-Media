(() => {
  const root = new URL('.', document.currentScript.src);
  const key = 'dhm.privacy';
  const version = 1;
  const signal = navigator.globalPrivacyControl || navigator.doNotTrack === '1';
  const external = new URL('https://digitalhopemedia.in/').origin !== location.origin;
  const actions = '<button data-choice="yes">Accept All</button><button data-choice="no">Reject Optional</button>';
  document.body.insertAdjacentHTML('beforeend', `
    <aside id="privacy-banner" aria-labelledby="privacy-title" hidden>
      <img alt="" width="80" height="64" src="${new URL('assets/legal/cookie-policy.svg',root)}">
      <h2 id="privacy-title">Your privacy matters.</h2>
      <p>We use essential technologies to keep this site working. You can also allow analytics, advertising and external video tools. Choose what works for you. <a href="${new URL('cookie-policy/',root)}">Cookie Policy</a></p>
      <div class="privacy-actions">${actions}<button data-settings aria-haspopup="dialog">Customise</button></div>
    </aside>
    <dialog id="preferences" aria-labelledby="preference-title">
      <button class="icon-button dialog-close" aria-label="Close preferences"><svg aria-hidden="true"><use href="#close"/></svg></button>
      <h2 id="preference-title">Your cookies, your choice.</h2>
      <p id="media-note" hidden>These videos use files hosted on digitalhopemedia.in. Allow external media to watch here.</p>
      <p ${signal?'':'hidden'}>Your browser’s privacy signal is on. No analytics or advertising is active.</p>
      <section><h3>Essential</h3><strong>Always on</strong>
        <p>Digital Hope Media remembers your choices, policy version and save time in this browser’s local storage (dhm.privacy) until you clear it. This record stays on your device.</p></section>
      <section ${external?'':'hidden'}><label for="media-choice">External Media</label>
        <input type="checkbox" id="media-choice">
        <p>When you open a testimonial, your browser requests an MP4 and poster from Digital Hope Media at digitalhopemedia.in. Its host receives your IP address and browser details. This site stores no playback preferences. Host cookies and log retention are unconfirmed.</p></section>
      <p>Analytics and advertising are off. Neither is installed on this site.</p>
      <div class="privacy-actions">${actions}<button data-choice="save">Save My Choices</button></div>
    </dialog>
    <p id="privacy-feedback" role="status"></p>`);
  const banner = document.querySelector('#privacy-banner');
  const dialog = document.querySelector('#preferences');
  const checkbox = dialog.querySelector('input');
  const feedback = document.querySelector('#privacy-feedback');
  const permission = document.querySelector('#media-permission');
  let pending = null;
  function read() {
    try {
      const item = JSON.parse(localStorage.getItem(key));
      if (item?.version === version && typeof item.media === 'boolean') return item;
    } catch { /* Storage may be disabled. Default to off. */ }
    return null;
  }
  let choice = read();
  function sync() {
    if (permission) permission.hidden = !external || !!choice?.media;
    banner.hidden = !!choice || dialog.open || !external;
    checkbox.checked = !!choice?.media;
    if (!choice?.media && external) document.dispatchEvent(new Event('media-withdrawn'));
  }
  function openSettings(callback = null) {
    pending = callback;
    dialog.querySelector('#media-note').hidden = !callback;
    checkbox.checked = !!choice?.media;
    dialog.showModal();
  }
  window.requestTestimonial = callback => {
    if (!external || choice?.media) callback();
    else openSettings(callback);
  };
  dialog.querySelector('.dialog-close').onclick = () => dialog.close();
  dialog.onclose = () => {
    pending = null;
    sync();
    if (!banner.hidden && document.activeElement === document.body) banner.querySelector('[data-settings]').focus();
  };
  document.querySelectorAll('[data-settings]').forEach(button => {
    button.onclick = () => openSettings();
  });
  document.querySelectorAll('[data-choice]').forEach(button => {
    button.onclick = () => {
      const action = button.dataset.choice;
      choice = { version, media: external && (action === 'yes' || (action === 'save' && checkbox.checked)), saved: Date.now() };
      try {
        localStorage.setItem(key, JSON.stringify(choice));
      } catch {
        feedback.textContent = 'Browser storage unavailable. Your choice applies to this page only.';
        setTimeout(() => feedback.textContent = '', 6000);
      }
      if (dialog.open) dialog.close();
      sync();
      if (choice.media && pending) pending();
      pending = null;
    };
  });
  window.addEventListener('storage', event => {
    if (!event.key || event.key === key) { choice = read(); sync(); }
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) { choice = read(); sync(); }
  });
  sync();
})();
