let DNOTE='';try{history.scrollRestoration='manual'}catch(e){}
let _stp;const STP=()=>_stp||(_stp=fetch('states.json').then(r=>r.json()));
const DATA='../civilwar_data/dyer_compendium/';
let D,ORG=null;
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const FMT_M=new Intl.DateTimeFormat('en-US',{month:'short',year:'numeric'}),FMT_D=new Intl.DateTimeFormat('en-US',{month:'short',day:'numeric',year:'numeric'}),FMTC=new Map();
const fmt=d=>{if(!d)return'';d=String(d);if(/^\d{4}$/.test(d))return d;let r=FMTC.get(d);if(r!==undefined)return r;const t=new Date(d+(d.length===7?'-01':d.length===4?'-07-01':'')+'T12:00');r=isNaN(t)?d:(d.length===7?FMT_M:FMT_D).format(t);if(FMTC.size<50000)FMTC.set(d,r);return r};
const range=(a,b)=>a&&b&&a!==b?fmt(a)+' – '+fmt(b):fmt(a||b);
const rangeC=(a,b)=>{if(!(a&&b&&a!==b)||a.length!==10||b.length!==10)return range(a,b);const fa=fmt(a),fb=fmt(b);if(a.slice(0,4)!==b.slice(0,4))return fa+' – '+fb;const ya=', '+a.slice(0,4),da=fa.replace(ya,'');return a.slice(0,7)===b.slice(0,7)?da+'–'+(+b.slice(8))+ya:da+' – '+fb};
/* citations: src = "<key>:<p>,<p>;<key>:<p>". key = a source key in x/sources.json, pages = book pages (roman front matter allowed) */
let SRCS={};
const citeList=p=>{const L=[];String(p||'').split(';').forEach(x=>{x=x.trim();if(!x)return;const j=x.indexOf(':'),k=(j<0?x:x.slice(0,j)).trim(),v=j<0?'':x.slice(j+1),s=SRCS[k]||{},sh=s.short||k,ti=s.title||sh;const ps=v.split(',').map(n=>n.trim()).filter(Boolean);
  if(!ps.length)L.push({k,p:'',text:sh,title:ti});else ps.forEach(n=>{const pp=/[-–]/.test(n)?'pp. ':'p. ';L.push({k,p:n,text:`${sh}, ${pp}${n}`,title:`${ti}, ${pp}${n}`})})});return L};
const citeText=p=>{const by=new Map();for(const c of citeList(p)){if(!by.has(c.k))by.set(c.k,[]);if(c.p)by.get(c.k).push(c.p)}return[...by].map(([k,ps])=>{const s=SRCS[k]||{},t=s.title||s.short||k;return ps.length?`${t}, ${ps.length>1||/[-–]/.test(ps[0])?'pp.':'p.'} ${ps.join(', ')}`:t}).join('; ')};
const pages=(p,max=4)=>{const L=citeList(p);if(!L.length)return'';const sh=L.slice(0,max).map(c=>`<span class="cite-chip" title="${esc(c.title)}">${esc(c.text)}</span>`).join(' ');return`<span class="cite cites">${sh}${L.length>max?` <span class="cite-chip" title="${esc(L.slice(max).map(c=>c.title).join('; '))}">+${L.length-max}</span>`:''}</span>`};
const STN={AL:'Alabama',AZ:'Arizona',AR:'Arkansas',CA:'California',CO:'Colorado',CT:'Connecticut',DE:'Delaware',DC:'District of Columbia',FL:'Florida',GA:'Georgia',ID:'Idaho',IL:'Illinois',IN:'Indiana',IA:'Iowa',KS:'Kansas',KY:'Kentucky',LA:'Louisiana',ME:'Maine',MD:'Maryland',MA:'Massachusetts',MI:'Michigan',MN:'Minnesota',MS:'Mississippi',MO:'Missouri',MT:'Montana',NE:'Nebraska',NV:'Nevada',NH:'New Hampshire',NJ:'New Jersey',NM:'New Mexico',NY:'New York',NC:'North Carolina',ND:'Dakota Territory',OH:'Ohio',OK:'Indian Territory',OR:'Oregon',PA:'Pennsylvania',RI:'Rhode Island',SC:'South Carolina',TN:'Tennessee',TX:'Texas',UT:'Utah',VT:'Vermont',VA:'Virginia',WA:'Washington Territory',WV:'West Virginia',WI:'Wisconsin',WY:'Wyoming',US:'U.S. (Regulars / national)'};
/* sides: values as printed in v5 (USA, CSA, state:SC, neutral, unknown, ''), ';'-joined when several (most recent last).
   group u = Union (blue), c = Confederate and state forces (brown), n = neutral / other (grey) */
const sideList=s=>[...new Set(String(s??'').split(';').map(x=>x.trim()).filter(Boolean))];
const sideGrp=v=>{v=String(v??'').trim();if(!v)return'';if(/^(usa?|u|union|federal|united states)$/i.test(v))return'u';if(/^(csa?|c|confedera|rebel)/i.test(v)||/^state[:\-_]/i.test(v))return'c';return'n'};
const sideOf=s=>{const L=sideList(s);return L.length?sideGrp(L[L.length-1]):''};
const sideGroups=s=>new Set(sideList(s).map(sideGrp).filter(Boolean));
const sideLabel=v=>{v=String(v??'').trim();const m=v.match(/^state[:\-_]([A-Za-z]{2})$/i);if(m){const k=m[1].toUpperCase();return(STN[k]||k)+' (state forces)'}const g=sideGrp(v);if(g==='u')return'Union';if(/^(csa?|c|confedera)/i.test(v))return'Confederate';if(/^neutral$/i.test(v))return'Neutral';if(/^unknown$/i.test(v))return'Side unknown';const o=v.match(/^other[:\-_](.+)$/i);if(o)return o[1].replace(/_/g,' ').replace(/^./,c=>c.toUpperCase());return v.replace(/_/g,' ').replace(/^./,c=>c.toUpperCase())};
const SIDEG={u:'Union',c:'Confederate & state forces',n:'Neutral & other'};
const sideBadges=(s,cls='badge')=>sideList(s).map(v=>{const g=sideGrp(v);return`<span class="${cls}${g==='u'||g==='c'?' '+g:''}">${esc(sideLabel(v))}</span>`}).join(cls==='pill'?'':' ');
const sideText=s=>sideList(s).map(sideLabel).join(' · ');
/* a table filter on side groups; null when the rows carry fewer than two groups */
const sideFilter=(rows,get,id)=>{const n={u:0,c:0,n:0};rows.forEach(r=>sideGroups(get(r)).forEach(g=>n[g]++));const opts=['u','c','n'].filter(g=>n[g]).map(g=>[g,SIDEG[g],n[g]]);return opts.length?{key:'side',id,label:'Side',all:'All sides',options:opts,test:(r,v)=>sideGroups(get(r)).has(v)}:null};
/* table cell: the side values as badges; with more than two, one badge per side group (full list in the tooltip) */
const SIDEGS={u:'Union',c:'Confederate',n:'Neutral'};
const sideCell=s=>{const L=sideList(s);if(L.length<=2)return sideBadges(s);const G=['u','c','n'].filter(g=>L.some(v=>sideGrp(v)===g));return`<span title="${esc(sideText(s))}">${G.map(g=>`<span class="badge${g!=='n'?' '+g:''}">${SIDEGS[g]}</span>`).join(' ')}</span>`};
const sideCol=(get,w='170px')=>({key:'side',label:'Side',width:w,value:r=>sideText(get(r))||null,render:r=>sideCell(get(r)),text:r=>esc(sideText(get(r))),priority:2});
/* records: event [id,name,type,ds,de,state,locs,uk,uw,uc,ua,oa,n,campaign]; unit [des,state,arm,ech,org,mo,deaths,id]; loc [name,state,lat,lon,id] */
const EV=i=>D.events[i],UN=i=>D.units[i],LO=i=>D.locs[i];
const lk=(kind,id,label)=>`<a onclick="openRec('${kind}','${id}')">${esc(label)}</a>`;
const evl=i=>EV(i)?lk('event',EV(i)[0],EV(i)[1]):'';
const ul=i=>UN(i)?lk('unit',UN(i)[7],UN(i)[0]):'';
const ll=i=>LO(i)?lk('loc',LO(i)[4],LO(i)[0]+(LO(i)[1]?', '+LO(i)[1]:'')):'';
const shard=id=>id.slice(1,3),SH={};
const XSH={},xShard=(k,id)=>{const f=`x/${k}/${('0'+(parseInt(String(id).slice(1,3),16)%64).toString(16)).slice(-2)}.json`;return XSH[f]??=fetch(f).then(r=>r.ok?r.json():{}).catch(()=>({}))};
const getShard=(k,id)=>{const f=`d/${k}_${shard(id)}.json`;return SH[f]??=fetch(f).then(r=>r.json())};
/* event e[14] = class: 0 combat, 1 operation, 2 movement, 3 campaign record, 4 administrative; e[15] = campaign index or -1 */
const grpE=e=>e[14]===0?(/skirmish|affair/.test(e[2]||'')?1:0):e[14]===1?2:e[14]===2?3:9;
const grpT=t=>/skirmish|affair/.test(t||'')?1:0;
const loss=e=>e[10]||((e[7]||0)+(e[8]||0)+(e[9]||0));/* Union losses: e[7..10] */
const lossC=e=>e[11]||0;/* Confederate aggregate: e[11] */
const lossAll=e=>loss(e)+lossC(e);
const lossTip=e=>{const a=loss(e),b=lossC(e);return[a?a.toLocaleString()+' Union losses':'',b?b.toLocaleString()+' Confederate losses':''].filter(Boolean).join(' · ')};

Promise.all([fetch('core.json',{cache:'no-cache'}).then(r=>r.json()),fetch('tracks.json').then(r=>r.json()),fetch('x/sources.json').then(r=>r.ok?r.json():{}).catch(()=>({}))]).then(([d,tr,src])=>{D=d;D.tracks=tr;SRCS=src&&typeof src==='object'?src:{};init()}).catch(err=>{console.error(err);CW._fail(err)});

function init(){
  D.byEv={};D.events.forEach((e,i)=>D.byEv[e[0]]=i);D.byUn={};D.units.forEach((u,i)=>D.byUn[u[7]]=i);D.byLoc={};D.locs.forEach((l,i)=>D.byLoc[l[4]]=i);
  D.unitEv=D.units.map(()=>[]);D.parts.forEach((ps,ei)=>ps.forEach(u=>D.unitEv[u].push(ei)));
  D.locEv={};D.events.forEach((e,i)=>e[6].forEach(l=>(D.locEv[l]??=[]).push(i)));
  const big=D.events.filter(e=>e[14]===0).length;D.camps.forEach(c=>c.pts=null);
  D.stats=D.stats||{};D.hasUL=D.events.some(e=>e[7]!=null||e[8]!=null||e[9]!=null||e[10]!=null);D.hasCL=D.events.some(e=>e[11]!=null);D.hasLoss=D.hasUL||D.hasCL;
  D.hasSide={u:D.units.some(u=>u[8]),e:D.events.some(e=>e[16]),c:D.camps.some(c=>c[12])};
  document.body.classList.toggle('no-losses',!D.hasLoss);
  D.isPH=u=>/^Unidentified\b|\(as printed/i.test(u[0]);D.nUnits=D.units.reduce((a,u)=>a+!D.isPH(u),0);
  /* one definition of the headline counts, shared with Browse (placeholders excluded; commands include Confederate) */
  D.counts=Promise.all([fetch('x/b/index.json').then(r=>r.json()),fetch('x/b/commands/meta.json').then(r=>r.json())]).then(([ix,cm])=>{const t={};ix.entities.forEach(e=>t[e.key]=e.total);const sd={};((cm.facets||[]).find(f=>f.key==='side')||{values:[]}).values.forEach(v=>sd[v.v]=v.n);return{units:t.units??D.nUnits,events:t.events,commands:t.commands??D.stats.commands,commandsCSA:sd.CSA||0,commandsUSA:sd.USA||0,persons:t.persons,vessels:t.vessels,service:D.stats.service}}).catch(()=>({units:D.nUnits,commands:D.stats.commands,commandsCSA:0,service:D.stats.service}));
  D.counts.then(c=>{document.querySelectorAll('[data-stat]').forEach(el=>{const v=c[el.dataset.stat];if(v!=null)el.textContent=v.toLocaleString()});const b=document.querySelector('#stats [data-k="commands"] b');if(b&&c.commands){b.textContent=c.commands.toLocaleString();if(c.commandsCSA)b.parentNode.title=`incl. ${c.commandsCSA.toLocaleString()} Confederate`}});
  {const st=$('#stats');if(st)st.innerHTML=[[D.nUnits,'regiments, batteries, companies','regiments'],[big,'battles, engagements, skirmishes','fights',`Fighting only: ${big.toLocaleString()} of ${D.events.length.toLocaleString()} recorded events. The rest are expeditions, scouts, raids and troop movements.`],[D.camps.length,'campaigns','campaigns'],[D.events.filter(e=>e[14]===1).length,'expeditions, scouts, raids','expeditions'],[D.stats.service,'service-record entries','service entries'],[D.stats.attachments,'brigade/division/corps assignments','assignments'],[D.stats.commands,'commands','commands']].map(([n,l,sh,tt])=>`<div class="stat" data-k="${sh}"${tt?` title="${esc(tt)}"`:''}><b>${n.toLocaleString()}</b><span class="long">${l}</span><span class="short">${sh}</span></div>`).join('');}
  document.querySelectorAll('#tabs button[data-v]').forEach(b=>b.onclick=()=>show(b.dataset.v));
  buildMap();buildTables();bindCounts();
  CW._init();
}
/* data-bound copy: <x data-n="key"> gets the value; keys with no value keep their markup */
function bindCounts(){const sv=Object.entries(SRCS),pg=sv.reduce((a,[,v])=>a+(+v.pages||0),0),nf=n=>Number(n).toLocaleString(),iso=t=>dstr(t);
  const N={volumes:sv.length?nf(sv.length):null,volumesNoun:sv.length?(sv.length===1?'volume':'volumes'):null,
    volumeList:sv.length?sv.map(([k,v])=>{const m=String(v.title||'').match(/Series\s+[IVXLC]+\s*[—–,.-]+\s*Volume\s+[IVXLC\d]+(?:\s*[—–,.-]+\s*Part\s+[IVXLC\d]+)?/i);return esc(m?m[0].replace(/\s*[—–]\s*/g,', '):(v.short||k))}).join('; '):null,
    pages:pg?nf(pg):null,events:nf(D.events.length),units:nf(D.nUnits),places:nf(D.locs.length),geo:nf(D.locs.filter(l=>l[2]!=null).length),
    campaigns:nf(D.camps.length),vessels:nf(D.vessels.length),
    campList:D.camps.length?': '+D.camps.slice().sort((a,b)=>String(a[4]).localeCompare(String(b[4]))).slice(0,12).map(c=>lk('camp',c[0],c[1])).join('; ')+(D.camps.length>12?` and ${nf(D.camps.length-12)} more (see <a href="#camps">Campaigns</a>)`:''):'',
    possibleSame:D.stats.possible_same!=null?nf(D.stats.possible_same):null,conflicts:D.stats.conflicts!=null?nf(D.stats.conflicts):null,
    tStart:iso(START),tEnd:iso(END)};
  for(const k in D.stats)if(N[k]===undefined&&typeof D.stats[k]==='number')N[k]=nf(D.stats[k]);
  D.N=N;document.querySelectorAll('[data-n]').forEach(el=>{const v=N[el.dataset.n];if(v!=null)el.innerHTML=v})}
/* show a tab. Writes the tab into the URL (see CW.route) unless the router itself is applying a URL. */
let CURTAB='map';
function show(v){if(!document.getElementById('v-'+v))v='map';const prev=CURTAB;CURTAB=v;document.body.classList.toggle('on-map',v==='map');document.body.dataset.tab=v;document.querySelectorAll('#tabs button[data-v]').forEach(b=>b.classList.toggle('on',b.dataset.v===v));document.querySelectorAll('.view').forEach(s=>s.classList.toggle('on',s.id==='v-'+v));if((v==='cmds'||v==='people')&&!ORG)loadOrg();if(v==='govs')loadGov();
  CW._tabShown(v,prev)}

/* ---------- map (same drawing model as /civilwar: canvas over SVG states, continuous time) ---------- */
const DAY=864e5,T0=Date.UTC(1860,0,1);/* day 0 = 1860-01-01 (tracks.json uses the same epoch) */
const d2t=s=>{if(!s)return null;const m=String(s).match(/^(\d{4})-(\d{2})(?:-(\d{2}))?/);if(!m)return null;return(Date.UTC(+m[1],+m[2]-1,m[3]?+m[3]:15)-T0)/DAY};
const dstr=t=>new Date(T0+Math.floor(t)*DAY).toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric',timeZone:'UTC'});
const dshort=t=>new Date(T0+Math.floor(t)*DAY).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric',timeZone:'UTC'});
const hav=(a,b)=>{const r=Math.PI/180,x=Math.sin((b[0]-a[0])*r/2)**2+Math.cos(a[0]*r)*Math.cos(b[0]*r)*Math.sin((b[1]-a[1])*r/2)**2;return 7918*Math.asin(Math.sqrt(x))};
const S={t:0,playing:false,fade:21,filt:[true,true,true,false],camp:null,cp:true,mv:true,rr:true,rail:false,sure:false,pick:null,chap:'',follow:null};
const ZOOMS={all:[0,0,975,610]};const ZB={east:[[-81.8,36.4],[-74.8,41.0]],wt:[[-91.7,30.2],[-82.2,39.3]],tm:[[-106.5,26.0],[-89.6,40.8]],coast:[[-91.2,25.2],[-75.4,36.6]],pac:[[-124.6,31.2],[-103,49]],
  /* older area keys, kept so shared links still open */ va:[[-80.6,36.5],[-75.9,39.9]],shen:[[-79.5,38.1],[-77.3,39.7]],tn:[[-90.3,34.4],[-81.6,38.9]],msv:[[-93,29.4],[-87.6,37.4]],ga:[[-86.2,30.6],[-76.5,36.4]],trans:[[-97.5,33],[-89.2,40.6]],gulf:[[-97.8,25.6],[-80.5,31.6]],west:[[-124.5,31],[-102,49]]};
const GROUPC=()=>[COL.r,COL.s,COL.e,COL.inc];
let EVX={},proj,cv,ctx,W=0,H=0,K=1,DPR=1,VB=[0,0,975,610],LVB=[0,0,975,610],VBA=0,NET=null,NETP=null,NADJ,NGRID,RAILC=new Map(),stFeat,COL={},EVM=[],MOVERS=[],HB=null,START=0,END=1,LBOX=[],HITS=[],raf=0,lastTs=0,shownDay=-1,RZ=1;
/* the map box can have any aspect: LVB is the requested view (theater bounds), VB = LVB grown to the box aspect (contain) */
const ZK=()=>975/Math.min(VB[2],VB[3]*975/610);
const fitA=v=>{if(!W||!H)return v.slice();const a=W/H;let[x,y,w,h]=v;if(w/h<a){const n=h*a;x-=(n-w)/2;w=n}else{const n=w/a;y-=(n-h)/2;h=n}return[x,y,w,h]};
const X=p=>(p[0]-VB[0])*K,Y=p=>(p[1]-VB[1])*K;
function colors(){const probe=document.createElement('span');document.body.appendChild(probe);const get=v=>{probe.style.color=`var(${v})`;return getComputedStyle(probe).color};
  COL={cat:['--cat1','--cat2','--cat3','--cat4','--cat5','--cat6'].map(get),r:get('--red'),s:get('--sk'),e:get('--ex'),u:get('--u'),c:get('--c'),ink:get('--ink'),bg:get('--bg'),hl:get('--hl'),mute:get('--mute'),neu:get('--neu'),inc:get('--inc'),line:get('--line')};probe.remove()}
const ARMC={cavalry:'cav',artillery:'art',light_artillery:'art',heavy_artillery:'art'};
function buildMap(){
  colors();matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{if(!document.documentElement.dataset.theme)CW._recolor()});
  EVM=D.events.map((e,i)=>{const g=grpE(e);if(g>3)return null;const l=e[6].map(LO).find(l=>l&&l[2]!=null);const s=d2t(e[3]);if(s==null||!l)return null;const ls=lossAll(e);
    return{i,e,s,end:d2t(e[4])??s,lat:l[2],lon:l[3],g,key:g===0&&(e[12]>=15||ls>=500),loss:ls,size:ls?2+Math.sqrt(ls)/4:[3.4,2.3,2.1,1.6][g]}}).filter(Boolean).sort((a,b)=>a.s-b.s);
  EVX={};EVM.forEach(o=>EVX[o.i]=o);
  D.camps.forEach(c=>{c.t0=d2t(c[4]);c.t1=d2t(c[5])??c.t0});
  $('#campsel').innerHTML+=D.camps.map((c,i)=>[c,i]).filter(([c])=>c.t0!=null).sort((a,b)=>a[0].t0-b[0].t0).map(([c,i])=>`<option value="${i}">${esc(c[1])} (${c[4].slice(0,4)})</option>`).join('');
  /* movers: one per unit; stations [arrive, leave, lat, lon, guessed] */
  for(const[k,f]of Object.entries(D.tracks)){const u=UN(+k);if(!u)continue;const s=[];for(let j=0;j<f.length;j+=4){const l=LO(f[j+2]);if(!l||l[2]==null)continue;s.push([f[j],f[j+1],l[2],l[3],!!f[j+3],0,f[j+2]])}if(!s.length)continue;
    MOVERS.push({u:+k,name:u[0],arm:ARMC[u[2]]||'inf',sd:sideOf(u[8])||'n',s,n:MOVERS.length})}
  /* time window from the data: core.stats.t_start..t_end; if absent, the months of the first and last dated events */
  {let a=D.stats.t_start?d2t(D.stats.t_start):null,b=D.stats.t_end?d2t(D.stats.t_end):null;
    if(a==null||b==null){let lo=null,hi=null;for(const e of D.events){const x=e[3];if(!x||x.length<7||d2t(x)==null)continue;const y=e[4]&&e[4].length>=7?e[4]:x;if(!lo||x<lo)lo=x;if(!hi||y>hi)hi=y}
      if(lo){if(a==null)a=d2t(lo.slice(0,7)+'-01');if(b==null)b=(Date.UTC(+hi.slice(0,4),+hi.slice(5,7),0)-T0)/DAY}}
    START=a??0;END=b!=null&&b>START?b:START+365}
  {const f=EVM.find(o=>o.s>=START&&o.s<=END);S.t=f?f.s:START;D.firstT=S.t}
  HB=[];for(const o of EVM){const w=Math.floor((o.s-START)/7);if(w<0||o.s>END)continue;(HB[w]??=[0,0,0,0])[o.g]++}for(let i=0;i<Math.ceil((END-START)/7);i++)HB[i]??=[0,0,0,0];
  const stc={};D.events.forEach(e=>{if(e[5])stc[e[5]]=(stc[e[5]]||0)+1});
  $('#chap').innerHTML+=Object.entries(stc).sort((a,b)=>b[1]-a[1]).map(([k,n])=>`<option value="${k}">${esc(STN[k]||k)} (${n.toLocaleString()})</option>`).join('');
  $('#ulist').innerHTML=MOVERS.map(m=>`<option value="${esc(m.name)}">`).join('');
  proj=d3.geoAlbersUsa().scale(1300).translate([487.5,305]);
  for(const m of MOVERS)for(const st of m.s)st[7]=proj([st[3],st[2]]);
  for(const[k,b]of Object.entries(ZB)){const p0=proj(b[0]),p1=proj(b[1]);if(!p0||!p1)continue;let x0=Math.min(p0[0],p1[0]),x1=Math.max(p0[0],p1[0]),y0=Math.min(p0[1],p1[1]),y1=Math.max(p0[1],p1[1]),w=(x1-x0)*1.1,h=(y1-y0)*1.1;if(w/h>975/610)h=w*610/975;else w=h*975/610;ZOOMS[k]=[(x0+x1)/2-w/2,(y0+y1)/2-h/2,w,h]}
  cv=document.getElementById('cv');ctx=cv.getContext('2d');
  STP().then(t=>{stFeat=topojson.feature(t,t.objects.states).features;d3.select('#base').selectAll('path').data(stFeat).join('path').attr('class','st').attr('d',d3.geoPath(proj));size()});
  fetch('net.json').then(r=>r.json()).then(n=>{NET=n;const N=n.g.n;NADJ=N.map(()=>[]);for(const[a,b,m]of n.g.e){NADJ[a].push(b,m);NADJ[b].push(a,m)}NGRID=new Map();N.forEach((p,i)=>{const k=Math.round(p[0]*4)+','+Math.round(p[1]*4);let v=NGRID.get(k);if(!v)NGRID.set(k,v=[]);v.push(i)});
    const pa=d3.geoPath(proj),Lp=c=>new Path2D(pa({type:'LineString',coordinates:c})||'');NETP={rv:n.rivers.flatMap(r=>r.l).map(Lp),rr:n.rails.map(Lp)};paintNet();draw()}).catch(()=>{});
  new ResizeObserver(size).observe(document.getElementById('mapbox'));new ResizeObserver(drawHist).observe(document.getElementById('hist'));
  $('#play').onclick=()=>play(!S.playing);
  $('#zoom').onchange=()=>{const v=$('#zoom').value||'all';$('#zoom').value=v;tweenVB(ZOOMS[v]||ZOOMS.all)};
  $('#chap').onchange=()=>{S.chap=$('#chap').value;update()};
  [0,1,2,3].forEach(g=>$('#f'+g).onchange=()=>{S.filt[g]=$('#f'+g).checked;drawHist();update()});
  $('#gcp').onchange=()=>{S.cp=$('#gcp').checked;draw()};
  $('#campsel').onchange=()=>{const v=$('#campsel').value;if(v===''){S.camp=null;draw();return}showCampOnMap(+v)};
  $('#gmv').onchange=()=>{S.mv=$('#gmv').checked;draw()};$('#grr').onchange=()=>{S.rr=$('#grr').checked;paintNet()};$('#grail').onchange=()=>{S.rail=$('#grail').checked;draw()};$('#gsure').onchange=()=>{S.sure=$('#gsure').checked;draw()};
  $('#ufind').onchange=()=>{const v=$('#ufind').value.trim().toLowerCase();const m=MOVERS.find(m=>m.name.toLowerCase()===v)||MOVERS.find(m=>m.name.toLowerCase().includes(v));S.follow=v&&m?m.u:null;if(m){if(S.t<m.s[0][0]||S.t>m.s[m.s.length-1][1])setT(m.s[0][0]);}draw()};
  const hc=document.getElementById('hist'),hj=ev=>{const r=hc.getBoundingClientRect();setT(START+(ev.clientX-r.left)/r.width*(END-START))};
  hc.addEventListener('pointerdown',ev=>{hj(ev);hc.setPointerCapture(ev.pointerId)});hc.addEventListener('pointermove',ev=>{if(ev.buttons)hj(ev)});
  const keys=ev=>{const k={ArrowRight:7,ArrowUp:7,ArrowLeft:-7,ArrowDown:-7,PageUp:30,PageDown:-30}[ev.key];if(k!=null){ev.preventDefault();setT(S.t+k)}else if(ev.key===' '){ev.preventDefault();play(!S.playing)}};
  hc.addEventListener('keydown',keys);cv.addEventListener('keydown',keys);
  let LPT='mouse';const tipOff=ev=>{LPT=ev.pointerType;if(LPT!=='mouse')document.getElementById('mvtip').hidden=true};cv.addEventListener('pointerdown',tipOff);cv.addEventListener('pointerup',tipOff);
  cv.addEventListener('mousemove',ev=>{if(LPT!=='mouse')return;const h=hit(ev),tp=document.getElementById('mvtip');if(!h){tp.hidden=true;return}tp.hidden=false;tp.innerHTML=(typeof h.html==='function'?h.html():h.html)??`<b>${esc(h.m.name)}</b><br>${esc(moveNote(h.m,h.t))}`;const r=cv.getBoundingClientRect();tp.style.left=Math.min(ev.clientX-r.left+12,r.width-290)+'px';tp.style.top=(ev.clientY-r.top+12)+'px'});
  cv.addEventListener('mouseleave',()=>document.getElementById('mvtip').hidden=true);
  cv.addEventListener('click',ev=>{const h=hit(ev);if(!h)return;if(h.onClick)h.onClick(ev,h);else if(h.ev)pickEv(h.ev.i);else if(h.m)openRec('unit',UN(h.m.u)[7]);else if(h.camp!=null)openRec('camp',D.camps[h.camp][0])});
  const zq=new URLSearchParams(location.hash.slice(1)).get('zoom');if(zq&&ZOOMS[zq]){$('#zoom').value=zq;setTimeout(()=>setVB(ZOOMS[zq]),0)}else syncZoom()
  update();
}
function size(force){const r=document.getElementById('mapbox').getBoundingClientRect();if(!r.width||!cv)return;const dpr=devicePixelRatio||1,cw=Math.round(r.width*dpr),ch=Math.round(r.height*dpr);DPR=dpr;const asp=W&&H?W/H:0;W=r.width;H=r.height;if(!VBA){VB=fitA(LVB);document.getElementById('base').setAttribute('viewBox',VB.join(' '))}K=W/VB[2];if(Math.abs(asp-W/H)>1e-3)force=true;if(cv.width!==cw||cv.height!==ch){cv.width=cw;cv.height=ch;force=true}if(force)paintNet();draw()}
/* keep the theater select in step with the view: the current choice if it still matches, else the first theater option whose bounds match, else '' (Custom view) */
function syncZoom(){const z=document.getElementById('zoom');if(!z)return;const m=k=>ZOOMS[k]&&ZOOMS[k].every((x,i)=>Math.abs(x-LVB[i])<.5);if(z.value&&m(z.value))return;const o=[...z.options].find(o=>o.value&&m(o.value));z.value=o?o.value:''}
function setVB(v){LVB=v.slice();VB=fitA(v);if(!VBA)syncZoom();document.getElementById('base').setAttribute('viewBox',VB.join(' '));K=W?W/VB[2]:K;paintNet();draw()}
/* during a tween only the main canvas redraws; the rail canvas and SVG base move by a compositor-only transform */
function setView(v,from,K0){VB=v.slice();K=W/VB[2];const s=K/K0,tx=(from[0]-VB[0])*K,ty=(from[1]-VB[1])*K,tf=`translate(${tx}px,${ty}px) scale(${s})`;for(const id of['ncv','base']){const el=document.getElementById(id);el.style.transformOrigin='0 0';el.style.transform=tf}draw()}
function clearViewTf(){for(const id of['ncv','base']){const el=document.getElementById(id);if(el)el.style.transform=''}}
function tweenVB(to,ms=750){if(VBA){cancelAnimationFrame(VBA);VBA=0;clearViewTf();setVB(VB)}const from=VB.slice();if(!ms||matchMedia('(prefers-reduced-motion: reduce)').matches){setVB(to);CW._mapStateChanged();return}const t0=performance.now();
  const K0=K,tf=fitA(to);const f=now=>{const k=Math.min(1,(now-t0)/ms),e=k<.5?2*k*k:1-((-2*k+2)**2)/2;if(k<1){setView(from.map((v,i)=>v+(tf[i]-v)*e),from,K0);VBA=requestAnimationFrame(f)}else{VBA=0;clearViewTf();setVB(to);CW._mapStateChanged()}};VBA=requestAnimationFrame(f)}
function paintNet(){const c=document.getElementById('ncv');if(!c||!W)return;c.width=Math.round(W*DPR);c.height=Math.round(H*DPR);const g=c.getContext('2d');g.setTransform(DPR*K,0,0,DPR*K,-VB[0]*K*DPR,-VB[1]*K*DPR);
  if(S.rr&&NETP){g.lineCap='round';g.strokeStyle=COL.u;g.globalAlpha=.45;g.lineWidth=1.1/K;for(const p of NETP.rv)g.stroke(p);g.strokeStyle=COL.mute;g.globalAlpha=.4;g.lineWidth=.7/K;g.setLineDash([3/K,2/K]);for(const p of NETP.rr)g.stroke(p);g.setLineDash([]);g.globalAlpha=1}}
function nearNode(lat,lon){const N=NET.g.n,gx=Math.round(lon*4),gy=Math.round(lat*4);let best=-1,bd=25;for(let x=gx-1;x<=gx+1;x++)for(let y=gy-1;y<=gy+1;y++)for(const i of NGRID.get(x+','+y)||[]){const d=hav([lat,lon],[N[i][1],N[i][0]]);if(d<bd){bd=d;best=i}}return best}
function railPath(la,lo,lb,mb){const d=hav([la,lo],[lb,mb]);if(d<60)return null;const s=nearNode(la,lo),t=nearNode(lb,mb);if(s<0||t<0||s===t)return null;
  const lim=1.5*d+40,dist=new Map([[s,0]]),prev=new Map(),Hp=[[0,s]];const push=x=>{Hp.push(x);let i=Hp.length-1;while(i){const p=(i-1)>>1;if(Hp[p][0]<=Hp[i][0])break;[Hp[p],Hp[i]]=[Hp[i],Hp[p]];i=p}},pop=()=>{const top=Hp[0],l=Hp.pop();if(Hp.length){Hp[0]=l;let i=0;for(;;){const a=2*i+1,b=a+1;let m=i;if(a<Hp.length&&Hp[a][0]<Hp[m][0])m=a;if(b<Hp.length&&Hp[b][0]<Hp[m][0])m=b;if(m===i)break;[Hp[m],Hp[i]]=[Hp[i],Hp[m]];i=m}}return top};
  while(Hp.length){const[du,u]=pop();if(u===t)break;if(du>dist.get(u)||du>lim)continue;const A=NADJ[u];for(let k=0;k<A.length;k+=2){const v=A[k],nd=du+A[k+1];if(nd<(dist.get(v)??1e9)){dist.set(v,nd);prev.set(v,u);push([nd,v])}}}
  if(!dist.has(t)||dist.get(t)>lim)return null;const N=NET.g.n,ids=[t];while(ids[ids.length-1]!==s)ids.push(prev.get(ids[ids.length-1]));ids.reverse();
  const pts=[[la,lo],...ids.map(i=>[N[i][1],N[i][0]]),[lb,mb]],cum=[0];for(let i=1;i<pts.length;i++)cum.push(cum[i-1]+hav(pts[i-1],pts[i]));return{pts,cum,len:cum[cum.length-1],pp:pts.map(q=>proj([q[1],q[0]])||[0,0])}}
function alongRail(r,f){const x=f*r.len;let i=1;while(i<r.cum.length-1&&r.cum[i]<x)i++;const a=r.pts[i-1],b=r.pts[i],seg=Math.max(1e-9,r.cum[i]-r.cum[i-1]),g=(x-r.cum[i-1])/seg;return[a[0]+(b[0]-a[0])*g,a[1]+(b[1]-a[1])*g]}
function railFor(a,b){if(!S.rail||!NET)return null;const k=a[2]+','+a[3]+'>'+b[2]+','+b[3];if(!RAILC.has(k))RAILC.set(k,railPath(a[2],a[3],b[2],b[3]));return RAILC.get(k)}
const MVHOLD=30,TSTEP=1,TDAYS=14,TJUMP=30,MAXGAP=150,TRAVEL=14;
/* position of a unit at time t: it stays at a station until it must leave for the next one (at most TRAVEL days before), then moves */
function mvAt(s,t){let lo=0,hi=s.length-1,k=-1;while(lo<=hi){const m=(lo+hi)>>1;if(s[m][0]<=t){k=m;lo=m+1}else hi=m-1}
  if(k<0)return null;const a=s[k];if(t<=a[1])return[a[2],a[3],1,a[4]];const b=s[k+1];
  if(!b)return t-a[1]<=MVHOLD?[a[2],a[3],.45,true]:null;
  const gap=b[0]-a[1];if(gap>MAXGAP)return t-a[1]<=MVHOLD?[a[2],a[3],.45,true]:null;
  const dep=Math.max(a[1],b[0]-Math.max(TRAVEL,Math.min(gap,hav([a[2],a[3]],[b[2],b[3]])/15)));if(t<dep)return[a[2],a[3],.8,a[4]];
  const f=(t-dep)/Math.max(1,b[0]-dep),rl=railFor(a,b);if(rl){const q=alongRail(rl,f);return[q[0],q[1],1,b[4]]}return[a[2]+(b[2]-a[2])*f,a[3]+(b[3]-a[3])*f,1,b[4]]}
function mvShape(g,m,x,y,r){if(m.arm==='cav'){r*=1.25;g.beginPath();g.moveTo(x,y-r);g.lineTo(x+r,y+r*.8);g.lineTo(x-r,y+r*.8);g.closePath();g.fill();return}if(m.arm==='art'){g.beginPath();g.arc(x,y,r*1.05,0,7);g.fill();return}g.fillRect(x-r,y-r,2*r,2*r)}
/* same as mvAt but in projected map units (stations are projected once), so playback never calls the projection per unit */
function alongRailXY(r,f){const x=f*r.len;let i=1;while(i<r.cum.length-1&&r.cum[i]<x)i++;const a=r.pp[i-1],b=r.pp[i],seg=Math.max(1e-9,r.cum[i]-r.cum[i-1]),g=(x-r.cum[i-1])/seg;return[a[0]+(b[0]-a[0])*g,a[1]+(b[1]-a[1])*g]}
function mvXY(s,t){let lo=0,hi=s.length-1,k=-1;while(lo<=hi){const m=(lo+hi)>>1;if(s[m][0]<=t){k=m;lo=m+1}else hi=m-1}
  if(k<0)return null;const a=s[k],pa=a[7];if(!pa)return null;if(t<=a[1])return[pa[0],pa[1],1,a[4]];const b=s[k+1];
  if(!b)return t-a[1]<=MVHOLD?[pa[0],pa[1],.45,true]:null;
  const gap=b[0]-a[1];if(gap>MAXGAP||!b[7])return t-a[1]<=MVHOLD?[pa[0],pa[1],.45,true]:null;
  const dep=Math.max(a[1],b[0]-Math.max(TRAVEL,Math.min(gap,hav([a[2],a[3]],[b[2],b[3]])/15)));if(t<dep)return[pa[0],pa[1],.8,a[4]];
  const f=(t-dep)/Math.max(1,b[0]-dep),rl=railFor(a,b),pb=b[7];if(rl){const q=alongRailXY(rl,f);return[q[0],q[1],1,b[4]]}return[pa[0]+(pb[0]-pa[0])*f,pa[1]+(pb[1]-pa[1])*f,1,b[4]]}
function mvShapeP(P,arm,x,y,r){if(arm==='cav'){r*=1.25;P.moveTo(x,y-r);P.lineTo(x+r,y+r*.8);P.lineTo(x-r,y+r*.8);P.closePath();return}if(arm==='art'){P.moveTo(x+r*1.05,y);P.arc(x,y,r*1.05,0,7);return}P.rect(x-r,y-r,2*r,2*r)}
const SDC=sd=>sd==='u'?COL.u:sd==='c'?COL.c:COL.neu;
function drawMoves(t){ctx.lineCap='round';ctx.lineJoin='round';const n={inf:0,cav:0,art:0,u:0,c:0,n:0};let nlive=0;const fol=S.follow,vx=VB[0],vy=VB[1];
  /* draw in batches: one path per side, tail band and marker opacity level, instead of one canvas call per unit */
  const TP=()=>[[new Path2D(),new Path2D(),new Path2D()],[new Path2D(),new Path2D(),new Path2D()]],tailS={u:TP(),c:TP(),n:TP()},dotP=new Map(),B=3,step=K>2.2?1:2;
  const ms=[];for(const m of MOVERS){const q=mvXY(m.s,t);if(q){ms.push(m,q);nlive++}}
  const tails=nlive<1500||K>2.2,rr0=1.7*Math.min(2,Math.max(1,K/1.5));let folD=null;
  for(let j=0;j<ms.length;j+=2){const m=ms[j],q=ms[j+1];if(!S.mv&&m.u!==fol)continue;const x0=(q[0]-vx)*K,y0=(q[1]-vy)*K;if(x0<-20||y0<-20||x0>W+20||y0>H+20){n[m.arm]++;n[m.sd]++;continue}
    const isF=m.u===fol,jx=((m.n*37)%7-3)*.8,jy=((m.n*61)%7-3)*.8,dim=S.sure&&q[3],x=x0+jx,y=y0+jy;
    if(isF){folD=[m,q,x,y];n[m.arm]++;n[m.sd]++;continue}
    if(tails){const T=[x,y];let len=0;for(let d=step;d<=TDAYS;d+=step){const o=mvXY(m.s,t-d);if(!o)break;const x2=(o[0]-vx)*K+jx,y2=(o[1]-vy)*K+jy,lx=T[T.length-2],ly=T[T.length-1],g=Math.hypot(x2-lx,y2-ly);if(g>TJUMP*Math.max(1,K))break;if(g<.4)continue;T.push(x2,y2);len+=g}
      const np=T.length/2;if(np>2&&len>2){const n0=np-1,tp=tailS[m.sd][dim?1:0];for(let b=0;b<B;b++){const i0=Math.floor(n0*b/B),i1=Math.floor(n0*(b+1)/B);if(i1<=i0)continue;const P=tp[b];P.moveTo(T[2*i0],T[2*i0+1]);for(let i=i0+1;i<=i1;i++)P.lineTo(T[2*i],T[2*i+1])}}}
    const al=dim?0:Math.round((.25+.55*q[2])*4),key=m.sd+m.arm+al;let P=dotP.get(key);if(!P)dotP.set(key,P=new Path2D());mvShapeP(P,m.arm,x,y,rr0);
    HITS.push({x,y,r:4,m,t});n[m.arm]++;n[m.sd]++}
  const lwK=Math.min(1.6,Math.max(1,K/1.3));
  for(const sd of['n','c','u']){ctx.strokeStyle=SDC(sd);for(let dm=0;dm<2;dm++)for(let b=0;b<B;b++){ctx.globalAlpha=(dm?.4:1)*.4*(1-b/B)**1.5;ctx.lineWidth=(1.5-.4*b)*lwK;ctx.stroke(tailS[sd][dm][b])}}
  for(const[key,P]of dotP){const al=+key.slice(4);ctx.fillStyle=SDC(key[0]);ctx.globalAlpha=al?al/4:.15;ctx.fill(P)}
  if(folD){const[m,q,x,y]=folD,c=COL.hl;ctx.strokeStyle=c;ctx.fillStyle=c;const T=[[x,y]];for(let d=1;d<=60;d++){const o=mvXY(m.s,t-d);if(!o)break;const x2=(o[0]-vx)*K+x-((q[0]-vx)*K),y2=(o[1]-vy)*K+y-((q[1]-vy)*K),l=T[T.length-1];if(Math.hypot(x2-l[0],y2-l[1])>TJUMP*Math.max(1,K)*4)break;T.push([x2,y2])}
    if(T.length>2){ctx.globalAlpha=.9;ctx.lineWidth=3*lwK;ctx.beginPath();ctx.moveTo(T[0][0],T[0][1]);for(const p of T)ctx.lineTo(p[0],p[1]);ctx.stroke()}
    const rr=3.4*Math.min(2,Math.max(1,K/1.5));ctx.globalAlpha=1;mvShape(ctx,m,x,y,rr);lab(m.name,[q[0],q[1]],rr+2,COL.ink,13);HITS.push({x,y,r:8,m,t})}
  ctx.globalAlpha=1;mvLegend(n,nlive)}
function moveNote(m,t){const s=m.s;let k=-1;for(let i=0;i<s.length;i++){if(s[i][0]<=t)k=i;else break}if(k<0)return'';const a=s[k],b=s[k+1],la=LO(a[6]);
  if(t<=a[1]||!b)return`At ${la?la[0]:''}${la&&la[1]?', '+la[1]:''} · ${dshort(a[0])}${a[1]>a[0]?' – '+dshort(a[1]):''}`;const lb=LO(b[6]);return`${la?la[0]:''} → ${lb?lb[0]:''}, arriving ${dshort(b[0])}`}
function mvLegend(n,tot){const ic=COL.mute,sq=`<i style="background:${ic};border-radius:var(--r-xs)"></i>`,tri=`<i style="background:none;width:0;height:0;border-left:6px solid transparent;border-right:6px solid transparent;border-bottom:11px solid ${ic};border-radius:0"></i>`,ci=`<i style="background:${ic}"></i>`,sw=c=>`<i style="background:${c}"></i>`;
  const sides=[['u','Union'],['c','Confederate & state forces'],['n','Neutral, other or unknown']].filter(([k])=>n[k]||MOVERS.some(m=>m.sd===k));
  const htm=(S.mv?`<span>${sq}Infantry (${n.inf.toLocaleString()})</span><span>${tri}Cavalry (${n.cav.toLocaleString()})</span><span>${ci}Artillery (${n.art.toLocaleString()})</span>`+sides.map(([k,l])=>`<span>${sw(SDC(k))}${l} (${n[k].toLocaleString()})</span>`).join(''):'')+`<span class="full">Each marker is a unit at the place the records put it on this date, moving between stations; its colour is its side and the tail shows the last two weeks. Type a unit's name above to follow it.</span>`;if(htm!==mvLegend.last){mvLegend.last=htm;document.getElementById('mvkey').innerHTML=htm}}
function lbHit(a,b,c,d){a-=2;b-=2;c+=2;d+=2;return LBOX.some(q=>a<q[2]&&c>q[0]&&b<q[3]&&d>q[1])||EVC.some(h=>h.x+h.r>a&&h.x-h.r<c&&h.y+h.r>b&&h.y-h.r<d)}
let EVC=[];/* event circles drawn this frame (label obstacles) */
/* map chrome: floating legend card is an obstacle for labels */
function lbChrome(){if(!cv)return;const c=cv.getBoundingClientRect();for(const el of document.querySelectorAll('#v-map .mt-legend,#v-map .fw-panel,#v-map .fw-card,#v-map .mt-mapf')){if(!el.offsetParent)continue;const r=el.getBoundingClientRect();if(r.width&&r.height)LBOX.push([r.left-c.left-6,r.top-c.top-6,r.right-c.left+6,r.bottom-c.top+6])}}
function lab(s,p,r,col,fs){ctx.font=`700 ${fs}px -apple-system,system-ui,sans-serif`;ctx.textBaseline='middle';const w=ctx.measureText(s).width,y=Y(p);let x=X(p)+r+6,al='start';
  const box=(x,al)=>al==='end'?[x-w,y-fs*.6,x,y+fs*.6]:[x,y-fs*.6,x+w,y+fs*.6];
  if(x+w>W-4||lbHit(...box(x,al))){x=X(p)-r-6;al='end'}if(lbHit(...box(x,al))||(al==='end'&&x-w<4))return false;LBOX.push(box(x,al));
  ctx.textAlign=al;ctx.lineWidth=4;ctx.strokeStyle=COL.bg;ctx.strokeText(s,x,y);ctx.fillStyle=col;ctx.fillText(s,x,y);ctx.textAlign='start';return true}
function visible(){const t=S.t,out=[];for(const o of EVM){if(o.s>t)break;if(o.end+S.fade<t||!S.filt[o.g]||(S.chap&&o.e[5]!==S.chap)||(S.camp!=null&&o.e[15]!==S.camp))continue;out.push(o)}return out}
function drawWar(){const vis=visible(),t=S.t;vis.sort((a,b)=>b.size-a.size);RZ=Math.max(.75,Math.min(K,W/975*1.8));const rad=o=>o.size*RZ,cols=GROUPC();
  for(const o of vis){const p=proj([o.lon,o.lat]);if(!p)continue;const on=t<=o.end+1,a=on?1:Math.max(0,1-(t-o.end)/S.fade);
    ctx.globalAlpha=.15+.65*a;ctx.fillStyle=cols[o.g];ctx.beginPath();ctx.arc(X(p),Y(p),rad(o),0,7);ctx.fill();
    if(o.key){ctx.globalAlpha=.35+.65*a;ctx.lineWidth=on?2:1.2;ctx.strokeStyle=COL.ink;ctx.stroke()}
    if(rad(o)>=6)EVC.push({x:X(p),y:Y(p),r:rad(o)+2});
    HITS.push({x:X(p),y:Y(p),r:Math.max(5,rad(o)+2),ev:o,html:()=>{const lt=lossTip(o.e);return`<b>${esc(o.e[1])}</b><br>${range(o.e[3],o.e[4])}${lt?` · ${lt}`:''}`}})}
  ctx.globalAlpha=1;
  if(S.pick!=null){const o=EVM.find(x=>x.i===S.pick);const p=o&&o.s<=t&&proj([o.lon,o.lat]);if(p){ctx.lineWidth=3;ctx.strokeStyle=COL.hl;ctx.beginPath();ctx.arc(X(p),Y(p),rad(o)+6,0,7);ctx.stroke()}}
  const fs=Math.round(Math.max(12,Math.min(15,13*W/975)));let n=0;
  for(const o of vis){if(t>o.end+4||!o.key)continue;const nm=o.e[1].replace(/^(Battle|Engagement|Action|Siege|Assault)\s+(of|at)\s+/i,'');if(lab(nm.length>30?nm.slice(0,29).replace(/\s+\S*$/,'').replace(/[\s,;:–-]+$/,'')+'…':nm,proj([o.lon,o.lat]),rad(o),COL.ink,fs)&&++n>=6)break}}
const CITIES=[['Washington',-77.03,38.9],['Richmond',-77.44,37.54],['Petersburg',-77.4,37.23],['Nashville',-86.78,36.16],['Chattanooga',-85.31,35.05],['Atlanta',-84.39,33.75],['Vicksburg',-90.88,32.35],['New Orleans',-90.07,29.95],['Memphis',-90.05,35.15],['Charleston',-79.93,32.78],['Savannah',-81.09,32.08],['St. Louis',-90.2,38.63],['Little Rock',-92.29,34.75],['Mobile',-88.04,30.69],['Knoxville',-83.92,35.96],['Louisville',-85.76,38.25],['Harpers Ferry',-77.74,39.32],['Fredericksburg',-77.46,38.3],['Winchester',-78.16,39.19],['Baltimore',-76.61,39.29],['Corinth',-88.52,34.93],['Jackson',-90.18,32.3],['Raleigh',-78.64,35.78],['Wilmington',-77.94,34.23],['Kansas City',-94.58,39.1],['Santa Fe',-105.94,35.69]];
function drawCities(){if(Math.min(VB[2],VB[3]*975/610)>620)return;const fs=Math.round(Math.max(11,Math.min(13,12*W/975)));ctx.globalAlpha=.85;
  for(const[n,lo,la]of CITIES){const p=proj([lo,la]);if(!p)continue;const x=X(p),y=Y(p);if(x<0||y<0||x>W||y>H)continue;ctx.fillStyle=COL.mute;ctx.fillRect(x-2.5,y-2.5,5,5);lab(n,p,3,COL.mute,fs)}ctx.globalAlpha=1}
/* campaign scope areas and labels, as on /civilwar_v2 */
function campActive(){if(S.camp!=null)return[S.camp];if(!S.cp)return[];const t=S.t;return D.camps.map((c,i)=>i).filter(i=>{const c=D.camps[i];return c.t0!=null&&c.t0-5<=t&&t<=c.t1+10&&campPts(i).length>=5})}
function campPts(i){const c=D.camps[i];if(c.pts)return c.pts;const sts=(c[6]||'').split(';').filter(Boolean);
  let p=c[11].map(k=>EVX[k]).filter(o=>o&&o.g<=2&&(!sts.length||!o.e[5]||sts.includes(o.e[5])||(o.e[5]==='WV'&&sts.includes('VA'))||(o.e[5]==='VA'&&sts.includes('WV'))));
  if(p.length>3){const med=a=>{const b=a.slice().sort((x,y)=>x-y);return b[b.length>>1]},la=med(p.map(o=>o.lat)),lo=med(p.map(o=>o.lon)),ds=p.map(o=>hav([la,lo],[o.lat,o.lon])),md=med(ds);p=p.filter((o,j)=>ds[j]<=Math.max(120,3*md))}
  return c.pts=p}
function campHull(pts,t){const P=[],r=Math.max(9,11*RZ);for(const o of pts){if(t!=null&&o.s>t)continue;const p=proj([o.lon,o.lat]);if(!p)continue;const x=X(p),y=Y(p);for(let a=0;a<12;a++)P.push([x+r*Math.cos(a*Math.PI/6),y+r*Math.sin(a*Math.PI/6)])}return P.length>2?d3.polygonHull(P):null}
function hullPath(h){ctx.beginPath();h.forEach((q,k)=>k?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]));ctx.closePath()}
function campFull(i){const c=D.camps[i],k=VB.join()+K+RZ;if(c.hk!==k){c.hk=k;c.hull=campHull(campPts(i))}return c.hull}
function campNow(i,pts){const c=D.camps[i],k=c.hk+'|'+Math.floor(S.t);if(c.nk!==k){c.nk=k;c.now=campHull(pts,S.t)}return c.now}
function campArea(i,sel){const pts=campPts(i),col=COL.cat[i%6],full=campFull(i),now=campNow(i,pts);if(!full)return;
  ctx.lineJoin='round';hullPath(full);ctx.globalAlpha=sel?.06:.04;ctx.fillStyle=col;ctx.fill();ctx.globalAlpha=sel?.75:.45;ctx.setLineDash([6,5]);ctx.lineWidth=sel?2:1.3;ctx.strokeStyle=col;ctx.stroke();ctx.setLineDash([]);
  if(now){hullPath(now);ctx.globalAlpha=sel?.16:.1;ctx.fill();ctx.globalAlpha=sel?.9:.55;ctx.lineWidth=sel?2:1.3;ctx.stroke()}ctx.globalAlpha=1;
  HITS.push({poly:full,camp:i,html:()=>`<b>${esc(D.camps[i][1])}</b><br>${range(D.camps[i][4],D.camps[i][5])}`})}
let CLBN=0;/* campaign labels: small-caps serif in the campaign colour, at most 8 per frame (collision-culled) */
function campLabel(i,sel){if(CLBN>=8&&!sel)return;const c=D.camps[i],h=campFull(i);if(!h)return;let top=h[0],bot=h[0];for(const q of h){if(q[1]<top[1])top=q;if(q[1]>bot[1])bot=q}
  const t=S.t,st=t<c.t0?'begins in '+Math.ceil(c.t0-t)+' days':t>c.t1+1?'ended '+dshort(c.t1):'day '+(Math.floor(t-c.t0)+1)+' of '+(Math.round(c.t1-c.t0)+1);
  const fs=Math.round(Math.max(12,Math.min(15,14*W/975))),nm=c[1].replace(/^(Operations|Campaign) (in|against|on|of) /,'');
  ctx.font=`600 ${fs+5}px -apple-system,system-ui,sans-serif`;ctx.fontVariantCaps='all-small-caps';ctx.letterSpacing='0.04em';const w1=ctx.measureText(nm).width;ctx.fontVariantCaps='normal';ctx.letterSpacing='0px';ctx.font=`600 ${fs-2}px -apple-system,system-ui,sans-serif`;const w=Math.max(w1,ctx.measureText(st).width);
  let x,y,box,ok=false;for(const[px,py]of[[top[0],top[1]-fs*1.9],[bot[0],bot[1]+fs*.9],[top[0]+w*.6,top[1]-fs*1.9],[top[0]-w*.6,top[1]-fs*1.9]]){x=Math.max(w/2+4,Math.min(W-w/2-4,px));y=Math.max(fs*.7,py);box=[x-w/2,y-fs*.7,x+w/2,y+fs*1.6];if(!lbHit(...box)){ok=true;break}}
  if(!ok&&!sel)return;CLBN++;LBOX.push(box);ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineWidth=4;ctx.strokeStyle=COL.bg;ctx.fillStyle=COL.cat[i%6];
  ctx.font=`600 ${fs+5}px -apple-system,system-ui,sans-serif`;ctx.fontVariantCaps='all-small-caps';ctx.letterSpacing='0.04em';ctx.strokeText(nm,x,y);ctx.fillText(nm,x,y);ctx.fontVariantCaps='normal';ctx.letterSpacing='0px';ctx.font=`600 ${fs-2}px -apple-system,system-ui,sans-serif`;ctx.fillStyle=COL.mute;ctx.strokeText(st,x,y+fs*1.05);ctx.fillText(st,x,y+fs*1.05);ctx.textAlign='start'}
function showCampOnMap(i){const c=D.camps[i];if(!c)return;S.camp=i;$('#campsel').value=String(i);show('map');closeDrawer();const pts=campPts(i).map(o=>proj([o.lon,o.lat])).filter(Boolean);
  if(pts.length){let x0=Math.min(...pts.map(p=>p[0])),x1=Math.max(...pts.map(p=>p[0])),y0=Math.min(...pts.map(p=>p[1])),y1=Math.max(...pts.map(p=>p[1]));let w=Math.max(60,(x1-x0)*1.3),h=Math.max(40,(y1-y0)*1.3);if(w/h>975/610)h=w*610/975;else w=h*975/610;tweenVB([(x0+x1)/2-w/2,(y0+y1)/2-h/2,w,h])}
  if(S.t<c.t0||S.t>c.t1)S.t=c.t0;update();CW.emit('campaign',{id:c[0],index:i})}
/* built-in passes have fixed zIndex: campaign areas 10, unit markers 20, engagements 30, campaign labels 40, cities 50. Layers added with CW.map.addLayer are merged in by zIndex; with none added, the original fast path runs. */
let LAYERS=[];
function draw(){if(!W||!proj||!ctx)return;LBOX=[];HITS=[];EVC=[];lbChrome();ctx.setTransform(DPR,0,0,DPR,0,0);ctx.clearRect(0,0,W,H);const ca=campActive();
  if(!LAYERS.length){for(const i of ca)campArea(i,S.camp===i);drawMoves(S.t);drawWar();CLBN=0;for(const i of ca)campLabel(i,S.camp===i);drawCities();return}
  const tf=CW._frame(),L=LAYERS;let j=0;const lay=z=>{while(j<L.length&&L[j].z<z){const l=L[j++];if(l.on){ctx.save();try{l.fn(ctx,tf,tf.state)}catch(e){console.error('layer '+l.name,e)}ctx.restore()}}};
  lay(10);for(const i of ca)campArea(i,S.camp===i);lay(20);drawMoves(S.t);lay(30);drawWar();lay(40);CLBN=0;for(const i of ca)campLabel(i,S.camp===i);lay(50);drawCities();lay(Infinity)}
function hit(ev){const r=cv.getBoundingClientRect(),x=ev.clientX-r.left,y=ev.clientY-r.top;let best=null,bd=1e9;for(const h of HITS){if(h.poly)continue;if(h.box){if(x>=h.box[0]&&x<=h.box[2]&&y>=h.box[1]&&y<=h.box[3]&&0<bd){bd=0;best=h}continue}const d=Math.hypot(h.x-x,h.y-y)-(h.ev?2:0);if(d<=h.r+3&&d<bd){bd=d;best=h}}if(!best)for(const h of HITS)if(h.poly&&d3.polygonContains(h.poly,[x,y])){best=h;break}return best}
function drawHist(){const hc=document.getElementById('hist'),hx=hc.getContext('2d'),w=hc.clientWidth,h=hc.clientHeight;if(!w||!HB)return;hc.width=Math.round(w*DPR);hc.height=Math.round(h*DPR);hx.setTransform(DPR,0,0,DPR,0,0);hx.clearRect(0,0,w,h);
  const mx=Math.max(1,...HB.map(b=>b.reduce((s,v,i)=>s+(S.filt[i]?v:0),0))),bw=w/((END-START)/7),cols=GROUPC();
  HB.forEach((b,i)=>{let y=h-15;for(const g of[0,1,2,3]){if(!S.filt[g])continue;const bh=b[g]/mx*(h-20);hx.globalAlpha=.75;hx.fillStyle=cols[g];hx.fillRect(i*bw,y-bh,Math.max(1,bw-.3),bh);y-=bh}});
  hx.globalAlpha=1;hx.fillStyle=COL.mute;hx.font='600 12px -apple-system,system-ui,sans-serif';hx.textBaseline='bottom';
  {const d0=new Date(T0+START*DAY),y0=d0.getUTCFullYear(),m0=d0.getUTCMonth(),nm=Math.ceil((END-START)/30.44)+2,ms=nm<=24?1:3;let first=true;
    for(let mo=0;mo<nm;mo++){const tt=(Date.UTC(y0,m0+mo,1)-T0)/DAY;if(tt<START||tt>END)continue;const dd=new Date(T0+tt*DAY),M=dd.getUTCMonth(),x=(tt-START)/(END-START)*w;hx.fillRect(x,h-15,1,M?3:6);
      const nj=(Date.UTC(dd.getUTCFullYear()+1,0,1)-T0)/DAY,roomY=nj>END||(nj-tt)/(END-START)*w>80;
      if(M===0||(first&&roomY))hx.fillText(M===0?String(dd.getUTCFullYear()):dd.toLocaleDateString('en-US',{month:'short',year:'numeric',timeZone:'UTC'}),x+3,h);else if(M%ms===0&&w>(ms===1?nm*38:700))hx.fillText(dd.toLocaleDateString('en-US',{month:'short',timeZone:'UTC'}),x+3,h);first=false}}cursor()}
function cursor(){const hc=document.getElementById('hist'),w=hc.clientWidth,x=(S.t-START)/(END-START)*w;hc.style.background=`linear-gradient(to right,transparent ${x-1}px,${COL.ink} ${x-1}px,${COL.ink} ${x+1}px,transparent ${x+1}px)`}
function setT(t){S.t=Math.max(START,Math.min(END,t));update()}
function play(on){const was=S.playing;S.playing=on;if(was!==on)setTimeout(()=>{CW.emit('play',on);if(!on)CW._mapStateChanged()},0);$('#play').setAttribute('aria-pressed',on);$('#play').textContent=on?'Pause':'Play';cancelAnimationFrame(raf);lastTs=0;if(on){if(S.t>=END-1)S.t=START;raf=requestAnimationFrame(tick)}}
function tick(ts){if(!S.playing)return;const dt=lastTs?Math.min(100,ts-lastTs):16;lastTs=ts;S.t+=+$('#speed').value*dt/1000;if(S.t>=END){S.t=END;play(false)}update(true);if(S.playing)raf=requestAnimationFrame(tick)}
function update(quiet){const t=Math.floor(S.t);const d=document.getElementById('date');d.firstChild.nodeValue=dstr(t);draw();cursor();if(t!==shownDay||!quiet){const ch=t!==shownDay;shownDay=t;ticker();if(ch)CW._dayChanged(t)}if(!quiet)CW._mapStateChanged()}
function ticker(){const t=S.t,act=[];let wk=0;for(const o of EVM){if(o.s>t)break;if(!S.filt[o.g]||(S.chap&&o.e[5]!==S.chap))continue;if(o.end>=t-6){act.push(o);wk++}}
  if(S.camp!=null)for(let k=act.length-1;k>=0;k--)if(act[k].e[15]!==S.camp)act.splice(k,1);
  act.sort((a,b)=>(b.key-a.key)||(a.g-b.g)||(b.loss-a.loss)||(b.e[12]-a.e[12]));{const dn=`${wk.toLocaleString()} engagements in the last 7 days`+(S.camp!=null?` · ${D.camps[S.camp][1]}`:'');if(dn!==DNOTE){DNOTE=dn;document.getElementById('dnote').textContent=dn}}const cols=GROUPC();
  document.getElementById('ticker').innerHTML=act.slice(0,14).map(o=>`<li data-e="${o.i}"><i style="background:${cols[o.g]}"></i><span>${esc(o.e[1])}<span class="note"> · ${esc(o.e[5]||'')}</span></span><b>${o.loss?o.loss.toLocaleString()+' lost':esc(dshort(o.s))}</b></li>`).join('')||'<li class="note" style="cursor:default;display:block">No fighting recorded this week.</li>';
  document.querySelectorAll('#ticker li[data-e]').forEach(li=>li.onclick=()=>pickEv(+li.dataset.e))}
function pickEv(i){const e=EV(i);if(!e)return;S.pick=i;const p=$('#panel');p.hidden=false;{const ws=p.parentElement;if(ws&&ws.scrollTop)ws.scrollTop=0}showEvent(i,p,true);const o=EVM.find(x=>x.i===i);if(o&&(S.t<o.s||S.t>o.end+S.fade))S.t=o.s;else if(!o&&e[3]){const t=d2t(e[3]);if(t!=null&&!isNaN(t))S.t=Math.max(START,Math.min(END,t))}update();setHash('event',e[0]);CW.emit('pick',{type:'event',id:e[0]})}
function unpick(){S.pick=null;$('#panel').hidden=true;draw();CW._detailClosed('event')}

/* ---------- records ---------- */
function openRec(kind,id){
  const box=$('#dbody'),dr=$('#drawer'),wasOpen=dr.classList.contains('on'),mapEv=kind==='event'&&$('#v-map').classList.contains('on')&&!wasOpen;
  const done=()=>{dr.classList.add('on');dr.scrollTop=0;setHash(kind,id);CW.emit('detail',{type:kind==='camp'?'campaign':kind,id:String(id)});
    if(wasOpen&&box.animate&&!matchMedia('(prefers-reduced-motion: reduce)').matches)box.animate([{opacity:0},{opacity:1}],{duration:150,easing:'cubic-bezier(.2,.7,.2,1)'})};
  const render=()=>{
    {const ov=CW._ovr&&CW._ovr[kind];if(ov&&!mapEv&&ov(box,id)!==false){done();return true}}
    if(kind==='event'){const i=D.byEv[id];if(i==null)return false;if(mapEv){pickEv(i);return 'map'}showEvent(i,box)}
    else if(kind==='unit'){const i=D.byUn[id];if(i==null)return false;showUnit(i,box)}
    else if(kind==='loc'){const i=D.byLoc[id];if(i==null)return false;showLoc(i,box)}
    else if(kind==='camp'){const i=D.camps.findIndex(c=>c[0]===id);if(i<0)return false;showCamp(i,box)}
    else if(kind==='vessel')showVessel(+id,box);else if(kind==='naval')showNaval(+id,box);else if(kind==='cmd'){if(!ORG){loadOrg().then(()=>openRec(kind,id));return 'wait'}showCmd(id,box)}
    else if(kind==='person'){if(!ORG){loadOrg().then(()=>openRec(kind,id));return 'wait'}if(!showPerson(id,box))return false}
    else if(CW._details[kind]){CW._details[kind](box,id)}else return false;
    done();return true};
  /* slide the panel in first with a light skeleton, then fill it on a later task so the transition keeps its first frames */
  if(!wasOpen&&!mapEv&&(DETAILS_SET.has(kind)||(CW._ovr&&CW._ovr[kind])||CW._details[kind])){
    box.innerHTML='<p class="meta">Loading…</p>';dr.scrollTop=0;dr.classList.add('on');
    requestAnimationFrame(()=>setTimeout(()=>{const r=render();if(r===false||r==='map')dr.classList.remove('on')},0));return}
  render();
}
const DETAILS_SET=new Set(['event','unit','loc','camp','vessel','naval','cmd','person']);
function setHash(k,id){CW._detailOpened(k,id)}
function closeDrawer(){const was=$('#drawer').classList.contains('on');$('#drawer').classList.remove('on');if(was)CW._detailClosed('drawer')}
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if($('#drawer').classList.contains('on'))closeDrawer();else if(S.pick!=null)unpick()}});
const kv=rows=>'<dl class="kv">'+rows.filter(r=>r[1]!=null&&r[1]!=='').map(([k,v])=>`<dt>${k}</dt><dd>${v}</dd>`).join('')+'</dl>';
const H3=s=>`<h3 class="sec-h">${s}</h3>`;
const TYPEN={0:'Battle / engagement',1:'Skirmish',2:'Operation',3:'Campaign'};
function showEvent(i,box,inPanel){
  const e=EV(i),ps=D.parts[i]||[];const close=inPanel?'<button class="btn x" style="float:right" aria-label="Close" onclick="unpick()"><svg class="dt-ic" viewBox="0 0 16 16" aria-hidden="true"><path d="M3.5 3.5l9 9M12.5 3.5l-9 9"/></svg></button>':'';
  const head=`${close}<span class="pill">${esc((e[2]||'event').replace(/_/g,' '))}</span>${e[5]?`<span class="pill">${esc(STN[e[5]]||e[5])}</span>`:''}${sideBadges(e[16],'pill')}<h2>${esc(e[1])}</h2><div class="meta">${range(e[3],e[4])}${e[6].length?' · ':''}${e[6].slice(0,4).map(ll).join(', ')}${e[6].length>4?` +${e[6].length-4} more`:''}</div>`;
  const lossU=e[7]||e[8]||e[9]?`Killed ${(e[7]||0).toLocaleString()} · wounded ${(e[8]||0).toLocaleString()} · missing/captured ${(e[9]||0).toLocaleString()}`+(e[10]?` · total ${e[10].toLocaleString()}`:''):e[10]?`Total ${e[10].toLocaleString()}`:'';
  box.innerHTML=head+'<p class="meta">Loading…</p>';
  Promise.all([getShard('e',e[0]).catch(()=>({})),xShard('event',e[0])]).then(([sh,xs])=>{const x=(sh||{})[e[0]]||{},xe=(xs||{})[e[0]]||{};
    /* v5: x/event fo = every participant [id,name,kind,side,roles,src]; listed by side in the two boxes */
    const FOK={U:'unit',C:'cmd',V:'vessel',P:'person',O:'gov'},fo=Array.isArray(xe.fo)?xe.fo:[],foG={u:[],c:[],n:[]};fo.forEach(r=>foG[sideOf(r[3])||'n'].push(r));
    const foL=l=>l.length?`<div class="fs-m">${l.slice(0,12).map(r=>{const k=FOK[String(r[0]||'')[0]],ok=k==='unit'?D.byUn[r[0]]!=null:!!k&&k!=='vessel';return(ok?lk(k,r[0],r[1]||r[0]):esc(r[1]||r[0]))+(r[2]?` <span class="meta">${esc(r[2])}</span>`:'')}).join(' · ')}${l.length>12?` <span class="meta">+${l.length-12} more</span>`:''}</div>`:'';
    const us=ps.map(u=>[u,UN(u)]).filter(a=>a[1]).sort((a,b)=>(a[1][1]+a[1][0]).localeCompare(b[1][1]+b[1][0]));
    const byS={u:[],c:[],n:[]};us.forEach(a=>byS[sideOf(a[1][8])||'n'].push(a));const anyS=D.hasSide.u;
    const cls=e[17]?String(e[17]).replace(/^./,c=>c.toUpperCase()):(['Fighting','Operation','Movement','Campaign record','Political / administrative'][e[14]]||'');
    const uBox=[foL(foG.u),esc((x.uc||'').split(';').filter(Boolean).slice(0,6).join('; ')),lossU?`<div><b>Union losses:</b> ${lossU}</div>`:'',x.lr?`<div class="meta">${esc(x.lr.split(';')[0])}</div>`:''].filter(Boolean).join('');
    const cBox=[foL(foG.c),esc((x.oc||'').split(';').filter(Boolean).slice(0,6).join('; ')),x.ou?`<div class="meta">${esc(x.ou.slice(0,400))}</div>`:'',e[11]?`<div><b>Confederate losses:</b> ${e[11].toLocaleString()}</div>`:''].filter(Boolean).join('');
    const uLst=l=>`<p class="fs-m">${l.slice(0,250).map(([u])=>ul(u)).join(' · ')}${l.length>250?` <span class="meta">+${l.length-250} more</span>`:''}</p>`;
    box.innerHTML=head+`
    ${x.sm?`<p>${esc(x.sm.split(';')[0])}</p>`:''}
    ${kv([['Campaign',e[15]>=0&&D.camps[e[15]]?lk('camp',D.camps[e[15]][0],D.camps[e[15]][1]):esc(e[13])],['Class',esc(cls)],['Sides',esc(sideText(e[16]))],['Result',esc((r=>r.length>320?r.slice(0,320).replace(/\s+\S*$/,'')+'…':r)(String(x.r||xe.r||'')))],['Also called',esc((x.nv||'').split(';').filter(v=>v&&v!==e[1]).slice(0,6).join('; '))]])}
    ${uBox||cBox?`<div class="sides"><div class="u"><h4>Union</h4>${uBox||'<span class="meta">None recorded</span>'}</div><div class="c"><h4>${anyS?'Confederate':'Opposing forces'}</h4>${cBox||'<span class="meta">None recorded</span>'}</div></div>`:''}
    ${foG.n.length?`<div class="meta"><b>Neutral, other or side not given:</b></div>${foL(foG.n)}`:''}
    ${fo.length?'':anyS?['u','c','n'].map(g=>byS[g].length?H3(`${SIDEG[g]} units engaged (${byS[g].length.toLocaleString()})`)+uLst(byS[g]):'').join(''):us.length?H3(`Units engaged (${us.length.toLocaleString()})`)+uLst(us):''}
    ${x.uu?`<details><summary class="meta" style="cursor:pointer">Troops engaged, as printed</summary><div class="raw">${esc(x.uu.split(';').join('\n'))}</div></details>`:''}
    <p>${pages(x.src||xe.src)}${x.src||xe.src?' · ':''}${e[12]} record${e[12]>1?'s':''} merged</p>`})}
function showUnit(i,box){
  const u=UN(i),id=u[7];const evs=(D.unitEv[i]||[]).slice().sort((a,b)=>(EV(a)[3]||'').localeCompare(EV(b)[3]||''));
  const head=`${sideBadges(u[8],'pill')}${u[1]?`<span class="pill">${esc(STN[u[1]]||u[1])}</span>`:''}<span class="pill">${esc((u[2]||'').replace(/_/g,' '))}</span><h2>${esc(u[0])}</h2><div class="meta">${range(u[4],u[5])}</div>`;
  box.innerHTML=head+'<p class="meta">Loading the service record…</p>';
  getShard('u',id).then(sh=>{const x=sh[id]||{};
    box.innerHTML=head+`${D.tracks[i]?`<p><a class="btn" onclick="followUnit(${i})">Follow on the map</a></p>`:''}
    ${kv([['Also known as',esc([x.nk,x.v].filter(Boolean).join('; ').split(';').map(s=>s.trim()).filter((s,j,a)=>s&&s!==u[0]&&a.indexOf(s)===j).slice(0,5).join('; '))],['Organized',esc([x.op,x.od].filter(Boolean).join(', '))],['Mustered in',esc(x.mi)],['Mustered out',esc([x.mop,x.mo].filter(Boolean).join(', '))],['Term',esc(x.tm)],['Designation changes',esc(x.dc&&x.dc!=='[]'?x.dc:'')],['Consolidated with',esc(x.cw&&x.cw!=='[]'?x.cw:'')],['Fate',esc(x.f)],['Losses',lossText(x.lo)]])}
    ${(x.at||[]).length?H3(`Brigade, division and corps (${x.at.length})`)+`<ul class="svc">${x.at.map(a=>`<li><b>${range(a[0],a[1])}</b><span>${esc(a[2])}${a[4]?' <span class="meta">('+esc(a[4])+')</span>':''}</span></li>`).join('')}</ul>`:''}
    ${(x.sv||[]).length?H3(`Service record (${x.sv.length})`)+`<ul class="svc">${x.sv.map(s=>`<li><b>${range(s[0],s[1])}</b><span>${s[3]!=null&&EV(s[3])?`<a onclick="openRec('event','${EV(s[3])[0]}')">${esc(s[2])}</a>`:esc(s[2])}${s[6]?' <span class="meta">('+esc(s[6])+')</span>':''}</span></li>`).join('')}</ul>`:''}
    ${(x.ls||[]).length?H3('Loss records')+`<ul class="fs-m">${x.ls.map(l=>`<li>${esc(l[0].replace(/_/g,' '))}: ${esc(l[8]||[l[1]&&'killed '+l[1],l[2]&&'wounded '+l[2],l[7]&&'disease '+l[7]].filter(Boolean).join(', '))}</li>`).join('')}</ul>`:''}
    ${evs.length?H3(`Engagements linked (${evs.length})`)+`<ul class="fs-m">${evs.slice(0,400).map(e=>`<li>${evl(e)} <span class="meta">${range(EV(e)[3],EV(e)[4])}</span></li>`).join('')}</ul>`:''}
    <p>${pages(x.src)}</p>`})}
const CLN=['Battles, engagements, skirmishes','Expeditions, scouts, raids','Troop movements','Campaign records','Proceedings'];
function showCamp(i,box){const c=D.camps[i];const evs=c[11].slice().sort((a,b)=>(EV(a)[3]||'9999').localeCompare(EV(b)[3]||'9999'));const us=new Set();evs.forEach(e=>(D.parts[e]||[]).forEach(u=>us.add(u)));
  const kids=D.camps.map((k,j)=>[k,j]).filter(([k])=>k[7]===c[0]),par=c[7]?D.camps.find(k=>k[0]===c[7]):null;
  const loss=evs.reduce((a,e)=>a+(EV(e)[14]===0?(EV(e)[10]||((EV(e)[7]||0)+(EV(e)[8]||0)+(EV(e)[9]||0))):0),0),lossCs=evs.reduce((a,e)=>a+(EV(e)[14]===0?lossC(EV(e)):0),0);
  box.innerHTML=`<span class="pill">${esc(c[3]||'campaign')}</span><span class="pill">${esc(c[2]||'')}</span><h2>${esc(c[1])}</h2><div class="meta">${range(c[4],c[5])} · ${esc((c[6]||'').split(';').map(x=>STN[x]||x).join(', '))}</div>
  <p><a class="btn" onclick="showCampOnMap(${i})">Show on the map</a></p>
  ${kv([['Part of',par?lk('camp',par[0],par[1]):''],['Includes',kids.map(([k])=>lk('camp',k[0],k[1])).join(', ')],['Engagements',evs.filter(e=>EV(e)[14]===0).length.toLocaleString()],['Union losses in them',loss?loss.toLocaleString():''],['Confederate losses in them',lossCs?lossCs.toLocaleString():''],['Units',us.size.toLocaleString()]])}
  ${[0,1,2,4].map(k=>{const l=evs.filter(e=>EV(e)[14]===k);return l.length?H3(`${CLN[k]} (${l.length})`)+`<ul class="svc">${l.map(e=>`<li><b>${range(EV(e)[3],EV(e)[4])}</b><span>${evl(e)}${lossTip(EV(e))?' <span class="meta">· '+lossTip(EV(e))+'</span>':''}</span></li>`).join('')}</ul>`:''}).join('')}
  ${us.size?H3(`Units (${us.size})`)+`<p class="fs-m">${[...us].sort((a,b)=>(UN(a)[1]+UN(a)[0]).localeCompare(UN(b)[1]+UN(b)[0])).slice(0,400).map(ul).join(' · ')}</p>`:''}`}
const loss_=e=>e[10]||((e[7]||0)+(e[8]||0)+(e[9]||0));
function lossText(s){if(!s||s==='null')return'';try{const o=JSON.parse(s);if(typeof o!=='object'||!o)return esc(s);return esc(Object.entries(o).filter(([k,v])=>v!=null&&v!==''&&typeof v!=='object').map(([k,v])=>`${k.replace(/_/g,' ')} ${v}`).join(' · '))}catch(e){return esc(s)}}
function followUnit(i){closeDrawer();show('map');S.follow=i;const m=MOVERS.find(m=>m.u===i);$('#ufind').value=UN(i)[0];if(m&&(S.t<m.s[0][0]||S.t>m.s[m.s.length-1][1]))S.t=m.s[0][0];update()}
function showLoc(i,box){const l=LO(i),evs=(D.locEv[i]||[]).slice().sort((a,b)=>(EV(a)[3]||'').localeCompare(EV(b)[3]||''));
  box.innerHTML=`<span class="pill">${esc(STN[l[1]]||l[1]||'')}</span><h2>${esc(l[0])}</h2>${kv([['Coordinates',l[2]!=null?`${l[2]}, ${l[3]} <span class="meta">(© OpenStreetMap contributors, ODbL)</span>`:'Not geocoded']])}
  ${evs.length?H3(`Engagements here (${evs.length})`)+`<ul class="fs-m">${evs.map(e=>`<li>${evl(e)} <span class="meta">${range(EV(e)[3],EV(e)[4])}</span></li>`).join('')}</ul>`:''}`}
function showVessel(i,box){const v=D.vessels[i];if(!v)return;const ne=D.naval.map((n,j)=>[n,j]).filter(([n])=>n[4].includes(i));
  box.innerHTML=`${sideBadges(v[1],'pill')}<span class="pill">${esc((v[2]||'').replace(/_/g,' '))}</span><h2>${esc(v[0])}</h2>${kv([['Service',esc(armL(v[3]))]])}${ne.length?H3('Naval actions')+`<ul class="fs-m">${ne.map(([n,j])=>`<li>${lk('naval',j,n[0])} <span class="meta">${range(n[1],n[2])}</span></li>`).join('')}</ul>`:''}`}
function showNaval(i,box){const n=D.naval[i];if(!n)return;
  box.innerHTML=`<span class="pill">${esc((n[3]||'').replace(/_/g,' '))}</span><h2>${esc(n[0])}</h2><div class="meta">${range(n[1],n[2])}</div><p>${esc(n[6])}</p>${kv([['Ships',n[4].map(v=>lk('vessel',v,D.vessels[v][0])).join(', ')],['Engagement',n[5]!=null?evl(n[5]):'']])}<p>${pages(n[7])}</p>`}
/* person ids are "P" + index into orgs.json persons; side = p[4] (v5) or p.side; command side = c.side (v5) or c.sd */
const personSide=p=>p?(Array.isArray(p)?p[4]:p.side||p.sd)||'':'';
const cmdSide=c=>c?c.side||c.sd||'':'';
function showPerson(id,box){const i=+String(id).replace(/^P/,''),p=ORG&&ORG.persons[i];if(!p)return false;const sur=p[0].split(',')[0].trim().toLowerCase();
  const led=Object.entries(ORG.cmd).filter(([k,c])=>c.cc.some(x=>x[0]===p[0]||(x[0].split(',')[0].trim().toLowerCase()===sur&&x[0].replace(/\s/g,'')===p[0].replace(/\s/g,'')))).slice(0,200);
  box.innerHTML=`<span class="pill">Person</span>${sideBadges(personSide(p),'pill')}<h2>${esc(p[0])}</h2>${kv([['Ranks',esc(p[1])],['Fate',esc(p[2])]])}${led.length?H3(`Commands (${led.length})`)+`<ul class="svc">${led.map(([k,c])=>{const x=c.cc.find(x=>x[0].replace(/\s/g,'')===p[0].replace(/\s/g,''))||[];return`<li><b>${range(x[2],x[3])||'—'}</b><span>${lk('cmd',k,c.n)}</span></li>`}).join('')}</ul>`:''}<p>${pages(p[3])}</p>`;return true}
function showCmd(id,box){const c=ORG.cmd[id];if(!c)return;
  box.innerHTML=`<span class="pill">${esc(c.t||'command')}</span>${sideBadges(cmdSide(c),'pill')}<h2>${esc(c.n)}</h2>${kv([['Part of',esc(c.p)],['Created',esc(c.cr)],['Discontinued',esc(c.dc)],['Area',esc(c.b)],['Regiments assigned',c.tr||'']])}
  ${c.cc.length?H3('Commanders')+`<ul class="svc">${c.cc.map(x=>`<li><b>${range(x[2],x[3])||'—'}</b><span>${esc(x[1]?x[1]+' ':'')}${esc(x[0])}</span></li>`).join('')}</ul>`:''}<p>${pages(c.src)}</p>`}

/* ---------- tables (area C: every table tab mounts CW.table, modules/table.js) ---------- */
const TB={};
const whenTable=f=>window.CW&&CW.table?f(CW.table):(CW._tq??=[]).push(f);
const dayN=d=>{if(!d||d.length<10)return null;const t=Date.parse(d+'T12:00Z');return isNaN(t)?null:Math.round(t/864e5)};
const KINDG=t=>/skirmish|affair/.test(t||'')?1:/expedition|scout|reconnaissance|raid|demonstration|operations|capture|seizure/.test(t||'')?2:/movement|march|occupation|evacuation|pursuit|garrison/.test(t||'')?3:0;
const kindB=(t,g)=>t?`<span class="cwt-k cwt-k${g??KINDG(t)}">${esc(String(t).replace(/_/g,' '))}</span>`:'';
const armL=a=>(a||'').replace(/_/g,' ');
/* take a table view's static intro and filter row out of the page; the component draws its own */
function tabShell(sec){const s=typeof sec==='string'?document.getElementById(sec):sec;if(!s)return{};const note=s.querySelector(':scope>.note,:scope>p.meta,:scope>.view-intro');const html=note?note.innerHTML:'';if(note)note.remove();s.querySelectorAll('.tblbar').forEach(b=>b.remove());let tw=s.querySelector('.tw');if(!tw){tw=document.createElement('div');tw.className='tw';s.appendChild(tw)}return{tw,intro:html}}
const campCol=r=>r.e[15]>=0&&D.camps[r.e[15]]?D.camps[r.e[15]]:null;
function evTable(key,secId,rows,opts){const{tw,intro}=tabShell(secId);if(!tw)return;
  whenTable(TBL=>{const stOpts=TBL.counts(rows,r=>r.e[5],k=>STN[k]||k);
    const cols=[
      {key:'date',label:'Dates',align:'date',width:'172px',value:r=>r.e[3],render:r=>esc(rangeC(r.e[3],r.e[4])),priority:2},
      {key:'name',label:opts.label,primary:true,value:r=>r.e[1],render:r=>evl(r.i)},
      {key:'kind',label:'Kind',width:'140px',value:r=>r.e[2],render:r=>kindB(r.e[2],opts.kindG),text:r=>esc(String(r.e[2]||'').replace(/_/g,' ')),priority:2}];
    if(opts.cls17&&rows.some(r=>r.e[17]))cols.push({key:'cls',label:'Class',width:'130px',value:r=>r.e[17]||null,render:r=>r.e[17]?`<span class="badge">${esc(String(r.e[17]).replace(/^./,c=>c.toUpperCase()))}</span>`:'',text:r=>esc(r.e[17]||''),priority:3});
    cols.push({key:'state',label:'State',width:'120px',value:r=>STN[r.e[5]]||r.e[5],render:r=>esc(STN[r.e[5]]||r.e[5]||''),text:r=>esc(r.e[5]||''),priority:2});
    if(D.hasSide.e&&rows.some(r=>r.e[16]))cols.push(sideCol(r=>r.e[16],'190px'));
    const withL=opts.losses&&rows.some(r=>loss(r.e)),withC=opts.losses&&rows.some(r=>lossC(r.e));
    if(withL)cols.push({key:'losses',label:'Union losses',align:'num',width:'118px',value:r=>loss(r.e)||null,text:r=>loss(r.e)?nfmt(loss(r.e))+' lost':'',priority:2});
    if(withC)cols.push({key:'closses',label:'Confederate losses',align:'num',width:'130px',value:r=>lossC(r.e)||null,text:r=>lossC(r.e)?nfmt(lossC(r.e))+' lost':'',priority:3});
    if(rows.some(r=>(D.parts[r.i]||[]).length))cols.push({key:'units',label:'Units',align:'num',width:'76px',value:r=>(D.parts[r.i]||[]).length||null,text:r=>{const n=(D.parts[r.i]||[]).length;return n?n+' unit'+(n>1?'s':''):''},priority:withL?3:2});
    if(rows.some(r=>campCol(r)))cols.push(
      {key:'campaign',label:'Campaign',width:'22%',value:r=>{const c=campCol(r);return c?c[1]:null},render:r=>{const c=campCol(r);return c?lk('camp',c[0],c[1]):''},priority:3});
    const filters=[];
    if(opts.cls17){const o=TBL.counts(rows,r=>r.e[17],k=>String(k).replace(/^./,c=>c.toUpperCase()));if(o.length>1)filters.push({key:'c17',id:opts.cls17,label:'Class',all:'All classes',options:o,test:(r,v)=>r.e[17]===v})}
    if(opts.cat)filters.push({key:'cat',id:'evcat',label:'Kind',all:'All fighting',options:[['0','Battles, engagements, actions, sieges'],['1','Skirmishes and affairs']],test:(r,v)=>r.g===+v});
    filters.push({key:'st',id:opts.stId,label:'State',all:'All states',options:stOpts,test:(r,v)=>r.e[5]===v});
    if(opts.sideId&&D.hasSide.e){const f=sideFilter(rows,r=>r.e[16],opts.sideId);if(f)filters.push(f)}
    TB[key]=TBL.mount(tw,{id:key,noun:opts.noun,columns:cols,rows,filters,defaultSort:opts.sort==='-losses'&&!withL?(withC?'-closses':'date'):opts.sort,description:intro,label:opts.noun[1],
      search:{placeholder:opts.ph,text:r=>r._s},empty:`No ${opts.noun[1]} match these filters.`,onRow:r=>openRec('event',r.e[0])})})}
const nfmt=n=>Number(n).toLocaleString();
function buildTables(){
  const ev=D.events.map((e,i)=>({i,e,g:grpT(e[2]),_s:(e[1]+' '+e[2]+' '+(STN[e[5]]||'')+' '+e[5]+' '+e[3]+' '+e[13]+' '+(e[15]>=0&&D.camps[e[15]]?D.camps[e[15]][1]:'')).toLowerCase()}));
  evTable('events','v-events',ev.filter(r=>r.e[14]===0),{label:'Engagement',noun:['battle','battles'],losses:true,cat:true,stId:'evst',sideId:'evside',sort:'-losses',ph:'Search battles, places, states…'});
  evTable('ops','v-ops',ev.filter(r=>r.e[14]===1),{label:'Operation',noun:['operation','operations'],stId:'opst',sideId:'opside',sort:'date',ph:'Search expeditions, scouts, raids…'});
  evTable('moves','v-moves',ev.filter(r=>r.e[14]===2),{label:'Movement',noun:['movement','movements'],stId:'mvst',sideId:'mvside',sort:'date',ph:'Search movements…'});
  evTable('proceedings','v-proceedings',ev.filter(r=>r.e[14]===4),{label:'Proceeding',noun:['proceeding','proceedings'],stId:'prst',sideId:'prside',cls17:'prcls',kindG:3,sort:'date',ph:'Search ordinances, demands, orders…'});
  /* campaigns */
  {const{tw,intro}=tabShell('v-camps');const cps=D.camps.map((c,i)=>{let ls=0,lc=0;for(const e of c[11]||[]){const x=EV(e);if(x){ls+=loss(x)||0;lc+=lossC(x)}}const a=dayN(c[4]),b=dayN(c[5]);return{i,c,ls,lc,days:a!=null&&b!=null?b-a+1:null,_s:(c[1]+' '+c[2]+' '+c[3]+' '+(c[6]||'').split(';').map(x=>x+' '+(STN[x]||'')).join(' ')+' '+(c[4]||'').slice(0,4)).toLowerCase()}});
    if(tw)whenTable(TBL=>{TB.camps=TBL.mount(tw,{id:'camps',noun:['campaign','campaigns'],empty:'No campaigns match these filters.',rows:cps,defaultSort:'date',description:intro,search:{placeholder:'Search campaigns…',text:r=>r._s},
      filters:[{key:'th',id:'cth',label:'Theater',all:'All theaters',options:TBL.counts(cps,r=>r.c[2]),test:(r,v)=>r.c[2]===v},{key:'kd',id:'ckind',label:'Kind',all:'All kinds',options:TBL.counts(cps,r=>r.c[3],k=>CW.util.label?CW.util.label(k):k),test:(r,v)=>r.c[3]===v}],
      columns:[{key:'date',label:'Dates',align:'date',width:'196px',value:r=>r.c[4],render:r=>esc(rangeC(r.c[4],r.c[5])),priority:2},
        {key:'name',label:'Campaign',primary:true,value:r=>r.c[1],render:r=>lk('camp',r.c[0],r.c[1])},
        {key:'theater',label:'Theater',width:'156px',value:r=>r.c[2],priority:2},
        {key:'states',label:'States',width:'14%',sort:false,value:r=>r.c[6],render:r=>esc((r.c[6]||'').split(';').filter(Boolean).join(', ')),priority:3},
        {key:'days',label:'Days',align:'num',width:'70px',value:r=>r.days,text:r=>r.days?r.days+' d':'',priority:2},
        {key:'eng',label:'Engagements',align:'num',width:'112px',value:r=>r.c[9]||null,text:r=>r.c[9]?r.c[9]+' eng.':'',priority:2},
        ...(cps.some(r=>r.ls)?[{key:'losses',label:'Union losses',align:'num',width:'112px',value:r=>r.ls||null,text:r=>r.ls?nfmt(r.ls)+' lost':'',priority:2}]:[]),
        ...(cps.some(r=>r.lc)?[{key:'closses',label:'Confederate losses',align:'num',width:'124px',value:r=>r.lc||null,text:r=>r.lc?nfmt(r.lc)+' lost':'',priority:3}]:[]),
        ...(cps.some(r=>r.c[12])?[sideCol(r=>r.c[12],'180px')]:[]),
        {key:'units',label:'Units',align:'num',width:'70px',value:r=>r.c[10]||null,priority:3},
        {key:'map',label:'',width:'64px',sort:false,value:()=>'',render:r=>`<a class="cwt-maplink" onclick="showCampOnMap(${r.i})" title="Show ${esc(r.c[1])} on the map">Map</a>`,priority:3}],
      onRow:r=>openRec('camp',r.c[0])})})}
  /* regiments */
  {const{tw,intro}=tabShell('v-units');const un=D.units.map((u,i)=>D.isPH(u)?null:({i,u,ne:(D.unitEv[i]||[]).length,_s:(u[0]+' '+(STN[u[1]]||'')+' '+u[1]+' '+armL(u[2])+' '+sideText(u[8])).toLowerCase()})).filter(Boolean);
    const hasD=un.some(r=>r.u[6]),hasO=un.some(r=>r.u[4]),hasM=un.some(r=>r.u[5]);
    if(tw)whenTable(TBL=>{const sf=sideFilter(un,r=>r.u[8],'uside');TB.units=TBL.mount(tw,{id:'units',noun:['unit','units'],empty:'No units match these filters.',rows:un,defaultSort:hasD?'-deaths':'-eng',description:intro||'Every unit named in the records, both sides: regiments, batteries, companies and garrisons, with the events each took part in. Sort any column; pick one to read its record.',search:{placeholder:'Search units, e.g. 1st Artillery…',text:r=>r._s},
      filters:[...(sf?[sf]:[]),{key:'st',id:'ust',label:'State',all:'All states',options:TBL.counts(un,r=>r.u[1]||'—',k=>STN[k]||k),test:(r,v)=>(r.u[1]||'—')===v},{key:'arm',id:'uarm',label:'Arm',all:'All arms',options:TBL.counts(un,r=>r.u[2],armL),test:(r,v)=>r.u[2]===v}],
      columns:[{key:'name',label:'Unit',primary:true,value:r=>r.u[0],render:r=>ul(r.i)},
        ...(sf?[sideCol(r=>r.u[8],'190px')]:[]),
        {key:'state',label:'State',width:'130px',value:r=>STN[r.u[1]]||r.u[1],text:r=>esc(r.u[1]||''),priority:2},
        {key:'arm',label:'Arm',width:'150px',value:r=>armL(r.u[2]),render:r=>r.u[2]?`<span class="badge">${esc(armL(r.u[2]))}</span>`:'',text:r=>esc(armL(r.u[2])),priority:2},
        ...(hasO?[{key:'org',label:'Organized',align:'date',width:'118px',value:r=>r.u[4],render:r=>esc(fmt(r.u[4])),priority:3}]:[]),
        ...(hasM?[{key:'mo',label:'Mustered out',align:'date',width:'118px',value:r=>r.u[5],render:r=>esc(fmt(r.u[5])),priority:3}]:[]),
        {key:'eng',label:'Events',align:'num',width:'90px',value:r=>r.ne||null,text:r=>r.ne?r.ne+' ev.':'',priority:2},
        ...(hasD?[{key:'deaths',label:'Deaths',align:'num',width:'90px',value:r=>r.u[6]||null,text:r=>r.u[6]?nfmt(r.u[6])+' died':'',priority:2}]:[])],
      azBy:r=>TBL.unitLetter(r.u[0],r.u[1]&&r.u[1]!=='US'?(STN[r.u[1]]||r.u[1]):''),azLabel:'State',azHint:'Letters filter units by state; U.S. units by name.',azTitle:L=>L==='#'?'Other':'Units from states starting with '+L,
      onRow:r=>openRec('unit',r.u[7])})})}
  /* navy lists (the Navy tab body belongs to fleet.js; these keep its two lists on the shared component) */
  {const vt=document.getElementById('tw-vessels'),nt=document.getElementById('tw-naval');
    const vs=D.vessels.map((v,i)=>({i,v,_s:(v.join(' ')+' '+sideText(v[1])).toLowerCase()})),ne=D.naval.map((n,i)=>({i,n,_s:(n[0]+' '+n[6]).toLowerCase()}));
    whenTable(TBL=>{const strip=el=>{if(!el)return null;const p=el.parentElement;p&&p.querySelectorAll(':scope>.tblbar').forEach(b=>b.remove());return el};
      if(strip(vt))TB.vessels=TBL.mount(vt,{id:'vessels',noun:['ship','ships'],rows:vs,defaultSort:'name',search:{placeholder:'Search ships…',text:r=>r._s},
        filters:[sideFilter(vs,r=>r.v[1],'vside')].filter(Boolean),
        columns:[{key:'name',label:'Ship',primary:true,value:r=>r.v[0],render:r=>lk('vessel',r.i,r.v[0])},sideCol(r=>r.v[1],'170px'),
          {key:'type',label:'Type',width:'26%',value:r=>armL(r.v[2]),priority:2},{key:'svc',label:'Service',width:'34%',value:r=>armL(r.v[3]),priority:3}],onRow:r=>openRec('vessel',r.i)});
      if(strip(nt))TB.naval=TBL.mount(nt,{id:'naval',noun:['action','actions'],rows:ne,defaultSort:'date',search:{placeholder:'Search naval actions…',text:r=>r._s},
        columns:[{key:'date',label:'Date',align:'date',width:'170px',value:r=>r.n[1],render:r=>esc(rangeC(r.n[1],r.n[2])),priority:2},{key:'name',label:'Action',primary:true,value:r=>r.n[0],render:r=>lk('naval',r.i,r.n[0])},
          {key:'kind',label:'Kind',width:'140px',value:r=>armL(r.n[3]),priority:2}],onRow:r=>openRec('naval',r.i)})})}
  /* commands and commanders wait for orgs.json: show the skeleton until it arrives */
  for(const[k,sec,noun]of[['cmds','v-cmds',['command','commands']],['people','v-people',['commander','commanders']]]){const{tw,intro}=tabShell(sec);if(!tw)continue;TB['_'+k]={tw,intro};
    whenTable(TBL=>{if(!TB[k])TB[k]=TBL.mount(tw,orgSpec(k,intro,TBL,[]));})}
}
const LEVEL={army:1,military_division:1,department:2,wing:3,corps:3,cavalry_corps:3,district:4,sub_district:5,division:5,defenses:5,artillery_reserve:5,separate_brigade:6,brigade:6,post:7,other:8};
const LVL_N={army:'Army',military_division:'Military division',department:'Department',wing:'Wing',corps:'Corps',cavalry_corps:'Cavalry corps',district:'District',sub_district:'Sub-district',division:'Division',defenses:'Defenses',artillery_reserve:'Artillery reserve',separate_brigade:'Separate brigade',brigade:'Brigade',post:'Post',other:'Other'};
const yr=s=>{const m=String(s||'').match(/1[86]\d\d/);return m?+m[0]:null};
const lvlN=t=>String(t||'').replace(/_/g,' ').replace(/^./,c=>c.toUpperCase());
function orgSpec(k,intro,TBL,rows){
  if(k==='cmds'){const sf=sideFilter(rows,r=>cmdSide(r.c),'cside');return{id:'cmds',noun:['command','commands'],rows,loading:!rows.length,defaultSort:'level',description:intro||'Armies, departments, districts, garrisons and other commands of both sides, with their commanders in order.',search:{placeholder:'Search commands or commanders…',text:r=>r._s},
    filters:[...(sf?[sf]:[]),{key:'t',id:'ctype',label:'Level',all:'All levels',options:TBL.counts(rows,r=>r.c.t,t=>LVL_N[t]||lvlN(t)).sort((a,b)=>(LEVEL[a[0]]||9)-(LEVEL[b[0]]||9)),test:(r,v)=>r.c.t===v}],
    columns:[{key:'name',label:'Formation',primary:true,value:r=>r.c.n,render:r=>lk('cmd',r.id,r.c.n)},
      ...(sf?[sideCol(r=>cmdSide(r.c),'180px')]:[]),
      {key:'level',label:'Level',width:'140px',value:r=>(LEVEL[r.c.t]||9)*1e5-(r.c.tr||0)-r.c.cc.length/100,sort:true,render:r=>`<span class="badge">${esc(LVL_N[r.c.t]||lvlN(r.c.t))}</span>`,text:r=>esc(LVL_N[r.c.t]||lvlN(r.c.t)),priority:2},
      {key:'parent',label:'Parent',width:'24%',value:r=>r.c.p||null,render:r=>esc(r.c.p||''),priority:3},
      {key:'period',label:'Period',align:'date',width:'130px',value:r=>r.y0,render:r=>r.y0?esc(r.y0+(r.y1&&r.y1!==r.y0?'–'+r.y1:'')):'',priority:2},
      {key:'cmdrs',label:'Commanders',align:'num',width:'110px',value:r=>r.c.cc.length||null,priority:3},
      ...(rows.some(r=>r.c.tr)?[{key:'units',label:'Units',align:'num',width:'76px',value:r=>r.c.tr||null,text:r=>r.c.tr?r.c.tr+' units':'',priority:2}]:[])],
    onRow:r=>openRec('cmd',r.id)}}
  const pf=sideFilter(rows,r=>personSide(r.p),'pside');
  return{id:'people',noun:['commander','commanders'],rows,loading:!rows.length,defaultSort:'-cmds',description:intro||'Every officer the records name in command, on both sides, with the commands each led.',search:{placeholder:'Search commanders…',text:r=>r._s},
    filters:[...(pf?[pf]:[]),{key:'hl',id:'plevel',label:'Highest command',all:'Any level',options:TBL.counts(rows,r=>r.top&&r.top.c.t,t=>LVL_N[t]||lvlN(t)).sort((a,b)=>(LEVEL[a[0]]||9)-(LEVEL[b[0]]||9)),test:(r,v)=>!!r.top&&r.top.c.t===v}],
    columns:[{key:'name',label:'Name',primary:true,value:r=>r.p[0],render:r=>lk('person','P'+r.i,r.p[0])},
      ...(pf?[sideCol(r=>personSide(r.p),'180px')]:[]),
      {key:'top',label:'Highest command',width:'38%',value:r=>r.top?(LEVEL[r.top.c.t]||9)*1e4+r.i:null,render:r=>r.top?lk('cmd',r.top.id,r.top.c.n):'<span class="cwt-mute">—</span>',text:r=>r.top?esc(LVL_N[r.top.c.t]||lvlN(r.top.c.t)):'',priority:2},
      {key:'cmds',label:'Commands',align:'num',width:'104px',value:r=>r.n||null,text:r=>r.n?r.n+' command'+(r.n>1?'s':''):'',priority:2},
      {key:'years',label:'Years',align:'date',width:'100px',value:r=>r.y0,render:r=>r.y0?esc(r.y0+(r.y1&&r.y1!==r.y0?'–'+r.y1:'')):'',priority:3}],
    onRow:r=>openRec('person','P'+r.i)}}
let ORGP=null;function loadOrg(){return ORGP??=fetch('orgs.json').then(r=>r.json()).then(o=>{ORG=o;
  const nk=s=>String(s||'').replace(/[\s.]/g,'').toLowerCase();const byName=new Map();
  o.cmd=o.cmd||{};o.persons=o.persons||[];for(const c of Object.values(o.cmd)){if(!Array.isArray(c.cc))c.cc=[];c.n=c.n||'';}
  const cs=Object.entries(o.cmd).map(([id,c])=>{const ys=[yr(c.cr),yr(c.dc)];c.cc.forEach(x=>{ys.push(yr(x[1]),yr(x[2]))});const v=ys.filter(Boolean);const r={id,c,y0:v.length?Math.min(...v):null,y1:v.length?Math.max(...v):null,_s:(c.n+' '+(LVL_N[c.t]||c.t)+' '+c.p+' '+c.cc.map(x=>x[0]).join(' ')+' '+sideText(cmdSide(c))).toLowerCase()};
    c.cc.forEach(x=>{const k=nk(x[0]);if(!byName.has(k))byName.set(k,[]);byName.get(k).push({r,x})});return r});
  const ps=o.persons.map((p,i)=>{const led=byName.get(nk(p[0]))||[];let top=null;const ys=[];led.forEach(({r,x})=>{if(!top||(LEVEL[r.c.t]||9)<(LEVEL[top.c.t]||9))top=r;ys.push(yr(x[1]),yr(x[2]),r.y0,r.y1)});const v=ys.filter(Boolean);
    return{p,i,top,n:led.length,y0:v.length?Math.min(...v):null,y1:v.length?Math.max(...v):null,_s:(p[0]+' '+p[1]+' '+p[2]+' '+(top?top.c.n:'')+' '+sideText(personSide(p))).toLowerCase()}});
  whenTable(TBL=>{for(const[k,rows]of[['cmds',cs],['people',ps]]){const sh=TB['_'+k];if(!sh)continue;if(TB[k])TB[k].destroy();TB[k]=TBL.mount(sh.tw,orgSpec(k,sh.intro,TBL,rows))}});
  CW.emit('orgs',ORG);return ORG})}

/* governments & offices (x/gov.json {cols,rows}); record pages #gov/<O-id> are drawn by detail.js from x/gov/<sh>.json */
let GOV=null,GOVP=null;const GOVK=t=>String(t||'').replace(/_/g,' ').replace(/^./,c=>c.toUpperCase());
function loadGov(){return GOVP??=fetch('x/gov.json').then(r=>r.ok?r.json():{cols:[],rows:[]}).catch(()=>({cols:[],rows:[]})).then(g=>{
  const C=g.cols||[],ix=k=>C.indexOf(k),I={id:ix('id'),name:ix('name'),va:ix('variants'),kind:ix('kind'),side:ix('side'),state:ix('state'),n:ix('n'),src:ix('src')},at=(r,k)=>I[k]>=0?r[I[k]]:null;
  const rows=(g.rows||[]).map(r=>{const o={id:at(r,'id'),name:at(r,'name')||'',va:at(r,'va'),kind:at(r,'kind')||'',side:at(r,'side')||'',state:at(r,'state')||'',n:+at(r,'n')||0,src:at(r,'src')||''};const va=Array.isArray(o.va)?o.va.join(' '):String(o.va||'');o._s=(o.name+' '+va+' '+GOVK(o.kind)+' '+sideText(o.side)+' '+o.state+' '+(STN[o.state]||'')).toLowerCase();return o}).filter(o=>o.id);
  GOV={rows,byId:Object.fromEntries(rows.map(o=>[o.id,o]))};
  const sec=document.getElementById('v-govs');if(sec){const{tw,intro}=tabShell(sec);if(tw)whenTable(TBL=>{const sf=sideFilter(rows,r=>r.side,'gside');
    TB.govs=TBL.mount(tw,{id:'govs',noun:['government or office','governments and offices'],rows,defaultSort:'-n',description:intro,empty:'Nothing matches these filters.',emptyAll:'No governments or offices in this dataset yet.',search:{placeholder:'Search governments, offices, conventions…',text:r=>r._s},
      filters:[...(sf?[sf]:[]),{key:'kind',id:'gkind',label:'Kind',all:'All kinds',options:TBL.counts(rows,r=>r.kind,GOVK),test:(r,v)=>r.kind===v},{key:'st',id:'gst',label:'State',all:'All states',options:TBL.counts(rows,r=>r.state,k=>STN[k]||k),test:(r,v)=>r.state===v}],
      columns:[{key:'name',label:'Name',primary:true,value:r=>r.name,render:r=>lk('gov',r.id,r.name)},
        {key:'kind',label:'Kind',width:'190px',value:r=>GOVK(r.kind)||null,render:r=>r.kind?`<span class="badge">${esc(GOVK(r.kind))}</span>`:'',text:r=>esc(GOVK(r.kind)),priority:2},
        sideCol(r=>r.side,'190px'),
        {key:'state',label:'State',width:'130px',value:r=>STN[r.state]||r.state||null,render:r=>esc(STN[r.state]||r.state||''),priority:3},
        {key:'n',label:'Mentions',align:'num',width:'100px',value:r=>r.n||null,text:r=>r.n?nfmt(r.n):'',priority:2}],
      onRow:r=>openRec('gov',r.id)})})}
  CW.emit('gov',GOV);return GOV})}

/* =====================================================================================
   window.CW: the extension API for feature modules (documented in API.md).
   Everything above is the original app; the hooks it calls are the CW._* functions here.
   ===================================================================================== */
const t2iso=t=>new Date(T0+Math.floor(t)*DAY).toISOString().slice(0,10);
const CW=window.CW=(()=>{
  const CW={version:'1.0.0'};
  /* ---------- event bus ---------- */
  const BUS=new Map();
  CW.on=(name,fn)=>{let s=BUS.get(name);if(!s)BUS.set(name,s=new Set());s.add(fn);return()=>s.delete(fn)};
  CW.off=(name,fn)=>{BUS.get(name)?.delete(fn)};
  CW.once=(name,fn)=>{const off=CW.on(name,(...a)=>{off();fn(...a)});return off};
  CW.emit=(name,...args)=>{const s=BUS.get(name);if(!s)return;for(const fn of[...s]){try{fn(...args)}catch(e){console.error('CW handler for "'+name+'"',e)}}};

  /* ---------- readiness ---------- */
  let readyRes,readyRej,modsRes;const modsDone=new Promise(r=>modsRes=r);
  CW.ready=new Promise((r,j)=>{readyRes=r;readyRej=j});CW.ready.catch(()=>{});
  CW.isReady=false;
  CW.onReady=fn=>CW.ready.then(()=>fn(CW));
  CW._fail=e=>readyRej(e);

  /* ---------- utilities ---------- */
  CW.util={esc,fmt,range:rangeC,rangeFull:range,cite:pages,d2t,t2iso,dateLabel:t=>dstr(t),dateShort:t=>dshort(t),states:STN,
    link:(type,id,label)=>`<a onclick="CW.openDetail('${esc(type)}','${esc(String(id).replace(/'/g,''))}')">${esc(label)}</a>`,
    unionLoss:e=>loss(e),confedLoss:e=>lossC(e),lossTip:e=>lossTip(e),distanceMiles:(a,b)=>hav(a,b),$,
    /* v5 additions: generic sources, sides, loss flags, time window */
    citeList,citeText,sources:()=>SRCS,source:k=>SRCS[k]||null,
    sideList,sideGroup:sideGrp,sideOf,sideGroups,sideLabel,sideText,sideBadges,sideNames:SIDEG,personSide,cmdSide,sideFilter,sideCol,
    hasLosses:()=>!!(D&&D.hasLoss),hasUnionLosses:()=>!!(D&&D.hasUL),hasConfedLosses:()=>!!(D&&D.hasCL),
    window:()=>({start:t2iso(START),end:t2iso(END),t0:START,t1:END,first:t2iso(D&&D.firstT!=null?D.firstT:START)}),T0};

  /* ---------- data ---------- */
  const EVF=['id','name','type','start','end','state','locs','killed','wounded','missing','unionLoss','opposingLoss','records','campaignName','cls','campaign','sides','klass'];
  const obj=(row,names)=>{if(!row)return null;const o={};names.forEach((k,j)=>o[k]=row[j]);return o};
  const idx=(map,x)=>typeof x==='number'?x:map[x];
  CW.data={counts:()=>D.counts,isPlaceholder:u=>D.isPH(u),
    get core(){return D},
    events:()=>D.events,units:()=>D.units,locs:()=>D.locs,camps:()=>D.camps,vessels:()=>D.vessels,naval:()=>D.naval,parts:()=>D.parts,tracks:()=>D.tracks,stats:()=>D.stats,
    eventIndex:id=>D.byEv[id],unitIndex:id=>D.byUn[id],locIndex:id=>D.byLoc[id],campaignIndex:id=>{const i=D.camps.findIndex(c=>c[0]===id);return i<0?undefined:i},
    event:x=>{const i=idx(D.byEv,x),e=D.events[i];if(!e)return null;const o=obj(e,EVF);o.index=i;o.campaignId=e[15]>=0?D.camps[e[15]][0]:null;o.units=(D.parts[i]||[]).map(u=>D.units[u][7]);
      const m=EVX[i];o.lat=m?m.lat:null;o.lon=m?m.lon:null;o.major=!!(m&&m.key);o.group=m?m.g:null;return o},
    unit:x=>{const i=idx(D.byUn,x),u=D.units[i];if(!u)return null;const o=obj(u,['name','state','arm','echelon','organized','musteredOut','deaths','id','side']);o.index=i;o.events=(D.unitEv[i]||[]).map(e=>D.events[e][0]);o.hasTrack=!!D.tracks[i];return o},
    loc:x=>{const i=idx(D.byLoc,x),l=D.locs[i];if(!l)return null;const o=obj(l,['name','state','lat','lon','id']);o.index=i;o.events=(D.locEv[i]||[]).map(e=>D.events[e][0]);return o},
    campaign:x=>{const i=typeof x==='number'?x:CW.data.campaignIndex(x),c=D.camps[i];if(!c)return null;const o=obj(c,['id','name','theater','kind','start','end','states','parent','events','engagements','units','eventIndexes','sides']);
      o.states=(c[6]||'').split(';').filter(Boolean);o.events=c[11].map(e=>D.events[e][0]);o.eventCount=c[8];o.index=i;return o},
    /* lazy detail shards: d/e_XX.json (events) and d/u_XX.json (units) */
    shard:(kind,id)=>getShard(kind,id),
    eventDetail:id=>getShard('e',id).then(s=>s[id]||null),
    unitDetail:id=>getShard('u',id).then(s=>s[id]||null),
    orgs:()=>ORG?Promise.resolve(ORG):loadOrg(),
    orgsLoaded:()=>ORG,
    person:i=>{const p=ORG&&ORG.persons[+String(i).replace(/^P/,'')];return p?{id:'P'+(+String(i).replace(/^P/,'')),name:p[0],ranks:p[1],fate:p[2],src:p[3]}:null},
    command:id=>ORG?ORG.cmd[id]||null:null,
    gov:()=>loadGov(),govLoaded:()=>GOV,
    states:()=>STP(),
    net:()=>NET?Promise.resolve(NET):fetch('net.json').then(r=>r.json()),
    mapEvents:()=>EVM,movers:()=>MOVERS,
    unitPositionAt:(id,iso)=>{const i=idx(D.byUn,id),m=MOVERS.find(m=>m.u===i);if(!m)return null;const q=mvAt(m.s,d2t(iso));return q?{lat:q[0],lon:q[1],certain:!q[3],opacity:q[2]}:null}
  };

  /* ---------- details ---------- */
  CW._details={};
  const KIND={campaign:'camp',camp:'camp'};
  CW.openDetail=(type,id)=>{openRec(KIND[type]||type,String(id))};
  CW.closeDetail=()=>{closeDrawer();if(S.pick!=null)unpick()};
  CW._ovr={};
  CW.registerDetail=(type,render,opts)=>{if(opts&&opts.override&&DETAILS.has(type)){CW._ovr[KIND[type]||type]=render;return}CW._details[type]=render;DETAILS.add(type)};
  const DETAILS=new Set(['event','unit','loc','campaign','person','cmd','vessel','naval']);

  /* ---------- router ---------- */
  const GLOBALS=['date','t','zoom','view','chap','camp','follow','f','g','speed','focus','tab'];
  const ALIAS={battles:'events',engagements:'events',regiments:'units',units:'units',raids:'ops',expeditions:'ops',movements:'moves',campaigns:'camps',commands:'cmds',commanders:'people',statistics:'stats',insights:'stats',about:'data',method:'data',orbat:'oob',fleet:'navy',explore:'map',governments:'govs',offices:'govs',government:'govs',political:'proceedings'};
  const R={path:'map',q:new URLSearchParams(),ready:false,applying:false,last:null,routes:[]};
  const parse=h=>{h=String(h||'').replace(/^#/,'');
    if(h&&!h.includes('?')&&!h.includes('/')&&/^[\w-]+=/.test(h)){/* legacy #tab=x&t=..&unit=.. */
      const o=new URLSearchParams(h),q=new URLSearchParams();let path=o.get('tab')||'map';
      if(o.get('t'))q.set('date',o.get('t'));if(o.get('zoom'))q.set('zoom',o.get('zoom'));
      for(const k of['event','unit','loc','vessel','naval','cmd','camp'])if(o.get(k)){if(path!=='map')q.set('tab',path);path=(k==='camp'?'campaign':k)+'/'+o.get(k)}
      return{path,q}}
    const i=h.indexOf('?');let path=i<0?h:h.slice(0,i);try{path=decodeURIComponent(path)}catch(e){}if(ALIAS[path])path=ALIAS[path];return{path:path||'map',q:new URLSearchParams(i<0?'':h.slice(i+1))}};
  /* short links: #battles, #regiments, ... redirect (replace) to the route key */
  const fmtH=(path,q)=>{const qs=q.toString().replace(/%2C/g,',').replace(/%2F/g,'/');return'#'+path+(qs?'?'+qs:'')};
  const write=push=>{if(R.applying||!R.ready)return;const h=fmtH(R.path,R.q);if(h===location.hash)return;R.last=h;history[push?'pushState':'replaceState'](null,'',h)};
  const isTab=v=>!!document.getElementById('v-'+v)&&!!document.querySelector(`#tabs button[data-v="${CSS.escape(v)}"]`);
  const compile=pat=>{if(pat instanceof RegExp)return s=>{const m=s.match(pat);return m?{...m.groups,_:m.slice(1)}:null};const keys=[];
    const re=new RegExp('^'+pat.replace(/[.+^${}()|[\]\\]/g,'\\$&').replace(/\*/g,'(.*)').replace(/:(\w+)/g,(_,k)=>{keys.push(k);return'([^/?]+)'})+'$');
    return s=>{const m=s.match(re);if(!m)return null;const o={};keys.forEach((k,j)=>o[k]=decodeURIComponent(m[j+1]));return o}};
  const current=()=>{const seg=R.path.split('/'),head=seg[0],id=seg.slice(1).join('/');return{path:R.path,hash:fmtH(R.path,R.q),query:new URLSearchParams(R.q),params:Object.fromEntries(R.q),tab:CURTAB,detail:DETAILS.has(head)&&id?{type:head,id}:null}};
  /* map state <-> URL */
  const mapVal={
    date:()=>t2iso(S.t),
    zoom:()=>{const z=$('#zoom').value;return z!=='all'&&ZOOMS[z]&&ZOOMS[z].every((v,i)=>Math.abs(v-LVB[i])<.5)?z:''},
    view:()=>{if(LVB.every((v,i)=>Math.abs(v-ZOOMS.all[i])<.5)||mapVal.zoom())return'';const c=proj.invert([VB[0]+VB[2]/2,VB[1]+VB[3]/2]);return c?`${c[0].toFixed(3)},${c[1].toFixed(3)},${ZK().toFixed(2)}`:''},
    chap:()=>S.chap||'',camp:()=>S.camp!=null&&D.camps[S.camp]?D.camps[S.camp][0]:'',follow:()=>S.follow!=null&&UN(S.follow)?UN(S.follow)[7]:'',
    f:()=>{const v=S.filt.map(b=>b?1:0).join('');return v==='1110'?'':v},
    g:()=>{const v=[S.cp,S.mv,S.rr,S.rail,S.sure].map(b=>b?1:0).join('');return v==='11100'?'':v},
    speed:()=>{const v=$('#speed').value;return v==='7'?'':v}};
  const syncMapQ=()=>{for(const k in mapVal){const v=mapVal[k]();if(v)R.q.set(k,v);else R.q.delete(k)}R.q.delete('t')};
  let mapT=0;
  CW._mapStateChanged=()=>{if(!R.ready||R.applying)return;clearTimeout(mapT);mapT=setTimeout(()=>{if(S.playing)return;syncMapQ();write(false)},250)};
  const applyMapQ=q=>{let need=false,redrawNet=false;const g=k=>q.get(k);
    const ds=g('date')||g('t');if(ds&&ds!==mapVal.date()){const t=d2t(ds);if(t!=null){S.t=Math.max(START,Math.min(END,t));need=true}}
    if(g('f')!=null&&g('f')!==(mapVal.f()||'1110')){g('f').split('').slice(0,4).forEach((c,i)=>{S.filt[i]=c==='1';$('#f'+i).checked=S.filt[i]});need=true;drawHist()}
    if(g('g')!=null&&g('g')!==(mapVal.g()||'11100')){const b=g('g').split('').map(c=>c==='1');[['cp','gcp'],['mv','gmv'],['rr','grr'],['rail','grail'],['sure','gsure']].forEach(([k,el],i)=>{if(b[i]!=null){S[k]=b[i];$('#'+el).checked=b[i]}});redrawNet=true;need=true}
    if((g('chap')||'')!==S.chap){S.chap=g('chap')||'';$('#chap').value=S.chap;need=true}
    if(g('speed')&&g('speed')!==$('#speed').value)CW.map.setSpeed(+g('speed'));
    if(g('follow')!=null&&g('follow')!==mapVal.follow()){const i=D.byUn[g('follow')];if(i!=null){S.follow=i;$('#ufind').value=UN(i)[0];need=true}}
    if((g('camp')||'')!==mapVal.camp()){if(!g('camp')){S.camp=null;$('#campsel').value=''}else{const i=CW.data.campaignIndex(g('camp'));if(i!=null){S.camp=i;$('#campsel').value=String(i);if(!g('view')&&!g('zoom')){const keep=S.t;showCampOnMap(i);if(ds)S.t=keep}}}need=true}
    if(g('zoom')&&ZOOMS[g('zoom')]&&g('zoom')!==mapVal.zoom()){$('#zoom').value=g('zoom');setVB(ZOOMS[g('zoom')])}
    else if(g('view')&&g('view')!==mapVal.view()){const[lo,la,k]=g('view').split(',').map(Number);if(isFinite(lo)&&isFinite(la))CW.map.flyTo(lo,la,k||1,{duration:0})}
    if(g('focus'))CW.map.focus(g('focus'));
    if(redrawNet)paintNet();if(need)update()};
  /* filters of table views: the search box (q, or q-<table> when a view has several) and every select with an id */
  const viewEls=v=>{const sec=document.getElementById('v-'+v);if(!sec||v==='map')return[];return[...sec.querySelectorAll('input[type=search][data-t],select[id]')].map(el=>[el.tagName==='SELECT'?el.id:(el.dataset.t===v?'q':'q-'+el.dataset.t),el])};
  const syncViewQ=v=>{for(const k of[...R.q.keys()])if(!GLOBALS.includes(k))R.q.delete(k);for(const[k,el]of viewEls(v))if(el.value)R.q.set(k,el.value)};
  const applyViewQ=(v,q)=>{for(const[k,el]of viewEls(v)){let want=q.get(k)||'';if(el.tagName==='SELECT'&&![...el.options].some(o=>o.value===want)){const d=[...el.options].find(o=>o.defaultSelected)||el.options[0];if(!d)continue;want=d.value}if(el.value!==want){el.value=want;if(el.value===want)el.dispatchEvent(new Event(el.tagName==='SELECT'?'change':'input'))}}};
  let viewT=0;
  const onViewInput=ev=>{if(!R.ready||R.applying)return;const sec=ev.target.closest('.view');if(!sec||sec.id==='v-map'||!ev.target.matches('input[type=search][data-t],select[id]'))return;clearTimeout(viewT);viewT=setTimeout(()=>{syncViewQ(CURTAB);write(false)},300)};
  const apply=()=>{R.applying=true;try{const{path,q}=R,seg=path.split('/'),head=seg[0],id=seg.slice(1).join('/');
      applyMapQ(q);
      let tab=null,detail=null;
      if(isTab(head))tab=head;else if(DETAILS.has(head)&&id){detail=[head,id];tab=q.get('tab')&&isTab(q.get('tab'))?q.get('tab'):(R.ready?CURTAB:'map')}
      const custom=R.routes.map(r=>[r,r.m(path)]).filter(x=>x[1]);
      if(!tab&&!detail&&!custom.length)tab='map';
      if(tab&&tab!==CURTAB)show(tab);else if(tab)CW._tabShown(tab,tab);
      if(tab){applyViewQ(tab,q);if(tab==='govs')loadGov().then(()=>{R.applying=true;try{applyViewQ(tab,R.q)}finally{R.applying=false}});if((tab==='cmds'||tab==='people'))loadOrg().then(()=>{R.applying=true;try{applyViewQ(tab,R.q)}finally{R.applying=false}})}
      if(detail){const[k,i]=detail;if(k==='event'&&CURTAB==='map'){const n=D.byEv[i];if(n!=null&&S.pick!==n){closeDrawer();pickEv(n)}}else openRec(KIND[k]||k,i)}
      else{closeDrawer();if(S.pick!=null&&!custom.length)unpick()}
      for(const[r,params]of custom){try{r.fn(params,new URLSearchParams(q),current())}catch(e){console.error('route '+r.pat,e)}}
    }finally{R.applying=false}
    CW.emit('route',current())};
  const fromLocation=()=>{if(location.hash===R.last&&R.ready)return;R.last=location.hash;const p=parse(location.hash);R.path=p.path;R.q=p.q;const canon=fmtH(p.path,p.q);if(location.hash&&location.hash!=='#'&&canon!==location.hash&&/^#[a-z]+(\?|$)/.test(location.hash)&&ALIAS[location.hash.slice(1).split('?')[0]]){R.last=canon;history.replaceState(null,'',canon)}apply()};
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
  CW._detailOpened=(kind,id)=>{if(R.applying)return;const path=(kind==='camp'?'campaign':kind)+'/'+id;if(R.path===path)return;R.path=path;if(CURTAB!=='map')R.q.set('tab',CURTAB);else R.q.delete('tab');write(true)};
  CW._detailClosed=which=>{CW.emit('detailclose',which);if(R.applying)return;const head=R.path.split('/')[0];if(!DETAILS.has(head))return;
    if(which==='drawer'&&head==='event'&&CURTAB==='map')return;
    R.path=CURTAB==='map'&&S.pick!=null&&EV(S.pick)?'event/'+EV(S.pick)[0]:CURTAB;R.q.delete('tab');write(false)};
  const TABR={};
  CW._tabShown=(v,prev)=>{const r=TABR[v];if(r){if(!r.done&&D){r.done=true;try{r.render(r.el,CW)}catch(e){console.error('tab '+v,e)}}if(r.onShow)try{r.onShow(r.el,CW)}catch(e){console.error(e)}}
    if(v!==prev)CW.emit('tab',v,prev);if(R.applying)return;const head=R.path.split('/')[0],drawerOpen=$('#drawer').classList.contains('on');
    if(DETAILS.has(head)&&drawerOpen&&head!=='event'){if(v!=='map')R.q.set('tab',v);else R.q.delete('tab')}else{R.path=v;R.q.delete('tab')}
    if(v!==prev){syncViewQ(v);write(true)}};
  CW._dayChanged=t=>{if(BUS.has('date'))CW.emit('date',t2iso(t),{t,playing:S.playing})};

  /* ---------- tabs ---------- */
  CW.registerTab=(id,label,render,opts={})=>{if(document.getElementById('v-'+id))throw new Error('tab exists: '+id);
    const b=document.createElement('button');b.dataset.v=id;b.textContent=label;b.onclick=()=>show(id);
    const nav=$('#tabs'),before=opts.before&&nav.querySelector(`button[data-v="${CSS.escape(opts.before)}"]`);nav.insertBefore(b,before||nav.querySelector('.cw-slot')||null);
    const sec=document.createElement('section');sec.className='view';sec.id='v-'+id;document.querySelector('main').appendChild(sec);
    TABR[id]={el:sec,render:render||(()=>{}),onShow:opts.onShow,done:false};
    if(R.ready&&R.path.split('/')[0]===id)show(id);
    return sec};
  CW.showTab=id=>show(id);
  CW.currentTab=()=>CURTAB;

  /* ---------- UI slots ---------- */
  CW.ui={cite:pages,
    slots:()=>[...document.querySelectorAll('.cw-slot')].map(e=>e.dataset.slot),
    slot:name=>document.querySelector(`.cw-slot[data-slot="${CSS.escape(name)}"]`),
    add(name,content,opts={}){const s=CW.ui.slot(name);if(!s)throw new Error('no UI slot '+name);let el;
      if(typeof content==='string'){el=document.createElement(opts.tag||'div');el.innerHTML=content}else el=content;
      if(opts.id)el.id=opts.id;el.dataset.order=opts.order??0;
      const after=[...s.children].find(c=>+(c.dataset.order||0)>+el.dataset.order);s.insertBefore(el,after||null);return el},
    remove:el=>el&&el.remove(),
    drawer:{open(html,{title}={}){$('#dbody').innerHTML=(title?`<h2>${esc(title)}</h2>`:'')+(typeof html==='string'?html:'');if(typeof html!=='string'&&html)$('#dbody').appendChild(html);$('#drawer').classList.add('on');$('#drawer').scrollTop=0;return $('#dbody')},close:()=>closeDrawer(),body:()=>$('#dbody'),isOpen:()=>$('#drawer').classList.contains('on')},
    panel:{open(html){const p=$('#panel');p.hidden=false;p.innerHTML=html;return p},close:()=>unpick(),el:()=>$('#panel')}
  };

  /* ---------- theme ---------- */
  CW._recolor=()=>{colors();paintNet();draw();drawHist();ticker();mvLegend.last=null;CW.emit('theme',CW.theme.get())};
  CW.theme={
    get:()=>document.documentElement.dataset.theme||'auto',
    effective:()=>{const t=document.documentElement.dataset.theme;return t||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light')},
    set(t){if(t==='light'||t==='dark')document.documentElement.dataset.theme=t;else delete document.documentElement.dataset.theme;try{t==='light'||t==='dark'?localStorage.setItem('cw-theme',t):localStorage.removeItem('cw-theme')}catch(e){}if(D)CW._recolor()},
    color:name=>{const p=document.createElement('span');p.style.color=`var(--${name.replace(/^--/,'')})`;document.body.appendChild(p);const c=getComputedStyle(p).color;p.remove();return c},
    colors:()=>COL,
    refresh:()=>CW._recolor()
  };

  /* ---------- map ---------- */
  const FR={state:{}};let dayIso='',dayT=NaN;
  FR.project=ll=>{const p=proj(ll);return p?[(p[0]-VB[0])*K,(p[1]-VB[1])*K]:null};
  FR.toScreen=p=>[(p[0]-VB[0])*K,(p[1]-VB[1])*K];
  FR.label=(text,ll,o={})=>{const p=Array.isArray(ll)&&ll.length===2&&o.raw?ll:proj(ll);if(!p)return false;return lab(text,p,o.r??3,o.color||COL.ink,o.size||13)};
  FR.reserve=box=>{if(lbHit(...box))return false;LBOX.push(box);return true};
  FR.collides=box=>lbHit(...box);
  FR.addHit=h=>{HITS.push(h)};
  CW._frame=()=>{FR.k=K;FR.x0=VB[0];FR.y0=VB[1];FR.viewBox=VB;FR.width=W;FR.height=H;FR.dpr=DPR;FR.colors=COL;FR.radiusScale=RZ;
    const d=Math.floor(S.t);if(d!==dayT){dayT=d;dayIso=t2iso(d)}const st=FR.state;st.t=S.t;st.date=dayIso;st.playing=S.playing;st.camp=S.camp;st.campaignId=S.camp!=null?D.camps[S.camp][0]:null;st.follow=S.follow;st.pick=S.pick;st.filters=S.filt;st.chap=S.chap;st.fade=S.fade;return FR};
  const fitVB=(cx,cy,w)=>{const h=w*610/975;return[cx-w/2,cy-h/2,w,h]};
  let rq=0;
  CW.map={
    addLayer(name,fn,opts={}){LAYERS=LAYERS.filter(l=>l.name!==name);const l={name,fn,z:opts.zIndex??45,on:opts.enabled!==false};LAYERS.push(l);LAYERS.sort((a,b)=>a.z-b.z);CW.map.redraw();
      return{remove:()=>CW.map.removeLayer(name),setEnabled:b=>{l.on=!!b;CW.map.redraw()},get enabled(){return l.on}}},
    removeLayer(name){LAYERS=LAYERS.filter(l=>l.name!==name);CW.map.redraw()},
    layers:()=>LAYERS.map(l=>({name:l.name,zIndex:l.z,enabled:l.on})),
    redraw(){if(S.playing||rq)return;rq=requestAnimationFrame(()=>{rq=0;draw()})},
    setDate(iso){const t=typeof iso==='number'?iso:d2t(iso instanceof Date?iso.toISOString().slice(0,10):iso);if(t==null)throw new Error('bad date '+iso);setT(t)},
    getDate:()=>t2iso(S.t),
    getTime:()=>S.t,
    range:()=>({start:t2iso(START),end:t2iso(END)}),
    onDateChange:fn=>CW.on('date',fn),
    play(){if(!S.playing)play(true)},pause(){if(S.playing)play(false)},toggle(){play(!S.playing)},isPlaying:()=>S.playing,
    setSpeed(n){const sel=$('#speed');if(![...sel.options].some(o=>o.value===String(n))){const o=document.createElement('option');o.value=String(n);o.textContent=n+' days/sec';sel.appendChild(o)}sel.value=String(n);CW._mapStateChanged()},
    getSpeed:()=>+$('#speed').value,
    flyTo(lon,lat,k=4,opts={}){const p=proj([lon,lat]);if(!p)return false;tweenVB(fitVB(p[0],p[1],975/Math.max(.5,k)),opts.duration??750);return true},
    fitBounds(b,opts={}){const ps=[b[0],b[1],[b[0][0],b[1][1]],[b[1][0],b[0][1]]].map(c=>proj(c)).filter(Boolean);if(!ps.length)return false;const pad=opts.padding??1.2;
      let x0=Math.min(...ps.map(p=>p[0])),x1=Math.max(...ps.map(p=>p[0])),y0=Math.min(...ps.map(p=>p[1])),y1=Math.max(...ps.map(p=>p[1]));let w=Math.max(40,(x1-x0)*pad),h=Math.max(25,(y1-y0)*pad);if(w/h<975/610)w=h*975/610;tweenVB(fitVB((x0+x1)/2,(y0+y1)/2,w),opts.duration??750);return true},
    resetView(){$('#zoom').value='all';tweenVB(ZOOMS.all)},
    getView(){const c=proj.invert([VB[0]+VB[2]/2,VB[1]+VB[3]/2]);return{lon:c&&c[0],lat:c&&c[1],k:ZK(),viewBox:VB.slice()}},
    project:ll=>FR.project(ll),
    projectRaw:ll=>proj(ll),
    invert:xy=>proj.invert([xy[0]/K+VB[0],xy[1]/K+VB[1]]),
    focus(spec){spec=String(spec);const m=spec.match(/^(?:(event|unit|campaign|camp)\/)?(.+)$/),type=m[1],id=m[2];
      if(/^-?[\d.]+,-?[\d.]+(,[\d.]+)?$/.test(spec)){const[lo,la,k]=spec.split(',').map(Number);return CW.map.flyTo(lo,la,k||6)}
      if(type==='event'||(!type&&D.byEv[id]!=null)){const i=D.byEv[id];if(i==null)return false;show('map');pickEv(i);const o=EVX[i];if(o)CW.map.flyTo(o.lon,o.lat,Math.max(ZK(),5));return true}
      if(type==='unit'||(!type&&D.byUn[id]!=null)){const i=D.byUn[id];if(i==null)return false;followUnit(i);return true}
      const ci=CW.data.campaignIndex(id);if(ci!=null){showCampOnMap(ci);return true}return false},
    follow(id){if(id==null){S.follow=null;$('#ufind').value='';draw();CW._mapStateChanged();return}const i=D.byUn[id];if(i!=null)followUnit(i)},
    showCampaign(id){const i=CW.data.campaignIndex(id);if(i!=null)showCampOnMap(i)},
    pickEvent(id){const i=D.byEv[id];if(i!=null){show('map');pickEv(i)}},
    get state(){return CW._frame().state},
    get canvas(){return cv},get container(){return document.getElementById('mapbox')}
  };

  /* ---------- modules ---------- */
  CW.loadModules=(url='modules/manifest.json')=>fetch(url,{cache:'no-cache'}).then(r=>r.ok?r.json():{modules:[]}).catch(()=>({modules:[]})).then(man=>{
    const base=url.replace(/[^/]*$/,''),v=man.version?'?v='+encodeURIComponent(man.version):'';const jobs=[];
    const q=n=>v?v+'&r='+n:'?r='+n;
    for(const f of man.modules||[]){if(/\.css$/.test(f)){const add=n=>{const l=document.createElement('link');l.rel='stylesheet';l.href=base+f+(n?q(n):v);if(n<3)l.onerror=()=>{l.remove();setTimeout(()=>add(n+1),250*(n+1))};document.head.appendChild(l)};add(0)}
      else if(/\.m?js$/.test(f))jobs.push(new Promise(res=>{const add=n=>{const s=document.createElement('script');s.src=base+f+(n?q(n):v);s.async=false;s.onload=res;s.onerror=()=>{s.remove();if(n<3)setTimeout(()=>add(n+1),250*(n+1));else{console.error('module failed to load: '+f);res()}};document.body.appendChild(s)};add(0)}))}
    return Promise.all(jobs)}).then(()=>{CW.modulesLoaded=true;modsRes()});

  /* ---------- start-up (called by init once core data is loaded) ---------- */
  CW._init=()=>{document.getElementById('v-map').addEventListener('change',()=>CW._mapStateChanged());
    document.querySelector('main').addEventListener('input',onViewInput);document.querySelector('main').addEventListener('change',onViewInput);
    Promise.race([modsDone,new Promise(r=>setTimeout(r,4000))]).then(()=>{
      for(const id in TABR)if(TABR[id].el.classList.contains('on')&&!TABR[id].done){TABR[id].done=true;TABR[id].render(TABR[id].el,CW)}
      if(!location.hash||location.hash==='#')history.replaceState(null,'',location.pathname+location.search+'#home');
      fromLocation();R.ready=true;syncMapQ();if(CURTAB!=='map'&&!R.path.includes('/'))syncViewQ(CURTAB);write(false);
      window.addEventListener('hashchange',fromLocation);window.addEventListener('popstate',fromLocation);
      CW.isReady=true;readyRes(CW);CW.emit('ready',CW)})};
  return CW})();
