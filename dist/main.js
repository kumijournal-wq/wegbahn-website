const header=document.querySelector('header'), menu=document.querySelector('#menu');
function toggle(open){
 header.classList.toggle('open',open);
 menu.setAttribute('aria-expanded',String(open));
 menu.setAttribute('aria-label',open?'メニューを閉じる':'メニューを開く');
}
menu.onclick=()=>toggle(!header.classList.contains('open'));
header.querySelectorAll('a').forEach(a=>a.onclick=()=>toggle(false));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&header.classList.contains('open')){toggle(false);menu.focus()}});
document.addEventListener('click',e=>{if(!header.contains(e.target))toggle(false)});
header.addEventListener('focusout',e=>{if(e.relatedTarget&&!header.contains(e.relatedTarget))toggle(false)});
const art=document.querySelector('.art'), pictures=[...art.children], choices=[...document.querySelectorAll('.controls button')];
choices.forEach((b,i)=>b.onclick=()=>{
 choices.forEach((item,j)=>item.setAttribute('aria-pressed',String(i===j)));
 pictures.forEach((img,j)=>img.classList.toggle('on',i===j));
});
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
let queued=false;
function paint(){
 queued=false;
 header.classList.toggle('dark',scrollY>48);
 const y=reduced.matches?0:Math.min(innerHeight,Math.max(0,scrollY));
 art.style.transform='translateY('+y*.13+'px)';
 document.querySelector('figure img').style.setProperty('--shift',reduced.matches?'0%':Math.max(-5,Math.min(5,5-10*document.querySelector('figure').getBoundingClientRect().top/innerHeight))+'%');
}
function queue(){if(!queued){queued=true;requestAnimationFrame(paint)}}
addEventListener('scroll',queue,{passive:true});addEventListener('resize',queue);reduced.addEventListener('change',queue);paint();
