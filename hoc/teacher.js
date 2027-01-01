// Cô giáo: đi lại, viết bảng, vẽ hình từng nét, chỉ và khoanh chỗ quan trọng.
// Mọi toạ độ tính theo điểm ảnh trong khung #room.
const CO=(()=>{
const $=id=>document.getElementById(id),room=$('room'),fx=$('fx'),still=matchMedia('(prefers-reduced-motion:reduce)');
const wait=ms=>new Promise(r=>setTimeout(r,ms)),frame=()=>new Promise(r=>requestAnimationFrame(r)),cl=(v,a,b)=>Math.max(a,Math.min(Math.max(a,b),v));
fx.innerHTML=`<path id="khoanh"/><g id="than"><ellipse cx="0" cy="2" rx="44" ry="6" fill="#0004"/>
<g id="bong">
 <path d="M-31-250Q-34-296 0-298 34-296 31-250 32-200 38-178H-38Q-32-200-31-250" fill="#2a1b18"/>
 <g id="chan1"><path d="M-9-118-11-8" stroke="#d9d3ea" stroke-width="21"/><path d="M-17-5H2" stroke="#8d3b32" stroke-width="9"/></g>
 <g id="chan2"><path d="M9-118 10-8" stroke="#f7f4ff" stroke-width="21"/><path d="M4-5H24" stroke="#8d3b32" stroke-width="9"/></g>
 <path id="ta" fill="#c9455b"/>
 <path id="tay2" fill="none" stroke="#b23a50" stroke-width="15"/><circle id="ban2" r="8" fill="#f2bd98"/>
 <path d="M-29-196Q-27-210-10-212H10Q27-210 29-196L21-138 25-104H-25L-21-138Z" fill="#dd5a70"/><path d="M-29-196-21-138-25-104H-12L-10-150Z" fill="#c9455b"/>
 <path d="M-8-226H8V-210Q0-203-8-210Z" fill="#dca27f"/><path d="M-10-215Q0-206 10-215L11-208Q0-200-11-208Z" fill="#fff"/>
 <g id="dau"><path d="M-25-256Q-25-284 0-285 25-284 25-256 24-226 0-221-24-226-25-256" fill="#f2bd98"/>
  <path d="M-27-250Q-30-292 2-293 30-291 27-250 21-262 15-272 0-258-27-250" fill="#3a2622"/>
  <g id="mat"><circle cx="-10" cy="-250" r="2.8"/><circle cx="12" cy="-250" r="2.8"/></g>
  <g fill="none" stroke="#7d2f28" stroke-width="2"><circle cx="-10" cy="-250" r="8.5"/><circle cx="12" cy="-250" r="8.5"/><path d="M-1.5-250h5"/></g>
  <path id="may" d="M-16-263Q-10-266-4-263M6-263Q12-266 18-263" fill="none" stroke="#3a2622" stroke-width="2"/>
  <ellipse id="mieng" cx="1" cy="-233" rx="5" fill="#a63a3a"/><path id="cuoi" d="M-7-236Q1-228 9-236" fill="none" stroke="#a63a3a" stroke-width="2.6"/></g>
 <path id="tay1" fill="none" stroke="#dd5a70" stroke-width="15"/><circle id="ban1" r="8" fill="#f2bd98"/>
</g></g><path id="que"/><circle id="dau-que" r="5"/>`;
const P={};for(const e of fx.querySelectorAll('[id]'))P[e.id]=e;
let W=0,H=0,s=1,x=null,tx=0,face=-1,aim=null,pha=0,di=0,noi=false,mood='',moodEnd=0,last=0,h1=[40,-150],h2=[-34,-120];
const rel=(a,b)=>{const r=room.getBoundingClientRect();return{x:a-r.left,y:b-r.top}};
const small=()=>W<640;
function size(){const r=room.getBoundingClientRect();W=r.width;H=r.height;s=small()?.5:cl(W/1000,.72,1);if(x===null)x=tx=W-80*s;tx=cl(tx,50*s,W-50*s)}
const ro=new ResizeObserver(size);ro.observe(room);size();

// ---------- chuyển động từng khung hình ----------
function tick(t){
  requestAnimationFrame(tick);t/=1000;const dt=Math.min(.05,t-last);last=t;
  const v=cl((tx-x)*5,-430,430);x=still.matches?tx:x+v*dt;const w=Math.abs(v)>22&&!still.matches;
  di+=((w?1:0)-di)*Math.min(1,dt*9);pha+=Math.abs(v)*dt*.042/s;
  const m=t*1000<moodEnd?mood:'',a=aim?.();
  if(a){if(Math.abs(a.x-x)>14)face=a.x>x?1:-1}else if(w)face=v>0?1:-1;
  const vai=[24,-192];let g1,g2=[-36+Math.sin(pha)*16*di,-122+(noi?Math.sin(t*2.6)*9:0)];
  if(a){const dx=(a.x-x)*face/s-vai[0],dy=(a.y-H+8)/s-vai[1],d=Math.hypot(dx,dy)||1,k=Math.min(76,d)/d;g1=[vai[0]+dx*k,vai[1]+dy*k]}
  else if(m==='cheer'){g1=[52,-268+Math.sin(t*14)*7];g2=[-52,-268-Math.sin(t*14)*7]}
  else if(m==='wave')g1=[60+Math.sin(t*10)*14,-252];
  else if(m==='ask')g1=[16,-214];
  else if(noi)g1=[62+Math.sin(t*2.1)*12,-160+Math.sin(t*3.3)*16];
  else g1=[36-Math.sin(pha)*16*di,-122];
  const k=still.matches?1:Math.min(1,dt*13);for(const i of[0,1]){h1[i]+=(g1[i]-h1[i])*k;h2[i]+=(g2[i]-h2[i])*k}
  const bob=-Math.abs(Math.sin(pha))*5*di-(m==='cheer'?Math.abs(Math.sin(t*7))*16:0),big=m==='wave'?1.1:1;
  P.than.setAttribute('transform',`translate(${x} ${H-8}) scale(${face*s*big} ${s*big})`);
  P.bong.setAttribute('transform',`translate(0 ${bob}) rotate(${di*3})`);
  const q=Math.sin(pha)*20*di;P.chan1.setAttribute('transform',`rotate(${q} -9 -116)`);P.chan2.setAttribute('transform',`rotate(${-q} 9 -116)`);
  P.ta.setAttribute('d',`M-25-108H25L${27+q*.5}-34Q${2+q*.4}-26 ${-27+q*.5}-34Z`);
  const tay=(p,b,o,h,c)=>{p.setAttribute('d',`M${o}Q${(o[0]+h[0])/2+c} ${(o[1]+h[1])/2+13} ${h}`);b.setAttribute('cx',h[0]);b.setAttribute('cy',h[1])};
  tay(P.tay1,P.ban1,vai,h1,6);tay(P.tay2,P.ban2,[-24,-192],h2,-8);
  P.dau.setAttribute('transform',`rotate(${m==='ask'?9:noi?Math.sin(t*2.3)*3:Math.sin(t)*1.2} 0 -222)`);
  const ex=a?2.4:0,ey=a?cl((a.y-(H-250*s))/90,-2.4,2.4):0;P.mat.setAttribute('transform',t%3.7<.13?'translate(0 -225) scale(1 .1)':`translate(${ex} ${ey})`);
  P.may.setAttribute('transform',`translate(0 ${m==='ask'||m==='wave'?-3:0})`);
  P.mieng.setAttribute('ry',noi?1.5+Math.abs(Math.sin(t*11)+.6*Math.sin(t*17))*3:0);P.cuoi.style.display=noi?'none':'';
  if(a){const hx=x+face*h1[0]*s*big,hy=H-8+(h1[1]+bob)*s*big,far=Math.hypot(a.x-hx,a.y-hy)>230;
    P.que.setAttribute('d',`M${hx} ${hy}L${a.x} ${a.y}`);P.que.setAttribute('class',far?'xa':'');P['dau-que'].setAttribute('cx',a.x);P['dau-que'].setAttribute('cy',a.y)}
  P.que.style.display=P['dau-que'].style.display=a?'':'none';
}
requestAnimationFrame(tick);

// ---------- chỗ đứng ----------
function zone(){const f=$('fig'),l=$('lines');if(small()||!l)return[45*s,W-45*s];
  const a=rel(l.getBoundingClientRect().right,0).x+62*s,b=f?rel(f.getBoundingClientRect().left,0).x-62*s:W-62*s;return b>a?[a,b]:[(a+b)/2,(a+b)/2]}
const stand=(p,near)=>{const z=zone();if(small())return cl(p.x-70*s,z[0],z[1]);
  return near==='write'?cl(p.x+88*s,60*s,Math.max(z[1],z[0])):near==='draw'?cl(p.x-92*s,z[0],W-60*s):$('fig')?cl(p.x,z[0],z[1]):cl(p.x+125*s,z[0]-60*s,z[1])};
function stroll(){clear();const z=zone();tx=z[0]+(z[1]-z[0])*Math.random()}

// ---------- viết bảng ----------
async function write(p,alive){
  if(still.matches)return;
  const cs=[],walk=n=>{for(const c of[...n.childNodes]){if(c.nodeType===3){const f=document.createDocumentFragment();for(const ch of c.data){const e=document.createElement('span');e.textContent=ch;e.className='cho';f.append(e);if(ch.trim())cs.push(e)}c.replaceWith(f)}else walk(c)}};
  walk(p);if(!cs.length)return;let i=0;
  const tip=aim=()=>{const r=cs[Math.min(i,cs.length-1)].getBoundingClientRect();return rel(r.right,r.top+r.height*.6)};
  tx=stand(tip(),'write');const go=performance.now();while(alive()&&Math.abs(tx-x)>90&&performance.now()-go<900)await frame();
  const T=cl(cs.length*42,450,2600),t0=performance.now();
  while(alive()&&i<cs.length){const n=Math.ceil((performance.now()-t0)/T*cs.length);while(i<Math.min(n,cs.length))cs[i++].className='';tx=stand(tip(),'write');await frame()}
  for(const c of cs)c.className='';p.normalize();if(aim===tip)aim=null;
}
// ---------- hình vẽ: mỗi phần là <g data-id> ----------
let drawn=new Set(),hot=[];
const el=id=>$('pic')?.querySelector(`[data-id="${id}"]`),geo='line,path,circle:not(.dot),ellipse,polygon';
const at=(e,k)=>{const m=e.getScreenCTM?.();if(!m)return null;const p=e.getPointAtLength(e.getTotalLength()*k);return rel(p.x*m.a+p.y*m.c+m.e,p.x*m.b+p.y*m.d+m.f)};
const mid=e=>{const r=e.getBoundingClientRect();return rel(r.left+r.width/2,r.top+r.height/2)};
const show=()=>{for(const g of $('pic')?.querySelectorAll('[data-id]')||[])g.classList.toggle('no',!drawn.has(g.dataset.id))};
async function draw(ids,alive){
  for(const id of ids){
    if(drawn.has(id))continue;drawn.add(id);const g=el(id);if(!g)continue;g.classList.remove('no');
    if(!alive()||still.matches)continue;
    const rest=[...g.querySelectorAll('.dot,text')],gs=[...g.querySelectorAll(geo)];rest.forEach(e=>e.classList.add('an'));
    for(const e of gs){e.style.strokeDasharray='0 9999';e.style.fillOpacity=0}
    for(const e of gs){
      const len=e.getTotalLength(),T=cl(len*5,260,1300);let k=0,old=at(e,0)||{x,y:H/2};
      aim=()=>old=at(e,k)||old;tx=stand(old,'draw');
      const go=performance.now();while(alive()&&Math.abs(tx-x)>110&&performance.now()-go<800)await frame();
      const t0=performance.now();while(alive()&&k<1){k=Math.min(1,(performance.now()-t0)/T);e.style.strokeDasharray=`${len*k} 9999`;tx=stand(old,'draw');await frame()}
      e.style.strokeDasharray=e.style.fillOpacity='';
    }
    if(rest.length){const c=mid(rest[0]);if(!gs.length){aim=()=>mid(rest[0]);tx=stand(c,'draw');if(alive())await wait(260)}
      rest.forEach(e=>{e.classList.remove('an');e.classList.add('bat')});if(g.querySelector('.dot')&&alive()){ring(rest[0],13);await wait(330)}}
  }
}
// ---------- chỉ và khoanh ----------
function clear(){aim=null;hot.forEach(e=>e.classList.remove('hot'));hot=[];P.khoanh.removeAttribute('d')}
function ring(e,min=0){const r=e.getBoundingClientRect(),c=mid(e),a=Math.max(min,r.width/2+10),b=Math.max(min,r.height/2+3);
  P.khoanh.setAttribute('d',`M${c.x+a} ${c.y-3}C${c.x+a} ${c.y+b*1.35} ${c.x-a} ${c.y+b*1.35} ${c.x-a} ${c.y}S${c.x+a} ${c.y-b*1.4} ${c.x+a+4} ${c.y+4}`);
  P.khoanh.style.animation='none';P.khoanh.getBoundingClientRect();P.khoanh.style.animation=''}
async function point(list,alive){
  for(const t of list){if(!alive())return;const e=typeof t==='string'?el(t):t;if(!e)continue;clear();
    const g=e.dataset?.id?(e.querySelector('.dot')||e.querySelector(geo)||e):e,id=e.dataset?.id;
    e.classList.add('hot');hot=[e];const now=()=>{const y=id?el(id):e,k=y&&(y.querySelector('.dot')||y.querySelector(geo)||y);return k||g};
    const where=()=>{const k=now();if(k.matches('line'))return at(k,.5)||mid(k);const c=mid(k);if(id)return c;const r=k.getBoundingClientRect();return rel(r.left+r.width/2,r.bottom+2)};
    aim=where;tx=stand(where());if(!id||g.matches('.dot,text'))ring(g,14);await wait(id?1150:1500)}
}
// Một đoạn bài: viết, xoá phần cũ, vẽ thêm, cho M chạy, rồi chỉ.
async function perform(p,isNew,cue,alive){
  clear();cue=cue||{};
  if(isNew)await write(p,alive);
  if(cue.h){cue.h.forEach(i=>drawn.delete(i));show()}
  if(cue.d)await draw(cue.d,alive);
  if(cue.move&&alive()&&!still.matches){const m=$('mx'),t0=performance.now();const noi=()=>{const k=el('K');return k?mid(k.querySelector('.dot')):null};aim=noi;tx=stand(noi()||{x,y:0});
    for(let u=0;alive()&&u<1&&m?.isConnected;){u=Math.min(1,(performance.now()-t0)/4600);m.value=140+Math.sin(u*Math.PI*2)*48;m.oninput({target:m});await frame()}}
  const key=p.querySelector('b,i');
  if(alive())await point(cue.p||(key?[key]:p.querySelector('.sys')&&!cue.d?[p.querySelector('.sys')]:[]),alive);
  if(alive())stroll();
}
return{perform,write,draw,point,clear,stroll,show,talk:v=>{noi=v},mood:(m,ms=1e9)=>{mood=m;moodEnd=performance.now()+ms},set:a=>{drawn=new Set(a);clear();show()}};
})();
