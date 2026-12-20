const mobile = matchMedia('(max-width:760px)');
const still = matchMedia('(prefers-reduced-motion:reduce)');
const tiles = document.querySelectorAll('.tiles details');
function tileMode(){
  for(const tile of tiles){
    tile.open = !mobile.matches;
    const label = tile.querySelector('summary');
    label.tabIndex = mobile.matches ? 0 : -1;
    label.onclick = event => { if(!mobile.matches) event.preventDefault(); };
  }
}
mobile.addEventListener('change',tileMode);
tileMode();

const balance = document.querySelector('.balance');
const positions = [[4,32],[65,18],[37,28],[11,14],[61,43]];
document.querySelectorAll('.points details').forEach((item,index)=>{
  function highlight(){
    const [left,top] = positions[index];
    balance.style.setProperty('--left',left+'%');
    balance.style.setProperty('--up',top+'%');
  }
  item.ontoggle = () => {if(item.open) highlight()};
  item.onmouseenter = () => {if(matchMedia('(hover:hover)').matches) highlight()};
  item.addEventListener("focusin",highlight);
});
const toggle = document.querySelector('.toggle');
toggle.onclick = () => {
  toggle.textContent = document.querySelector('#logos').classList.toggle('paused') ? 'Resume logos' : 'Pause logos';
};
const observer = new IntersectionObserver(entries=>{
  for(const {target,isIntersecting} of entries){
    if(!isIntersecting) continue;
    target.classList.remove('waiting');
    target.classList.add('seen');
    observer.unobserve(target);
  }
},{threshold:.12});
document.querySelectorAll('mark,.story-intro,.words article,.signature,.globe').forEach(node=>{
  if(node.matches('mark')) node.classList.add('waiting');
  observer.observe(node);
});
const sky = document.querySelector('.dawn .sky');
addEventListener('scroll',()=>{
  if(!still.matches && scrollY < innerHeight) sky.style.translate = '0 '+Math.min(32,scrollY*.055)+'px';
},{passive:true});

// Wait for the route between the two dates to be visible, even on short screens.
const frame = document.querySelector('.founder-frame');
const route = frame.querySelector('.milestone-path');
const milestones = new IntersectionObserver(([entry], observer) => {
  if (entry.intersectionRatio < 0.78) return;
  frame.classList.add('seen');
  observer.disconnect();
}, {threshold: 0.78});
milestones.observe(route);
