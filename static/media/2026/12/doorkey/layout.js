if(matchMedia('(max-width:600px)').matches){const v=document.querySelector('.flight video');if(v)v.poster=v.poster.replace('.png','-phone.png')}
(() => {
 const svg=document.querySelector('.dk2-elevation svg');
 const layers=Array.from(svg.children).slice(1);
 const split=layers.findIndex(el=>el.getAttribute('x')==='368');
 if(split<1)return;
 const mobile=matchMedia('(max-width:650px)');
 function layout(){
   svg.setAttribute('viewBox',mobile.matches?'0 0 396 680':'0 0 760 340');
   layers.forEach((el,i)=>mobile.matches?el.setAttribute('transform',i<split?'translate(16 0)':'translate(-360 340)'):el.removeAttribute('transform'));
 }
 mobile.addEventListener('change',layout);
 layout();
})();

// Keep small numerals legible on mid-tone tiles. The widget replaces cells on each input.
(() => {
  const maps = document.querySelector('.dk2-maps .maps');
  if (!maps) return;
  function ink() {
    for (const cell of maps.querySelectorAll('.grid span:not(:empty)')) {
      const rgb = cell.style.backgroundColor.match(/\d+/g);
      if (!rgb || rgb.length !== 3) continue;
      const [r, g, b] = rgb.map(v => v <= 10 ? v / 3294.6 : ((v / 255 + .055) / 1.055) ** 2.4);
      const luminance = .2126 * r + .7152 * g + .0722 * b;
      cell.style.color = luminance >= .29 ? '#132d3c' : luminance >= .18 ? '#000' : '#fff';
    }
  }
  new MutationObserver(ink).observe(maps, {childList: true, subtree: true});
  ink();
})();
