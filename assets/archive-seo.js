(()=>{'use strict';
const root=document.documentElement, theme=document.querySelector('#seo-theme'), menu=document.querySelector('#seo-menu'), links=document.querySelector('#seo-links');
function setTheme(t){root.dataset.theme=t;theme.textContent=t==='dark'?'☀':'☾';theme.setAttribute('aria-label',t==='dark'?'Switch to light mode':'Switch to dark mode');theme.setAttribute('aria-pressed',String(t==='dark'))}
setTheme(root.dataset.theme==='dark'?'dark':'light');
theme.addEventListener('click',()=>{const t=root.dataset.theme==='dark'?'light':'dark';setTheme(t);try{localStorage.setItem('junet-theme',t)}catch{}});
menu.addEventListener('click',()=>{const open=links.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));menu.setAttribute('aria-label',open?'Close menu':'Open menu')});
const search=document.querySelector('#seo-search');if(search){const cards=[...document.querySelectorAll('[data-photo-card]')], count=document.querySelector('#seo-results'), empty=document.querySelector('#seo-empty');search.closest('.seo-filter').hidden=false;search.addEventListener('input',()=>{const q=search.value.trim().toLocaleLowerCase();let n=0;for(const card of cards){card.hidden=!card.textContent.toLocaleLowerCase().includes(q);if(!card.hidden)n++}count.textContent=n+' photograph'+(n===1?'':'s');empty.hidden=n!==0;});}
})();
