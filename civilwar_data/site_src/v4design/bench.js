<script>
setTimeout(()=>{const out=[];const run=(lbl,fn)=>{S.t=(Date.UTC(1863,4,1)-T0)/DAY;fn&&fn();draw();const t0=performance.now();let n=0;while(n<120){S.t+=7/60;update(true);n++}out.push(lbl+'='+((performance.now()-t0)/n).toFixed(1)+'ms')};
run('default');run('rail',()=>{S.rail=true});run('allcamps',()=>{S.cp=true});
const pre=document.createElement('pre');pre.id='bench';pre.textContent=out.join(' ');document.body.appendChild(pre)},9000);
</script>
