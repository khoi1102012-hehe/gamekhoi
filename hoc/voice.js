// Hiểu lời học sinh nói: đổi chữ thành số, tìm đáp án khớp nhất. Không dính tới mic nên thử riêng được.
const NGHE=(()=>{
const DV={một:1,mốt:1,hai:2,ba:3,bốn:4,tư:4,năm:5,lăm:5,nhăm:5,sáu:6,bảy:7,bẩy:7,tám:8,chín:9},DUOI=['mốt','tư','lăm','nhăm'];
const DOI={trừ:'âm',cốt:'cos',cót:'cos',cosin:'cos',côsin:'cos',tang:'tan',tăng:'tan',sinh:'sin',xin:'sin',ếch:'x',ích:'x',xờ:'x',ô:'o',rờ:'r',chấm:'phẩy',phảy:'phẩy',y:'i',pai:'pi'};
const chu=t=>t.normalize('NFC').replace(/\b[A-Z]{2,3}\b/g,m=>m.split('').join(' ')).toLowerCase().replace(/cô sin/g,'cos').replace(/(\d)[,.](\d)/g,'$1 phẩy $2').replace(/[−–-]/g,' âm ').replace(/\+/g,' cộng ').replace(/π/g,' pi ').replace(/√/g,' căn ')
  .replace(/(\d)([^\d\s])/g,'$1 $2').replace(/([^\d\s])(\d)/g,'$1 $2').replace(/[^\p{L}\p{M}\d\s]/gu,' ').trim().split(/\s+/).filter(Boolean).map(w=>DOI[w]||w);
// đọc một số nguyên bắt đầu ở i, trả về [số, vị trí kế]
function nguyen(w,i,sau){
  if(/^\d+$/.test(w[i]))return[w[i],i+1];
  if(w[i]==='không'&&(sau||w[i-1]==='bằng'))return['0',i+1];
  let v=0,d=null,ok=false,hang=false;
  for(;i<w.length;i++){const t=w[i];
    if(t in DV){if(d!==null){if(DUOI.includes(t)&&!hang){v+=d*10;d=DV[t];hang=true;continue}break}d=DV[t];ok=true}
    else if(t==='mười'&&d===null&&!hang){v+=10;hang=ok=true}
    else if(t==='mươi'&&d!==null&&!hang){v+=d*10;d=null;hang=true}
    else if(t==='trăm'&&d!==null){v+=d*100;d=null;hang=false}
    else if((t==='linh'||t==='lẻ')&&ok&&d===null){hang=true}
    else break}
  return ok?[String(v+(d||0)),i]:null;
}
// câu nói → danh sách từ, số đã gộp thành dạng "114.25"
function tach(text){
  const w=chu(text),o=[];let i=0;
  while(i<w.length){const a=nguyen(w,i);if(!a){o.push(w[i++]);continue}
    let[n,j]=a;
    if(w[j]==='phẩy'){let le='',k=j+1,b;while(le.length<2&&(b=nguyen(w,k,true))&&!(le&&w[b[1]]==='phẩy')){le+=b[0];k=b[1]}if(le){n+='.'+le;j=k}}
    o.push(n);i=j}
  return o;
}
const laSo=t=>/^\d+(\.\d+)?$/.test(t);
// số trong câu: [{v, truoc: các từ đứng trước}]
function so(text){const w=tach(text),r=[];let t=[];for(const x of w){if(laSo(x)){r.push({v:(t.at(-1)==='âm'?-1:1)*x,truoc:t});t=[]}else t.push(x)}return r}
const noiTiep=(a,b)=>{let i=0;for(const x of b)if(x===a[i])i++;return i===a.length};
// chọn đáp án: nói đúng nội dung, nói số thứ tự, hoặc nói từ riêng của đáp án đó. -1 là chưa rõ
function chon(text,ops){
  const h=tach(text),O=ops.map(tach),y=h.join(' ');
  const full=O.map((o,i)=>[noiTiep(o,h)?o.length:0,i]).sort((a,b)=>b[0]-a[0]);
  if(full[0][0]>1&&full[0][0]>full[1][0])return full[0][1];
  const tt=y.match(/^(?:dạ |thưa cô |em |là |chọn )*(?:câu|số|đáp án|cái|ý|phương án|thứ)?\s*(?:số |thứ )?(\d|a|b|c|nhất|đầu tiên)(?: ạ)?$/);
  if(tt){const k={a:0,b:1,c:2,nhất:0,'đầu tiên':0}[tt[1]]??tt[1]-1;if(k>=0&&k<ops.length)return k}
  const diem=O.map((o,i)=>[new Set(o.filter(x=>h.includes(x)&&!O.some((p,j)=>j!==i&&p.includes(x)))).size,i]).sort((a,b)=>b[0]-a[0]);
  return diem[0][0]>0&&diem[0][0]>diem[1][0]?diem[0][1]:-1;
}
// điền số vào các ô có nhãn
function dien(text,nhan){
  const s=so(text),ra=nhan.map(()=>null),N=nhan.map(n=>tach(n).join(' '));
  s.forEach((x,i)=>{const t=' '+x.truoc.join(' ')+' ';let k=N.findIndex(n=>t.includes(' '+n+' '));if(k<0||ra[k]!==null)k=ra.findIndex(v=>v===null);if(k>=0)ra[k]=x.v});
  return ra;
}
return{tach,so,chon,dien};
})();
if(typeof module!=='undefined')module.exports=NGHE;
