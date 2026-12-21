(() => {
  for(const deck of document.querySelectorAll('.ai-deck')){
    const section=deck.closest('section');
    const bar=deck.querySelector('.ai-switch');
    const buttons=[...bar.children];
    const panels=[...deck.querySelectorAll('.ai-panel')];
    const surface=section.querySelector('.ai-shop,.ai-source');
    let index=0, start;
    function choose(i,focus=false) {
      const changed=index!==i;
      index=i;
      buttons.forEach((button,j)=>{
        button.setAttribute('aria-selected',i===j);
        button.tabIndex=i===j?0:-1;
        panels[j].hidden=i!==j;
      });
      if(surface)for(const [j,el] of [...surface.children].entries())el.hidden=j%buttons.length!==i;
      if(focus)buttons[i].focus({preventScroll:true});
      if(changed)section.dispatchEvent(new CustomEvent('dhm-step',{bubbles:true,detail:i+1}));
    }
    bar.setAttribute('role','tablist');
    bar.setAttribute('aria-label',section.querySelector('h2').textContent);
    buttons.forEach((button,i)=>{
      button.id=panels[i].id+'-tab';
      button.setAttribute('role','tab');
      panels[i].setAttribute('role','tabpanel');
      panels[i].setAttribute('aria-labelledby',button.id);
      panels[i].tabIndex=0;
      button.onclick=()=>choose(i);
      button.onkeydown=e=>{
        const n=buttons.length;
        const next={ArrowRight:(i+1)%n,ArrowLeft:(i+n-1)%n,Home:0,End:n-1}[e.key];
        if(next!==undefined){e.preventDefault();choose(next,true)}
      };
    });
    section.addEventListener('touchstart',e=>{start=e.touches.length===1?e.touches[0]:null},{passive:true});
    section.addEventListener('touchend',e=>{
      if(!start)return;
      const dx=e.changedTouches[0].clientX-start.clientX;
      const dy=e.changedTouches[0].clientY-start.clientY;
      start=null;
      if(Math.abs(dx)>Math.max(42,Math.abs(dy)*1.6))choose(Math.min(buttons.length-1,Math.max(0,index-Math.sign(dx))));
    },{passive:true});
    choose(0);
    bar.hidden=false;
  }
  const pics=document.querySelectorAll('.gallery img');
  document.querySelectorAll('.explore details').forEach((d,i)=>d.addEventListener('toggle',()=>{
    if(d.open)pics.forEach((pic,j)=>pic.classList.toggle('active',i===j));
  }));
})();
