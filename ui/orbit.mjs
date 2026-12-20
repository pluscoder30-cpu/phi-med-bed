// The original console owns the data, terminal, command editor and all transports.
const id = key => document.getElementById(key);
const panel = key => id('panel-' + key);
const scroll = document.querySelector('.panels-scroll');
for (const name of ['coherence','gates']) {
  const p = panel(name);
  id('stack').append(p);
  const more = document.createElement('details');
  more.innerHTML = '<summary>Source &amp; definitions</summary>';
  more.append(...p.querySelectorAll('.panel-note,.verdict-line'));
  p.append(more);
}
for (const name of ['session','sessionmap','ears','sniffer','anatomy','field','register','drive','chain','battery','calibration','manual']) {
  if (panel(name)) scroll.append(panel(name));
}
const fields = document.querySelectorAll('[data-read]');
function mirror() {
  for (const f of fields) f.textContent = id('sess-' + f.dataset.read).textContent;
  id('flags').classList.toggle('alert',id('sess-quarantine').textContent === 'QUARANTINED' ||
    id('sess-refusal').textContent !== '—');
}
new MutationObserver(mirror).observe(id('session-kv'),{childList:true,subtree:true});
mirror();
const links = [...id('sections').children];
function indicate() {
  const top = scroll.getBoundingClientRect().top + 32;
  let active = links.filter(a => id(a.hash.slice(1)).getBoundingClientRect().top <= top).pop() || links[0];
  if (scroll.scrollTop + scroll.clientHeight >= scroll.scrollHeight - 2) active = links.at(-1);
  links.forEach(a => a === active ? a.setAttribute('aria-current','location') : a.removeAttribute('aria-current'));
}
scroll.addEventListener('scroll', indicate, {passive:true});
indicate();
function expand(on) {
  document.body.classList.toggle('expanded',on);
  id('expand').textContent = on ? 'Restore ↙' : 'Expand ↗';
  id('expand').setAttribute('aria-expanded', String(on));
}
id('expand').onclick = () => expand(!document.body.classList.contains('expanded'));
document.addEventListener('keydown', e => {if(e.key === 'Escape') expand(false)});
for (const a of document.querySelectorAll('a[href^="#panel-"]')) {
  a.onclick = e => {
    e.preventDefault();
    expand(false);
    const target = id(a.hash.slice(1));
    if (!target) return;
    target.tabIndex = -1;
    target.focus({preventScroll:true});
    target.scrollIntoView({block:'start'});
  };
}
const plate = id('anatomy-canvas');
const zoom = document.createElement('div');
zoom.className = 'zoom';
for (const [label,deltaY] of [['− Zoom out',200],['Fit',0],['+ Zoom in',-200]]) {
  const button = document.createElement('button');
  button.textContent = label;
  button.onclick = () => {
    const r = plate.getBoundingClientRect();
    plate.dispatchEvent(deltaY ? new WheelEvent('wheel',{deltaY,clientX:r.left+r.width/2,clientY:r.top+r.height/2}) : new MouseEvent('dblclick'));
  };
  zoom.append(button);
}
plate.parentNode.before(zoom);
plate.addEventListener('pointerdown', e => {
  if(e.pointerType === 'touch') plate.dispatchEvent(new PointerEvent('pointermove',{clientX:e.clientX,clientY:e.clientY}));
});

// Decorative, unitless contour model. No clinical data or inferred readings.
const canvas = id('portrait'), ctx = canvas.getContext('2d');
const {sin,cos,PI} = Math, tau = PI*2;
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let angle = 0, spin = false, orbit = true, drag, prior = 0, frame = 0, visible = true;
const shapes = [];
// Sections specified as height from crown, lateral offset, width radius, depth, forward offset.
function contour(knots,side=1,step=5) {
  const segments=knots[0][2]<=5 && knots[0][0]>400?10:48;
  const rows=[];
  for(let i=1;i<knots.length;i++) {
    const a=knots[i-1], b=knots[i], count=Math.ceil((b[0]-a[0])/step);
    for(let j=0;j<count;j++){
      const [y,x,w,d,z=0] = a.map((v,k)=>v+(b[k]-v)*j/count);
      const row=[];
      for(let n=0;n<segments;n++){
        const t=tau*n/segments;
        row.push([side*x+w*sin(t),y-500,z+d*cos(t)]);
      }
      rows.push(row);
    }
  }
  shapes.push(rows);
}
contour([[0,0,5,7,0],[5,0,23,28,0],[18,0,37,45,0],[40,0,44,54,0],[67,0,43,54,2],[82,0,40,50,7],[101,0,35,39,12],[120,0,22,28,15],[125,0,12,18,17]],1,3);
contour([[95,0,27,29,0],[136,0,30,33,0],[151,0,54,41,0],[167,0,93,50,0],[194,0,105,61,0],[229,0,99,71,3],[255,0,91,68,0],[300,0,83,59,0],[340,0,70,52,0],[374,0,72,55,0],[412,0,87,64,0],[454,0,91,65,0],[481,0,78,52,0],[505,0,34,25,0]]);
for(const s of [-1,1]){
  contour([[161,93,8,12,0],[174,101,23,25,0],[201,110,30,34,0],[229,117,27,30,0],[255,124,24,29,0],[286,131,23,25,0],[322,140,17,21,-5],[344,146,21,25,0],[368,154,21,21,4],[408,169,14,15,8],[444,180,11,12,13],[466,185,17,10,14],[486,190,17,9,15],[500,194,14,7,16]],s,4);
  for(let i=-2;i<2;i++) contour([[486,194+i*8,4,5,16],[524-Math.abs(i)*4,201+i*9,3.5,4,18],[551-Math.abs(i)*9,203+i*9,2,3,21]],s,4);
  contour([[464,172,5,6,16],[501,162,3,4,23]],s);
  contour([[426,46,40,54,-3],[465,49,47,64,-3],[519,53,45,61,0],[575,56,39,52,3],[634,60,29,37,6],[666,61,26,33,6],[696,62,25,30,6],[724,63,30,38,-2],[762,65,32,42,-9],[808,67,26,31,-8],[881,70,16,22,-4],[927,72,15,18,0],[951,74,18,27,4],[976,78,23,56,29],[991,81,25,65,31],[1000,81,22,57,30]],s);
}
function draw() {
  const w=canvas.clientWidth,h=canvas.clientHeight,dpr=Math.min(devicePixelRatio,2);
  if(!w||!h)return;
  canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);
  ctx.scale(dpr,dpr);ctx.translate(w/2,h/2-12);
  const k=Math.min((h-85)/1000,w/665);
  ctx.scale(k,k);
  const stroke=(color,width=1)=>{ctx.strokeStyle=color;ctx.lineWidth=width/k;ctx.stroke()};
  const ellipse=(x,y,rx,ry,tilt,color,line=1,start=0,end=tau)=>{
    ctx.beginPath();ctx.ellipse(x,y,rx,ry,tilt,start,end);stroke(color,line);
  };
  const mark=(x,y,r,color)=>{ctx.beginPath();ctx.arc(x,y,r,0,tau);ctx.fillStyle=color;ctx.fill()};
  for(let i=0;i<180;i++){
    ctx.rotate(tau/180);
    ctx.beginPath();ctx.moveTo(0,428);ctx.lineTo(0,i%5?434:445);stroke(i%5?'#d4a84347':'#f5d77a99');
  }
  for(const r of [270,360,419,475])ellipse(0,0,r,r,0,'#d4a84329',.8);
  for(let i=0;i<4;i++)ellipse(0,0,456,456,0,'#f5d77a82',1.6,i*PI/2+.23,i*PI/2+.93);
  for(let i=-24;i<=24;i++){
    const x=Math.min(650,w/k/2-28);
    for (const s of [-1,1]){
      ctx.beginPath();ctx.moveTo(s*x,i*19);ctx.lineTo(s*(x-(i%4?6:17)),i*19);stroke('#d4a84355');
    }
  }
  function orbits(back) {
    if(!orbit)return;
    for (const [y,r,tilt] of [[-166,340,-.28],[0,520,.24],[165,362,-.29]]){
      const a=back?PI:0;
      for(let i=-2;i<=2;i++)ellipse(0,y,r+i*9,r*.2+i*5,tilt,i?'#ffbc5638':'#ffcc79db',i?.65:1.25,a,a+PI);
      const t=a+PI*.26;
      const x=r*cos(t),z=r*.2*sin(t);
      ctx.shadowColor='#ffab2f';ctx.shadowBlur=14;
      mark(x*cos(tilt)-z*sin(tilt),y+x*sin(tilt)+z*cos(tilt),5,'#fff0ac');
      ctx.shadowBlur=0;
    }
  }
  orbits(true);
  const c=cos(angle),s=sin(angle);
  ctx.globalCompositeOperation='lighter';
  for(const shape of shapes){
    const rowCount=shape[0].length;
    const rows=shape.map(row=>row.map(([x,y,z])=>[x*c+z*s,y,z*c-x*s]));
    for (const [index,row] of rows.entries()){
      ctx.beginPath();
      for(const [x,y] of row)ctx.lineTo(x,y);
      ctx.closePath(); stroke('#d4a84385',.68);
      for(let i=index%2;i<rowCount;i+=4)mark(row[i][0],row[i][1],1.25,'#f5d77a99');
    }
    for(let i=0;i<rowCount;i+=2){
      ctx.beginPath();
      for(const row of rows)ctx.lineTo(row[i][0],row[i][1]);
      stroke('#a88d3066',.65);
    }
  }
  ctx.globalCompositeOperation='source-over';
  orbits(false);
  id('angle').textContent=String((Math.round(angle*180/PI)%360+360)%360).padStart(3,'0')+'°';
}
function tick(t){
  frame=0;
  if(!spin||!visible)return;
  if(t-prior>=50){angle+=Math.min(100,t-prior)*.00038;prior=t;draw()}
  frame=requestAnimationFrame(tick);
}
function spinning(on){
  spin=on;
  id('rotate').setAttribute('aria-pressed',String(on));
  id('rotate').textContent=on?'Ⅱ Pause':'↻ Rotate';
  if(on&&!frame)frame=requestAnimationFrame(tick);
}
id('rotate').onclick=()=>spinning(!spin);
id('rings').onclick=()=>{orbit=!orbit;id('rings').setAttribute('aria-pressed',String(orbit));draw()};
id('reset').onclick=()=>{spinning(false);angle=0;draw()};
id('motion-toggle').addEventListener('click',()=>spinning(false));
reduced.addEventListener('change',()=>spinning(false));
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);spinning(false);drag=[e.clientX,angle]};
canvas.onpointermove=e=>{if(drag){angle=drag[1]+(e.clientX-drag[0])*.012;draw()}};
canvas.onlostpointercapture=()=>{drag=null};
canvas.onkeydown=e=>{if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();spinning(false);angle+=(e.key==='ArrowLeft'?-1:1)*PI/12;draw()}};
new ResizeObserver(draw).observe(canvas);
new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;if(visible)spinning(spin)}).observe(canvas);

// Jump to an existing panel without creating a second copy of its data.
const dialog = id('finder'), search = dialog.querySelector('input');
const destinations = [panel('overview'), ...scroll.querySelectorAll('.panel[id^="panel-"]'), id('terminal')];
function filterPanels() {
  const results = id('matches');
  results.replaceChildren();
  for (const target of destinations) {
    const label = target.querySelector('.panel-title')?.textContent ||
      (target === panel('overview') ? 'OVERVIEW' : 'TERMINAL');
    if (!(label+' '+target.id).toLowerCase().includes(search.value.trim().toLowerCase())) continue;
    const item = document.createElement('button');
    item.textContent = label;
    item.onclick = () => {
      dialog.close();
      expand(false);
      if (target === id('terminal')) {
        (target.querySelector('textarea') || target).focus();
      } else {
        target.tabIndex = -1;
        target.focus({preventScroll:true});
        target.scrollIntoView({block:'start'});
      }
    };
    results.append(item);
  }
  if (!results.childElementCount) results.textContent = 'No matching panels';
}
id('jump').onclick = () => {
  search.value='';
  filterPanels();
  dialog.showModal();
  search.focus();
};
search.oninput = filterPanels;
search.onkeydown = e => {
  if(e.key==='Enter') {e.preventDefault();id('matches').querySelector('button')?.click()}
};
document.addEventListener('keydown',e=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='k'&&!e.target.closest('#terminal')){
    e.preventDefault();
    id('jump').click();
  }
});
