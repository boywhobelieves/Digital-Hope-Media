/* Original scroll choreography. No imported reference scripts or trackers. */
(() => {
 const hero=document.querySelector('.journey');
 const stage=hero.querySelector('.hero-stage');
 const scene=hero.querySelector('.hero-landscape');
 const valley=hero.querySelector('.far-valley');
 const dust=hero.querySelector('.sun-dust');
 const heroCopy=hero.querySelector('.hero-copy');
 const hint=hero.querySelector('.hero-scroll');
 const ending=hero.querySelector('.journey-ending');
 const wash=hero.querySelector('.journey-wash');

 const reviews=document.querySelector('.reviews');
 const reviewStage=reviews.querySelector('.reviews-stage');
 const reviewRail=document.getElementById('reviews-rail');
 const process=document.querySelector('.process');
 const processLine=process.querySelector('.process-progress span');
 const header=document.querySelector('.site-header');
 const navTrigger=document.querySelector('.nav-trigger');
 const navPanel=document.getElementById('services-menu');
 const systemReduced=matchMedia('(prefers-reduced-motion: reduce)');
 const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
 const smooth=(a,b,v)=>{const x=clamp((v-a)/(b-a));return x*x*(3-2*x)};
 let geometry={};
 let queued=false;
 let lastY=window.scrollY;
 let currentReviewMax=0;
 const enabled=()=>!document.body.classList.contains('motion-off');
 function updateReviewButtons(){
  document.querySelector('[data-rail="reviews"][data-dir="-1"]').disabled=reviewRail.scrollLeft<2;
  document.querySelector('[data-rail="reviews"][data-dir="1"]').disabled=reviewRail.scrollLeft>=currentReviewMax-2;
 }
 function measure(){
  const y=window.scrollY;
  const linked=innerWidth>=1024&&!systemReduced.matches;
  reviews.classList.toggle('scroll-linked',linked);
  geometry={heroStart:hero.getBoundingClientRect().top+y,heroTravel:Math.max(1,hero.offsetHeight-stage.offsetHeight),reviewStart:reviews.getBoundingClientRect().top+y,reviewTravel:Math.max(1,reviews.offsetHeight-reviewStage.offsetHeight),processStart:process.getBoundingClientRect().top+y,processHeight:process.offsetHeight,linked};
  // Centre the sun in the opening as the camera approaches.
  const portrait=matchMedia("(max-aspect-ratio: 4/5)").matches;
  geometry.panX=scene.offsetWidth*(portrait ? .28 : .136)-stage.clientWidth*.5;
  geometry.panY=scene.offsetHeight*(portrait ? .295 : .42)-stage.clientHeight*.5;
  const overflow=Math.max(0,stage.offsetHeight-innerHeight);
  stage.style.top=enabled() ? -overflow+"px" : "";
  ending.style.paddingTop=overflow+innerHeight*.22+"px";
  currentReviewMax=Math.max(0,reviewRail.scrollWidth-reviewRail.clientWidth);
  updateReviewButtons();
  if(innerWidth>960){const nav=document.getElementById('mobile-nav');nav.hidden=true;const b=document.querySelector('.menu-toggle');b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Open navigation')}
  schedule();
 }
 function paint(){
  queued=false;
  const y=window.scrollY;
  const delta=y-lastY;
  if(y<110||delta<-5||!navPanel.hidden)header.classList.remove('header-away');
  else if(delta>5&&y>160)header.classList.add('header-away');
  lastY=y;
  if(!enabled())return;
  const p=clamp((y-geometry.heroStart)/geometry.heroTravel);
  // Hold the valley still until the copy clears the sky.
  const camera=smooth(.15,.67,p);
  const zoom=1+camera*3.8;
  scene.style.transform=`translate3d(${geometry.panX*camera}px,${geometry.panY*camera}px,0) scale(${zoom})`;
  dust.style.transform=`translate3d(${-55*camera}%,${-35*camera}%,0) scale(${1+camera*6})`;
  heroCopy.style.opacity=String(1-smooth(.015,.15,p));
  heroCopy.style.transform='translate3d(0,'+(-smooth(0,.23,p)*18)+'px,0)';
  hint.style.opacity=String(1-smooth(0,.1,p));
  hint.style.pointerEvents=p>.12?'none':'';
  // Match the sun in both scenes and let the distant road advance more slowly.
  const opening=smooth(.56,.76,p);
  valley.style.opacity=String(smooth(.54,.63,p));
  valley.style.setProperty('--opening',opening*101+'%');
  valley.style.transform='scale('+(1+.24*smooth(.59,1,p))+')';
  const endOpacity=smooth(.77,.87,p);
  ending.style.opacity=String(endOpacity);
  ending.style.transform='translate3d(0,'+((1-endOpacity)*20)+'px,0)';
  wash.style.opacity=String(smooth(.92,1,p));
  hero.dataset.progress=String(Math.round(p*100));
  if(geometry.linked&&currentReviewMax>0){
   const q=clamp((y-geometry.reviewStart)/geometry.reviewTravel);
   if(y>=geometry.reviewStart-1&&y<=geometry.reviewStart+geometry.reviewTravel+1)reviewRail.scrollLeft=q*currentReviewMax;
   reviews.dataset.progress=String(Math.round(q*100));
   updateReviewButtons();
  }
  const processProgress=clamp((y+innerHeight*.8-geometry.processStart)/(Math.max(1,geometry.processHeight*.7)));
  processLine.style.transform='scaleX('+processProgress+')';
 }
 function schedule(){if(!queued){queued=true;requestAnimationFrame(paint)}}
 scene.addEventListener('load',measure);
 addEventListener('scroll',schedule,{passive:true});
 addEventListener('resize',measure,{passive:true});
 addEventListener('load',measure,{once:true});
 if(document.fonts)document.fonts.ready.then(measure);
 systemReduced.addEventListener('change',()=>requestAnimationFrame(measure));
 document.getElementById('motion-toggle').addEventListener('click',()=>{
  if(!enabled()){
   ending.style.opacity='0';wash.style.opacity='0';hint.style.pointerEvents='';dust.style.transform='';
  }
  requestAnimationFrame(measure);
 });
 // Desktop review controls move through the same vertical scroll sequence.
 // Phones/tablets and static mode retain the native horizontal rail.
 document.querySelectorAll('[data-rail="reviews"]').forEach(button=>button.addEventListener('click',event=>{
  if(!geometry.linked||!enabled()||currentReviewMax===0)return;
  event.preventDefault();event.stopImmediatePropagation();
  const step=reviewRail.firstElementChild.getBoundingClientRect().width+22;
  const target=clamp(reviewRail.scrollLeft+Number(button.dataset.dir)*step,0,currentReviewMax);
  window.scrollTo({top:geometry.reviewStart+geometry.reviewTravel*(target/currentReviewMax),behavior:'smooth'});
 },true));
 function closePanel(returnFocus=false){navPanel.hidden=true;navTrigger.setAttribute('aria-expanded','false');if(returnFocus)navTrigger.focus()}
 navTrigger.addEventListener('click',event=>{
  const open=navPanel.hidden;
  navPanel.hidden=!open;navTrigger.setAttribute('aria-expanded',String(open));header.classList.remove('header-away');
  if(open&&event.detail===0)navPanel.querySelector('button').focus();
 });
 navPanel.querySelectorAll('button,a').forEach(el=>el.addEventListener('click',()=>closePanel()));
 document.addEventListener('click',event=>{if(!navPanel.hidden&&!navPanel.contains(event.target)&&!navTrigger.contains(event.target))closePanel()});
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&!navPanel.hidden)closePanel(true)});
 document.addEventListener('focusin',event=>{if(!navPanel.hidden&&!navPanel.contains(event.target)&&!navTrigger.contains(event.target))closePanel()});
 // Stop repeating decoration when its section is offscreen or the tab is hidden.
 if('IntersectionObserver'in window){
  const loops=new IntersectionObserver(entries=>entries.forEach(entry=>entry.target.classList.toggle('is-offscreen',!entry.isIntersecting)),{rootMargin:'100px'});
  [hero,document.querySelector('.brands'),document.querySelector('footer')].forEach(el=>loops.observe(el));
 }
 document.addEventListener('visibilitychange',()=>document.body.classList.toggle('page-hidden',document.hidden));
 // Capture/review entry: same page and content, system-like reduced-motion path.
 const parameters=new URLSearchParams(location.search);
 if(parameters.get('motion')==='reduced'){
  document.getElementById('motion-toggle').click();
  document.body.classList.add('review-reduced');
 }
 // Visible review-only control; never present on the visitor-facing URL.
 if(parameters.get('review')==='1'){
  const panel=document.createElement('div');panel.className='motion-review-panel';
  panel.innerHTML='<span>Review hero</span>'+[0,25,50,75,100].map(value=>'<button type="button" data-progress="'+value+'">'+value+'%</button>').join('')+'<output>0%</output><button type="button" data-play="forward">Play forward</button><button type="button" data-play="reverse">Play reverse</button><button type="button" data-stop>Stop</button>';
  document.body.append(panel);
  let playback=0;
  const stopPlayback=()=>{cancelAnimationFrame(playback);playback=0;panel.dataset.playing='false'};
  panel.querySelectorAll('[data-progress]').forEach(button=>button.addEventListener('click',()=>{
   stopPlayback();
   const value=Number(button.dataset.progress);panel.querySelector('output').textContent=value+'%';
   measure();window.scrollTo({top:geometry.heroStart+geometry.heroTravel*value/100,behavior:'instant'});
  }));
  panel.querySelectorAll('[data-play]').forEach(button=>button.addEventListener('click',()=>{
   stopPlayback();measure();
   const reverse=button.dataset.play==='reverse';const started=performance.now();panel.dataset.playing='true';
   function advance(now){
    const elapsed=clamp((now-started)/4200);const progress=reverse?1-elapsed:elapsed;
    window.scrollTo({top:geometry.heroStart+geometry.heroTravel*progress,behavior:'instant'});
    panel.querySelector('output').textContent=Math.round(progress*100)+'%';
    if(elapsed<1)playback=requestAnimationFrame(advance);else stopPlayback();
   }
   playback=requestAnimationFrame(advance);
  }));
  panel.querySelector('[data-stop]').addEventListener('click',stopPlayback);
  addEventListener('wheel',stopPlayback,{passive:true});addEventListener('touchstart',stopPlayback,{passive:true});
 }
 measure();
})();
