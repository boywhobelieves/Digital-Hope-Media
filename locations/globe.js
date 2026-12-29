(() => {
  const select = document.querySelector('#discuss-market [name=target_market]');
  for (const link of document.querySelectorAll('[data-market]')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      select.value = link.dataset.market;
      select.dispatchEvent(new Event('change', {bubbles:true}));
    });
  }
  select.addEventListener('change', () => {
    document.querySelector('#market-choice').textContent = 'Target market selected — ' + select.value;
  });

  // Inverse orthographic projection of the local Natural Earth 1:110m land mask.
  const canvas = document.querySelector('.atlas-ball canvas');
  const image = document.querySelector('#coast');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  if (!canvas.getContext('2d')) return;
  const rad = Math.PI/180;
  let longitude=35, latitude=19, frame, mask;
  const ctx=canvas.getContext('2d');
  function paint(size) {
    if (canvas.width!==size) canvas.width=canvas.height=size;
    const pixels=ctx.createImageData(size,size);
    const data=pixels.data;
    const south=Math.sin(latitude*rad), north=Math.cos(latitude*rad);
    const w=image.naturalWidth, h=image.naturalHeight;
    for (let y=0;y<size;y++) {
      const v=1-(2*y+1)/size;
      for (let x=0;x<size;x++) {
        const u=(2*x+1)/size-1, d=1-u*u-v*v;
        if (d<0) continue;
        const z=Math.sqrt(d);
        const lon=Math.atan2(u,z*north-v*south)/rad+longitude;
        const lat=Math.asin(v*north+z*south)/rad;
        const i=Math.min(h-1,Math.floor((90-lat)*h/180))*w+Math.floor(((lon+540)%360)*w/360);
        const land=mask[i]/255;
        // A raised cream shoreline with a small shadow to the southeast.
        const shade=(mask[i-5*w-5]||0)/255, rim=(mask[i+4*w+4]||0)/255;
        const light=Math.max(-.55,.64*z+.46*v-.59*u);
        const intensity=.73+.3*light+.09*(1-z);
        const bounce=32*Math.max(0,light)**5;
        const edge=land*(1-rim)*(-37)+land*(1-shade)*22-(1-land)*shade*36;
        const j=4*(y*size+x);
        data[j]=(83+165*land)*intensity+bounce+edge+Math.min(0,light)*46;
        data[j+1]=(202+28*land)*intensity+bounce+edge+Math.min(0,light)*70;
        data[j+2]=(208-29*land)*intensity+bounce+edge+Math.min(0,light)*42;
        data[j+3]=255;
      }
    }
    ctx.putImageData(pixels,0,0);
  }
  function face(link) {
    if (!mask || reduce.matches) return;
    const [lon,lat]=link.dataset.centre.split(',').map(Number);
    const start=performance.now(), from=longitude, tilt=latitude;
    const shift=((lon-from+540)%360)-180;
    cancelAnimationFrame(frame);
    function rotate(now) {
      const t=Math.min(1,Math.max(0,(now-start)/780));
      const ease=t*t*(3-2*t);
      longitude=from+shift*ease;
      latitude=tilt+(lat-tilt)*ease;
      paint(t===1?820:360);
      if (t<1) frame=requestAnimationFrame(rotate);
    }
    frame=requestAnimationFrame(rotate);
  }
  function prepare() {
    if (reduce.matches || mask) return;
    const map=document.createElement('canvas');
    map.width=image.naturalWidth;map.height=image.naturalHeight;
    const surface=map.getContext('2d');
    surface.drawImage(image,0,0);
    const rgba=surface.getImageData(0,0,map.width,map.height).data;
    mask=new Uint8Array(map.width*map.height);
    for(let i=0;i<mask.length;i++) mask[i]=rgba[i*4+3];
    paint(820);
    canvas.hidden=false;
  }
  for(const link of document.querySelectorAll('[data-centre]')){
    link.addEventListener('focus',()=>face(link));
    link.addEventListener('pointerenter',e=>{if(e.pointerType==='mouse')face(link)});
  }
  reduce.addEventListener('change',()=>{
    cancelAnimationFrame(frame);
    if (reduce.matches) canvas.hidden=true;
    else if (mask) {paint(820);canvas.hidden=false}
    else image.decode().then(prepare);
  });
  image.decode().then(prepare).catch(()=>{}); // The static globe remains visible.
})();
