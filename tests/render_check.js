// Render check: every frame, with and without land estimates. Fails if any state covers more than 8 % of the globe
// (a wrongly wound ring) or if open-ocean probe points land on a state or texture. Serve web/model on :8766 first:
// (cd web/model && python3 -m http.server 8766) & node tests/render_check.js   (D3=path to d3.min.js if offline)
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.route('**/d3.min.js',r=>r.fulfill({path:process.env.D3||'/tmp/d3pkg/package/dist/d3.min.js',contentType:'text/javascript'}));await p.route('**fonts**',r=>r.abort());
await p.goto('http://localhost:8766/index.html');await p.waitForTimeout(2500);
const n=await p.$eval('#slider',el=>+el.max);let fails=0;
for(const show of [3,2]){await p.selectOption('#show',String(show));
for(let i=0;i<=n;i++){
  await p.$eval('#slider',(el,v)=>{el.value=v;el.dispatchEvent(new Event('input'))},i);await p.waitForTimeout(600);
  const r=await p.evaluate(()=>{
    const st=[...document.querySelectorAll('#map path.st')].map(e=>d3.select(e).datum());
    const big=st.filter(f=>d3.geoArea(f)/(4*Math.PI)>0.08).map(f=>f.properties.name);
    // ocean probes: the map must show sea, not a state, at points in open ocean
    const probes=[[-140,0],[-30,-30],[80,-30],[-150,-40],[-35,25],[170,20],[60,-55]];
    const svg=document.getElementById('map').getBoundingClientRect(),fg=document.getElementById('fig'),proj=d3.geoEqualEarth().fitExtent([[8,8],[fg.clientWidth-8,fg.clientHeight-8]],{type:'Sphere'});
    const hit=probes.map(([lo,la])=>{const [x,y]=proj([lo,la]);const el=document.elementFromPoint(svg.left+x,svg.top+y);
      return el&&el.closest('#map')&&(el.classList.contains('st')||(el.getAttribute('fill')||'').startsWith('url'))?`${lo},${la}`:null}).filter(Boolean);
    return {big,hit}});
  const yr=await p.textContent('#yr');
  if(r.big.length||r.hit.length){fails++;console.log('FAIL',show,yr,JSON.stringify(r))}
  
}}
console.log('fails',fails,'errors',errs);process.exitCode=fails||errs.length?1:0;await b.close();})();
