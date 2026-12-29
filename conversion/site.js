(() => {
  const cfg = window.DHM;
  const root = new URL('../',document.currentScript.src);
  const url = path => new URL(path,root).href;
  const page = document.body.dataset.page;
  const $ = selector => document.querySelector(selector);
  const mobile = matchMedia('(max-width:960px)');
  const seo = page==='seo';
  const ai = page==='ai-seo';
  const technical = page==='technical-seo';
  const localSEO = page==='local-seo';
  const shop = page==='ecommerce-seo';
  const international = page==='international-seo';
  const googleAds = page==='google-ads';
  const social = page==='social-media';
  const socialLink = $('#navigation [data-route="/services/social-media/"]');
  if(socialLink && socialLink.hash) socialLink.href=url('services/social-media/');
  if(socialLink && !$('#navigation [data-route="/services/content-marketing/"]')){
    const link=document.createElement('a');
    link.href=url('services/content-marketing/');
    link.dataset.route='/services/content-marketing/';
    link.textContent='Content Marketing';
    socialLink.after(link);
  }
  const content = page==='content-marketing';
  const mailLink = $('#navigation [data-route="/services/email-marketing/"]');
  if(mailLink?.hash) mailLink.href=url('services/email-marketing/');
  const mail = page==='email-marketing';
  const websiteLink = $('#navigation [data-route="/services/website-design/"]');
  if(websiteLink?.hash) websiteLink.href=url('services/website-design/');
  const webDesign = page==='website-design';
  const brandLink = $('#navigation [data-route="/services/branding-creative/"]');
  if(brandLink?.hash) brandLink.href=url('services/branding-creative/');
  const branding = page==='branding-creative';
  const india = page==='india';
  const usa = page==='usa';
  const uk = page==='uk';
  const australia = page==='australia';
  const canada = page==='canada';
  const uae = page==='uae';
  const markets = page==='locations' || india || usa || uk || australia || canada || uae;
  const hub = page==='services';
  for(const link of document.querySelectorAll('a[data-route="/services/"]')){
    if(link.hash==='#services') link.href=url('services/');
  }
  const cro = page==='conversion-rate-optimisation';
  // Static headers on previously approved pages may predate this service.
  if(websiteLink && !$('#navigation [data-route="/services/conversion-rate-optimisation/"]')){
    const link=document.createElement('a');
    link.dataset.route='/services/conversion-rate-optimisation/';
    link.href=url('services/conversion-rate-optimisation/');
    link.textContent=usa?'Conversion Rate Optimization':'Conversion Rate Optimisation';
    websiteLink.after(link);
  }
  const editorial = cro || branding || webDesign || mail || content || social;
  const reviewLabel = cro ? 'conversion' : branding ? 'brand' : webDesign ? 'website' : mail ? 'email' : content ? 'content' : 'social media';
  const editorialReview = cro ? '#cro-enquiry' : branding ? '#brand-enquiry' : webDesign ? '#web-enquiry' : mail ? '#mail-enquiry' : content ? '#content-enquiry' : '#social-review';
  const metaAds = page==='meta-ads';
  const paid = page==='paid-advertising' || googleAds || metaAds;
  // Older About and Contact headers use the route as a fallback marker.
  const metaLink = $('#navigation [data-route="/services/paid-advertising/meta-ads/"]');
  if(metaLink){
    metaLink.href=url('services/paid-advertising/meta-ads/');
    metaLink.removeAttribute('data-route');
  }
  const serviceNames = {
    'conversion-rate-optimisation':'Conversion Rate Optimisation', 'branding-creative':'Branding & Creative Design', 'website-design':'Website Design & Development', 'email-marketing':'Email Marketing', 'content-marketing':'Content Marketing', 'social-media':'Social Media Marketing', 'meta-ads':'Meta Ads', 'google-ads':'Google Ads', 'paid-advertising':'Paid Advertising',
    'international-seo':'International SEO',
    'seo':'SEO', 'ai-seo':'AI SEO', 'local-seo':'Local SEO',
    'technical-seo':'Technical SEO', 'ecommerce-seo':'E-commerce SEO'
  };
  const service = Object.hasOwn(serviceNames,page);
  const eligible = service || ['home','about-us'].includes(page);
  const promo = eligible || page==='contact-us';
  const read = (key,local=false) => {
    try {return (local?localStorage:sessionStorage).getItem('dhm.'+key)} catch {return null}
  };
  function write(key,val,local=false) {
    try {
      const storage=local?localStorage:sessionStorage;
      if(val===null) storage.removeItem('dhm.'+key);
      else storage.setItem('dhm.'+key,val);
      return true;
    } catch {return false}
  }
  function consent() {
    if (!window.dhmConsent?.preferences || Number(read('until',true))<=Date.now()) write('until',null,true);
    if (!window.dhmConsent?.analytics) return write('source',null);
    if (read('source')) return;
    const source={landing:page};
    const params=new URLSearchParams(location.search);
    for (const key of ['utm_source','utm_medium','utm_campaign','utm_content','utm_term']) {
      const value=params.get(key);
      if (value && /^[a-z0-9_-]{1,64}$/i.test(value) && !/\d{7}/.test(value)) source[key]=value;
    }
    write('source',JSON.stringify(source));
  }
  addEventListener('dhm-consent',consent);
  consent();
  function track(event,params={}) {
    if (!window.dhmConsent?.analytics) return;
    const context=service ? {page_type:'service',service_name:page.replaceAll('-','_'),service_category:cro?'conversion_rate_optimisation':branding?'branding_creative':webDesign?'website_design':mail?'email_marketing':content?'content_marketing':social?'social_media':paid?'paid_advertising':'organic_search'} : {page_type:page};
    (window.dataLayer ||= []).push({event,...context,...params});
  }
  if(googleAds){
    document.addEventListener('click',event=>{
      const choice=event.target.closest('#print-shop [data-decision]');
      if(choice)track('keyword_decision',{selection:choice.dataset.decision});
    });
  }else if(paid){
    document.addEventListener('click',event=>{
      const choice=event.target.closest('[data-frame],[data-channel]');
      if(choice)track(choice.dataset.frame?'studio_frame_select':'campaign_channel_select',
        {selection:choice.dataset.frame || choice.dataset.channel});
    });
  }
  if(technical){
    const events = {
      technical_seo_hero:['technical_hero_interaction','technical_seo_hero'],
      'the-case-of-the-missing-course':['migration_example_interaction','missing_course_example'],
      technical_audit_demo:['audit_demo_interaction','technical_audit_demo']
    };
    document.addEventListener('dhm-step',e=>{
      const [name,cta_location]=events[e.target.id];
      track(name,{cta_location,step:e.detail});
    });
  }
  if(ai){
    const events = { 'the-chocolate-test':['ai_example_interaction','chocolate_test'],
      ai_comparison:['ai_comparison_interaction','ai_comparison'],visibility_report:['report_demo_interaction','visibility_report'] };
    document.addEventListener('dhm-step', e=>{
      const [name,cta_location]=events[e.target.id];
      track(name,{cta_location,step:e.detail});
    });
  }
  if(service){
    let viewed=false;
    function view(){
      if(!viewed && window.dhmConsent?.analytics){
        viewed=true;
        track('service_view');
      }
    }
    view();
    addEventListener('dhm-consent',view);
    for(const detail of document.querySelectorAll('.explore details,.case details,.faq-list details')){
      let wasOpen=detail.open;
      detail.addEventListener('toggle',()=>{
        if(detail.open && !wasOpen)track('service_detail_open',{cta_location:placement(detail),detail_name:detail.querySelector('h3').textContent});
        wasOpen=detail.open;
      });
    }
  }
  function placement(el) {
    if(editorial && el.closest('#offer'))return cro?'cro_popup':branding?'brand_popup':webDesign?'website_popup':mail?'email_popup':content?'content_popup':'social_popup';
    if(paid && el.closest('#offer'))return 'campaign_popup';
    if(international && el.closest('#offer'))return 'market_popup';
    if(shop && el.closest('#offer'))return 'store_popup';
    if(localSEO && el.closest('#offer'))return 'local_popup';
    if(technical && el.closest('#offer'))return 'technical_popup';
    if(technical && el.closest('#technical_service_explorer [data-book]'))return 'technical_migration';
    if(service && el.closest('#offer'))return ai?'ai_seo_popup':'seo_popup';
    if(el.closest('.sticky-actions'))return 'sticky';
    if(el.closest('.wa-float'))return 'floating';
    if(el.closest('.promo'))return 'announcement';
    const area=el.closest('header,footer,dialog,section');
    return area?.localName==='section' ? area.id || area.classList[0] || 'body' : area?.localName || 'body';
  }
  const waIcon='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15l-.94 1.16c-.17.2-.34.22-.64.07-1.73-.86-2.86-1.54-4.01-3.5-.3-.52.3-.49.87-1.62.1-.2.05-.37-.02-.52l-.92-2.2c-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.06 2.88 1.21 3.08c.15.2 2.09 3.2 5.07 4.48 1.89.81 2.63.88 3.58.74.58-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.79a9.86 9.86 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.38A9.86 9.86 0 1 1 12.05 21.79M12.05 0a11.88 11.88 0 0 0-10.3 17.81L.06 24l6.3-1.65A11.88 11.88 0 1 0 12.05 0" fill-rule="evenodd"/></svg>';
  const wa = cfg.whatsapp+'?text='+encodeURIComponent(cfg.messages[page]||cfg.messages.home);
  const link = 'href="'+wa+'" target="_blank" rel="noopener noreferrer"';
  const book = '<a data-book href="'+cfg.booking+'">Book a Free Call ↗</a>';
  const insert = html => document.body.insertAdjacentHTML('beforeend',html);
  const close = '<button type="button" class="close-x" aria-label="Close">×</button>';
  if (promo && !read('banner')) {
    const bar=document.createElement('div');
    bar.className='promo';
    bar.innerHTML='<i class="clay sun" aria-hidden="true"></i><span></span><button class="desktop-promo" data-audit></button><button class="mobile-promo" data-audit></button>'+close;
    bar.querySelectorAll('span,[data-audit]').forEach((el,i)=>el.textContent=editorial ? [cro?'Where do your visitors get stuck?':branding?'Have a question about your brand?':webDesign?'Have a question about your website?':mail?'Have a question about your emails?':'Have a question about your content?', `Get a free ${reviewLabel} review →`, `Free ${reviewLabel} review →`][i] : cfg.banner[i]);
    bar.querySelector('.close-x').onclick=()=>{write('banner',1);bar.remove();refresh()};
    $('header').before(bar);
    if(service)document.documentElement.style.removeProperty('--promo');
  }
  if (markets || hub || promo || page==='free-marketing-audit') {
    insert(`<a class="wa-float" ${link} aria-label="Chat on WhatsApp">${waIcon}<span>Have a quick question?<br>We're just a message away.</span></a>
    <nav class="sticky-actions" hidden aria-label="Quick contact">${book}<a ${link}>${waIcon}WhatsApp</a></nav>`);
  }

  let bookingOpen=false;
  let widget;
  let originButton, bookingLocation;
  const confirmed = new Set();
  insert(`<dialog class="call-sheet" aria-labelledby="book-title">${close}<h2 id="book-title">Book a free ${cfg.callMinutes}-minute call</h2>
    <p>We’ll use your information to arrange and follow up on your conversation with us. <a href="${url('privacy-policy/')}">Privacy Policy</a></p>
    <p>Opening the scheduler connects to Calendly, which may use cookies. Choose a time in your own time zone.</p>
    <button class="button button-gold">Open Calendly ↗</button>
    <p role="status"></p><a href="${cfg.booking}" target="_blank" rel="noopener noreferrer">Book directly on Calendly ↗</a></dialog>`);
  const sheet=$('.call-sheet');
  const launch=sheet.querySelector('.button');
  function widgetResources(){
    if (widget) return widget;
    widget=Promise.all(['css','js'].map(ext=>new Promise((resolve,reject)=>{
      const css=ext==='css';
      const el=document.createElement(css?'link':'script');
      const path='https://assets.calendly.com/assets/external/widget.'+ext;
      if(css){el.href=path;el.rel='stylesheet'}else el.src=path;
      el.onload=resolve;
      el.onerror=reject;
      document.head.append(el);
    })));
    return widget;
  }
  const frame=()=>$('.calendly-overlay iframe');
  addEventListener('message', e=>{
    if(!bookingOpen || e.origin!=='https://calendly.com' || !frame() || e.source!==frame().contentWindow ||
       e.data?.event!=='calendly.event_scheduled') return;
    const uri=e.data.payload?.event?.uri;
    if(typeof uri!=='string'||!/^https:\/\/api\.calendly\.com\/scheduled_events\/[\w-]+$/.test(uri)||confirmed.has(uri))return;
    confirmed.add(uri);
    track('appointment_booked');
  });
  function endBooking(){
    if(!bookingOpen)return;
    bookingOpen=false;
    window.Calendly?.closePopupWidget?.();
    document.querySelectorAll('[data-book-inert]').forEach(el=>{el.inert=false;delete el.dataset.bookInert});
    originButton?.focus({preventScroll:true});
    refresh();
  }
  launch.onclick=async()=>{
    if(bookingOpen||launch.disabled)return;
    const status=sheet.querySelector('[role=status]');
    launch.disabled=true;
    status.textContent='Opening Calendly…';
    try{
      await Promise.race([widgetResources(),new Promise((_,fail)=>setTimeout(fail,8000))]);
      if(!sheet.open)return;
      const event=new URL(cfg.booking);
      event.searchParams.set('primary_color','245466');
      event.searchParams.set('background_color','fff8e9');
      event.searchParams.set('text_color','28383d');
      window.Calendly.initPopupWidget({url:event.href});
      const overlay=$('.calendly-overlay');
      if(!overlay || !frame()) throw Error();
      bookingOpen=true;
      sheet.close();
      overlay.setAttribute('role','dialog');
      overlay.setAttribute('aria-modal','true');
      overlay.setAttribute('aria-label','Calendly scheduling');
      frame().title='Schedule your discovery call';
      const exit=document.createElement('button');
      exit.className='booking-exit';
      exit.textContent='Close ×';
      exit.onclick=endBooking;
      overlay.append(exit);
      for(const node of document.body.children) if(node!==overlay && !node.inert && !node.contains(overlay)){
        node.inert=true;node.dataset.bookInert='';
      }
      exit.focus();
      const observer=new MutationObserver(()=>{
        if(!overlay.isConnected){observer.disconnect();endBooking()}
      });
      observer.observe(document.body,{childList:true,subtree:true});
      track('calendly_open',{cta_location:bookingLocation});
      refresh();
    }catch{
      status.textContent="We couldn't load the scheduler. Use the direct link below.";
    }finally{launch.disabled=false}
  };
  function openCall(el){
    if(bookingOpen || sheet.open)return;
    originButton=el;bookingLocation=placement(el);
    const parent=el.closest('dialog');
    if(parent){parent.close();originButton=$('header [data-book]')}
    sheet.querySelector('[role=status]').textContent='';
    sheet.showModal();
  }
  if(promo){
    const markup=window.auditMarkup.replaceAll('../privacy-policy/',url('privacy-policy/')).replaceAll('../terms-and-conditions/',url('terms-and-conditions/')).replace('../api/leads',url(cfg.endpoint));
    insert(`<dialog id="offer" aria-labelledby="offer-heading">${close}<div class="audit-layout">
      <div class="pitch"><img class="miniature" loading="lazy" src="${url('assets/dhm-art-1.webp')}" width="512" height="512" alt="">
      <p class="eyebrow">A LITTLE SOMETHING FROM US</p><h2 id="offer-heading">Your website might be hiding a few <mark>bright opportunities.</mark></h2>
      <p>Let's find them together.</p><p>Get a free, personalised marketing audit and discover what could be holding your business back.</p>
      <ul><li>Search visibility and SEO opportunities.</li><li>Website experience and conversion improvements.</li><li>Actionable recommendations for your next steps.</li></ul></div>
      <div>${markup}<a class="talk-instead" data-book href="${cfg.booking}">Prefer to talk? Book a free 30-minute call ↗</a></div></div></dialog>
      <aside class="invitation-small" hidden><button data-audit>Get a free marketing audit →</button>${close}</aside>`);
  }
  const offer=$('#offer'), invite=$('.invitation-small');
  if(editorial && invite)invite.querySelector("[data-audit]").textContent=`Get a free ${reviewLabel} review →`;
  if(seo){
    offer.querySelector('h2').innerHTML='Your next customer might <mark>already be searching.</mark>';
    offer.querySelector('.pitch p:not(.eyebrow)').remove();
    offer.querySelector('.pitch p:not(.eyebrow)').textContent="Let's find out what's standing between your website and the people looking for what you offer.";
    const benefits=['Discover missed search opportunities.','Identify potential website issues.','Get practical recommendations.'];
    offer.querySelectorAll('li').forEach((el,i)=>el.textContent=benefits[i]);
    offer.querySelector('.talk-instead').textContent='Prefer to talk? Book a free call.';
    offer.querySelector('form button').firstChild.textContent='Get My Free SEO Audit';
    offer.querySelector('img').src=url('services/seo/art/piece-0.webp');
  }
  if(ai){
    offer.querySelector('h2').innerHTML='What does your website <mark>tell AI about you?</mark>';
    offer.querySelector('.pitch p:not(.eyebrow)').remove();
    offer.querySelector('.pitch p:not(.eyebrow)').textContent='Discover opportunities to make your website clearer, more useful and easier to understand.';
    offer.querySelector('.talk-instead').textContent='Book a Free AI SEO Consultation ↗';
    offer.querySelector('form button').firstChild.textContent='Get My Free Marketing Audit';
    offer.querySelector('img').src=url('services/ai-seo/art/tile-3.webp');
  }
  if(shop || international || editorial || paid){
    const review=editorial ? $(editorialReview) : paid ? $('#review-band') : $(international?'#market-review':'#store-review');
    offer.querySelector('form').replaceWith(review.querySelector('form').cloneNode(true));
    offer.querySelector('h2').textContent=review.querySelector('h2').textContent;
    offer.querySelector('.pitch img').src=cro ? url('services/conversion-rate-optimisation/pottery.svg') : branding ? url('services/branding-creative/worktable.svg') : webDesign ? url('services/website-design/studio.webp') : mail ? url('services/email-marketing/post.webp') : content ? url('services/content-marketing/shelf.webp') : social ? url('services/social-media/flowers.webp') : metaAds ? url('services/paid-advertising/meta-ads/lamp.webp') : googleAds ? url('services/paid-advertising/google-ads/art/desk.webp') : paid ? url('services/paid-advertising/art/tart.webp') : international ? url('services/seo/international-seo/art/case.webp') : url('services/seo/ecommerce-seo/art/sunday.webp');
    offer.querySelectorAll('.pitch p:not(.eyebrow),.pitch ul').forEach(el=>el.remove());
    offer.querySelector('.pitch').append(review.querySelector('p').cloneNode(true));
  }
  if(localSEO){
    offer.querySelector('form').replaceWith($('#local_review form').cloneNode(true));
    offer.querySelector('h2').textContent=$('#local_review h3').textContent;
  }
  if(technical){
    const pitch=offer.querySelector('.pitch');
    pitch.querySelector('.eyebrow').textContent='SOMETHING FEELS OFF?';
    pitch.querySelector('h2').innerHTML='Your website might be trying <mark>to tell you something.</mark>';
    pitch.querySelector('p:not(.eyebrow)').remove();
    pitch.querySelector('p:not(.eyebrow)').textContent="Slow pages, missing search results or an unexpected traffic drop? Let's take a closer look.";
    pitch.querySelector('ul').remove();
    pitch.querySelector('img').src=url('services/seo/technical-seo/art/inspect.webp');
    offer.querySelector('form').replaceWith($('#technical_review form').cloneNode(true));
    offer.querySelector('form button').firstChild.textContent='Take a Look at My Website';
    offer.querySelector('.talk-instead').textContent='Prefer to talk? Book a free call.';
  }
  let shown=false, trigger='', depth=0;
  function suppress(success){
    shown=true;
    write('seen',1);
    if(window.dhmConsent?.preferences){
      const days=success?cfg.popup.successDays:cfg.popup.dismissDays;
      write('until',Math.max(+read('until',true),Date.now()+days*86400000),true);
    }
    if(invite)invite.hidden=true;
  }
  function dismiss(){
    suppress(false);
    track('audit_popup_close',{popup_trigger:trigger,cta_location:placement(offer)});
    refresh();
  }
  if(offer){
    offer.onclose=dismiss;
    invite.querySelector('.close-x').onclick=dismiss;
  }
  function showAudit(reason){
    if(!offer||bookingOpen||$('dialog[open]'))return;
    trigger=reason;
    shown=true;write('seen',1);
    invite.hidden=true;
    offer.showModal();
    track('audit_popup_view',{popup_trigger:reason,cta_location:cro?'cro_popup':branding?'brand_popup':webDesign?'website_popup':mail?'email_popup':content?'content_popup':social?'social_popup':paid?'campaign_popup':international?'market_popup':shop?'store_popup':localSEO?'local_popup':technical?'technical_popup':ai?'ai_seo_popup':seo && reason==='inline'?'seo_hero':reason});
  }
  document.addEventListener('keydown',e=>{
    if(e.key!=='Escape')return;
    if(bookingOpen)endBooking();
    else if(invite && !invite.hidden && !$('dialog[open]'))dismiss();
  });
  const sticky=$('.sticky-actions');
  const hero=$('[data-hero],.journey,.dawn');
  const footer=$('footer');
  const started=performance.now();
  function refresh(){
    if(!sticky)return;
    document.body.style.setProperty('--bar-shift',$('.promo')?-Math.min(40,Math.max(0,scrollY))+'px':'0px');
    if($('.letter') && !matchMedia('(prefers-reduced-motion: reduce)').matches) $('.letter').style.translate='0 '+Math.min(scrollY*.035,16)+'px';
    const bottom=footer.getBoundingClientRect().top <= innerHeight;
    const auditZone=editorial ? $(editorialReview).getBoundingClientRect() : paid ? $('#review-band').getBoundingClientRect() : international ? $('#market-review').getBoundingClientRect() : shop ? $('#store-review').getBoundingClientRect() : localSEO ? $('#local_review').getBoundingClientRect() : technical ? $('#technical_review').getBoundingClientRect() : seo && $('#seo_audit').getBoundingClientRect();
    const readingAudit=auditZone && auditZone.top<innerHeight && auditZone.bottom>0;
    if(invite && readingAudit)invite.hidden=true;
    const pressZone=editorial ? $(cro?'#booking-lab':branding?'#brand-studio':webDesign?'#design-studio':mail?'#post-office':content?'#publishing-studio':'#content-studio').getBoundingClientRect() : metaAds ? $('#creative-studio').getBoundingClientRect() : googleAds && $('.press-game').getBoundingClientRect();
    const choosingSearch=pressZone && pressZone.top<innerHeight && pressZone.bottom>0;
    if(invite && choosingSearch)invite.hidden=true;
    const exploring=(hub || markets) && (uae ? ['#table-demo','#uae-plan'] : canada ? ['#pickup-demo','#canada-plan'] : australia ? ['#day-in-business','#australia-plan'] : uk ? ['#biscuit-tin','#uk-plan'] : usa ? ['#estimate-desk','#us-plan'] : india ? ['#reach','#india-plan'] : markets ? ['#markets','#discuss-market'] : ['#start-here','#discuss-project']).some(id=>{
      const box=$(id).getBoundingClientRect();
      return box.top<innerHeight && box.bottom>0;
    });
    const busy=exploring||choosingSearch||readingAudit||bookingOpen||document.hidden||$('dialog[open],#menu-toggle[aria-expanded=true],.dropdown[open],.dhm-form:focus-within,#privacy-banner:not([hidden])')||window.visualViewport?.height<innerHeight*.78;
    depth=Math.max(depth,scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight));
    const [seconds,minimum]=cfg.popup[mobile.matches?'mobile':'desktop'];
    if(eligible&&!shown&&!busy&&!bottom&&!read('seen')&&!(+read('until',true)>Date.now()) &&
       performance.now()-started>=seconds*1000 && depth>=minimum){
      shown=true;write('seen',1);
      if(mobile.matches){invite.hidden=false;trigger='mobile_invite'}
      else showAudit('scroll_time');
    }
    if(invite && bottom)invite.hidden=true;
    const activeControl=(ai||technical||localSEO||shop||international||editorial||paid) && document.activeElement.closest('.ai-deck,.questions,.demonstration') && document.activeElement.getBoundingClientRect();
    const interacting=activeControl && activeControl.bottom>0 && activeControl.top<innerHeight;
    sticky.hidden=!mobile.matches||!!busy||!!interacting||bottom||!hero||hero.getBoundingClientRect().bottom>0;
  }
  if(sticky){
    let scheduled=false;
    function update(){
      if(!scheduled)requestAnimationFrame(()=>{scheduled=false;refresh()});
      scheduled=true;
    }
    for(const type of ['scroll','resize','focusin','focusout','visibilitychange','dhm-consent']) addEventListener(type,update,true);
    window.visualViewport?.addEventListener('resize',update);
    for(const [seconds] of [cfg.popup.mobile,cfg.popup.desktop])setTimeout(update,seconds*1000+50);
    new MutationObserver(update).observe(document.body,{attributes:true,subtree:true,attributeFilter:['open','aria-expanded']});
    refresh();
  }
  document.addEventListener('click',e=>{
    const el=e.target.closest('button,a');
    if(!el)return;
    if(el.matches('dialog .close-x'))el.closest('dialog').close();
    if(el.hasAttribute('data-book')&&!e.ctrlKey&&!e.metaKey){e.preventDefault();openCall(el)}
    if(el.hasAttribute('data-audit') && !e.ctrlKey && !e.metaKey){
      if(el.matches('a'))e.preventDefault();
      showAudit(el.closest('.promo')?'announcement':el.closest('.invitation-small')?'mobile_invite':'inline');
    }
    if(international && el.matches('#travel-hero .buttons a,#market-services a,#market-final [data-book]'))track('service_click',{cta_location:placement(el)});
    if(shop && el.matches('#store-hero a,#store-scope a,#store-final [data-book]'))track('service_click',{cta_location:placement(el)});
    if(technical && el.matches('#technical_pricing a,#technical_ai a,#technical_definition a,#technical_seo_hero a[href^="#"],#technical_review .text-link'))track('service_click',{cta_location:placement(el)});
    if(ai && el.matches('#ai_seo_founder a:not([data-book]),#ai_seo_pricing a,#ai_seo_faq a,#ai_seo_services a'))track('service_click',{cta_location:placement(el)});
    if(seo && el.matches('#seo_founder a,#seo_pricing a,#seo_audit a:not(.disclosure a)'))track('service_click',{cta_location:placement(el)});
    const type=el.href?.startsWith('https://wa.me/')?'whatsapp_click':el.protocol==='tel:'?'phone_click':el.protocol==='mailto:'?'email_click':el.matches('[data-route^="/services/"],.service-choice,.service-path')?'service_click':null;
    if(content && el.matches('[data-print-brief]'))track('worksheet_print_click',{cta_location:'publishing-studio'});
    if(type)track(type,{cta_location:placement(el)});
  });
  const receipt=$('#receipt');
  if(receipt && (read('receipt')===page || history.state?.submitted===page)){
    history.replaceState({submitted:page},'');
    write('receipt',null);
    $('#neutral').hidden=true;
    receipt.hidden=false;
    $('#neutral').remove();
  }else if(receipt)receipt.remove();

  for(const form of document.querySelectorAll('.dhm-form')){
    const kind=form.dataset.kind;
    const fields=form.elements;
    const status=form.querySelector('[role=status]');
    const button=form.querySelector('button');
    // GitHub Pages cannot receive POST requests. Keep the draft under visitor control.
    const emailDraft=location.hostname.endsWith('.github.io') && cfg.endpoint==='api/leads';
    if(emailDraft){
      button.textContent='Open email draft ↗';
      const note=document.createElement('small');
      note.textContent='Review and send your request in your email app. You can also write to ';
      const address=document.createElement('a');
      address.href='mailto:'+cfg.email;
      address.textContent=cfg.email;
      note.append(address);
      button.before(note);
    }
    const original=button.innerHTML;
    let busy=false, begun=false, attempt;
    button.disabled=false;
    if(kind==='contact' && fields.currency){
      fields.currency.onchange=()=>{
        const ranges=cfg.ranges[fields.currency.value];
        fields.budget.disabled=fields.budget.hidden=!ranges;
        fields.amount.disabled=fields.amount.hidden=!!ranges;
        form.querySelector(".budget-label").htmlFor=ranges?"monthly-budget":"monthly-amount";
        fields.amount.value='';
        fields.budget.replaceChildren(new Option('Choose a range',''),...(ranges||[]).map(v=>new Option(v,v)));
      };
      fields.currency.onchange();
      form.querySelector('.pick').onchange=()=>{
        const selected=new FormData(form).getAll('services');
        form.querySelector('.pick summary').textContent=selected.join(', ')||'What can we help you with?';
        if(selected.length)status.textContent='';
      };
    }
    const interest=new URLSearchParams(location.search).get('service');
    if(kind==='contact' && !hub && !markets && Object.hasOwn(serviceNames,interest)){
      const first=[...form.querySelectorAll('[name=services]')].find(
        input=>input.value.startsWith(serviceNames[interest]) ||
          (interest==='ai-seo' && input.value.startsWith('AI Search')) ||
          (interest==='seo' && input.value.includes('(SEO)'))
      );
      if(first && !new FormData(form).has('services')){
        first.checked=true;
        first.dispatchEvent(new Event('change',{bubbles:true}));
      }
    }
    const formContext=()=>({form_type:kind,cta_location:placement(form)});
    form.oninput=()=>{
      if(!begun){begun=true;track(kind+'_form_start',formContext())}
      attempt=null;
    };
    form.addEventListener('invalid',event=>{
      const details=event.target.closest('details');
      if(details)details.open=true;
      if(!form.dataset.invalid)track('form_error',{form_type:kind,error_type:'validation'});
      form.dataset.invalid='true';
      setTimeout(()=>delete form.dataset.invalid,100);
    },true);
    if(fields.project_type || branding)fields.notes.oninput=()=>fields.website.setCustomValidity('');
    if(fields.topic)fields.topic.oninput=()=>fields.website.setCustomValidity('');
    fields.website.oninput=()=>fields.website.setCustomValidity('');
    fields.website.onblur=()=>{
      const value=fields.website.value.trim();
      if(value && !value.includes(':'))fields.website.value='https://'+value;
    };
    form.onsubmit=async e=>{
      e.preventDefault();
      if(busy)return;
      const website=fields.website.value.trim();
      if((fields.project_type || branding) && !website && !fields.notes.value.trim()){
        fields.website.setCustomValidity(branding ? 'Enter a public URL or describe your business below.' : 'Enter your website URL or describe your project below.');
        fields.website.reportValidity();
        return;
      }
      if(fields.topic && !website && !fields.topic.value.trim()){
        fields.website.setCustomValidity('Enter a public page URL or add a topic below.');
        fields.website.reportValidity();
        return;
      }
      if(website){
        let address;
        try{address=new URL(website)}catch{}
        if(!address?.hostname.includes('.') || !['https:','http:'].includes(address.protocol) || address.username || address.password){
          fields.website.setCustomValidity('Enter a website address such as https://example.com.');
          fields.website.reportValidity();
          return;
        }
      }
      const values=new FormData(form);
      const data=Object.fromEntries(values);
      if(service && kind==='audit')data.service=serviceNames[page];
      if(kind==='contact'){
        data.services=values.getAll('services');
        if(!data.services.length){
          form.querySelector('.pick').open=true;
          form.querySelector('.pick input').focus();
          status.textContent='Choose at least one service, or select the last option if you’re not sure.';
          track('form_error',{form_type:kind,error_type:'services'});
          return;
        }
      }
      if(emailDraft){
        if(data.fax)return;
        if(!data.budget && !data.amount)delete data.currency;
        const subject=cro?'CRO — Free conversion review':branding?'Branding — Free review':webDesign?'Website design — Free review':mail?'Email marketing — Free review':content?'Content marketing — Free review':social?'Social media — Free review':metaAds?'Meta Ads — Free campaign review':googleAds?'Google Ads — Free review':paid?'Paid Advertising — Free campaign review':international?'International SEO — Free market review':shop?'E-commerce SEO — Free store review':localSEO?'Local SEO — Free local visibility review':technical?'Technical SEO Services — Website review request':ai?'AI SEO page — Free marketing audit request':seo?'SEO service page — Free audit request':kind==='audit'?'Free marketing audit request':usa?'Website inquiry':'Website enquiry';
        const body=Object.entries(data).filter(([key,value])=>key!=='fax' && value)
          .map(([key,value])=>key[0].toUpperCase()+key.slice(1).replaceAll('_',' ')+': '+value).join('\r\n');
        const draft='mailto:'+cfg.email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(body);
        if(draft.length>1900){
          status.textContent='This draft is too long for an email link. Please copy your details into an email to '+cfg.email+'.';
          status.focus();
          return;
        }
        status.textContent='Please send the draft in your email app. If it didn’t open, email '+cfg.email+'.';
        location.assign(draft);
        return;
      }
      busy=true;button.disabled=true;
      status.textContent='Sending a little hope your way...';
      try{
        attempt ||= crypto.randomUUID();
        const source=window.dhmConsent?.analytics?JSON.parse(read('source')||'{}'):{};
        const attribution=window.dhmConsent?.analytics?{...source,submission:page,cta:form.closest('dialog')?trigger:'form'}:{};
        const response=await fetch(url(cfg.endpoint),{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({kind,data,attribution,id:attempt}),signal:AbortSignal.timeout(25000)});
        const result=await response.json();
        if(!response.ok||result.received!==true)throw Error();
        if(!result.duplicate)track('generate_lead',formContext());
        suppress(true);
        const target=kind==='audit'?'audit-thank-you':'thank-you';
        form.reset();
        if(!write('receipt',target)){
          status.textContent=kind==='audit'?'Your free audit request has been received.':'Your message has been received.';
          status.focus();
          button.hidden=true;
          return;
        }
        location.assign(url(target+'/'));
      }catch{
        track('form_error',{form_type:kind,error_type:'submission'});
        status.innerHTML=`<strong>Well, that wasn't part of the plan.</strong><br>Something went wrong while sending your message. Please try again or reach us directly at <a href="mailto:${cfg.email}">${cfg.email}</a>.`;
        status.focus();button.textContent='Try Again →';button.disabled=false;busy=false;
      }
    };
    addEventListener('pageshow',e=>{
      if(e.persisted){busy=false;button.disabled=false;button.innerHTML=original;status.textContent='';refresh()}
    });
  }
})();
