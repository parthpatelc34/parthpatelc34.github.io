'use strict';
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let D,BB,WM,HM,MLAT=111030,MLON,K0=1,T=450,playing=false,lastFrame=0,sel=null,follow=true,chapIdx=-1,tx=d3.zoomIdentity;
const svg=d3.select('#map'),lsvg=d3.select('#labels');
const world=svg.append('g'),terrainG=world.append('g'),featG=world.append('g'),trackG=world.append('g'),arrowG=world.append('g'),unitG=world.append('g');
const SPEED={M:60,A:45,R:70,L:45,H:45,X:60};// metres per minute
const xy=(lat,lon)=>[(lon-BB[0])*MLON,(BB[3]-lat)*MLAT];
const fmtT=t=>{const m=((Math.floor(t)%1440)+1440)%1440;let h=Math.floor(m/60),mm=m%60;const ap=h>=12?'PM':'AM';h=h%12||12;return `${h}:${String(mm).padStart(2,'0')} ${ap}`};
const dayOf=t=>Math.floor(t/1440);
let START=Date.UTC(1863,6,1);const MON=['January','February','March','April','May','June','July','August','September','October','November','December'];
const dateOf=t=>new Date(START+dayOf(t)*864e5);
const fmtD=t=>{const d=dateOf(t);return `${MON[d.getUTCMonth()]} ${d.getUTCDate()}, ${d.getUTCFullYear()}`};
const fmtDs=t=>{const d=dateOf(t);return `${MON[d.getUTCMonth()].slice(0,3)} ${d.getUTCDate()}`};
const rix=t=>{let i=0;DAYS.forEach(([a],j)=>{if(t>=a)i=j});return i};

/* ---------- time axis: three day ranges joined ---------- */
let DAYS,TOTAL;
function t2s(t){let o=0;for(const[a,b]of DAYS){if(t<=b)return o+Math.max(0,t-a);o+=b-a}return TOTAL}
function s2t(s){let o=0;for(const[a,b]of DAYS){if(s<=o+(b-a))return a+(s-o);o+=b-a}return DAYS[DAYS.length-1][1]}

/* ---------- unit state at time t ---------- */
function prep(u){
  let f=u.k[0][3]??90;
  u.kk=u.k.map(k=>{if(k[3]!=null)f=k[3];const p=xy(k[1],k[2]);return{t:k[0],x:p[0],y:p[1],f,s:k[4]||'L',n:k[5]||''}});
  // when each move starts: hold, then travel at the state's pace, arriving on time
  for(let i=1;i<u.kk.length;i++){const a=u.kk[i-1],b=u.kk[i],d=Math.hypot(b.x-a.x,b.y-a.y);b.dur=Math.min(b.t-a.t,Math.max(5,d/SPEED[b.s]));b.d=d}
}
function angLerp(a,b,q){let d=((b-a+540)%360)-180;return a+d*q}
function stateAt(u,t){
  const k=u.kk;if(t<k[0].t-8)return null;
  if(t<=k[0].t)return{x:k[0].x,y:k[0].y,f:k[0].f,s:k[0].s,op:Math.max(0,1-(k[0].t-t)/8),i:0};
  for(let i=1;i<k.length;i++){const b=k[i];if(t<b.t){const a=k[i-1],st=b.t-b.dur;
    if(t<=st)return{x:a.x,y:a.y,f:a.f,s:a.s,op:1,i:i-1};
    const q=(t-st)/b.dur,e=q<.5?2*q*q:1-2*(1-q)*(1-q);
    return{x:a.x+(b.x-a.x)*e,y:a.y+(b.y-a.y)*e,f:angLerp(a.f,b.f,Math.min(1,q*2)),s:b.s==='X'?'M':(b.s==='L'||b.s==='H')&&b.d>150?'M':b.s,op:1,i:i-1,mv:1}}}
  const z=k[k.length-1];if(z.s==='X'){if(t>z.t+8)return null;return{x:z.x,y:z.y,f:z.f,s:'M',op:1-(t-z.t)/8,i:k.length-1}}
  return{x:z.x,y:z.y,f:z.f,s:z.s,op:1,i:k.length-1};
}
function noteAt(u,t){let c=null;for(const k of u.kk){if(k.t<=t){if(k.n)c=k}else break}return c}

/* ---------- terrain ---------- */
let ELEV;
function drawTerrain(){
  const T0=D.map.terrain,w=T0.w,h=T0.h,raw=Uint8Array.from(atob(T0.data),c=>c.charCodeAt(0));
  ELEV=Float64Array.from(raw,v=>T0.min+v/255*(T0.max-T0.min));
  const dark=matchMedia('(prefers-color-scheme: dark)').matches&&document.documentElement.dataset.theme!=='light'||document.documentElement.dataset.theme==='dark';
  const cv=document.createElement('canvas');cv.width=w;cv.height=h;const cx=cv.getContext('2d'),im=cx.createImageData(w,h);
  const sx=WM/w,sy=HM/h,ex=2.2,L=[-.55,-.55,.63];
  const lo=dark?[24,31,44]:[226,222,203],hi=dark?[44,52,66]:[250,247,236];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x,z=ELEV[i];
    const zl=ELEV[y*w+Math.max(0,x-1)],zr=ELEV[y*w+Math.min(w-1,x+1)],zu=ELEV[Math.max(0,y-1)*w+x],zd=ELEV[Math.min(h-1,y+1)*w+x];
    const nx=-(zr-zl)/(2*sx)*ex,ny=-(zd-zu)/(2*sy)*ex,nl=Math.hypot(nx,ny,1);let s=(nx*L[0]+ny*L[1]+L[2])/nl;s=Math.max(0,s);
    const q=Math.min(1,Math.max(0,(z-T0.min)/(T0.max-T0.min))),f=.62+.55*s;
    for(let c=0;c<3;c++)im.data[i*4+c]=Math.min(255,(lo[c]+(hi[c]-lo[c])*q)*f);im.data[i*4+3]=255}
  cx.putImageData(im,0,0);
  terrainG.selectAll('*').remove();
  terrainG.append('image').attr('href',cv.toDataURL()).attr('width',WM).attr('height',HM).attr('preserveAspectRatio','none').style('image-rendering','auto');
  const th=d3.range(T0.min+6.096-(T0.min%6.096),T0.max,6.096);
  const gp=d3.geoPath(d3.geoTransform({point(x,y){this.stream.point(x*sx,y*sy)}}));
  terrainG.append('g').selectAll('path').data(d3.contours().size([w,h]).thresholds(th)(ELEV)).join('path').attr('d',gp)
    .attr('fill','none').attr('stroke',(d,i)=>dark?'#8c7a5c':'#8a6d43').attr('stroke-opacity',(d)=>Math.round(d.value/0.3048)%100<10?.5:.22)
    .attr('stroke-width',d=>Math.round(d.value/0.3048)%100<10?1.1:.6).attr('vector-effect','non-scaling-stroke');
}
function drawFeatures(){
  const M=D.map,line=d3.line(p=>xy(p[0],p[1])[0],p=>xy(p[0],p[1])[1]);
  featG.selectAll('*').remove();
  svg.select('defs').remove();svg.insert('defs',':first-child').append('clipPath').attr('id','clipb').append('rect').attr('width',WM).attr('height',HM);featG.attr('clip-path','url(#clipb)');
  featG.append('g').selectAll('path').data(M.woods).join('path').attr('d',p=>line(p)+'Z').attr('fill','var(--wood)').attr('fill-opacity',.38).attr('stroke','var(--wood)').attr('stroke-opacity',.5).attr('stroke-width',.6).attr('vector-effect','non-scaling-stroke');
  featG.append('g').selectAll('path').data(M.ponds||[]).join('path').attr('d',p=>line(p)+'Z').attr('fill','var(--water)').attr('fill-opacity',.55).attr('stroke','none');
  featG.append('g').selectAll('path').data(M.rivers||[]).join('path').attr('d',r=>line(r.p)).attr('fill','none').attr('stroke','var(--water)').attr('stroke-opacity',.6).attr('stroke-width',r=>r.w).attr('stroke-linecap','round').attr('stroke-linejoin','round');
  featG.append('g').selectAll('path').data(M.towns||(M.town?[M.town]:[])).join('path').attr('d',p=>line(p)+'Z').attr('fill','var(--town)').attr('fill-opacity',.28).attr('stroke','var(--town)').attr('stroke-width',1).attr('vector-effect','non-scaling-stroke');
  featG.append('g').selectAll('path').data(M.water).join('path').attr('d',w=>line(w.p)).attr('fill','none').attr('stroke','var(--water)').attr('stroke-width',w=>w.k?1.8:.9).attr('stroke-opacity',w=>w.k?.85:.6).attr('vector-effect','non-scaling-stroke');
  featG.append('g').selectAll('path').data(M.roads.filter(r=>r.k===0)).join('path').attr('d',r=>line(r.p)).attr('fill','none').attr('stroke','var(--road2)').attr('stroke-width',1).attr('vector-effect','non-scaling-stroke');
  featG.append('g').selectAll('path').data(M.roads.filter(r=>r.k>0)).join('path').attr('d',r=>line(r.p)).attr('fill','none').attr('stroke','var(--road)').attr('stroke-width',r=>r.k===2?2.4:1.4).attr('stroke-linecap','round').attr('vector-effect','non-scaling-stroke');
  const rg=featG.append('g');
  rg.selectAll('path.r').data(M.rail).join('path').attr('d',r=>line(r.p)).attr('fill','none').attr('stroke','var(--rail)').attr('stroke-width',r=>r.k?1.6:1.4).attr('stroke-dasharray',r=>r.k?null:'6 4').attr('vector-effect','non-scaling-stroke');
  rg.selectAll('path.t').data(M.rail.filter(r=>r.k)).join('path').attr('d',r=>line(r.p)).attr('fill','none').attr('stroke','var(--rail)').attr('stroke-width',5).attr('stroke-dasharray','1 7').attr('vector-effect','non-scaling-stroke');
}

/* ---------- render units, arrows, labels ---------- */
const UW={inf:330,cav:300,reg:110,art:300};
function render(){
  const k=tx.k,dpx=1/k,depth=Math.max(55,9*dpx);
  const now=[];
  for(const u of D.units){const s=stateAt(u,T);if(s)now.push([u,s])}
  // arrows: last move that is an attack or retreat, shown during the move and 40 minutes after
  const arr=[];
  for(const[u,s]of now){const kk=u.kk;for(let i=1;i<kk.length;i++){const b=kk[i];if(b.s!=='A'&&b.s!=='R')continue;const st=b.t-b.dur;if(T>=st&&T<=b.t+40&&b.d>120){const a=kk[i-1];arr.push({u,a,b,q:Math.min(1,(T-st)/b.dur)})}}}
  arrowG.selectAll('g').data(arr,d=>d.u.id+d.b.t).join(enter=>{const g=enter.append('g');g.append('path').attr('class','arrow');g.append('path').attr('class','ahead');return g})
    .each(function(d){const g=d3.select(this),x1=d.a.x+(d.b.x-d.a.x)*d.q,y1=d.a.y+(d.b.y-d.a.y)*d.q,ang=Math.atan2(y1-d.a.y,x1-d.a.x),L=Math.hypot(x1-d.a.x,y1-d.a.y),hs=Math.min(L*.6,11*dpx);
      g.select('.arrow').attr('class','arrow '+d.u.s+' '+d.b.s).attr('d',`M${d.a.x},${d.a.y}L${x1-Math.cos(ang)*hs*.6},${y1-Math.sin(ang)*hs*.6}`).attr('stroke-width',4*dpx).attr('stroke-opacity',T>d.b.t?Math.max(.15,.85-(T-d.b.t)/50):.85).style('stroke-dasharray',d.b.s==='R'?`${7*dpx} ${5*dpx}`:null);
      g.select('.ahead').attr('class','ahead '+d.u.s).attr('d',`M${x1},${y1}L${x1-Math.cos(ang-.45)*hs},${y1-Math.sin(ang-.45)*hs}L${x1-Math.cos(ang+.45)*hs},${y1-Math.sin(ang+.45)*hs}Z`).attr('opacity',T>d.b.t?Math.max(.15,.9-(T-d.b.t)/50):.9)});
  const sj=unitG.selectAll('g.unit').data(now,d=>d[0].id).join(enter=>{const g=enter.append('g').attr('tabindex',0).attr('role','button');
      g.append('rect').attr('class','body');g.append('line').attr('class','front');g.append('g').attr('class','deco');
      g.on('click',(ev,d)=>{ev.stopPropagation();select(d[0].id)}).on('keydown',(ev,d)=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();select(d[0].id)}})
       .on('pointerenter',(ev,d)=>showTip(ev,d[0])).on('pointermove',(ev,d)=>showTip(ev,d[0])).on('pointerleave',hideTip);return g});
  sj.attr('class',d=>`unit ${d[0].s} ${d[1].s} ${d[0].t}${sel===d[0].id?' sel':''}`).attr('aria-label',d=>d[0].n)
    .attr('transform',d=>`translate(${d[1].x},${d[1].y}) rotate(${d[1].f})`).attr('opacity',d=>d[1].op)
    .each(function([u,s]){const g=d3.select(this);let w=u.w||UW[u.t]||330,h=u.t==='reg'?depth*.8:depth;
      if(s.s==='M'){const ww=w;w=Math.max(70,ww*.3);h=Math.max(depth,ww*.45)}
      w=Math.max(w,u.t==='reg'?7*dpx:12*dpx);
      if(u.t==='art'&&s.s!=='M'){g.select('rect.body').attr('x',-w/2).attr('y',-h*.3).attr('width',w).attr('height',h*.6).attr('fill-opacity',.18);
        const n=Math.max(3,Math.round(w/(9*dpx))),r=Math.max(16,3.2*dpx);g.select('.deco').selectAll('circle').data(d3.range(Math.min(n,14))).join('circle').attr('class','gun').attr('r',r).attr('cx',i=>-w/2+(i+.5)*w/Math.min(n,14)).attr('cy',0);
        g.select('.front').attr('x1',0).attr('x2',0).attr('y1',0).attr('y2',0);return}
      g.select('.deco').selectAll('circle').remove();
      g.select('rect.body').attr('x',-w/2).attr('y',-h/2).attr('width',w).attr('height',h).attr('fill-opacity',null);
      g.select('.front').attr('x1',-w/2).attr('x2',w/2).attr('y1',-h/2).attr('y2',-h/2);
      g.select('.deco').selectAll('line').data(u.t==='cav'?[0]:[]).join('line').attr('class','cav').attr('x1',-w/2).attr('y1',h/2).attr('x2',w/2).attr('y2',-h/2)});
  // selected unit's whole route
  const su=sel&&D.units.find(u=>u.id===sel);
  trackG.selectAll('path').data(su?[su]:[]).join('path').attr('class','track').attr('d',u=>d3.line()(u.kk.map(k=>[k.x,k.y])));
  // labels in screen space
  const z=Math.log2(k/K0),W=$('map').clientWidth,H=$('map').clientHeight,boxes=[];
  const fits=(x,y,w,h)=>{if(x+w/2<0||x-w/2>W||y<0||y-h>H)return false;for(const b of boxes)if(Math.abs(b[0]-x)*2<b[2]+w&&Math.abs((b[1]-b[3]/2)-(y-h/2))*2<b[3]+h)return false;boxes.push([x,y,w,h]);return true};
  const short=n=>n.replace(/'s Brigade$/,'').replace(/ Brigade$/,'');
  const ucand=now.filter(([u,s])=>u.id===sel||(z>=1.35&&s.op>.5&&(u.t!=='art'||z>=2.2))).map(([u,s])=>({u,x:tx.applyX(s.x),y:tx.applyY(s.y)-Math.max(9,depth*k*.5)-4,s,pr:u.id===sel?0:(s.s==='A'||s.s==='R')?1:u.t==='reg'?1.5:3}));
  const lcand=D.map.labels.filter(l=>z>=l[4]*1.05-.05).map(l=>{const p=xy(l[1],l[2]);return{n:l[0],c:l[3],x:tx.applyX(p[0]),y:tx.applyY(p[1])+4,pr:l[3]==='town'?.5:l[4]===0?2:4}});
  const all=[...ucand.map(d=>({...d,kind:'u',w:short(d.u.n).length*6.4+6,h:13})),...lcand.map(d=>({...d,kind:'l',w:d.n.length*(d.c==='town'?11:d.c==='hill'?7.4:6.6)+6,h:d.c==='town'?17:14}))].sort((a,b)=>a.pr-b.pr);
  const keep=all.filter(d=>fits(d.x,d.y,d.w,d.h));
  lsvg.selectAll('text.lab').data(keep.filter(d=>d.kind==='l'),d=>d.n).join('text').attr('class',d=>'lab '+d.c).attr('x',d=>d.x).attr('y',d=>d.y).attr('text-anchor','middle').text(d=>d.n);
  lsvg.selectAll('text.ulab').data(keep.filter(d=>d.kind==='u'),d=>d.u.id).join('text').attr('class',d=>'ulab '+d.u.s).attr('x',d=>d.x).attr('y',d=>d.y).attr('text-anchor','middle').text(d=>short(d.u.n));
}

/* ---------- tooltip ---------- */
function showTip(ev,u){const t=$('tip'),r=$('mapwrap').getBoundingClientRect(),n=noteAt(u,T);
  t.innerHTML=`<b>${esc(u.n)}</b><br>${esc(u.c)}${n?`<br><span style="opacity:.8">${fmtT(n.t)}: ${esc(n.n)}</span>`:''}`;t.hidden=false;
  const x=ev.clientX-r.left,y=ev.clientY-r.top;t.style.left=Math.min(x+14,r.width-310)+'px';t.style.top=(y+16>r.height-120?y-110:y+16)+'px'}
function hideTip(){$('tip').hidden=true}

/* ---------- side panel ---------- */
function chapterAt(t){let i=0;D.phases.forEach((p,j)=>{if(p.t<=t)i=j});return i}
function updatePanel(){
  $('clock').innerHTML=`${fmtD(T)}<small>${fmtT(T)}</small>`;
  const ci=chapterAt(T);
  if(ci!==chapIdx){chapIdx=ci;const p=D.phases[ci];$('chh').textContent=p.h;$('cht').textContent=p.x;
    document.querySelectorAll('#chlist li[data-i]').forEach(li=>li.setAttribute('aria-current',+li.dataset.i===ci));}
  // feed: notes from the last 45 minutes
  const ev=[];for(const u of D.units)for(const k of u.kk)if(k.n&&k.t<=T&&k.t>T-45)ev.push([k.t,u,k.n]);
  ev.sort((a,b)=>b[0]-a[0]);
  $('feed').innerHTML=ev.slice(0,12).map(([t,u,n])=>`<li class="${u.s}" data-u="${u.id}"><time>${fmtT(t)}</time><span><b>${esc(u.n)}</b> ${esc(n)}</span></li>`).join('')||'<li class="empty">No recorded moves in the last 45 minutes. Press Play, or pick a chapter.</li>';
  document.querySelectorAll('#feed li[data-u]').forEach(li=>li.onclick=()=>select(li.dataset.u,true));
  document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.d===rix(T)));
  $('slider').value=t2s(T);$('slider').setAttribute('aria-valuetext',`${fmtD(T)}, ${fmtT(T)}`);
  if(sel)cardUpdate();
}
function select(id,pan){sel=id;const u=D.units.find(x=>x.id===id);if(!u)return;
  const c=$('card');c.className='card '+u.s;
  const regs=(u.r||[]).map(r=>r[0]?`<li><a href="./#unit-${esc(r[0].toLowerCase())}">${esc(r[1])}</a></li>`:`<li>${esc(r[1])}</li>`).join('');
  c.innerHTML=`<button class="x" id="cx" aria-label="Close">✕</button><p class="uname">${esc(u.n)}</p><p class="meta">${u.s==='U'?'Union':'Confederate'} · ${esc(u.c)}<br>${esc(u.o)}${u.src?`<br><span class="src">${esc(u.src)}</span>`:''}${u.nv?' <span class="src">(not found in the OR table)</span>':''}</p>
   <ol id="kl">${u.kk.map((k,i)=>`<li data-t="${k.t}" data-i="${i}"><time>${fmtDs(k.t)}<br>${fmtT(k.t)}</time><span>${esc(k.n||{L:'In line',H:'Held back',M:'On the march',A:'Attacks',R:'Falls back',X:'Leaves the field'}[k.s])}</span></li>`).join('')}</ol>
   ${regs?`<details style="margin-top:8px"><summary class="note" style="cursor:pointer">Regiments and batteries (${u.r.length})</summary><ul class="regs">${regs}</ul></details>`:''}`;
  $('cx').onclick=()=>{sel=null;c.className='';c.innerHTML='';render();writeHash()};
  c.querySelectorAll('#kl li').forEach(li=>li.onclick=()=>{setT(+li.dataset.t,true)});
  cardUpdate();render();writeHash();
  if(pan){const s=stateAt(u,T);if(s)panTo(s.x,s.y)}
}
function cardUpdate(){const u=D.units.find(x=>x.id===sel);if(!u)return;let cur=-1;u.kk.forEach((k,i)=>{if(k.t<=T)cur=i});
  document.querySelectorAll('#kl li').forEach(li=>li.classList.toggle('now',+li.dataset.i===cur))}

/* ---------- camera ---------- */
let zoom;
function fitBox(b,dur){// b = [south, west, north, east]
  const r=$('map').getBoundingClientRect(),p1=xy(b[2],b[1]),p2=xy(b[0],b[3]),w=p2[0]-p1[0],h=p2[1]-p1[1];
  const k=Math.min(r.width/w,r.height/h)*.94,t=d3.zoomIdentity.translate(r.width/2-k*(p1[0]+w/2),r.height/2-k*(p1[1]+h/2)).scale(k);
  (dur?svg.transition().duration(dur).ease(d3.easeCubicInOut):svg).call(zoom.transform,t)}
function panTo(x,y){const r=$('map').getBoundingClientRect();svg.transition().duration(600).call(zoom.translateTo,x,y,[r.width/2,r.height/2])}

/* ---------- time ---------- */
let lastChapterShown=-1;
function showChapterText(){const a=document.querySelector('aside');if(innerWidth>900)a.scrollTo({top:0,behavior:'smooth'})}
function setT(t,jump){T=Math.max(DAYS[0][0],Math.min(DAYS[DAYS.length-1][1],t));render();updatePanel();
  const ci=chapterAt(T);if(follow&&(jump||ci!==lastChapterShown)&&ci!==lastChapterShown){fitBox(D.phases[ci].f,900)}lastChapterShown=ci;writeHashSoon()}
/* ---------- quiz: guess the next chapter ---------- */
const QZ={right:0,asked:0};
function quizAsk(i){const P=D.phases,later=P.map((p,j)=>j).filter(j=>j>i),earlier=P.map((p,j)=>j).filter(j=>j<i-1);
  const pool=(later.length>=2?later:later.concat(earlier)).sort(()=>Math.random()-.5).slice(0,2),opts=[i,...pool].sort(()=>Math.random()-.5);
  const q=$('quiz');q.hidden=false;$('play').disabled=true;
  q.innerHTML=`<p class="qh">What happens next?</p><div class="qopts">${opts.map(j=>`<button data-j="${j}">${esc(P[j].h)}</button>`).join('')}</div><p class="note">Score: ${QZ.right} of ${QZ.asked}</p>`;
  q.querySelectorAll('button').forEach(b=>b.onclick=()=>{const ok=+b.dataset.j===i;QZ.asked++;if(ok)QZ.right++;
    q.querySelectorAll('button').forEach(x=>{x.disabled=true;if(+x.dataset.j===i)x.classList.add('ok');else if(x===b)x.classList.add('no')});
    q.insertAdjacentHTML('beforeend',`<p class="qr">${ok?'Right.':'Not quite: next is '+esc(P[i].h)+'.'} Score: ${QZ.right} of ${QZ.asked}</p><button id="qgo">See what happened →</button>`);
    $('qgo').onclick=()=>{q.hidden=true;$('play').disabled=false;lastChapterShown=-1;setT(P[i].t,true);showChapterText();$('play').focus()}})}
$('quizon').addEventListener('change',e=>{if(!e.target.checked){$('quiz').hidden=true;$('play').disabled=false}});
function play(on){playing=on;$('play').setAttribute('aria-pressed',on);$('play').textContent=on?'❚❚ Pause':'▶ Play';if(on){lastFrame=performance.now();requestAnimationFrame(tick)}else writeHash()}
function tick(now){if(!playing)return;const dt=Math.min(.25,(now-lastFrame)/1000);lastFrame=now;
  let t=T+dt*(+$('speed').value);const d=rix(T);
  if(t>DAYS[d][1]){if(d===DAYS.length-1){setT(DAYS[d][1]);play(false);return}t=DAYS[d+1][0]}
  const before=chapterAt(T),after=chapterAt(t);
  if($('quizon').checked&&after!==before&&after>before){setT(D.phases[after].t-1);play(false);quizAsk(after);return}
  if($('pausech').checked&&after!==before){setT(D.phases[after].t);play(false);return}
  setT(t);requestAnimationFrame(tick)}

/* ---------- URL ---------- */
let hashTimer;
function writeHash(){const d=dayOf(T)+1,m=Math.floor(T)%1440;const h=`#t=${d}-${String(Math.floor(m/60)).padStart(2,'0')}${String(Math.floor(m%60)).padStart(2,'0')}${sel?'&u='+sel:''}`;history.replaceState(null,'',h)}
function writeHashSoon(){clearTimeout(hashTimer);hashTimer=setTimeout(writeHash,400)}
function readHash(){const h=new URLSearchParams(location.hash.slice(1));const t=h.get('t'),u=h.get('u');let r=null;
  const mm=t&&/^(\d{1,2})-(\d\d)(\d\d)$/.exec(t);if(mm){r=(+mm[1]-1)*1440+(+mm[2])*60+(+mm[3])}
  /* #d=<day>: the first chapter on or after that day (used by links from the explorer's stories) */
  const dd=h.get('d');if(r==null&&dd&&/^\d{1,2}$/.test(dd)&&D){const p=D.phases.find(p=>p.t>=(+dd-1)*1440)||D.phases[D.phases.length-1];r=p.t}return{t:r,u}}

/* ---------- init ---------- */
const BATTLES=[['antietam','Antietam'],['bullrun','First Bull Run'],['chancellorsville','Chancellorsville'],['chickamauga','Chickamauga'],['franklin','Franklin'],['fredericksburg','Fredericksburg'],['gettysburg','Gettysburg'],['shiloh','Shiloh'],['spotsylvania','Spotsylvania Court House'],['stonesriver','Stones River'],['vicksburg','Vicksburg']];
const BNAME=(()=>{const b=window.BV||new URLSearchParams(location.search).get('b');return /^[a-z]{3,24}$/.test(b||'')?b:'gettysburg'})();
$('others').innerHTML+=BATTLES.filter(b=>b[0]!==BNAME).map(b=>`<option value="${b[0]}">${b[1]}</option>`).join('');
$('others').onchange=e=>{if(e.target.value)location.href=e.target.value+'.html'};
fetch(`battles/${BNAME}.json?v=2`).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json()}).then(data=>{
  D=data;const ME=D.meta;START=Date.parse(ME.start+'T00:00:00Z');
  document.title=ME.title;$('ttl').textContent=ME.title;$('sub').textContent=ME.sub;
  document.querySelector('meta[name=description]').content=ME.desc;
  $('back').href='./#battle-'+ME.nps.toLowerCase();$('back').textContent='← '+ME.name+' in the explorer';
  $('notes').innerHTML=(ME.notes||[]).map(n=>`<p>${esc(n)}</p>`).join('');
  $('lgrail').hidden=!(D.map.rail||[]).some(r=>!r.k);$('lgwood').hidden=!(D.map.woods||[]).length;BB=D.map.bbox;MLON=MLAT*Math.cos((BB[1]+BB[3])/2*Math.PI/180);WM=(BB[2]-BB[0])*MLON;HM=(BB[3]-BB[1])*MLAT;
  DAYS=D.days;TOTAL=DAYS.reduce((s,[a,b])=>s+b-a,0);$('slider').max=TOTAL;
  $('tabs').innerHTML=DAYS.map(([a],i)=>`<button data-d="${i}">${fmtDs(a)}</button>`).join('');
  document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{play(false);const d=+b.dataset.d,[a,z]=DAYS[d];const p=D.phases.find(p=>p.t>=a&&p.t<=z);lastChapterShown=-1;setT(p?p.t:a,true)});
  D.units.forEach(prep);
  $('srcs').textContent=D.src.pos+'. '+D.src.oob+'.';
  drawTerrain();drawFeatures();
  zoom=d3.zoom().scaleExtent([.3,60]).translateExtent([[-WM*.3,-HM*.3],[WM*1.3,HM*1.3]]).on('zoom',ev=>{tx=ev.transform;world.attr('transform',tx);render();if(ev.sourceEvent&&follow){follow=false;$('follow').checked=false}});
  svg.call(zoom).on('dblclick.zoom',null);
  svg.on('click',()=>{if(sel){sel=null;$('card').className='';$('card').innerHTML='';render();writeHash()}});
  const r=$('map').getBoundingClientRect();K0=Math.min(r.width/WM,r.height/HM);
  // chapter list
  let lastD=-1;$('chlist').innerHTML=D.phases.map((p,i)=>{const d=dayOf(p.t);const hd=d!==lastD?`<li class="day">${fmtDs(p.t)}</li>`:'';lastD=d;return hd+`<li data-i="${i}"><time>${fmtT(p.t)}</time><span>${esc(p.h)}</span></li>`}).join('');
  document.querySelectorAll('#chlist li[data-i]').forEach(li=>li.onclick=()=>{play(false);follow=$('follow').checked;lastChapterShown=-1;setT(D.phases[+li.dataset.i].t,true);showChapterText()});
  const h=readHash();
  fitBox(D.phases[0].f,0);
  lastChapterShown=-1;setT(h.t??D.phases[0].t,true);
  if(h.u)select(h.u);
  $('loading').remove();
}).catch(e=>{$('loading').textContent='Could not load the battle data: '+e.message});

addEventListener('hashchange',()=>{if(!D)return;const h=readHash();if(h.t!=null){play(false);lastChapterShown=-1;setT(h.t,true)}if(h.u&&h.u!==sel)select(h.u)});
$('play').onclick=()=>play(!playing);
$('slider').oninput=e=>{play(false);setT(s2t(+e.target.value))};
$('prev').onclick=()=>{play(false);const ci=chapterAt(T),p=D.phases[ci];const i=T>p.t+1?ci:Math.max(0,ci-1);lastChapterShown=-1;setT(D.phases[i].t,true);showChapterText()};
$('next').onclick=()=>{play(false);const ci=Math.min(D.phases.length-1,chapterAt(T)+1);lastChapterShown=-1;setT(D.phases[ci].t,true);showChapterText()};
$('follow').onchange=e=>{follow=e.target.checked;if(follow){lastChapterShown=-1;setT(T,true)}};
$('zin').onclick=()=>svg.transition().duration(300).call(zoom.scaleBy,1.6);
$('zout').onclick=()=>svg.transition().duration(300).call(zoom.scaleBy,1/1.6);
$('zfit').onclick=()=>fitBox([BB[1],BB[0],BB[3],BB[2]],600);
document.addEventListener('keydown',e=>{if(e.target.matches('input,select,textarea')&&e.target.id!=='slider')return;
  if(e.key===' '&&e.target.tagName!=='BUTTON'){e.preventDefault();play(!playing)}
  else if((e.key==='ArrowRight'||e.key==='ArrowLeft')&&e.target.id!=='slider'){e.preventDefault();play(false);setT(T+(e.key==='ArrowRight'?1:-1)*(e.shiftKey?1:5))}
  else if(e.key===']'||e.key==='PageDown'){e.preventDefault();$('next').click()}else if(e.key==='['||e.key==='PageUp'){e.preventDefault();$('prev').click()}});
addEventListener('resize',()=>{if(!D)return;const r=$('map').getBoundingClientRect();K0=Math.min(r.width/WM,r.height/HM);render()});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{if(D)drawTerrain()});
