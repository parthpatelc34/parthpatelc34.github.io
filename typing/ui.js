/* ui.js: page plumbing shared by /typing/ and /typing/mobile/: theme, saved state, copy, typing-guide sheet. */
(function(global){
'use strict';
const store={
  get(k,d){try{const v=localStorage.getItem(k);return v===null?d:v;}catch(e){return d;}},
  set(k,v){try{localStorage.setItem(k,v);}catch(e){}},
  del(k){try{localStorage.removeItem(k);}catch(e){}},
};

// ── Theme: <html data-theme> forces light/dark; no attribute follows the OS ──
const darkMQ=matchMedia('(prefers-color-scheme: dark)');
function resolvedTheme(){return document.documentElement.dataset.theme||(darkMQ.matches?'dark':'light');}
function paintTheme(){
  const dark=resolvedTheme()==='dark';
  document.querySelectorAll('[data-theme-toggle]').forEach(b=>{
    b.setAttribute('aria-label',dark?'Switch to light appearance':'Switch to dark appearance');
    b.title=b.getAttribute('aria-label');
    b.innerHTML=dark
      ?'<svg class="ic" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>'
      :'<svg class="ic" viewBox="0 0 24 24"><path d="M20.5 14.2A8.5 8.5 0 1 1 9.8 3.5a7 7 0 0 0 10.7 10.7z"/></svg>';
  });
  const meta=document.querySelector('meta[name=theme-color]');
  if(meta) meta.content=dark?'#000000':'#f5f5f7';
}
function toggleTheme(){
  const next=resolvedTheme()==='dark'?'light':'dark';
  document.documentElement.dataset.theme=next;store.set('ak-theme',next);paintTheme();
  global.dispatchEvent(new Event('ak-theme'));
}
darkMQ.addEventListener&&darkMQ.addEventListener('change',paintTheme);

// ── Copy with feedback on the button ──
async function copyText(text,btn){
  if(!text) return;
  let ok=false;
  try{await navigator.clipboard.writeText(text);ok=true;}catch(e){
    const ta=document.createElement('textarea');ta.value=text;ta.setAttribute('readonly','');
    ta.style.cssText='position:fixed;left:-9999px;top:0';document.body.appendChild(ta);ta.select();
    try{ok=document.execCommand('copy');}catch(e2){}
    document.body.removeChild(ta);
  }
  if(btn&&ok){
    const label=btn.querySelector('span')||btn;const was=label.textContent;
    btn.classList.add('done');label.textContent='Copied';
    clearTimeout(btn._t);btn._t=setTimeout(()=>{btn.classList.remove('done');label.textContent=was;},1300);
  }
}

// ── Typing guide sheet ──
function renderGuide(schemeId,els){
  const g=Akshara.buildGuide(schemeId);
  els.title.textContent=g.title;
  els.desc.textContent=g.desc;
  els.tabs.innerHTML='';els.tabs.hidden=g.tabs.length<2;
  els.body.innerHTML=g.tabs.map((t,i)=>`<div class="guide-pane${i?'':' on'}" data-pane="${t.id}"><div class="sheet-tablewrap">${t.html}</div></div>`).join('');
  if(g.tabs.length>1){
    g.tabs.forEach((t,i)=>{
      const b=document.createElement('button');b.type='button';b.textContent=t.label;b.dataset.tab=t.id;
      b.setAttribute('aria-pressed',i?'false':'true');
      b.addEventListener('click',()=>{
        els.tabs.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
        els.body.querySelectorAll('.guide-pane').forEach(p=>p.classList.toggle('on',p.dataset.pane===t.id));
        els.body.scrollTop=0;
      });
      els.tabs.appendChild(b);
    });
  }
}
function wireSheet(scrim,openers){
  let lastFocus=null;
  const open=()=>{lastFocus=document.activeElement;scrim.classList.add('open');scrim.setAttribute('aria-hidden','false');document.body.classList.add('sheet-open');
    const d=scrim.querySelector('[role=dialog]');d.tabIndex=-1;d.style.outline='none';d.focus({preventScroll:true});};
  const close=()=>{scrim.classList.remove('open');scrim.setAttribute('aria-hidden','true');document.body.classList.remove('sheet-open');lastFocus&&lastFocus.focus&&lastFocus.focus({preventScroll:true});};
  openers.forEach(b=>b.addEventListener('click',open));
  scrim.querySelectorAll('[data-close]').forEach(b=>b.addEventListener('click',close));
  scrim.addEventListener('click',e=>{if(e.target===scrim)close();});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&scrim.classList.contains('open'))close();});
  return {open,close};
}

global.AkUI={store,paintTheme,toggleTheme,copyText,renderGuide,wireSheet,
  DEFAULT_TEXT:'svAminArAyaNaH sAkShAt akSharapuruShottama'};
})(window);
