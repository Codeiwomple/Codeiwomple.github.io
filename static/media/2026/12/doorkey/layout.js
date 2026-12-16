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
