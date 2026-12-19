/* Local design prototype. No network submission, storage or analytics. */
(() => {
 const root=document.documentElement;
 const body=document.body;
 const systemReduced=matchMedia('(prefers-reduced-motion: reduce)');
 let motionEnabled=!systemReduced.matches;
 let scheduled=false;
 const hero=document.querySelector('.hero');
 const stage=document.querySelector('.hero-stage');
 const landscape=document.querySelector('.hero-landscape');
 const copy=document.querySelector('.hero-copy');
 const scrollHint=document.querySelector('.hero-scroll');
 const clouds=Array.from(document.querySelectorAll('.cloud'));
 const motionButton=document.getElementById('motion-toggle');
 const toggleIcon=motionButton.querySelector('use');
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 function paintScene(){scheduled=false;}
 function schedule(){if(!scheduled){scheduled=true;requestAnimationFrame(paintScene)}}
 function setMotion(enabled){
  motionEnabled=enabled;
  body.classList.toggle('motion-off',!enabled);
  root.classList.toggle('motion-ready',enabled);
  motionButton.setAttribute('aria-pressed',String(!enabled));
  motionButton.setAttribute('aria-label',enabled?'Pause decorative motion':'Resume decorative motion');
  motionButton.title=enabled?'Pause decorative motion':'Resume decorative motion';
  toggleIcon.setAttribute('href',enabled?'#pause':'#play');
  if(!enabled){landscape.style.transform='';copy.style.transform='';copy.style.opacity='';scrollHint.style.opacity='';clouds.forEach(c=>c.style.transform='')}
  schedule();
 }
 setMotion(motionEnabled);
 addEventListener('scroll',schedule,{passive:true});
 addEventListener('resize',schedule,{passive:true});
 systemReduced.addEventListener('change',event=>setMotion(!event.matches));
 motionButton.addEventListener('click',()=>setMotion(!motionEnabled));
 document.getElementById('replay').addEventListener('click',()=>{
  // Native #top navigation keeps replay reliable across mobile browsers.
  if(motionEnabled){copy.style.animation='none';requestAnimationFrame(()=>{copy.style.animation='';schedule()})}
 });
 if('IntersectionObserver'in window){
  const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{
   if(entry.isIntersecting){entry.target.classList.add('is-visible');observer.unobserve(entry.target)}
  }),{threshold:.08,rootMargin:'0px 0px 80px 0px'});
  document.querySelectorAll('.reveal').forEach((element,index)=>{
   if(element.closest('.service-grid,.process-steps,.guide-grid'))element.style.transitionDelay=((index%3)*60)+'ms';
   observer.observe(element);
  });
 }
 const menuButton=document.querySelector('.menu-toggle');
 const mobileNav=document.getElementById('mobile-nav');
 function closeMenu(){mobileNav.hidden=true;menuButton.setAttribute('aria-expanded','false');menuButton.setAttribute('aria-label','Open navigation');menuButton.querySelector('use').setAttribute('href','#menu')}
 menuButton.addEventListener('click',()=>{
  const open=menuButton.getAttribute('aria-expanded')!=='true';
  mobileNav.hidden=!open;menuButton.setAttribute('aria-expanded',String(open));
  menuButton.setAttribute('aria-label',open?'Close navigation':'Open navigation');
  menuButton.querySelector('use').setAttribute('href',open?'#close':'#menu');
 });
 mobileNav.querySelectorAll('a,button').forEach(el=>el.addEventListener('click',closeMenu));
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&!mobileNav.hidden){closeMenu();menuButton.focus()}});
 document.addEventListener('click',event=>{if(!mobileNav.hidden&&!mobileNav.contains(event.target)&&!menuButton.contains(event.target))closeMenu()});
 document.querySelectorAll('[data-rail]').forEach(button=>button.addEventListener('click',()=>{
  const rail=document.getElementById(button.dataset.rail+'-rail');
  const first=rail.firstElementChild;
  const amount=(first.getBoundingClientRect().width+parseFloat(getComputedStyle(rail).gap))*Number(button.dataset.dir);
  rail.scrollBy({left:amount,behavior:motionEnabled?'smooth':'instant'});
 }));
 document.querySelectorAll('.rail').forEach(rail=>{
  const name=rail.id.replace('-rail','');
  const controls=Array.from(document.querySelectorAll('[data-rail="'+name+'"]'));
  function updateRailControls(){
   const max=rail.scrollWidth-rail.clientWidth;
   controls.forEach(button=>{button.disabled=Number(button.dataset.dir)<0?rail.scrollLeft<2:rail.scrollLeft>=max-2});
  }
  rail.addEventListener('scroll',updateRailControls,{passive:true});
  addEventListener('resize',updateRailControls,{passive:true});
  updateRailControls();
 });
 const workRail=document.getElementById('work-rail');
 let railQueued=false;
 function updateWorkPosition(){
  if(railQueued)return;railQueued=true;
  requestAnimationFrame(()=>{
   railQueued=false;
   const rect=workRail.getBoundingClientRect();
   const visible=Array.from(workRail.children).map((card,index)=>({index:index+1,rect:card.getBoundingClientRect()})).filter(item=>item.rect.right>rect.left+45&&item.rect.left<rect.right-45);
   if(visible.length){const first=visible[0].index;const last=visible[visible.length-1].index;document.getElementById('work-position').textContent=(first===last?first:first+'–'+last)+' of '+workRail.children.length+' project examples'}
  });
 }
 workRail.addEventListener('scroll',updateWorkPosition,{passive:true});
 addEventListener('resize',updateWorkPosition,{passive:true});
 updateWorkPosition();
 document.querySelectorAll('.stars').forEach(el=>{for(let i=0;i<5;i++){const icon=document.createElementNS('http://www.w3.org/2000/svg','svg');icon.setAttribute('aria-hidden','true');const use=document.createElementNS('http://www.w3.org/2000/svg','use');use.setAttribute('href','#star');icon.append(use);el.append(icon)}});
 const dialog=document.getElementById('preview-dialog');
 const content=document.getElementById('dialog-content');
 let lastTrigger=null;
 function openDialog(html,trigger){lastTrigger=trigger;content.innerHTML=html;dialog.showModal();dialog.querySelector('.dialog-close').focus()}
 function closeDialog(){dialog.close();if(lastTrigger&&lastTrigger.isConnected)lastTrigger.focus()}
 document.querySelector('.dialog-close').addEventListener('click',closeDialog);
 dialog.addEventListener('click',event=>{if(event.target===dialog){const rect=dialog.getBoundingClientRect();if(event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom)closeDialog()}});
 dialog.addEventListener('cancel',()=>{if(lastTrigger)lastTrigger.focus()});
 document.querySelectorAll('[data-action]').forEach(button=>button.addEventListener('click',()=>{
  const audit=button.dataset.action==='audit';
  const heading=audit?'Get a Free Audit':'Book a Call';
  const explanation=audit?'Tell us what you’re building and what you’d like to improve.':'Bring your questions. Let’s find a useful next step.';
  openDialog('<h2 id="dialog-title">'+heading+'</h2><p>'+explanation+'</p><p class="preview-label">Design preview only. This form does not send or save your information.</p><form class="preview-form"><label>Your name<input required name="name" autocomplete="name" placeholder="Your name"></label><label>Work email<input required name="email" type="email" autocomplete="email" placeholder="you@business.com"></label><label>Website<input name="website" type="url" placeholder="https://"></label><label>What’s on your mind?<textarea name="goal" rows="3" placeholder="What would you like to work on?"></textarea></label><button class="button button-ocean" type="submit">Preview request <svg><use href="#arrow"/></svg></button><p class="form-message" role="status"></p></form>',button);
  const form=content.querySelector('form');form.addEventListener('submit',event=>{event.preventDefault();form.querySelector('.form-message').textContent='Preview complete. No request was sent and no information was stored.'});
 }));
 const nextQuestions={
  dosshh:'How many of those leads turned into conversations with a buyer?',
  fashion:'Which product pages attracted the extra clicks, and did shoppers add anything to their baskets?',
  wellness:'Which ads brought in people who went on to book a session?',
  education:'How many separate students got in touch, and which courses interested them?',
  property:'Which listings drew the extra clicks, and did they lead to viewing requests?',
  photography:'How many people who found the studio on Maps went on to book a shoot?'
 };
 const cases={
  dosshh:["Dosshh Now — B2B lead generation", "Three B2B campaigns in the Dosshh Now Meta Ads account recorded 523 reported leads on INR 26,829.53 spend: an average INR 51.30 per reported lead. Reporting window: 20 August–12 December 2026. The largest B2B campaign recorded 399 leads at INR 40.14 per lead.", "Source: collected portfolio result R13, using export S030. Job-seeker and engagement campaigns are excluded. Attribution: 7-day click or 1-day view. These are platform-reported leads, not deduplicated qualified buyers or closed sales. The 17 leads from the separate Doosshnow account (S029) are not included in the 523 total."],
  fashion:['Fashion & ecommerce','Google Search Console recorded 4,164 clicks in September–November 2026, compared with 1,527 during the same months of 2025: 2,637 additional clicks and 172.7% growth.','This result includes branded searches. It measures clicks, not purchases or SEO-attributed revenue.'],
  wellness:['Wellness','The Meta Ads export records 22 website lead results on CAD 303.17 spend, giving a calculated CAD 13.78 per reported lead. Exported reporting window: 9 August 2025–12 December 2026.','Platform-reported website leads are not confirmed unique or qualified people or sales. Attribution: 7-day click, 1-day view or 1-day engaged view. The window does not establish continuous campaign activity.'],
  education:['Education','The GA4 export contains 59 contact_form_filled events. Engagement milestones and product-page visits are excluded from this figure.','Requested reporting range: 1 January 2021–11 December 2026. Tracking inception is unverified; this is not evidence of continuous tracking throughout that range. Unique or qualified enquiries are unverified.'],
  property:['Real estate','Google Search Console recorded 4,081 clicks in September–November 2026, compared with 3,094 a year earlier. That is 987 additional search clicks and 31.9% growth.','A search-visibility result. It does not establish property enquiries or sales. Unvalidated Google Ads conversions are excluded.'],
  photography:['Photography','Google Business Profile recorded 767 direction requests and 92 website-button clicks between 12 June 2025 and 9 December 2026.','These are recorded profile interactions. Directions do not confirm visits or bookings. Available-period totals are shown because monthly history was unavailable.']
 };
 document.querySelectorAll('[data-case]').forEach(button=>button.addEventListener('click',()=>{
  const item=cases[button.dataset.case];openDialog('<h2 id="dialog-title">'+item[0]+'</h2><p>'+item[1]+'</p><p class="source">'+item[2]+'</p><p class="preview-label"><strong>What we’d ask next</strong><br>'+nextQuestions[button.dataset.case]+'</p>',button);
 }));
 document.querySelectorAll('[data-service]').forEach(button=>button.addEventListener('click',()=>openDialog('<h2 id="dialog-title">'+button.dataset.service+'</h2><p>A focused service-page direction would continue this visual world with useful details, relevant evidence and a clear next step.</p><p class="preview-label">This prototype currently covers the homepage. No existing website URL has been changed.</p>',button)));
 document.querySelectorAll('[data-guide]').forEach(button=>button.addEventListener('click',()=>openDialog('<h2 id="dialog-title">A little food for thought.</h2><p>These are draft editorial directions for the mockup. Final guide titles and links will be mapped to the existing article inventory before implementation.</p>',button)));
 document.querySelectorAll('[data-social]').forEach(button=>button.addEventListener('click',()=>openDialog('<h2 id="dialog-title">'+button.dataset.social+'</h2><p class="preview-label">Brand-icon placement preview. The approved profile URL will be connected during implementation.</p>',button)));
 document.querySelectorAll('[data-policy]').forEach(button=>button.addEventListener('click',()=>openDialog('<h2 id="dialog-title">'+button.dataset.policy+'</h2><p class="preview-label">Navigation placement preview. Existing policy content and URLs will be retained during implementation.</p>',button)));
 window.prototypeReview={version:'Concept 03',fonts:['Unbounded','Poppins'],scope:'local homepage motion prototype',caseCount:Object.keys(cases).length,motion:()=>motionEnabled};
 schedule();
})();
