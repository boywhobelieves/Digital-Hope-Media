(() => {
  const root = new URL('.', document.currentScript.src);
  const key = 'dhm.privacy';
  const version = 2;
  const signal = navigator.globalPrivacyControl || navigator.doNotTrack === '1';
  const external = new URL('https://digitalhopemedia.in/').origin !== location.origin;
  const actions = '<button data-choice="yes">Accept All</button><button data-choice="no">Reject Optional</button>';
  document.body.insertAdjacentHTML('beforeend', `
    <aside id="privacy-banner" aria-labelledby="privacy-title" hidden>
      <img alt="" width="80" height="64" src="${new URL('assets/legal/cookie-policy.svg',root)}">
      <h2 id="privacy-title">Your privacy matters.</h2>
      <p>We use essential technologies to keep this site working. You can also allow analytics, site preferences and external video tools. Choose what works for you. <a href="${new URL('cookie-policy/',root)}">Cookie Policy</a></p>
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
        <p>Allowing external media loads testimonial thumbnails from digitalhopemedia.in. Opening a video requests its MP4 from the same host. Its host receives your IP address and browser details. This site stores no playback preferences. Host cookies and log retention are unconfirmed.</p></section>
      <section><label for="analytics-choice">Analytics</label>
        <input type="checkbox" id="analytics-choice" ${signal?'disabled':''}>
        <p>Allow Digital Hope Media to measure actions locally and include the landing page and campaign tags with enquiries. Session storage lasts for this tab. No details from your form go into analytics.</p></section>
      <section><label for="preference-choice">Site preferences</label>
        <input type="checkbox" id="preference-choice">
        <p>Remember a dismissed audit invitation for seven days, or hide it for 30 days after an enquiry, using this browser’s local storage. Otherwise we use this tab only.</p></section>
      <p>Booking opens Calendly only when requested. You can also follow a direct link to its site.</p>
      <p>No advertising tags or external analytics scripts are installed.</p>
      <div class="privacy-actions">${actions}<button data-choice="save">Save My Choices</button></div>
    </dialog>
    <p id="privacy-feedback" role="status"></p>`);
  const banner = document.querySelector('#privacy-banner');
  const dialog = document.querySelector('#preferences');
  const checkbox = dialog.querySelector('input');
  const feedback = document.querySelector('#privacy-feedback');
  const permission = document.querySelector('#media-permission');
  const posters = document.querySelectorAll('.film img[data-poster]');
  for (const image of posters) {
    image.onload = () => { image.hidden = !image.hasAttribute('src'); };
    image.onerror = () => { image.hidden = true; };
  }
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
    const allowMedia = !external || !!choice?.media;
    if (permission) permission.hidden = allowMedia;
    for (const image of posters) {
      if (!allowMedia) {
        image.hidden = true;
        image.removeAttribute('src');
      } else if (!image.hasAttribute('src')) {
        image.src = image.dataset.poster;
      }
    }
    banner.hidden = !!choice || dialog.open;
    dialog.querySelector('#analytics-choice').checked = !signal && !!choice?.analytics;
    dialog.querySelector('#preference-choice').checked = !!choice?.preferences;
    window.dhmConsent = {analytics:!signal && !!choice?.analytics, preferences:!!choice?.preferences};
    window.dispatchEvent(new Event('dhm-consent'));
    checkbox.checked = !!choice?.media;
    if (!choice?.media && external) document.dispatchEvent(new Event('media-withdrawn'));
  }
  function openSettings(callback = null) {
    sync();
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
      const selected = id => action === 'yes' || (action === 'save' && dialog.querySelector(id).checked);
      choice = { version, analytics: !signal && selected('#analytics-choice'), preferences:selected('#preference-choice'), media: external && (action === 'yes' || (action === 'save' && checkbox.checked)), saved: Date.now() };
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
