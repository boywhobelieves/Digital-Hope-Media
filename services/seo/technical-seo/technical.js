(() => {
  const step = (el, detail) => el.closest('section').dispatchEvent(
    new CustomEvent('dhm-step', {bubbles:true, detail}));
  const toggle = document.querySelector('.reveal-engine');
  const hero = toggle.closest('.workshop');
  hero.classList.add('assembled');
  void hero.offsetWidth;
  toggle.hidden = false;
  toggle.onclick = () => {
    const open = !hero.classList.toggle('assembled');
    toggle.setAttribute('aria-pressed', open);
    toggle.textContent = open ? 'Back to the storefront ↑' : 'See What’s Underneath →';
    step(toggle, open ? 'underneath' : 'storefront');
  };

  for (const deck of document.querySelectorAll('.deck')) {
    const list = deck.querySelector('.switches');
    const tabs = [...list.children];
    const panels = deck.querySelectorAll('.panel');
    const prefix = deck.closest('section').id;
    list.setAttribute('role','tablist');
    list.hidden = false;
    function select(index, user=true) {
      deck.dataset.step = index;
      tabs.forEach((button,i) => {
        button.setAttribute('aria-selected', i===index);
        button.tabIndex = i===index ? 0 : -1;
        panels[i].hidden = i!==index;
      });
      if (user) step(deck, index+1);
    }
    tabs.forEach((button,i) => {
      const panel=panels[i];
      button.id = prefix+'-tab-'+i;
      panel.id = prefix+'-panel-'+i;
      button.setAttribute('role','tab');
      button.setAttribute('aria-controls',panel.id);
      panel.setAttribute('role','tabpanel');
      panel.setAttribute('aria-labelledby',button.id);
      panel.tabIndex=0;
      button.onclick=()=>select(i);
      button.onkeydown=e=>{
        const next={ArrowLeft:i-1,ArrowRight:i+1,Home:0,End:tabs.length-1}[e.key];
        if (next===undefined) return;
        e.preventDefault();
        const n=(next+tabs.length)%tabs.length;
        tabs[n].focus();
        select(n);
      };
    });
    select(0,false);
    let x,y;
    deck.addEventListener('touchstart',e=>{
      x=e.touches[0].clientX; y=e.touches[0].clientY;
    },{passive:true});
    deck.addEventListener('touchend',e=>{
      const dx=x-e.changedTouches[0].clientX;
      if(Math.abs(dx)<48 || Math.abs(dx)<2*Math.abs(y-e.changedTouches[0].clientY))return;
      const n=Number(deck.dataset.step)+Math.sign(dx);
      if(tabs[n])select(n);
    });
  }

  const copy = document.querySelector('.copy-task');
  copy.hidden=false;
  copy.onclick=async()=>{
    const ticket=copy.closest('article');
    const rows=[...ticket.querySelectorAll('dt')].map(dt=>dt.textContent+' — '+dt.nextElementSibling.textContent);
    const text=[ticket.querySelector('h3').textContent,'/weekend-design/ → /courses/weekend-design/',...rows].join('\n\n');
    try {
      await navigator.clipboard.writeText(text);
      copy.nextElementSibling.textContent=' Task copied.';
    } catch {
      let area=ticket.querySelector('textarea');
      if(!area){
        area=document.createElement('textarea');
        area.readOnly=true;
        area.setAttribute('aria-label','Developer task');
        ticket.append(area);
      }
      area.value=text;
      area.select();
      copy.nextElementSibling.textContent=' Select Copy on your device.';
    }
    step(copy,'copy_task');
  };
  const art=document.querySelectorAll('.gallery img');
  document.querySelectorAll('.explore details').forEach((row,i)=>{
    row.addEventListener('toggle',()=>{
      if(row.open)art.forEach((img,j)=>img.classList.toggle('active',i===j));
    });
  });
})();
