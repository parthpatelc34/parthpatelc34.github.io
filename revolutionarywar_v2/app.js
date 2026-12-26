/* The Toll of Independence: core app (data, map, tables, router) and the window.CW extension API used by modules/.
   Same architecture and API as /civilwar_v4design/app.js; the data is Peckham, The Toll of Independence (1974).
   data/engagements.json is the only file fetched at start; people, ships, places, book and regions load on demand. */
let DNOTE='';try{history.scrollRestoration='manual'}catch(e){}
let D=null;
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const nf=n=>n==null||n===''?'':Number(n).toLocaleString();
const FMT_M=new Intl.DateTimeFormat('en-US',{month:'short',year:'numeric',timeZone:'UTC'}),FMT_D=new Intl.DateTimeFormat('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'}),FMTC=new Map();
const fmt=d=>{if(!d)return'';let r=FMTC.get(d);if(r!==undefined)return r;const t=new Date(d+(d.length===7?'-01':d.length===4?'-07-01':'')+'T12:00Z');r=isNaN(t)?d:(d.length===7?FMT_M:FMT_D).format(t);if(FMTC.size<20000)FMTC.set(d,r);return r};
const range=(a,b)=>a&&b&&a!==b?fmt(a)+' – '+fmt(b):fmt(a||b);
const rangeC=(a,b)=>{if(!(a&&b&&a!==b)||a.length!==10||b.length!==10)return range(a,b);const fa=fmt(a),fb=fmt(b);if(a.slice(0,4)!==b.slice(0,4))return fa+' – '+fb;const ya=', '+a.slice(0,4),da=fa.replace(ya,'');return a.slice(0,7)===b.slice(0,7)?da+'–'+(+b.slice(8))+ya:da+' – '+fb};
/* region names (data/regions.json overrides these when it arrives) */
const REG={AL:'Alabama',AR:'Arkansas',CT:'Connecticut',DE:'Delaware',DC:'District of Columbia',FL:'Florida',GA:'Georgia',IL:'Illinois',IN:'Indiana',IA:'Iowa',KY:'Kentucky',LA:'Louisiana',ME:'Maine',MD:'Maryland',MA:'Massachusetts',MI:'Michigan',MN:'Minnesota',MS:'Mississippi',MO:'Missouri',NH:'New Hampshire',NJ:'New Jersey',NY:'New York',NC:'North Carolina',OH:'Ohio',PA:'Pennsylvania',RI:'Rhode Island',SC:'South Carolina',TN:'Tennessee',VT:'Vermont',VA:'Virginia',WV:'West Virginia',WI:'West Indies',CAN:'Canada',EUR:'Europe',ATL:'Atlantic'};
const regN=c=>REG[c]||c||'';
/* the book's state abbreviations (index places print "N.J.", "Que.") -> region codes */
const ABBR={'Mass.':'MA','Me.':'ME','N.H.':'NH','Vt.':'VT','Conn.':'CT','R.I.':'RI','N.Y.':'NY','N.J.':'NJ','Pa.':'PA','Del.':'DE','Md.':'MD','Va.':'VA','W. Va.':'WV','N.C.':'NC','S.C.':'SC','Ga.':'GA','Fla.':'FL','Ala.':'AL','Miss.':'MS','La.':'LA','Ark.':'AR','Tenn.':'TN','Ky.':'KY','O.':'OH','Ohio':'OH','Ind.':'IN','Ill.':'IL','Mich.':'MI','Mo.':'MO','Que.':'CAN','N.S.':'CAN','N.B.':'CAN','Newfoundland':'CAN','Prince Edward Island':'CAN','Ont.':'CAN','Can.':'CAN','West Indies':'WI','Bahama Islands':'WI','Virgin Islands':'WI','San Domingo':'WI','Bermuda':'WI','France':'EUR','England':'EUR','Scotland':'EUR','Ireland':'EUR','N.Y. Harbor':'NY','Long Island':'NY','Hudson River':'NY','Lake Champlain':'NY'};
const regCode=st=>{if(!st)return'';if(REG[st])return st;return ABBR[st]||ABBR[String(st).split('-')[0]]||''};
const TYL={battle:'Battle',skirmish:'Skirmish',raid:'Raid',ambush:'Ambush',siege:'Siege',assault:'Assault',bombardment:'Bombardment',capture:'Capture',surrender:'Surrender',massacre:'Massacre',naval:'Naval action',other:'Other'};
const RESL={A:'American success',B:'Enemy success',I:'Inconclusive'};
const GL=['Battles, sieges and assaults','Skirmishes, ambushes and raids','Captures, bombardments, surrenders','Naval actions'];
const GLS=['Battles & sieges','Skirmishes & raids','Captures & bombardments','Naval actions'];
const grpOf=e=>e.sec==='n'||e.ty==='naval'?3:/^(battle|siege|assault)$/.test(e.ty)?0:/^(skirmish|ambush|raid|massacre)$/.test(e.ty)?1:2;
const LK='kwcmd',LKN=['Killed','Wounded','Captured','Missing','Deserted'];
const lossOf=e=>(e.k||0)+(e.w||0)+(e.c||0)+(e.m||0)+(e.d||0);
const SCAN='https://archive.org/details/tollofindependen0000peck';
const pageUrl=p=>`${SCAN}/page/${encodeURIComponent(p)}/mode/1up`;
/* page citations: [3] or [3,4] -> chips linking to the scan */
const pages=(p,max=4)=>{const L=(Array.isArray(p)?p:p==null||p===''?[]:[p]).filter(x=>x!=null&&x!=='');if(!L.length)return'';const sh=L.slice(0,max).map(n=>`<a class="cite-chip" href="${pageUrl(String(n).split(/[–-]/)[0])}" target="_blank" rel="noopener" title="Peckham, The Toll of Independence (1974), p. ${esc(n)}: open the scan">p.&nbsp;${esc(n)}</a>`).join(' ');return`<span class="cite cites">${sh}${L.length>max?` <span class="cite-chip" title="pp. ${esc(L.slice(max).join(', '))}">+${L.length-max}</span>`:''}</span>`};
/* date of an engagement: day-precise dates normalised, vaguer ones as printed with the year */
const dateP=e=>!e?'':e.dp==='day'||!e.dp?(rangeC(e.s,e.e)||`${e.date||''} ${e.y||''}`.trim()):`${e.date||''}${e.date&&!/\b17\d\d\b/.test(e.date)?' '+e.y:''}`.trim()||rangeC(e.s,e.e);
const printed=e=>e&&e.date?`${e.date}${/\b17\d\d\b/.test(e.date)?'':', '+e.y}`:(e&&e.y?String(e.y):'');
const placeShort=e=>String(e&&e.nm||'').split(',')[0].trim();
/* lazy side files: data/*.json, each fetched at most once; a missing file resolves to the fallback */
const LZ={};
const lazy=(f,fb)=>LZ[f]??=fetch('data/'+f).then(r=>r.ok?r.json():fb).catch(()=>fb);

fetch('data/engagements.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw new Error('engagements.json '+r.status);return r.json()}).catch(err=>{console.warn('engagements.json',err);return{ev:[],totals:[],summ:[]}}).then(d=>{D=d;init()}).catch(err=>{console.error(err);CW._fail(err)});

function init(){
  D.ev=(D.ev||[]).filter(e=>e&&e.id);D.byId={};
  D.ev.forEach((e,i)=>{e.i=i;D.byId[e.id]=i;e.g=grpOf(e);e.loss=lossOf(e);e.major=/^(battle|siege)$/.test(e.ty)||e.loss>=100;e.est=e.est||[];e.ac=e.ac||[];e.ec=e.ec||[];e.ships=e.ships||[];e.fn=e.fn||[];e.pg=e.pg||[]});
  D.totals=D.totals||[];D.summ=D.summ||[];
  lazy('regions.json',{}).then(r=>{if(r&&typeof r==='object')Object.assign(REG,r)});
  document.querySelectorAll('#tabs button[data-v]').forEach(b=>b.onclick=()=>show(b.dataset.v));
  buildMap();buildTables();
  CW._init();
}
let CURTAB='map';
function show(v){if(!document.getElementById('v-'+v))v='map';const prev=CURTAB;CURTAB=v;document.body.classList.toggle('on-map',v==='map');document.body.dataset.tab=v;document.querySelectorAll('#tabs button[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v===v));document.querySelectorAll('.view').forEach(s=>s.classList.toggle('on',s.id==='v-'+v));
  CW._tabShown(v,prev)}

/* ---------- map (same drawing model as v4: canvas over an SVG base map, continuous time) ---------- */
const DAY=864e5,T0=Date.UTC(1775,0,1);
const d2t=s=>{if(!s)return null;const m=String(s).match(/^(\d{4})-(\d{2})(?:-(\d{2}))?/);if(!m)return null;return(Date.UTC(+m[1],+m[2]-1,m[3]?+m[3]:15)-T0)/DAY};
const dstr=t=>new Date(T0+Math.floor(t)*DAY).toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'});
const dshort=t=>new Date(T0+Math.floor(t)*DAY).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
const t2iso=t=>new Date(T0+Math.floor(t)*DAY).toISOString().slice(0,10);
const hav=(a,b)=>{const r=Math.PI/180,x=Math.sin((b[0]-a[0])*r/2)**2+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.sin((b[1]-a[1])*r/2)**2;return 7918*Math.asin(Math.sqrt(x))};
const START0='1775-04-19';
const S={t:d2t(START0),playing:false,fade:21,filt:[true,true,true,true],rr:true,ct:true,sure:false,pick:null,chap:'',res:''};
/* the main view covers eastern North America from Quebec and Nova Scotia to Florida and the Gulf, west to the Mississippi */
const MAIN=[[-91.5,24.3],[-59.5,48.6]];
const ZOOMS={all:[0,0,975,610]};
const ZB={ne:[[-75.8,40.6],[-63.5,47.2]],mid:[[-78.6,38.6],[-71.2,43.4]],south:[[-86.5,29.6],[-75.2,37.6]],west:[[-91.4,35.8],[-79.6,43.2]],wi:[[-86,9.8],[-58.5,27.2]],atl:[[-82,14],[8,56]]};
const GROUPC=()=>[COL.r,COL.s,COL.e,COL.u];
let EVM=[],EVX={},proj,cv,ctx,W=0,H=0,K=1,DPR=1,VB=[0,0,975,610],LVB=[0,0,975,610],VBA=0,COL={},HB=null,START=0,END=1,LBOX=[],HITS=[],raf=0,lastTs=0,shownDay=-1,RZ=1,GEO=null,RIVP=null;
const ZK=()=>975/Math.min(VB[2],VB[3]*975/610);
const fitA=v=>{if(!W||!H)return v.slice();const a=W/H;let[x,y,w,h]=v;if(w/h<a){const n=h*a;x-=(n-w)/2;w=n}else{const n=w/a;y-=(n-h)/2;h=n}return[x,y,w,h]};
const X=p=>(p[0]-VB[0])*K,Y=p=>(p[1]-VB[1])*K;
function colors(){const probe=document.createElement('span');document.body.appendChild(probe);const get=v=>{probe.style.color=`var(${v})`;return getComputedStyle(probe).color};
  COL={cat:['--cat1','--cat2','--cat3','--cat4','--cat5','--cat6'].map(get),r:get('--red'),s:get('--sk'),e:get('--ex'),u:get('--u'),c:get('--c'),ink:get('--ink'),bg:get('--bg'),hl:get('--hl'),mute:get('--mute'),inc:get('--inc'),line:get('--line')};probe.remove()}
const bboxPts=b=>{const[[x0,y0],[x1,y1]]=b,p=[];for(let i=0;i<=20;i++){const f=i/20;p.push([x0+(x1-x0)*f,y0],[x0+(x1-x0)*f,y1],[x0,y0+(y1-y0)*f],[x1,y0+(y1-y0)*f])}return{type:'MultiPoint',coordinates:p}};
function makeProj(){const p=d3.geoConicConformal().parallels([30,45]).rotate([76,0]).center([0,38]);p.fitExtent([[6,6],[969,604]],bboxPts(MAIN));
  /* clip generously: the Atlantic & Europe preset must still have land under it */
  const a=d3.geoPath(p).bounds(bboxPts([[-100,5],[20,62]]));p.clipExtent([[a[0][0]-200,a[0][1]-200],[a[1][0]+200,a[1][1]+200]]);return p}
function areaVB(b){const ps=bboxPts(b).coordinates.map(c=>proj(c)).filter(Boolean);let x0=Math.min(...ps.map(p=>p[0])),x1=Math.max(...ps.map(p=>p[0])),y0=Math.min(...ps.map(p=>p[1])),y1=Math.max(...ps.map(p=>p[1]));let w=(x1-x0)*1.06,h=(y1-y0)*1.06;if(w/h>975/610)h=w*610/975;else w=h*975/610;return[(x0+x1)/2-w/2,(y0+y1)/2-h/2,w,h]}
function buildMap(){
  colors();matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{if(!document.documentElement.dataset.theme)CW._recolor()});
  proj=makeProj();
  for(const[k,b]of Object.entries(ZB))ZOOMS[k]=areaVB(b);
  EVM=D.ev.map(e=>{const s=d2t(e.s);if(s==null||e.la==null||e.lo==null)return null;const ls=e.loss;
    return{i:e.i,e,s,end:Math.max(s,d2t(e.e)??s),lat:+e.la,lon:+e.lo,g:e.g,key:e.major,loss:ls,approx:e.gp==='r'||e.gp==='x',size:ls?2+Math.sqrt(ls)/4:[3.4,2.3,2.1,2.6][e.g]}}).filter(Boolean).sort((a,b)=>a.s-b.s);
  EVX={};EVM.forEach(o=>{EVX[o.i]=o;o.p=proj([o.lon,o.lat])});
  const ds=D.ev.map(e=>d2t(e.e||e.s)).filter(v=>v!=null);
  START=d2t('1775-04-01');END=Math.max(d2t('1783-04-30'),ds.length?Math.max(...ds)+14:0);
  HB=[];for(const o of EVM){const w=Math.floor((o.s-START)/7);if(w<0||o.s>END)continue;(HB[w]??=[0,0,0,0])[o.g]++}for(let i=0;i<Math.ceil((END-START)/7);i++)HB[i]??=[0,0,0,0];
  const stc={};D.ev.forEach(e=>{if(e.st)stc[e.st]=(stc[e.st]||0)+1});
  const chap=$('#chap');chap._fill=()=>{const v=chap.value;chap.innerHTML='<option value="">All states &amp; regions</option>'+Object.entries(stc).sort((a,b)=>b[1]-a[1]).map(([k,n])=>`<option value="${esc(k)}">${esc(regN(k))} (${n.toLocaleString()})</option>`).join('');chap.value=v};chap._fill();
  lazy('regions.json',{}).then(()=>chap._fill());
  cv=document.getElementById('cv');ctx=cv.getContext('2d');
  loadGeo().then(g=>{const P=d3.geoPath(proj),b=d3.select('#base');b.selectAll('*').remove();
    if(g.land)b.append('path').attr('class','st').attr('d',P(g.land));
    if(g.mesh)b.append('path').attr('class','rw-stb').attr('d',P(g.mesh));
    if(g.lakes)b.append('g').selectAll('path').data(g.lakes).join('path').attr('class','rw-lk').attr('d',P);
    if(g.rivers){const Pr=d3.geoPath(proj);RIVP=g.rivers.map(r=>new Path2D(Pr({type:'MultiLineString',coordinates:r.c})||''))}
    size(true)}).catch(e=>console.warn('base map',e));
  new ResizeObserver(()=>size()).observe(document.getElementById('mapbox'));new ResizeObserver(drawHist).observe(document.getElementById('hist'));
  $('#play').onclick=()=>play(!S.playing);
  $('#zoom').onchange=()=>{const v=$('#zoom').value||'all';$('#zoom').value=v;tweenVB(ZOOMS[v]||ZOOMS.all)};
  $('#chap').onchange=()=>{S.chap=$('#chap').value;update()};
  $('#res').onchange=()=>{S.res=$('#res').value;update()};
  [0,1,2,3].forEach(g=>$('#f'+g).onchange=()=>{S.filt[g]=$('#f'+g).checked;drawHist();update()});
  $('#grr').onchange=()=>{S.rr=$('#grr').checked;paintNet();document.getElementById('base').classList.toggle('rw-nolk',!S.rr)};
  $('#gct').onchange=()=>{S.ct=$('#gct').checked;draw()};
  $('#gsure').onchange=()=>{S.sure=$('#gsure').checked;draw()};
  const hc=document.getElementById('hist'),hj=ev=>{const r=hc.getBoundingClientRect();setT(START+(ev.clientX-r.left)/r.width*(END-START))};
  hc.addEventListener('pointerdown',ev=>{hj(ev);hc.setPointerCapture(ev.pointerId)});hc.addEventListener('pointermove',ev=>{if(ev.buttons)hj(ev)});
  const keys=ev=>{const k={ArrowRight:7,ArrowUp:7,ArrowLeft:-7,ArrowDown:-7,PageUp:30,PageDown:-30}[ev.key];if(k!=null){ev.preventDefault();setT(S.t+k)}else if(ev.key===' '){ev.preventDefault();play(!S.playing)}};
  hc.addEventListener('keydown',keys);cv.addEventListener('keydown',keys);
  let LPT='mouse';const tipOff=ev=>{LPT=ev.pointerType;if(LPT!=='mouse')document.getElementById('mvtip').hidden=true};cv.addEventListener('pointerdown',tipOff);cv.addEventListener('pointerup',tipOff);
  cv.addEventListener('mousemove',ev=>{if(LPT!=='mouse')return;const h=hit(ev),tp=document.getElementById('mvtip');cv.style.cursor=h?'pointer':'';if(!h){tp.hidden=true;return}tp.hidden=false;tp.innerHTML=typeof h.html==='function'?h.html():h.html;const r=cv.getBoundingClientRect();tp.style.left=Math.min(ev.clientX-r.left+12,r.width-290)+'px';tp.style.top=(ev.clientY-r.top+12)+'px'});
  cv.addEventListener('mouseleave',()=>document.getElementById('mvtip').hidden=true);
  cv.addEventListener('click',ev=>{const h=hit(ev);if(!h)return;if(h.onClick)h.onClick(ev,h);else if(h.ev)openRec('event',h.ev.e.id)});
  syncZoom();update();
}
let GEOP=null;
function loadGeo(){return GEOP??=Promise.all(['land50','states10','lakes','rivers'].map(f=>fetch('data/geo/'+f+'.json').then(r=>r.ok?r.json():null).catch(()=>null))).then(([land,st,lakes,rivers])=>{
  const g={};if(land&&window.topojson){const k=Object.keys(land.objects)[0];g.land=topojson.feature(land,land.objects[k])}
  if(st&&window.topojson&&st.objects.states){g.mesh=topojson.mesh(st,st.objects.states,(a,b)=>a!==b);g.states=st}
  if(Array.isArray(lakes))g.lakes=lakes.map(l=>({type:'MultiPolygon',coordinates:l.c.map(r=>{const p={type:'Polygon',coordinates:[r]};return d3.geoArea(p)>2*Math.PI?[r.slice().reverse()]:[r]})}));
  if(Array.isArray(rivers))g.rivers=rivers;GEO=g;return g})}
function size(force){const r=document.getElementById('mapbox').getBoundingClientRect();if(!r.width||!cv)return;const dpr=devicePixelRatio||1,cw=Math.round(r.width*dpr),ch=Math.round(r.height*dpr);DPR=dpr;const asp=W&&H?W/H:0;W=r.width;H=r.height;if(!VBA){VB=fitA(LVB);document.getElementById('base').setAttribute('viewBox',VB.join(' '))}K=W/VB[2];if(Math.abs(asp-W/H)>1e-3)force=true;if(cv.width!==cw||cv.height!==ch){cv.width=cw;cv.height=ch;force=true}if(force)paintNet();draw()}
function syncZoom(){const z=document.getElementById('zoom');if(!z)return;const m=k=>ZOOMS[k]&&ZOOMS[k].every((x,i)=>Math.abs(x-LVB[i])<.5);if(z.value&&m(z.value))return;const o=[...z.options].find(o=>o.value&&m(o.value));z.value=o?o.value:''}
function setVB(v){LVB=v.slice();VB=fitA(v);if(!VBA)syncZoom();document.getElementById('base').setAttribute('viewBox',VB.join(' '));K=W?W/VB[2]:K;paintNet();draw();CW.emit('view')}
function setView(v,from,K0){VB=v.slice();K=W/VB[2];const s=K/K0,tx=(from[0]-VB[0])*K,ty=(from[1]-VB[1])*K,tf=`translate(${tx}px,${ty}px) scale(${s})`;for(const id of['ncv','base']){const el=document.getElementById(id);if(el){el.style.transformOrigin='0 0';el.style.transform=tf}}draw()}
function clearViewTf(){for(const id of['ncv','base']){const el=document.getElementById(id);if(el)el.style.transform=''}}
function tweenVB(to,ms=750){if(VBA){cancelAnimationFrame(VBA);VBA=0;clearViewTf();setVB(VB)}const from=VB.slice();if(!ms||matchMedia('(prefers-reduced-motion: reduce)').matches){setVB(to);CW._mapStateChanged();return}
  const toF=fitA(to),K0=K,t0=performance.now(),ease=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2;
  const step=now=>{const f=Math.min(1,(now-t0)/ms),e=ease(f);setView(from.map((v,i)=>v+(toF[i]-v)*e),from,K0);if(f<1)VBA=requestAnimationFrame(step);else{VBA=0;clearViewTf();setVB(to);CW._mapStateChanged()}};VBA=requestAnimationFrame(step)}
function paintNet(){const c=document.getElementById('ncv');if(!c||!W)return;c.width=Math.round(W*DPR);c.height=Math.round(H*DPR);const g=c.getContext('2d');g.setTransform(DPR*K,0,0,DPR*K,-VB[0]*K*DPR,-VB[1]*K*DPR);
  if(S.rr&&RIVP){g.lineCap='round';g.strokeStyle=COL.u;g.globalAlpha=.45;g.lineWidth=1.1/K;for(const p of RIVP)g.stroke(p);g.globalAlpha=1}}
let EVC=[];
function lbHit(a,b,c,d){a-=2;b-=2;c+=2;d+=2;return LBOX.some(q=>a<q[2]&&c>q[0]&&b<q[3]&&d>q[1])||EVC.some(h=>h.x+h.r>a&&h.x-h.r<c&&h.y+h.r>b&&h.y-h.r<d)}
function lbChrome(){if(!cv)return;const c=cv.getBoundingClientRect();for(const el of document.querySelectorAll('#v-map .mt-legend,#v-map .mt-mapf')){if(!el.offsetParent)continue;const r=el.getBoundingClientRect();if(!r.width)continue;LBOX.push([r.left-c.left-4,r.top-c.top-4,r.right-c.left+4,r.bottom-c.top+4])}}
function lab(s,p,r,col,fs){ctx.font=`700 ${fs}px -apple-system,system-ui,sans-serif`;ctx.textBaseline='middle';const w=ctx.measureText(s).width,y=Y(p);let x=X(p)+r+6,al='start';
  const box=(x,al)=>al==='end'?[x-w,y-fs*.6,x,y+fs*.6]:[x,y-fs*.6,x+w,y+fs*.6];
  if(x+w>W-4||lbHit(...box(x,al))){x=X(p)-r-6;al='end'}if(lbHit(...box(x,al))||(al==='end'&&x-w<4))return false;LBOX.push(box(x,al));
  ctx.textAlign=al;ctx.lineWidth=4;ctx.strokeStyle=COL.bg;ctx.strokeText(s,x,y);ctx.fillStyle=col;ctx.fillText(s,x,y);ctx.textAlign='start';return true}
const passes=o=>S.filt[o.g]&&(!S.chap||o.e.st===S.chap)&&(!S.res||o.e.out===S.res);
function visible(){const t=S.t,out=[];for(const o of EVM){if(o.s>t)break;if(o.end+S.fade<t||!passes(o))continue;out.push(o)}return out}
const tipHtml=o=>`<b>${esc(o.e.nm)}</b><br>${esc(dateP(o.e))} · ${esc(TYL[o.e.ty]||'')}${o.loss?` · ${o.loss.toLocaleString()} American loss${o.loss===1?'':'es'}`:''}${o.approx?'<br><i>Approximate position</i>':''}`;
function drawWar(){const vis=visible(),t=S.t;vis.sort((a,b)=>b.size-a.size);RZ=Math.max(.75,Math.min(K,W/975*1.8));const rad=o=>o.size*RZ,cols=GROUPC();
  for(const o of vis){const p=o.p;if(!p)continue;const on=t<=o.end+1,a=on?1:Math.max(0,1-(t-o.end)/S.fade),fade=S.sure&&o.approx;
    ctx.globalAlpha=(.15+.65*a)*(fade?.35:1);ctx.fillStyle=cols[o.g];ctx.beginPath();ctx.arc(X(p),Y(p),rad(o),0,7);ctx.fill();
    if(fade){ctx.globalAlpha=.6*a+.2;ctx.setLineDash([2,2]);ctx.lineWidth=1;ctx.strokeStyle=cols[o.g];ctx.stroke();ctx.setLineDash([])}
    if(o.key){ctx.globalAlpha=(.35+.65*a)*(fade?.5:1);ctx.lineWidth=on?2:1.2;ctx.strokeStyle=COL.ink;ctx.stroke()}
    if(rad(o)>=6)EVC.push({x:X(p),y:Y(p),r:rad(o)+2});
    HITS.push({x:X(p),y:Y(p),r:Math.max(5,rad(o)+2),ev:o,html:()=>tipHtml(o)})}
  ctx.globalAlpha=1;
  if(S.pick!=null){const o=EVX[S.pick];const p=o&&o.s<=t&&o.p;if(p){ctx.lineWidth=3;ctx.strokeStyle=COL.hl;ctx.beginPath();ctx.arc(X(p),Y(p),rad(o)+6,0,7);ctx.stroke()}}
  const fs=Math.round(Math.max(12,Math.min(15,13*W/975)));let n=0;
  for(const o of vis){if(t>o.end+4||!o.key||!o.p)continue;const nm=placeShort(o.e);if(lab(nm.length>30?nm.slice(0,29).replace(/\s+\S*$/,'')+'…':nm,o.p,rad(o),COL.ink,fs)&&++n>=6)break}}
/* towns of the period, shown once the map is zoomed in */
const CITIES=[['Boston',-71.06,42.36],['New York',-74.01,40.71],['Philadelphia',-75.16,39.95],['Charleston',-79.93,32.78],['Savannah',-81.09,32.08],['Quebec',-71.21,46.81],['Montreal',-73.57,45.5],['Halifax',-63.57,44.65],['Newport',-71.31,41.49],['Albany',-73.76,42.65],['Baltimore',-76.61,39.29],['Williamsburg',-76.71,37.27],['Yorktown',-76.51,37.24],['Norfolk',-76.29,36.85],['Wilmington',-77.94,34.23],['New Bern',-77.04,35.11],['Augusta',-81.97,33.47],['Pittsburgh',-80,40.44],['Detroit',-83.05,42.33],['St. Augustine',-81.31,29.9],['Pensacola',-87.22,30.42],['New Orleans',-90.07,29.95],['Trenton',-74.76,40.22],['Richmond',-77.44,37.54],['Hartford',-72.69,41.76],['Portsmouth',-70.76,43.07]];
function drawCities(){if(!S.ct||ZK()<1.5)return;const fs=Math.round(Math.max(11,Math.min(13,12*W/975)));ctx.globalAlpha=.85;
  for(const[n,lo,la]of CITIES){const p=proj([lo,la]);if(!p)continue;const x=X(p),y=Y(p);if(x<0||y<0||x>W||y>H)continue;ctx.fillStyle=COL.mute;ctx.fillRect(x-2.5,y-2.5,5,5);lab(n,p,3,COL.mute,fs)}ctx.globalAlpha=1}
let LAYERS=[];
function draw(){if(!W||!proj||!ctx)return;LBOX=[];HITS=[];EVC=[];lbChrome();ctx.setTransform(DPR,0,0,DPR,0,0);ctx.clearRect(0,0,W,H);
  if(!LAYERS.length){drawWar();drawCities();return}
  const tf=CW._frame(),L=LAYERS;let j=0;const lay=z=>{while(j<L.length&&L[j].z<z){const l=L[j++];if(l.on){ctx.save();try{l.fn(ctx,tf,tf.state)}catch(e){console.error('layer '+l.name,e)}ctx.restore()}}};
  lay(30);drawWar();lay(50);drawCities();lay(Infinity)}
function hit(ev){const r=cv.getBoundingClientRect(),x=ev.clientX-r.left,y=ev.clientY-r.top;let best=null,bd=1e9;for(const h of HITS){if(h.box){if(x>=h.box[0]&&x<=h.box[2]&&y>=h.box[1]&&y<=h.box[3]&&0<bd){bd=0;best=h}continue}const d=Math.hypot(h.x-x,h.y-y)-(h.ev?2:0);if(d<=h.r+3&&d<bd){bd=d;best=h}}return best}
function drawHist(){const hc=document.getElementById('hist'),hx=hc.getContext('2d'),w=hc.clientWidth,h=hc.clientHeight;if(!w||!HB)return;hc.width=Math.round(w*DPR);hc.height=Math.round(h*DPR);hx.setTransform(DPR,0,0,DPR,0,0);hx.clearRect(0,0,w,h);
  const mx=Math.max(1,...HB.map(b=>b.reduce((s,v,i)=>s+(S.filt[i]?v:0),0))),bw=w/((END-START)/7),cols=GROUPC();
  HB.forEach((b,i)=>{let y=h-15;for(const g of[0,1,2,3]){if(!S.filt[g])continue;const bh=b[g]/mx*(h-20);hx.globalAlpha=.75;hx.fillStyle=cols[g];hx.fillRect(i*bw,y-bh,Math.max(1,bw-.3),bh);y-=bh}});
  hx.globalAlpha=1;hx.fillStyle=COL.mute;hx.font='600 12px -apple-system,system-ui,sans-serif';hx.textBaseline='bottom';
  for(let mo=0;mo<12*10;mo++){const tt=(Date.UTC(1775,mo,1)-T0)/DAY;if(tt<START||tt>END)continue;const x=(tt-START)/(END-START)*w;hx.fillRect(x,h-15,1,mo%12?3:6);const py=w/((END-START)/365.25);if(mo%12===0)hx.fillText(String(1775+mo/12),x+3,h);else if((py>260&&mo%3===0)||(py>150&&mo%12===6))hx.fillText(new Date(T0+tt*DAY).toLocaleDateString('en-US',{month:'short',timeZone:'UTC'}),x+3,h)}cursor()}
function cursor(){const hc=document.getElementById('hist'),w=hc.clientWidth,x=(S.t-START)/(END-START)*w;hc.style.background=`linear-gradient(to right,transparent ${x-1}px,${COL.ink} ${x-1}px,${COL.ink} ${x+1}px,transparent ${x+1}px)`}
function setT(t){S.t=Math.max(START,Math.min(END,t));update()}
function play(on){const was=S.playing;S.playing=on;if(was!==on)setTimeout(()=>{CW.emit('play',on);if(!on)CW._mapStateChanged()},0);$('#play').setAttribute('aria-pressed',on);$('#play').textContent=on?'Pause':'Play';cancelAnimationFrame(raf);lastTs=0;if(on){if(S.t>=END-1)S.t=START;raf=requestAnimationFrame(tick)}}
function tick(ts){if(!S.playing)return;const dt=lastTs?Math.min(100,ts-lastTs):16;lastTs=ts;S.t+=+$('#speed').value*dt/1000;if(S.t>=END){S.t=END;play(false)}update(true);if(S.playing)raf=requestAnimationFrame(tick)}
function update(quiet){const t=Math.floor(S.t);const d=document.getElementById('date');d.firstChild.nodeValue=dstr(t);draw();cursor();if(t!==shownDay||!quiet){const ch=t!==shownDay;shownDay=t;ticker();if(ch)CW._dayChanged(t)}if(!quiet)CW._mapStateChanged()}
function ticker(){const t=S.t,act=[];let wk=0;for(const o of EVM){if(o.s>t)break;if(!passes(o))continue;if(o.end>=t-6){act.push(o);wk++}}
  act.sort((a,b)=>(b.key-a.key)||(b.loss-a.loss)||(a.g-b.g));{const dn=`${wk.toLocaleString()} engagement${wk===1?'':'s'} in the last 7 days`;if(dn!==DNOTE){DNOTE=dn;document.getElementById('dnote').textContent=dn}}const cols=GROUPC();
  document.getElementById('ticker').innerHTML=act.slice(0,14).map(o=>`<li data-e="${esc(o.e.id)}"><i style="background:${cols[o.g]}"></i><span>${esc(o.e.nm)}</span><b>${o.loss?o.loss.toLocaleString()+' lost':esc(dshort(o.s))}</b></li>`).join('')||'<li class="note" style="cursor:default;display:block">No fighting recorded this week.</li>';
  document.querySelectorAll('#ticker li[data-e]').forEach(li=>li.onclick=()=>openRec('event',li.dataset.e))}
/* move the map to an engagement's date and mark it */
function pickEv(i){const e=D.ev[i];if(!e)return;S.pick=i;const o=EVX[i];if(o&&(S.t<o.s||S.t>o.end+S.fade))S.t=o.s;else if(!o&&e.s){const t=d2t(e.s);if(t!=null)S.t=Math.max(START,Math.min(END,t))}update()}
function unpick(){if(S.pick==null)return;S.pick=null;draw()}

/* ---------- records: every record opens in the drawer (modules/detail.js registers the renderers) ---------- */
const DETAILS_SET=new Set(['event','person','ship','place','region']);
function openRec(kind,id){
  const box=$('#dbody'),dr=$('#drawer'),wasOpen=dr.classList.contains('on');
  if(kind==='event'){const i=D.byId[id];if(i==null)return;S.pick=i;if(CURTAB==='map')draw()}
  const done=()=>{dr.classList.add('on');dr.scrollTop=0;CW._detailOpened(kind,id);CW.emit('detail',{type:kind,id:String(id)});
    if(wasOpen&&box.animate&&!matchMedia('(prefers-reduced-motion: reduce)').matches)box.animate([{opacity:0},{opacity:1}],{duration:150,easing:'cubic-bezier(.2,.7,.2,1)'})};
  const render=()=>{const fn=CW._details[kind];if(fn){if(fn(box,id)===false)return false}else box.innerHTML=fallbackRec(kind,id);done();return true};
  if(!wasOpen){box.innerHTML='<p class="meta">Loading…</p>';dr.scrollTop=0;dr.classList.add('on');requestAnimationFrame(()=>setTimeout(()=>{if(render()===false)dr.classList.remove('on')},0));return}
  render()}
function fallbackRec(kind,id){if(kind!=='event')return`<h2>${esc(id)}</h2>`;const e=D.ev[D.byId[id]];if(!e)return'<h2>Not found</h2>';return`<h2>${esc(e.nm)}</h2><div class="meta">${esc(dateP(e))}</div><p>${esc(e.text)}</p>${pages(e.pg)}`}
function closeDrawer(){const was=$('#drawer').classList.contains('on');$('#drawer').classList.remove('on');if(was){unpick();CW._detailClosed('drawer')}}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&$('#drawer').classList.contains('on'))closeDrawer()});

/* ---------- tables (modules/table.js): military and naval engagements; the rest are built by modules/pages.js ---------- */
const TB={};
const whenTable=f=>window.CW&&CW.table?f(CW.table):(CW._tq??=[]).push(f);
const kindB=e=>e.ty?`<span class="cwt-k cwt-k${e.g===3?'n':e.g}">${esc(TYL[e.ty]||e.ty)}</span>`:'';
const resB=o=>o?`<span class="cwt-k rw-k${esc(o)}">${esc(RESL[o]||o)}</span>`:'';
const lossCell=(e,k)=>{const v=e[k];if(!v)return'';return e.est.includes(k)?`<span class="rw-est" title="Figure in parentheses in the book: deduced, not reported">(${nf(v)})</span>`:nf(v)};
const evLink=e=>`<a href="#event/${encodeURIComponent(e.id)}" onclick="event.preventDefault();openRec('event','${esc(e.id)}')">${esc(e.nm||'(no place)')}</a>`;
function tabShell(sec){const s=typeof sec==='string'?document.getElementById(sec):sec;if(!s)return{};const note=s.querySelector(':scope>.note');const html=note?note.innerHTML:'';if(note)note.remove();let tw=s.querySelector('.tw');if(!tw){tw=document.createElement('div');tw.className='tw';s.appendChild(tw)}return{tw,intro:html}}
function evColumns(){return[
  {key:'date',label:'Date',align:'date',width:'150px',value:r=>r.s,render:r=>`<span title="${esc(rangeC(r.s,r.e))}">${esc(printed(r))}</span>`,text:r=>esc(printed(r)),priority:2},
  {key:'name',label:'Place',primary:true,value:r=>r.nm,render:r=>evLink(r)},
  {key:'region',label:'Region',width:'130px',value:r=>regN(r.st),render:r=>esc(regN(r.st)),text:r=>esc(r.st||''),priority:2},
  {key:'type',label:'Type',width:'130px',value:r=>TYL[r.ty]||r.ty,render:r=>kindB(r),text:r=>esc(TYL[r.ty]||''),priority:2},
  {key:'res',label:'Result',width:'150px',value:r=>RESL[r.out]||'',render:r=>resB(r.out),priority:3},
  ...[...LK].map((k,j)=>({key:k,label:'KWCMD'[j],title:LKN[j]+' (American)',align:'num',width:'62px',value:r=>r[k]||null,render:r=>lossCell(r,k),priority:j<3?2:3})),
  {key:'loss',label:'Total',title:'American losses, all columns',align:'num',width:'72px',value:r=>r.loss||null,text:r=>r.loss?nf(r.loss)+' lost':'',priority:2},
  {key:'pg',label:'Page',align:'num',width:'64px',value:r=>r.pg[0]||null,render:r=>r.pg.length?`<a class="rw-pg" href="${pageUrl(r.pg[0])}" target="_blank" rel="noopener" title="Open p. ${r.pg[0]} of the scan">${r.pg.join(', ')}</a>`:'',priority:3}]}
function evTable(key,secId,rows,opts){const{tw,intro}=tabShell(secId);if(!tw)return;
  whenTable(TBL=>{
    const filters=[{key:'yr',id:opts.yrId,label:'Year',all:'All years',options:TBL.counts(rows,r=>String(r.y)).sort((a,b)=>a[0].localeCompare(b[0])),test:(r,v)=>String(r.y)===v},
      {key:'st',id:opts.stId,label:'Region',all:'All regions',options:TBL.counts(rows,r=>r.st,k=>regN(k)),test:(r,v)=>r.st===v},
      {key:'ty',id:opts.tyId,label:'Type',all:'All types',options:TBL.counts(rows,r=>r.ty,k=>TYL[k]||k),test:(r,v)=>r.ty===v},
      {key:'out',id:opts.resId,label:'Result',all:'All results',options:TBL.counts(rows,r=>r.out,k=>RESL[k]||k),test:(r,v)=>r.out===v}];
    TB[key]=TBL.mount(tw,{id:key,noun:opts.noun,columns:evColumns(),rows,filters,defaultSort:'date',description:intro,label:opts.noun[1],
      search:{placeholder:opts.ph,text:r=>[r.nm,regN(r.st),r.st,TYL[r.ty],r.date,r.y,r.text,(r.ac||[]).join(' '),(r.ec||[]).join(' '),(r.ships||[]).map(s=>s.n).join(' ')].join(' ')},
      empty:`No ${opts.noun[1]} match these filters.`,onRow:r=>openRec('event',r.id)})})}
function buildTables(){
  evTable('events','v-events',D.ev.filter(e=>e.sec!=='n'),{noun:['engagement','engagements'],yrId:'eyr',stId:'est',tyId:'ety',resId:'eres',ph:'Search places, commanders, descriptions…'});
  evTable('naval','v-naval',D.ev.filter(e=>e.sec==='n'),{noun:['naval action','naval actions'],yrId:'nyr',stId:'nst',tyId:'nty',resId:'nres',ph:'Search ships, captains, waters…'});
  lazy('regions.json',{}).then(()=>{for(const k of['events','naval'])if(TB[k])TB[k].refresh()})}

/* =====================================================================================
   window.CW: the extension API for feature modules (same surface as civilwar_v4design).
   ===================================================================================== */
const CW=window.CW=(()=>{
  const CW={version:'1.0.0'};
  const BUS=new Map();
  CW.on=(name,fn)=>{let s=BUS.get(name);if(!s)BUS.set(name,s=new Set());s.add(fn);return()=>s.delete(fn)};
  CW.off=(name,fn)=>{BUS.get(name)?.delete(fn)};
  CW.once=(name,fn)=>{const off=CW.on(name,(...a)=>{off();fn(...a)});return off};
  CW.emit=(name,...args)=>{const s=BUS.get(name);if(!s)return;for(const fn of[...s]){try{fn(...args)}catch(e){console.error('CW handler for "'+name+'"',e)}}};
  let readyRes,readyRej,modsRes;const modsDone=new Promise(r=>modsRes=r);
  CW.ready=new Promise((r,j)=>{readyRes=r;readyRej=j});CW.ready.catch(()=>{});
  CW.isReady=false;CW.onReady=fn=>CW.ready.then(()=>fn(CW));CW._fail=e=>readyRej(e);

  CW.util={esc,fmt,nf,range:rangeC,rangeFull:range,cite:pages,pageUrl,scan:SCAN,d2t,t2iso,dateLabel:t=>dstr(t),dateShort:t=>dshort(t),states:REG,reg:regN,
    types:TYL,results:RESL,regCode,groups:GL,groupsShort:GLS,lossKeys:LK,lossNames:LKN,loss:lossOf,unionLoss:e=>e?e.loss||0:0,dateP,printed,placeShort,
    link:(type,id,label)=>`<a href="#${esc(type)}/${encodeURIComponent(id)}" onclick="event.preventDefault();CW.openDetail('${esc(type)}','${esc(String(id).replace(/'/g,''))}')">${esc(label)}</a>`,
    distanceMiles:(a,b)=>hav(a,b),$};

  CW.data={
    get core(){return D},
    ev:()=>D?D.ev:[],events:()=>D?D.ev:[],
    index:id=>D.byId[id],
    event:x=>typeof x==='number'?D.ev[x]||null:(D.byId[x]!=null?D.ev[D.byId[x]]:null),
    totals:()=>D.totals||[],summ:()=>D.summ||[],meta:()=>D.meta||{},
    mapEvents:()=>EVM,
    people:()=>lazy('people.json',[]),ships:()=>lazy('ships.json',[]),places:()=>lazy('places.json',[]),book:()=>lazy('book.json',null),regions:()=>lazy('regions.json',{}).then(()=>REG),
    geo:()=>loadGeo(),projection:()=>proj,
    /* commanders/ships/places by id, once their file has loaded */
    byId:(file,id)=>lazy(file,[]).then(a=>{const m=a._m||(a._m=new Map((Array.isArray(a)?a:[]).map(x=>[String(x.id),x])));return m.get(String(id))||null})
  };

  CW._details={};
  CW.openDetail=(type,id)=>{openRec(type,String(id))};
  CW.closeDetail=()=>{closeDrawer()};
  CW.registerDetail=(type,render)=>{CW._details[type]=render;DETAILS.add(type)};
  const DETAILS=DETAILS_SET;

  /* ---------- router ---------- */
  const GLOBALS=['date','zoom','view','chap','res','f','g','speed','focus','tab'];
  const ALIAS={battles:'events',engagements:'events',military:'events',navy:'naval',commanders:'people',statistics:'losses',stats:'losses',casualties:'losses',bibliography:'sources',about:'data',method:'data',explore:'map'};
  const R={path:'map',q:new URLSearchParams(),ready:false,applying:false,last:null,routes:[]};
  const parse=h=>{h=String(h||'').replace(/^#/,'');const i=h.indexOf('?');let path=i<0?h:h.slice(0,i);try{path=decodeURIComponent(path)}catch(e){}if(ALIAS[path])path=ALIAS[path];return{path:path||'map',q:new URLSearchParams(i<0?'':h.slice(i+1))}};
  const fmtH=(path,q)=>{const qs=q.toString().replace(/%2C/g,',').replace(/%2F/g,'/');return'#'+path+(qs?'?'+qs:'')};
  const write=push=>{if(R.applying||!R.ready)return;const h=fmtH(R.path,R.q);if(h===location.hash)return;R.last=h;history[push?'pushState':'replaceState'](null,'',h)};
  const isTab=v=>!!document.getElementById('v-'+v)&&!!document.querySelector(`#tabs button[data-v="${CSS.escape(v)}"]`);
  const compile=pat=>{if(pat instanceof RegExp)return s=>{const m=s.match(pat);return m?{...m.groups,_:m.slice(1)}:null};const keys=[];
    const re=new RegExp('^'+pat.replace(/[.+^${}()|[\]\\]/g,'\\$&').replace(/\*/g,'(.*)').replace(/:(\w+)/g,(_,k)=>{keys.push(k);return'([^/?]+)'})+'$');
    return s=>{const m=s.match(re);if(!m)return null;const o={};keys.forEach((k,j)=>o[k]=decodeURIComponent(m[j+1]));return o}};
  const current=()=>{const seg=R.path.split('/'),head=seg[0],id=seg.slice(1).join('/');return{path:R.path,hash:fmtH(R.path,R.q),query:new URLSearchParams(R.q),params:Object.fromEntries(R.q),tab:CURTAB,detail:DETAILS.has(head)&&id?{type:head,id}:null}};
  const mapVal={
    date:()=>t2iso(S.t),
    zoom:()=>{const z=$('#zoom').value;return z!=='all'&&ZOOMS[z]&&ZOOMS[z].every((v,i)=>Math.abs(v-LVB[i])<.5)?z:''},
    view:()=>{if(!proj||LVB.every((v,i)=>Math.abs(v-ZOOMS.all[i])<.5)||mapVal.zoom())return'';const c=proj.invert([VB[0]+VB[2]/2,VB[1]+VB[3]/2]);return c?`${c[0].toFixed(3)},${c[1].toFixed(3)},${ZK().toFixed(2)}`:''},
    chap:()=>S.chap||'',res:()=>S.res||'',
    f:()=>{const v=S.filt.map(b=>b?1:0).join('');return v==='1111'?'':v},
    g:()=>{const v=[S.rr,S.ct,S.sure].map(b=>b?1:0).join('');return v==='110'?'':v},
    speed:()=>{const v=$('#speed').value;return v==='7'?'':v}};
  const syncMapQ=()=>{if(CURTAB!=='map'&&R.path.split('/')[0]!=='map')return;for(const k in mapVal){const v=mapVal[k]();if(v)R.q.set(k,v);else R.q.delete(k)}};
  let mapT=0;
  CW._mapStateChanged=()=>{if(!R.ready||R.applying||CURTAB!=='map')return;clearTimeout(mapT);mapT=setTimeout(()=>{if(S.playing||CURTAB!=='map')return;syncMapQ();write(false)},250)};
  const applyMapQ=q=>{let need=false,redrawNet=false;const g=k=>q.get(k);
    const ds=g('date');if(ds&&ds!==mapVal.date()){const t=d2t(ds);if(t!=null){S.t=Math.max(START,Math.min(END,t));need=true}}
    if(g('f')!=null&&g('f')!==(mapVal.f()||'1111')){g('f').split('').slice(0,4).forEach((c,i)=>{S.filt[i]=c==='1';$('#f'+i).checked=S.filt[i]});need=true;drawHist()}
    if(g('g')!=null&&g('g')!==(mapVal.g()||'110')){const b=g('g').split('').map(c=>c==='1');[['rr','grr'],['ct','gct'],['sure','gsure']].forEach(([k,el],i)=>{if(b[i]!=null){S[k]=b[i];$('#'+el).checked=b[i]}});redrawNet=true;need=true}
    if((g('chap')||'')!==S.chap){S.chap=g('chap')||'';$('#chap').value=S.chap;need=true}
    if((g('res')||'')!==S.res){S.res=g('res')||'';$('#res').value=S.res;need=true}
    if(g('speed')&&g('speed')!==$('#speed').value)CW.map.setSpeed(+g('speed'));
    if(g('zoom')&&ZOOMS[g('zoom')]&&g('zoom')!==mapVal.zoom()){$('#zoom').value=g('zoom');setVB(ZOOMS[g('zoom')])}
    else if(g('view')&&g('view')!==mapVal.view()){const[lo,la,k]=g('view').split(',').map(Number);if(isFinite(lo)&&isFinite(la))CW.map.flyTo(lo,la,k||1,{duration:0})}
    if(g('focus'))CW.map.focus(g('focus'));
    if(redrawNet)paintNet();if(need)update(true)};
  const viewEls=v=>{const sec=document.getElementById('v-'+v);if(!sec||v==='map')return[];return[...sec.querySelectorAll('input[type=search][data-t],select[id]')].map(el=>[el.tagName==='SELECT'?el.id:(el.dataset.t===v?'q':'q-'+el.dataset.t),el])};
  const syncViewQ=v=>{for(const k of[...R.q.keys()])if(!GLOBALS.includes(k))R.q.delete(k);for(const[k,el]of viewEls(v))if(el.value)R.q.set(k,el.value)};
  const applyViewQ=(v,q)=>{for(const[k,el]of viewEls(v)){let want=q.get(k)||'';if(el.tagName==='SELECT'&&![...el.options].some(o=>o.value===want)){const d=[...el.options].find(o=>o.defaultSelected)||el.options[0];if(!d)continue;want=d.value}if(el.value!==want){el.value=want;if(el.value===want)el.dispatchEvent(new Event(el.tagName==='SELECT'?'change':'input'))}}};
  let viewT=0;
  const onViewInput=ev=>{if(!R.ready||R.applying)return;const sec=ev.target.closest('.view');if(!sec||sec.id==='v-map'||!ev.target.matches('input[type=search][data-t],select[id]'))return;clearTimeout(viewT);viewT=setTimeout(()=>{syncViewQ(CURTAB);write(false)},300)};
  const apply=()=>{R.applying=true;try{const{path,q}=R,seg=path.split('/'),head=seg[0],id=seg.slice(1).join('/');
      let tab=null,detail=null;
      if(isTab(head))tab=head;else if(DETAILS.has(head)&&id){detail=[head,id];tab=q.get('tab')&&isTab(q.get('tab'))?q.get('tab'):(R.ready?CURTAB:'map')}
      const custom=R.routes.map(r=>[r,r.m(path)]).filter(x=>x[1]);
      if(!tab&&!detail&&!custom.length)tab='map';
      if(tab&&tab!==CURTAB)show(tab);else if(tab)CW._tabShown(tab,tab);
      if(tab==='map'||(!tab&&CURTAB==='map'))applyMapQ(q);
      if(tab)applyViewQ(tab,q);
      if(detail){const[k,i]=detail;openRec(k,i)}else closeDrawer();
      for(const[r,params]of custom){try{r.fn(params,new URLSearchParams(q),current())}catch(e){console.error('route '+r.pat,e)}}
    }finally{R.applying=false}
    CW.emit('route',current())};
  const fromLocation=()=>{if(location.hash===R.last&&R.ready)return;R.last=location.hash;const p=parse(location.hash);R.path=p.path;R.q=p.q;const canon=fmtH(p.path,p.q);if(location.hash&&canon!==location.hash&&/^#[a-z]+(\?|$)/.test(location.hash)&&ALIAS[location.hash.slice(1).split('?')[0]]){R.last=canon;history.replaceState(null,'',canon)}apply()};
  CW.route={
    go(target,opts={}){let path,q;if(typeof target==='object'){path=target.path??R.path;q=new URLSearchParams(R.q);for(const[k,v]of Object.entries(target.params||{}))v==null||v===''?q.delete(k):q.set(k,v)}
      else{const p=parse(target);path=p.path;q=/[?=]/.test(String(target))?p.q:new URLSearchParams([...R.q].filter(([k])=>GLOBALS.includes(k)&&k!=='tab'&&k!=='focus'))}
      R.path=path;R.q=q;const h=fmtH(path,q);if(R.ready&&h!==location.hash){R.last=h;history[opts.replace?'replaceState':'pushState'](null,'',h)}apply()},
    on(pattern,handler){const r={pat:pattern,m:compile(pattern),fn:handler};R.routes.push(r);if(R.ready){const p=r.m(R.path);if(p)try{handler(p,new URLSearchParams(R.q),current())}catch(e){console.error(e)}}return()=>{R.routes=R.routes.filter(x=>x!==r)}},
    current,
    set(params,opts={}){for(const[k,v]of Object.entries(params))v==null||v===''?R.q.delete(k):R.q.set(k,String(v));write(!!opts.push)},
    get:k=>R.q.get(k),
    addGlobal:k=>{if(!GLOBALS.includes(k))GLOBALS.push(k)},
    href:(path,params)=>{const q=new URLSearchParams();for(const[k,v]of Object.entries(params||{}))if(v!=null&&v!=='')q.set(k,v);return fmtH(path,q)},
    parse:h=>{const p=parse(h);return{path:p.path,params:Object.fromEntries(p.q)}}
  };
  CW._detailOpened=(kind,id)=>{if(R.applying)return;const path=kind+'/'+id;if(R.path===path)return;R.path=path;for(const k of[...R.q.keys()])if(k!=='tab')R.q.delete(k);R.q.set('tab',CURTAB);write(true)};
  CW._detailClosed=which=>{CW.emit('detailclose',which);if(R.applying)return;const head=R.path.split('/')[0];if(!DETAILS.has(head))return;R.path=CURTAB;R.q.delete('tab');if(CURTAB==='map')syncMapQ();else syncViewQ(CURTAB);write(false)};
  const TABR={};
  CW._tabShown=(v,prev)=>{const r=TABR[v];if(r){if(!r.done&&D){r.done=true;try{r.render(r.el,CW)}catch(e){console.error('tab '+v,e)}}if(r.onShow)try{r.onShow(r.el,CW)}catch(e){console.error(e)}}
    if(v==='map'&&prev!=='map'&&W)requestAnimationFrame(()=>{size(true);drawHist()});
    if(v!==prev)CW.emit('tab',v,prev);if(R.applying)return;const head=R.path.split('/')[0],drawerOpen=$('#drawer').classList.contains('on');
    if(DETAILS.has(head)&&drawerOpen){R.q.set('tab',v)}else{R.path=v;R.q.delete('tab')}
    if(v!==prev){if(v==='map')syncMapQ();syncViewQ(v);write(true)}};
  CW._dayChanged=t=>{if(BUS.has('date'))CW.emit('date',t2iso(t),{t,playing:S.playing})};

  CW.registerTab=(id,label,render,opts={})=>{let sec=document.getElementById('v-'+id);
    if(!document.querySelector(`#tabs button[data-v="${CSS.escape(id)}"]`)){const b=document.createElement('button');b.dataset.v=id;b.textContent=label;b.onclick=()=>show(id);const nav=$('#tabs'),before=opts.before&&nav.querySelector(`button[data-v="${CSS.escape(opts.before)}"]`);nav.insertBefore(b,before||nav.querySelector('.cw-slot')||null)}
    if(!sec){sec=document.createElement('section');sec.className='view';sec.id='v-'+id;document.querySelector('main').appendChild(sec)}
    TABR[id]={el:sec,render:render||(()=>{}),onShow:opts.onShow,done:false};
    if(CURTAB===id&&D){TABR[id].done=true;try{TABR[id].render(sec,CW)}catch(e){console.error('tab '+id,e)}}
    return sec};
  CW.showTab=id=>show(id);
  CW.currentTab=()=>CURTAB;

  CW.ui={cite:pages,
    slots:()=>[...document.querySelectorAll('.cw-slot')].map(e=>e.dataset.slot),
    slot:name=>document.querySelector(`.cw-slot[data-slot="${CSS.escape(name)}"]`),
    add(name,content,opts={}){const s=CW.ui.slot(name);if(!s)throw new Error('no UI slot '+name);let el;
      if(typeof content==='string'){el=document.createElement(opts.tag||'div');el.innerHTML=content}else el=content;
      if(opts.id)el.id=opts.id;el.dataset.order=opts.order??0;
      const after=[...s.children].find(c=>+(c.dataset.order||0)>+el.dataset.order);s.insertBefore(el,after||null);return el},
    remove:el=>el&&el.remove(),
    drawer:{open(html,{title}={}){$('#dbody').innerHTML=(title?`<h2>${esc(title)}</h2>`:'')+(typeof html==='string'?html:'');if(typeof html!=='string'&&html)$('#dbody').appendChild(html);$('#drawer').classList.add('on');$('#drawer').scrollTop=0;return $('#dbody')},close:()=>closeDrawer(),body:()=>$('#dbody'),isOpen:()=>$('#drawer').classList.contains('on')},
    panel:{open(html){const p=$('#panel');p.hidden=false;p.innerHTML=html;return p},close:()=>{$('#panel').hidden=true},el:()=>$('#panel')}
  };

  CW._recolor=()=>{colors();paintNet();draw();drawHist();ticker();CW.emit('theme',CW.theme.get())};
  CW.theme={
    get:()=>document.documentElement.dataset.theme||'auto',
    effective:()=>{const t=document.documentElement.dataset.theme;return t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')},
    set(t){if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;else delete document.documentElement.dataset.theme;try{t==='light'||t==='dark'?localStorage.setItem('rw2-theme',t):localStorage.removeItem('rw2-theme')}catch(e){}if(D)CW._recolor()},
    color:name=>{const p=document.createElement('span');p.style.color=`var(--${name.replace(/^--/,'')})`;document.body.appendChild(p);const c=getComputedStyle(p).color;p.remove();return c},
    colors:()=>COL,
    refresh:()=>CW._recolor()
  };

  const FR={state:{}};let dayIso='',dayT=NaN;
  FR.project=ll=>{const p=proj(ll);return p?[(p[0]-VB[0])*K,(p[1]-VB[1])*K]:null};
  FR.toScreen=p=>[(p[0]-VB[0])*K,(p[1]-VB[1])*K];
  FR.label=(text,ll,o={})=>{const p=o.raw?ll:proj(ll);if(!p)return false;return lab(text,p,o.r??3,o.color||COL.ink,o.size||13)};
  FR.reserve=box=>{if(lbHit(...box))return false;LBOX.push(box);return true};
  FR.collides=box=>lbHit(...box);
  FR.addHit=h=>{HITS.push(h)};
  CW._frame=()=>{FR.k=K;FR.x0=VB[0];FR.y0=VB[1];FR.viewBox=VB;FR.width=W;FR.height=H;FR.dpr=DPR;FR.colors=COL;FR.radiusScale=RZ;
    const d=Math.floor(S.t);if(d!==dayT){dayT=d;dayIso=t2iso(d)}const st=FR.state;st.t=S.t;st.date=dayIso;st.playing=S.playing;st.pick=S.pick;st.filters=S.filt;st.chap=S.chap;st.res=S.res;st.fade=S.fade;return FR};
  const fitVB=(cx,cy,w)=>{const h=w*610/975;return[cx-w/2,cy-h/2,w,h]};
  let rq=0;
  CW.map={
    addLayer(name,fn,opts={}){LAYERS=LAYERS.filter(l=>l.name!==name);const l={name,fn,z:opts.zIndex??45,on:opts.enabled!==false};LAYERS.push(l);LAYERS.sort((a,b)=>a.z-b.z);CW.map.redraw();
      return{remove:()=>CW.map.removeLayer(name),setEnabled:b=>{l.on=!!b;CW.map.redraw()},get enabled(){return l.on}}},
    removeLayer(name){LAYERS=LAYERS.filter(l=>l.name!==name);CW.map.redraw()},
    layers:()=>LAYERS.map(l=>({name:l.name,zIndex:l.z,enabled:l.on})),
    redraw(){if(S.playing||rq)return;rq=requestAnimationFrame(()=>{rq=0;draw()})},
    setDate(iso){const t=typeof iso==='number'?iso:d2t(iso instanceof Date?iso.toISOString().slice(0,10):iso);if(t==null)throw new Error('bad date '+iso);setT(t)},
    getDate:()=>t2iso(S.t),getTime:()=>S.t,
    range:()=>({start:t2iso(START),end:t2iso(END)}),
    onDateChange:fn=>CW.on('date',fn),
    play(){if(!S.playing)play(true)},pause(){if(S.playing)play(false)},toggle(){play(!S.playing)},isPlaying:()=>S.playing,
    setSpeed(n){const sel=$('#speed');if(![...sel.options].some(o=>o.value===String(n))){const o=document.createElement('option');o.value=String(n);o.textContent=n+' days/sec';sel.appendChild(o)}sel.value=String(n);sel.dispatchEvent(new Event('change'));CW._mapStateChanged()},
    getSpeed:()=>+$('#speed').value,
    flyTo(lon,lat,k=4,opts={}){const p=proj([lon,lat]);if(!p)return false;tweenVB(fitVB(p[0],p[1],975/Math.max(.25,k)),opts.duration??750);return true},
    fitBounds(b,opts={}){tweenVB(areaVB(b),opts.duration??750);return true},
    resetView(){$('#zoom').value='all';tweenVB(ZOOMS.all)},
    getView(){const c=proj.invert([VB[0]+VB[2]/2,VB[1]+VB[3]/2]);return{lon:c&&c[0],lat:c&&c[1],k:ZK(),viewBox:VB.slice()}},
    project:ll=>FR.project(ll),projectRaw:ll=>proj(ll),
    invert:xy=>proj.invert([xy[0]/K+VB[0],xy[1]/K+VB[1]]),
    focus(spec){spec=String(spec);
      if(/^-?[\d.]+,-?[\d.]+(,[\d.]+)?$/.test(spec)){const[lo,la,k]=spec.split(',').map(Number);return CW.map.flyTo(lo,la,k||6)}
      const id=spec.replace(/^event\//,''),i=D.byId[id];if(i==null)return false;show('map');pickEv(i);const o=EVX[i];if(o)CW.map.flyTo(o.lon,o.lat,Math.max(ZK(),4));return true},
    pickEvent(id){const i=D.byId[id];if(i!=null){show('map');pickEv(i)}},
    get state(){return CW._frame().state},
    get canvas(){return cv},get container(){return document.getElementById('mapbox')}
  };

  CW.loadModules=(url='modules/manifest.json')=>fetch(url,{cache:'no-cache'}).then(r=>r.ok?r.json():{modules:[]}).catch(()=>({modules:[]})).then(man=>{
    const base=url.replace(/[^/]*$/,''),v=man.version?'?v='+encodeURIComponent(man.version):'';const jobs=[];
    for(const f of man.modules||[]){if(/\.css$/.test(f)){const l=document.createElement('link');l.rel='stylesheet';l.href=base+f+v;document.head.appendChild(l)}
      else if(/\.m?js$/.test(f))jobs.push(new Promise(res=>{const s=document.createElement('script');s.src=base+f+v;s.async=false;s.onload=res;s.onerror=()=>{console.error('module failed to load: '+f);res()};document.body.appendChild(s)}))}
    return Promise.all(jobs)}).then(()=>{CW.modulesLoaded=true;modsRes()});

  CW._init=()=>{document.getElementById('v-map').addEventListener('change',()=>CW._mapStateChanged());
    document.querySelector('main').addEventListener('input',onViewInput);document.querySelector('main').addEventListener('change',onViewInput);
    Promise.race([modsDone,new Promise(r=>setTimeout(r,4000))]).then(()=>{
      if(!location.hash||location.hash==='#')history.replaceState(null,'',location.pathname+location.search+'#home');
      CW.isReady=true;readyRes(CW);CW.emit('ready',CW);
      fromLocation();R.ready=true;if(CURTAB==='map')syncMapQ();else if(!R.path.includes('/'))syncViewQ(CURTAB);write(false);
      window.addEventListener('hashchange',fromLocation);window.addEventListener('popstate',fromLocation)})};
  return CW})();
