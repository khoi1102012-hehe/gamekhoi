{
const $=id=>document.getElementById(id),wait=ms=>new Promise(r=>setTimeout(r,ms));
let L=LESSONS[0],LESSON=L.steps;
const store={get(){try{return JSON.parse(localStorage[L.key]||'{}')}catch{return{}}},set(o){try{localStorage[L.key]=JSON.stringify({...this.get(),...o})}catch{}}};
let step=0,score={},run=0,playing=false,seg=0,list=[],after=null,voiceOn=true,tts=null,sample=null,started=false,hoi=null,tieng=false,tiengTat=0,lanNoi=0;
const mic={ro:false,mode:null,nghe:null,tat:null};// mode: null, 'cau' (nói một câu), 'ranh' (rảnh tay)

// ---------- giọng đọc ----------
// Giọng chọn được: 4 giọng Claude (c:tên) và các giọng tiếng Việt có trên máy (m:tên).
const NAM=/\bAn\b|nam ?minh|\bmale/i,NU=/ho[aà]i ?my|linh|female|google/i;
let giong='';try{giong=localStorage.giongco||''}catch{}
const mayVi=()=>(window.speechSynthesis?.getVoices()||[]).filter(v=>/^vi/i.test(v.lang)).sort((a,b)=>NU.test(b.name)-NU.test(a.name)||NAM.test(a.name)-NAM.test(b.name));
const viVoice=()=>mayVi().find(v=>'m:'+v.name===giong)||mayVi()[0];
const dungMay=()=>giong.startsWith('m:')&&!!viVoice();
function veGiong(){const o=[...(tts?[['airy','Giọng Claude 1'],['glassy','Giọng Claude 2'],['buttery','Giọng Claude 3'],['rounded','Giọng Claude 4']].map(([v,t])=>['c:'+v,t]):[]),...mayVi().map(v=>['m:'+v.name,'Máy: '+v.name.replace(/^Microsoft /,'').replace(/ - .*/,'')+(NAM.test(v.name)?' (nâng tông)':'')])];
  $('giong').hidden=o.length<1;$('giong').replaceChildren(...o.map(([v,t])=>new Option(t,v)));if(o.some(x=>x[0]===giong))$('giong').value=giong}
window.speechSynthesis?.addEventListener?.('voiceschanged',()=>veGiong());
function hush(){try{Promise.resolve(tts?.stop()).catch(()=>{})}catch{}window.speechSynthesis?.cancel();lanNoi++;if(tieng){tieng=false;tiengTat=Date.now()}CO.talk(false)}
async function speak(text){
  const quiet=()=>wait(Math.max(2200,text.length*60)),lan=++lanNoi;
  CO.talk(true);
  try{
    if(!voiceOn)await quiet();
    else if(tts&&!mic.mode&&!dungMay()){tieng=true;try{await tts.speak(text.slice(0,1900),{voice:giong.startsWith('c:')?giong.slice(2):'airy'})}catch(e){if(e?.code==='not_granted')tts=null;if(lan===lanNoi){tieng=false;await quiet()}}}
    else if(viVoice()){tieng=true;await new Promise(r=>{const u=new SpeechSynthesisUtterance(text);u.voice=viVoice();u.lang='vi-VN';u.pitch=NAM.test(u.voice.name)?1.55:1.1;u.onend=u.onerror=r;speechSynthesis.speak(u)})}
    else await quiet();
  }finally{if(lan===lanNoi){CO.talk(false);if(tieng){tieng=false;tiengTat=Date.now()}}}
}
// ---------- bảng và lời cô ----------
function say(t,warn){$('txt').textContent=t;$('say').classList.toggle('warn',!!warn)}
function chalk(h){const p=document.createElement('p');p.innerHTML=h;$('lines').append(p);return p}
function acts(a,h=null){hoi=h;$('act').replaceChildren(...a.map(x=>{if(x instanceof Node)return x;const b=document.createElement('button');b.textContent=x[0];b.onclick=x[1];if(x[2])b.className='go';return b}))}
function dots(){$('dots').innerHTML=LESSON.map((s,i)=>`<button class="${i===step?'now':i<step?'done':''}" title="${s.t}" aria-label="Phần ${i+1}: ${s.t}"></button>`).join('');[...$('dots').children].forEach((b,i)=>b.onclick=()=>go(i))}
function head(full){const s=LESSON[step];
  $('board').className=s.fig?'cohinh':'';
  $('board').innerHTML=`<h3>${s.t}</h3><div id="lines"></div>`+(s.fig?`<div id="fig"><div id="pic">${s.fig()}</div>${s.move?'<label>Kéo để M chạy<input type="range" id="mx" min="90" max="190" value="140"></label>':''}</div>`:'');
  if(s.move)$('mx').oninput=e=>{$('pic').innerHTML=s.fig(+e.target.value);CO.show()};
  CO.set([...(s.has||[]),...(full?s.segs.flatMap(x=>x[2]?.d||[]).filter(d=>!/^t[A-Z]|seg|quat/.test(d)):[])])}
function setPlay(p){playing=p;$('play').textContent=p?'Tạm dừng':'Học tiếp';$('play').disabled=!started||(!p&&!after)}

// Chạy lần lượt từng đoạn. Dừng giữa chừng thì học tiếp từ đúng đoạn đó.
async function playSegs(){
  const me=++run;hush();setPlay(true);acts([]);
  while(seg<list.length){
    const [h,s,c]=list[seg];
    const n=$('lines').children.length<=seg+base,p=n?chalk(h):$('lines').children[seg+base];
    say(s);CO.mood('');await Promise.all([speak(s),CO.perform(p,n,c,()=>me===run)]);if(me!==run)return;
    seg++;await wait(350);if(me!==run)return;
  }
  const f=after;after=null;setPlay(false);f?.();if(mic.mode==='ranh')nghe('Đang nghe. '+goiY());
}
let base=0;
function play(segs,then){list=segs;seg=0;base=$('lines').children.length;after=then;playSegs()}
function pause(){run++;hush();CO.clear();setPlay(false)}
function go(i){step=i;started=true;store.set({step});dots();head();const s=LESSON[i];tries=0;
  play(s.ask?[...s.segs,s.ask]:s.segs,s.check?check:quiz)}
function next(){step+1<LESSON.length?go(step+1):finish()}

function check(n=0){
  say('Em hiểu phần này chưa?');CO.mood('ask');lastInput=Date.now();
  const s=LESSON[step];
  acts([['Em hiểu rồi',next,1],['Chưa hiểu lắm',()=>{
    if(typeof n!=='number'||n===0){head(true);play(s.again,()=>check(1))}
    else askTeacher('Em vẫn chưa hiểu phần này. Cô giảng lại thật dễ, bằng một ví dụ khác đời thường hơn được không ạ?',()=>check(1))}]],'hieu');
}
// ---------- hỏi bài ----------
const KHEN=['Chính xác! Em làm tốt lắm.','Chuẩn luôn! Cô biết em làm được mà.','Đúng rồi! Nhanh đấy.','Tuyệt vời! Cứ thế nhé.'];
let tries=0;
function quiz(){
  const s=LESSON[step];lastInput=Date.now();hinted=false;CO.mood('ask');
  if(s.pick)acts(s.pick.map((p,i)=>[p,()=>mark(i===s.ok,p)]),'chon');
  else{
    const n=s.f||['x','y'],f=document.createElement('form');f.id='xy';f.style.cssText='display:flex;gap:10px;flex-wrap:wrap;align-items:center';
    f.innerHTML=`<label>${n[0]} = <input id="ax" inputmode="text" autocomplete="off"></label><label>${n[1]} = <input id="ay" inputmode="text" autocomplete="off"></label><button class="go">Trả lời</button>`;
    f.onsubmit=e=>{e.preventDefault();const v=['ax','ay'].map(k=>$(k).value.trim().replace(',','.').replace('−','-'));
      if(v.some(x=>x===''||isNaN(x))){say('Em điền số vào cả hai ô nhé.');return}
      mark(v.every((x,i)=>Math.abs(x-s.xy[i])<.0051),`${n[0]} = ${v[0]}, ${n[1]} = ${v[1]}`)};
    acts([f],'so');if(!mic.mode)$('ax').focus({preventScroll:true});
  }
}
function tell(t){say(t);const me=++run;hush();speak(t).then(()=>{if(me===run)hush()})}
function mark(ok,ans){
  const s=LESSON[step];lastInput=Date.now();CO.mood(ok?'cheer':'ask',ok?2400:1e9);CO.clear();
  if(s.done&&(ok||tries))CO.draw(s.done,()=>true).then(()=>CO.clear());
  if(ok){if(tries<1)score[step]=1;else score[step]??=0;store.set({score});
    tell(tries?'Đúng rồi! Sai rồi sửa được là nhớ lâu lắm đấy.':KHEN[Math.random()*KHEN.length|0]);acts([['Tiếp tục',next,1]]);return}
  tries++;score[step]??=0;store.set({score});
  if(tries===1){tell('Chưa đúng, không sao. '+s.hint);return}
  CO.write(chalk(s.sol),()=>true);tell('Cô giải cho em xem nhé. '+s.sol);
  acts([['Em hiểu rồi, tiếp tục',next,1],['Giải thích chỗ em sai',()=>askTeacher(`Em trả lời "${ans}" nhưng sai. Cô chỉ giúp em sai ở bước nào ạ?`,()=>acts([['Tiếp tục',next,1]]))]]);
}
function finish(){
  run++;const quizzes=LESSON.filter(s=>!s.check).length,n=Object.values(score).reduce((a,b)=>a+b,0);
  CO.mood('cheer',4000);CO.set([]);$('board').className='';$('board').innerHTML=`<h3>Học xong rồi!</h3><div id="lines"><p>Đúng ngay lần đầu: <b>${n}/${quizzes}</b> câu</p>${L.end.map(x=>`<p>${x}</p>`).join('')}</div>`;
  setPlay(false);tell(n>=quizzes-1?'Giỏi lắm! Em nắm chắc bài này rồi.':'Em đã học hết bài. Mai em làm lại các câu còn sai nhé, sẽ nhớ hơn nhiều.');
  acts([['Học lại từ đầu',()=>{score={};store.set({score});go(0)},1],['Cho em thêm bài tập',()=>askTeacher(`Cô cho em 3 bài về ${L.topic}, từ dễ đến vừa, chưa cần đáp án ạ.`)]]);
}
// ---------- hỏi cô (Claude) ----------
const chat=[];let asking=false;
function bubble(t,me){const p=document.createElement('p');p.textContent=t;if(me)p.className='me';$('log').append(p);$('log').scrollTop=1e6;return p}
async function askTeacher(q,then){
  if(asking)return;
  const resume=playing;if(playing)pause();
  bubble(q,1);
  if(!sample){bubble('Cô chưa kết nối được để trả lời. Phần Hỏi cô chỉ chạy khi em mở bài này trên claude.ai bằng đúng tài khoản của em.');then?.();return}
  asking=true;$('send').disabled=true;const p=bubble('Cô đang nghĩ…');
  const s=LESSON[step],strip=h=>h.replace(/<\/span><span>/g,' ; ').replace(/<[^>]+>/g,'');
  chat.push({role:'user',content:q});
  const ctx=`Bạn là cô giáo dạy Toán lớp 9 ở Việt Nam, xưng "cô", gọi học sinh là "em". Học sinh học yếu, cần lời giải thích thật dễ, từng bước ngắn, ấm áp. Trả lời tối đa 120 chữ, tiếng Việt, chữ thường, không Markdown, không LaTeX. Tự kiểm tra phép tính trước khi trả lời. Với câu em chưa trả lời xong, gợi ý chứ đừng cho ngay đáp án. Nếu hỏi lạc đề, trả lời một câu rồi kéo về bài.\nĐang học phần "${s.t}". Trên bảng: ${[...s.segs,...(s.ask?[s.ask]:[])].map(x=>strip(x[0])).join(' | ')}.`;
  const h=chat.slice(-8);while(h[0].role!=='user')h.shift();
  const msgs=h.map((m,i)=>i?m:{role:'user',content:ctx+'\n\nHọc sinh: '+m.content});
  try{
    const r=await sample(msgs,{cache:false,onText:({text})=>{p.textContent=text;$('log').scrollTop=1e6}});
    p.textContent=r.text;chat.push({role:'assistant',content:r.text});
    tell(r.text);
  }catch(e){chat.pop();p.textContent=e?.code==='rate_limited'?'Cô đang bận, em đợi một phút rồi hỏi lại nhé.':'Cô chưa trả lời được. Em thử hỏi lại nhé.'}
  asking=false;$('send').disabled=false;lastInput=Date.now();
  if(then)then();
  else if(resume)acts([['Học tiếp',playSegs,1]]);
}
$('ask').onsubmit=e=>{e.preventDefault();const q=$('q').value.trim();if(!q||asking)return;$('q').value='';askTeacher(q)};

// ---------- nhắc nhở ----------
let nudged=null,nudges=0,lastNudge=0,lastInput=Date.now(),hinted=false;
const SAY={away:['Em ơi, em đi đâu rồi? Cô đợi em quay lại nhé.','Cô không thấy em. Quay lại học với cô nào.'],
 look:['Em ơi, nhìn lên bảng nào!','Mắt em đang nhìn đi đâu đấy? Quay lại với cô nhé.','Cố thêm chút nữa, sắp xong phần này rồi.'],
 sleep:['Em buồn ngủ à? Ngồi thẳng dậy, hít một hơi sâu nhé.'],
 down:['Em cúi xuống hơi lâu rồi. Chép xong chưa? Nhìn lên bảng nhé.'],
 body:['Em ngồi thẳng lưng lên nào, ngồi lệch lâu sẽ mỏi đấy.'],
 tab:['Em vừa rời trang học. Mình học tiếp từ chỗ cũ nhé?']};
function nudge(k){
  if(nudged||asking||!started||Date.now()-lastNudge<9000)return;
  const was=playing,old=[$('txt').textContent,[...$('act').childNodes],hoi];
  if(was)pause();
  nudges++;lastNudge=Date.now();const a=SAY[k];let t=a[nudges%a.length];
  if(nudges%5===0)t='Em mất tập trung mấy lần rồi. Nghỉ năm phút, uống nước, rồi mình học tiếp nhé.';
  CO.clear();CO.mood('wave');tell(t);$('say').classList.add('warn');
  const back=()=>{if(!nudged)return;nudged=null;CO.mood('');run++;hush();if(was)playSegs();else{say(old[0]);acts(old[1],old[2])}};
  nudged={k,back,at:Date.now(),rest:nudges%5===0};acts([['Em học tiếp đây',back,1]]);
}
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(playing){pause();document.addEventListener('visibilitychange',()=>{lastNudge=0;playing=true;nudge('tab')},{once:true})}}});
setInterval(()=>{if(started&&!playing&&!hinted&&!nudged&&!asking&&!document.hidden&&$('act').childElementCount&&tries===0&&LESSON[step].hint&&Date.now()-lastInput>60000&&!$('q').value){hinted=true;tell('Em đang bí à? Cô gợi ý nhé. '+LESSON[step].hint)}},3000);
for(const x of ['keydown','pointerdown'])addEventListener(x,()=>lastInput=Date.now(),true);

// ---------- camera: mắt, đầu, thân ----------
let stream=null,face=null,pose=null,timer=0,cal=[],baseL=null,bodyBase=null,bodyCal=[],since={},okSince=0,body=null,tick=0;
const focus=(t,c)=>{$('focus').textContent=t;$('focus').className=c||''};
async function buf(u,label){const r=await fetch(u);if(!r.ok)throw Error(u);const rd=r.body.getReader(),c=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;c.push(value);n+=value.length;focus(`${label}: ${(n/1e6).toFixed(1)} MB`)}return new Uint8Array(await new Blob(c).arrayBuffer())}
async function loadAI(){
  if(face)return;
  const at=p=>new URL('vision/'+p,document.baseURI).href;
  const V=await import(at('vision_bundle.js'));
  const wasm=at('vision_wasm_internal.wasm');await buf(wasm,'Đang tải AI nhìn');
  const fs={wasmLoaderPath:at('vision_wasm_internal.js'),wasmBinaryPath:wasm};
  const fb=await buf(at('face.task'),'Đang tải phần nhận mắt'),pb=await buf(at('pose.task'),'Đang tải phần nhận dáng');
  const f=await V.FaceLandmarker.createFromOptions(fs,{baseOptions:{modelAssetBuffer:fb,delegate:'CPU'},runningMode:'VIDEO',numFaces:1,outputFaceBlendshapes:true,outputFacialTransformationMatrixes:true});
  try{pose=await V.PoseLandmarker.createFromOptions(fs,{baseOptions:{modelAssetBuffer:pb,delegate:'CPU'},runningMode:'VIDEO',numPoses:1})}catch(e){console.warn('pose',e)}
  face=f;
}
async function camOn(){
  $('cambtn').disabled=true;
  try{stream=await navigator.mediaDevices.getUserMedia({video:{width:640,height:480,facingMode:'user'}})}
  catch(e){$('cambtn').disabled=false;focus('Chưa dùng được camera');
    $('camtxt').textContent=e?.name==='NotFoundError'?'Máy này không có camera. Cô vẫn nhắc khi em rời trang.':'Camera chưa được phép ở đây. Em mở trang bằng trình duyệt Chrome trên máy tính, rồi bấm Cho phép. Nếu trang tự tải lại thì bấm Bật camera lần nữa.';return false}
  const v=$('vid');v.srcObject=stream;v.hidden=false;await v.play().catch(()=>{});
  try{await loadAI()}catch(e){console.error(e);camOff();focus('Không tải được AI nhìn');$('camtxt').textContent='Không tải được phần theo dõi. Nếu đang mở link công khai trên claude.ai thì em đăng nhập đúng tài khoản của mình. Nếu không thì kiểm tra mạng rồi thử lại.';return false}
  if(!stream)return false;
  $('cambtn').disabled=false;$('cambtn').textContent='Tắt camera';recal();timer=setInterval(look,200);return true;
}
function camOff(){clearInterval(timer);stream?.getTracks().forEach(t=>t.stop());stream=null;$('vid').srcObject=null;$('vid').hidden=true;$('cambtn').disabled=false;$('cambtn').textContent='Bật camera';$('camtxt').textContent='Camera đã tắt.';focus('Chưa theo dõi');$('detail').textContent='Cúi xuống chép bài thì cô không nhắc.';if(nudged&&nudged.k!=='tab')nudged.back()}
function recal(){cal=[];baseL=null;bodyCal=[];bodyBase=null;body=null;since={};okSince=0}
const avg=(a,k)=>a.reduce((s,x)=>s+x[k],0)/a.length;
function read(r){
  if(!r.faceLandmarks?.length)return null;
  const m=r.facialTransformationMatrixes[0].data,d=180/Math.PI,b={};
  for(const c of r.faceBlendshapes[0].categories)b[c.categoryName]=c.score;
  return{yaw:Math.atan2(m[8],m[10])*d,pitch:Math.atan2(-m[9],Math.hypot(m[8],m[10]))*d,
    gx:(b.eyeLookOutLeft+b.eyeLookInRight-b.eyeLookInLeft-b.eyeLookOutRight)/2,
    gy:(b.eyeLookDownLeft+b.eyeLookDownRight-b.eyeLookUpLeft-b.eyeLookUpRight)/2,
    shut:(b.eyeBlinkLeft+b.eyeBlinkRight)/2};
}
function readBody(r){const p=r.landmarks?.[0];if(!p||p[11].visibility<.5||p[12].visibility<.5)return null;
  const a=p[11],b=p[12],w=Math.hypot(a.x-b.x,a.y-b.y)||.01;return{x:(a.x+b.x)/2,y:(a.y+b.y)/2,w,tilt:Math.atan2(a.y-b.y,Math.abs(a.x-b.x))*180/Math.PI}}
function look(){
  const v=$('vid');if(!stream||v.readyState<2||document.hidden)return;
  const now=performance.now(),f=read(face.detectForVideo(v,now));
  if(pose&&tick++%5===0){body=readBody(pose.detectForVideo(v,now));if(body&&!bodyBase){bodyCal.push(body);if(bodyCal.length>=4)bodyBase={x:avg(bodyCal,'x'),y:avg(bodyCal,'y'),w:avg(bodyCal,'w'),tilt:avg(bodyCal,'tilt')}}}
  if(!baseL){if(f&&f.shut<.5)cal.push(f);focus(f?'Em nhìn thẳng vào bảng một chút…':'Em ngồi vào giữa khung hình nhé');
    if(cal.length>=10)baseL={yaw:avg(cal,'yaw'),pitch:avg(cal,'pitch'),gx:avg(cal,'gx'),gy:avg(cal,'gy')};return}
  let k=null,t='Đang tập trung';
  if(!f){k='away';t='Không thấy khuôn mặt'}
  else{
    const yaw=f.yaw-baseL.yaw,pit=f.pitch-baseL.pitch,gx=f.gx-baseL.gx,gy=f.gy-baseL.gy;
    if(Math.abs(yaw)>25){k='look';t='Đầu quay sang bên'}
    else if(pit>16||gy>.5){k='down';t='Đang cúi xuống (chép bài?)'}
    else if(f.shut>.6){k='sleep';t='Mắt đang nhắm'}
    else if(pit<-20||gy<-.45){k='look';t='Đang nhìn lên cao'}
    else if(Math.abs(gx)>.42){k='look';t='Mắt nhìn sang bên'}
    else if(body&&bodyBase&&(Math.abs(body.tilt-bodyBase.tilt)>14||Math.abs(body.x-bodyBase.x)>bodyBase.w*.6||body.y-bodyBase.y>bodyBase.w*.4)){k='body';t='Người ngồi lệch'}
    $('detail').textContent=`Đầu lệch ${Math.round(Math.abs(yaw))}°, ${body?'thấy hai vai':'chưa thấy vai'}`;
  }
  focus(t,!k||k==='down'?'ok':'bad');
  for(const x of Object.keys(since))if(x!==k)delete since[x];
  if(!k){okSince||=now;if(nudged&&nudged.k!=='tab'&&!nudged.rest&&now-okSince>1500&&Date.now()-nudged.at>2500)nudged.back();return}
  okSince=0;since[k]||=now;
  const s=+$('strict').value,lim={away:s,look:s,sleep:Math.max(2.5,s*.7),down:playing?s*5:s*20,body:s*3}[k];
  if(now-since[k]>lim*1000)nudge(k);
}
// ---------- nút ----------
$('cambtn').onclick=()=>stream?camOff():camOn();
$('play').onclick=()=>playing?pause():after&&playSegs();
$('replay').onclick=()=>{nudged=null;go(step)};
$('voice').onclick=()=>{voiceOn=!voiceOn;$('voice').textContent='Giọng đọc: '+(voiceOn?'bật':'tắt');$('voice').setAttribute('aria-pressed',voiceOn);if(playing)playSegs();else hush()};
$('giong').onchange=e=>{giong=e.target.value;try{localStorage.giongco=giong}catch{}
  if(!voiceOn)$('voice').click();if(playing)playSegs();else{hush();speak('Chào em, cô là cô giáo của em đây. Em thích giọng này không?')}};
veGiong();
addEventListener('pagehide',()=>{hush();stream?.getTracks().forEach(t=>t.stop())});

function open(){
  run++;hush();nudged=null;after=null;started=false;tries=0;chat.length=0;
  L=LESSONS.find(x=>'#'+x.id===location.hash)||LESSONS[0];LESSON=L.steps;$('pickl').value=L.id;
  const o=store.get();step=Math.min(o.step|0,LESSON.length-1);score=o.score||{};setPlay(false);
  dots();head(true);LESSON[step].segs.slice(0,2).forEach(s=>chalk(s[0]));
  say(step?'Chào em, mình học tiếp từ phần đang dở nhé.':'Chào em! Cô là cô giáo AI. Bài này khoảng 10 phút, cô sẽ dừng lại hỏi em vài câu. Em lấy giấy nháp nhé.');
  acts([['Học có camera',async()=>{if(stream){go(step);return}acts([]);say('Em bấm Cho phép camera, rồi đợi cô tải phần theo dõi một chút.');const ok=await camOn();if(ok)go(step);else{say('Chưa bật được camera. Em xem hướng dẫn ở khung camera, hoặc cứ học không camera trước.');acts([['Thử lại camera',()=>camOn().then(o=>o&&go(step))],['Học không camera',()=>go(step),1]])}},1],['Học không camera',()=>go(step)]]);
}
$('pickl').innerHTML=LESSONS.map(x=>`<option value="${x.id}">${x.name}</option>`).join('');
$('pickl').onchange=e=>location.hash=e.target.value;
addEventListener('hashchange',open);open();
// ---------- trả lời bằng giọng nói ----------
const nghe=t=>$('nghe').textContent=t,goiY=()=>({hieu:'Em nói: "hiểu rồi" hoặc "chưa hiểu".',chon:'Em đọc đáp án, hoặc nói "đáp án một", "đáp án hai".',so:`Em nói, ví dụ: "${(LESSON[step].f||['x','y']).join(' bằng 5, ')} bằng 7".`})[hoi]||(playing?'Cần gì thì gọi "cô ơi" rồi hỏi luôn.':'Em nói "tiếp tục", hoặc hỏi cô điều em muốn.');
let doiHoi=false,cham=0;
// Hiểu một câu học sinh vừa nói. Trả về true nếu đã làm gì đó.
function hieuLoi(cau,mot){
  const t=cau.normalize('NFC').toLowerCase().replace(/[.,!?…]/g,' ').replace(/\s+/g,' ').trim(),co=r=>r.test(t),nut=$('act').querySelector('.go');
  if(!t)return false;lastInput=Date.now();nghe('Cô nghe: "'+cau.trim()+'"');
  const bam=b=>{b.click();return true};
  if(nudged)return bam(nut);
  if(cham){clearTimeout(cham);cham=0;if(co(/^(không|sai|nhầm|chưa|khoan)/)&&!NGHE.so(cau).length){say('Ừ, em nói lại nhé.');$('ax').value=$('ay').value='';return true}if(co(/^(đúng|ừ|vâng|dạ|rồi|ok|chấm)/))return bam(nut)}
  const goi=t.match(/cô ơi(.*)/);
  if(goi||doiHoi){const h=(goi?goi[1]:t).trim();doiHoi=false;
    if(goi&&h.split(' ').length<2){if(playing)pause();tell('Cô nghe đây, em hỏi đi.');if(after)acts([['Học tiếp',playSegs,1]]);doiHoi=true;return true}
    if(!/^(tiếp|dừng|nghe lại|hiểu|chưa hiểu)/.test(h)){askTeacher(h);return true}}
  if(co(/dừng lại|tạm dừng|dừng đã|khoan đã/)){if(playing){pause();say('Cô dừng rồi. Em nói "tiếp tục" khi sẵn sàng nhé.')}return true}
  if(co(/nghe lại|nói lại|nhắc lại|đọc lại/)){nudged=null;go(step);return true}
  if(playing)return false;
  if(!started){if(co(/không/)||!nut)return bam($('act').lastChild);if(co(/bắt đầu|học|có camera|rồi/))return bam(nut);return false}
  if(hoi==='hieu'){const b=$('act').children;if(co(/(chưa|không|chả|hổng) (hiểu|rõ|biết)|khó hiểu|giảng lại|^chưa/))return bam(b[1]);if(co(/hiểu|rồi|tiếp|^(dạ|vâng|có|ok)/))return bam(b[0])}
  else if(hoi&&co(/gợi ý/)){tell(LESSON[step].hint);return true}
  else if(hoi==='chon'){const k=NGHE.chon(cau,LESSON[step].pick);if(k>=0)return bam($('act').children[k])}
  else if(hoi==='so'){const n=LESSON[step].f||['x','y'],v=NGHE.dien(cau,n),o=[$('ax'),$('ay')];
    if(v.some(x=>x!==null)){if(v[1]===null&&o[0].value&&!o[1].value&&!NGHE.tach(cau).includes(NGHE.tach(n[0])[0]))v.reverse();
      v.forEach((x,i)=>{if(x!==null)o[i].value=String(x).replace('.',',')});const thieu=o.findIndex(e=>!e.value);
      if(thieu>=0)say(`Cô ghi rồi. Còn ${n[thieu]} bằng bao nhiêu?`);
      else{say(`Cô nghe là ${n[0]} = ${o[0].value}, ${n[1]} = ${o[1].value}. Cô chấm nhé? Nếu nhầm thì em nói "không phải".`);cham=setTimeout(()=>{cham=0;if(hoi==='so')$('xy').requestSubmit()},3500)}return true}}
  else if(nut&&co(/tiếp|hiểu|rồi|xong|^(dạ|vâng|ok|có)/))return bam(nut);
  if(co(/tiếp tục|học tiếp/)&&after){playSegs();return true}
  if(t.split(' ').length>=3&&(mot||co(/sao|gì|nào|không hiểu|chưa hiểu|giải thích|giúp|làm thế|bao nhiêu/))){askTeacher(cau.trim());return true}
  nghe(`Cô nghe "${cau.trim()}" mà chưa rõ ý. ${goiY()}`);return false;
}
// Gom các mẩu chữ tới khi em ngừng nói một chút rồi mới hiểu cả câu.
let gom='',hen=0;
function chuMoi(text,xong){
  if(!mic.mode)return;
  if(mic.mode==='ranh'&&(tieng||Date.now()-tiengTat<700)&&!/cô ơi|dừng lại|khoan đã/i.test(text))return;// tiếng cô lọt vào mic
  if(!xong){if(text.trim()){nghe('Đang nghe: '+(gom+' '+text).trim());clearTimeout(hen);if(gom)hen=setTimeout(hetCau,1600)}return}
  gom=(gom+' '+text).trim();clearTimeout(hen);hen=setTimeout(hetCau,900);
}
function hetCau(){const c=gom;gom='';clearTimeout(hen);if(!c||!mic.mode)return;
  if(mic.mode==='cau'){tatMic(true).then(()=>{mic.mode=null;veMic();const r=hieuLoi(c,true);if(!r&&phatLai){phatLai=false;playSegs()}phatLai=false})}else hieuLoi(c)}
let phatLai=false,hetGio=0;
function veMic(){const r=mic.mode==='ranh';$('ranh').textContent='Rảnh tay: '+(r?'bật':'tắt');$('ranh').setAttribute('aria-pressed',r);$('mot').hidden=!mic.ro||r;$('ranh').hidden=!mic.ro;$('mot').textContent=mic.mode==='cau'?'Đang nghe… bấm để dừng':'Nói một câu (phím cách)';$('nghe').classList.toggle('on',!!mic.mode);if(!mic.mode)$('nghe').textContent=''}
async function tatMic(giu){clearTimeout(hetGio);clearTimeout(hen);if(!giu)mic.mode=null;try{await mic.tat()}catch{}if(!giu){gom='';veMic()}}
function batMic(mode){
  mic.mode=mode;gom='';hush();const p=mic.nghe();// phải gọi ngay trong cú bấm
  phatLai=mode==='cau'&&playing;if(phatLai)pause();else if(mode==='ranh'&&playing)playSegs();
  veMic();nghe(goiY());
  if(mode==='cau')hetGio=setTimeout(()=>{if(mic.mode==='cau'&&!gom){const l=phatLai;phatLai=false;tatMic().then(()=>{nghe('Cô chưa nghe thấy gì. Em bấm rồi nói lại nhé.');if(l)playSegs()})}},9000);
  p.catch(e=>{const m=mic.mode;clearTimeout(hetGio);mic.mode=null;if(['unavailable','not_granted'].includes(e?.code))mic.ro=false;veMic();
    nghe(e?.code==='not_granted'?'Mic chưa được phép. Em bật lại trong phần quyền của trang nhé.':e?.code==='unavailable'?'Mic ở đây chưa nghe được tiếng Việt. Em bấm nút như cũ nhé.':'Mic chưa bật được. Em thử lại nhé.');if(m==='cau'&&phatLai){phatLai=false;playSegs()}});
}
$('mot').onclick=()=>mic.mode?tatMic():batMic('cau');
$('ranh').onclick=()=>{if(mic.mode){const p=playing;tatMic().then(()=>{if(p&&playing)playSegs()})}else batMic('ranh')};
addEventListener('keydown',e=>{if(e.code!=='Space'||e.repeat||!mic.ro||mic.mode==='ranh'||e.target.closest?.('input,select,button,a,textarea'))return;e.preventDefault();$('mot').click()});
setInterval(()=>{if(mic.mode==='ranh'&&!gom&&Date.now()-lastInput>7000)nghe('Đang nghe. '+goiY())},2500);
// Trên claude.ai và trong app: Claude nghe giúp.
function micClaude(d){
  d.onPartial(({text})=>chuMoi(text,false));d.onFinal(({text})=>chuMoi(text,true));
  d.onState(({state,reason})=>{if(state==='idle'&&mic.mode&&reason!=='stopped'){const m=mic.mode;mic.mode=null;veMic();nghe(reason==='hidden'?'Mic tắt vì em rời trang. Em bấm bật lại nhé.':'Mic đã tắt.');if(m==='ranh'&&playing)playSegs()}});
  mic.nghe=()=>d.start({language:'vi'});mic.tat=()=>d.stop();mic.ro=true;veMic();
}
// Trên trang web thường: dùng bộ nghe có sẵn của trình duyệt.
function micWeb(){
  const R=window.SpeechRecognition||window.webkitSpeechRecognition;if(!R)return;let r=null,muon=false;
  mic.nghe=()=>new Promise((ok,loi)=>{muon=true;const chay=()=>{r=new R();r.lang='vi-VN';r.continuous=r.interimResults=true;let chet=false;
    r.onstart=()=>ok();r.onresult=e=>{for(let i=e.resultIndex;i<e.results.length;i++)chuMoi(e.results[i][0].transcript,e.results[i].isFinal)};
    r.onerror=e=>{if(!['no-speech','aborted'].includes(e.error)){chet=true;muon=false;const err={code:/not-allowed|service/.test(e.error)?'not_granted':e.error==='language-not-supported'?'unavailable':'loi'};loi(err);if(mic.mode){mic.mode=null;veMic();nghe(err.code==='not_granted'?'Mic chưa được phép. Em cho phép mic trong trình duyệt nhé.':'Mic bị ngắt. Em bật lại nhé.')}}};
    r.onend=()=>{if(muon&&!chet)setTimeout(()=>muon&&chay(),250)};try{r.start()}catch(e){loi({code:'loi'})}};chay()});
  mic.tat=async()=>{muon=false;try{r?.stop()}catch{}};mic.ro=true;$('ghichu').hidden=false;veMic();
}
if(!window.claude)micWeb();
(async()=>{const c=window.claude;if(!c?.use)return;
  c.use('tts').then(t=>{tts=t;veGiong()}).catch(()=>{});
  c.use('sample').then(s=>sample=s).catch(()=>{});
  c.use('dictation').then(d=>d&&micClaude(d)).catch(()=>{});
})();
}
