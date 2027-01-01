// Nội dung bài. Mỗi đoạn là [chữ trên bảng, lời cô đọc]. Mỗi phần kết thúc bằng check (hiểu chưa), pick (chọn) hoặc xy (điền).
const sys=(a,b)=>`<span class="sys"><span>${a}</span><span>${b}</span></span>`;
const HPT=[
{t:'Bài toán mua bút',segs:[
 ['2 bút + 1 vở = 11 nghìn','Chào em! Cô bắt đầu bằng chuyện đi mua đồ nhé. Hai cái bút và một quyển vở hết mười một nghìn.'],
 ['1 bút + 1 vở = 7 nghìn','Một cái bút và một quyển vở thì hết bảy nghìn.'],
 ['Hơn nhau đúng <b>1 bút</b>, và 11 − 7 = <b>4 nghìn</b>','Lần đầu chỉ mua nhiều hơn đúng một cái bút, mà tốn thêm bốn nghìn. Vậy một cái bút giá bốn nghìn.'],
 ['Vở = 7 − 4 = <b>3 nghìn</b>','Quyển vở là bảy trừ bốn, bằng ba nghìn. Em vừa giải xong một hệ phương trình rồi đấy!']],
 again:[['Lần 1: bút, bút, vở → 11','Em tưởng tượng hai túi đồ. Túi một có bút, bút, vở, giá mười một nghìn.'],
 ['Lần 2: bút, vở → 7','Túi hai có bút, vở, giá bảy nghìn.'],
 ['Bỏ phần giống nhau: còn <b>1 bút = 4</b>','Bỏ những món giống nhau ở hai túi đi, túi một còn thừa đúng một cái bút. Tiền thừa ra là bốn nghìn, chính là giá cái bút.']],check:1},
{t:'Hệ phương trình là gì?',segs:[
 ['Gọi bút là x, vở là y','Bây giờ cô viết gọn lại. Giá bút gọi là x, giá vở gọi là y.'],
 [sys('2x + y = 11','x + y = 7'),'Hai phương trình đi chung với nhau như thế này gọi là hệ phương trình.'],
 ['Nghiệm: cặp (x; y) đúng <b>cả hai</b> dòng','Nghiệm của hệ là cặp số x, y làm đúng cả hai dòng cùng lúc. Chỉ đúng một dòng thì chưa phải.'],
 ['Thử (4; 3): 2·4 + 3 = 11, 4 + 3 = 7','Thử x bằng bốn, y bằng ba. Dòng trên ra mười một, dòng dưới ra bảy. Đúng cả hai, nên đó là nghiệm.']],
 ask:['Cặp nào là nghiệm của hệ '+sys('x + y = 5','x − y = 1'),'Đến lượt em. Cặp nào là nghiệm của hệ trên bảng?'],
 pick:['(2; 3)','(3; 2)','(4; 1)'],ok:1,hint:'Em thay từng cặp vào cả hai dòng. Số đứng trước là x, số đứng sau là y.',sol:'Cặp (3; 2): 3 + 2 = 5 và 3 − 2 = 1, đúng cả hai dòng.'},
{t:'Cách 1: cộng hoặc trừ hai dòng',segs:[
 [sys('2x + y = 11','x + y = 7'),'Cách thứ nhất là phương pháp cộng đại số. Mục tiêu là làm một chữ biến mất.'],
 ['Hai dòng đều có <b>+y</b>, nên ta <b>trừ</b>','Cả hai dòng đều có cộng y. Giống dấu thì ta lấy dòng trên trừ dòng dưới.'],
 ['(2x − x) + (y − y) = 11 − 7','Trừ từng phần: hai x trừ x, y trừ y, mười một trừ bảy.'],
 ['<b>x = 4</b>','y biến mất, còn lại x bằng bốn.'],
 ['4 + y = 7, nên <b>y = 3</b>','Thay x bằng bốn vào dòng dưới: bốn cộng y bằng bảy, vậy y bằng ba.']],
 again:[['Nhớ câu: <b>cùng dấu thì trừ, khác dấu thì cộng</b>','Cô tóm lại thật ngắn. Hai số cùng dấu thì trừ, khác dấu thì cộng, để chúng triệt tiêu nhau.'],
 ['+y và +y: trừ → y − y = 0','Cộng y và cộng y là cùng dấu. Trừ đi thì còn không.'],
 ['+y và −y: cộng → y + (−y) = 0','Cộng y và trừ y là khác dấu. Cộng lại cũng còn không.'],
 ['Mất một chữ thì chỉ còn tìm một số','Khi chỉ còn một chữ, bài trở về phương trình em đã biết làm.']],check:1},
{t:'Em thử: cộng hay trừ?',segs:[[sys('x + y = 9','x − y = 3'),'Em nhìn hệ này nhé. Dòng trên có cộng y, dòng dưới có trừ y.']],
 ask:['Để y biến mất, ta làm gì?','Muốn làm y biến mất thì em cộng hay trừ hai dòng?'],
 pick:['Cộng hai dòng','Trừ hai dòng'],ok:0,hint:'+y và −y là khác dấu. Khác dấu thì sao nhỉ?',sol:'Khác dấu thì cộng: y + (−y) = 0, còn lại 2x = 12.'},
{t:'Em giải nốt',segs:[[sys('x + y = 9','x − y = 3'),'Vẫn hệ lúc nãy. Cộng hai dòng lại, em được hai x bằng mười hai.'],['2x = 12','Giờ em tự tìm x, rồi thay vào dòng trên để tìm y.']],
 ask:['x = ?   y = ?','Em điền x và y vào ô nhé.'],xy:[6,3],hint:'x là 12 chia 2. Có x rồi thì y = 9 − x.',sol:'x = 12 : 2 = 6, y = 9 − 6 = 3.'},
{t:'Cách 2: thế',segs:[
 [sys('2x + y = 11','x + y = 7'),'Cách thứ hai là phương pháp thế. Ta dùng lại hệ cũ để em dễ so sánh.'],
 ['Dòng dưới: <b>y = 7 − x</b>','Từ dòng dưới, chuyển x sang phải, ta có y bằng bảy trừ x.'],
 ['2x + <b>(7 − x)</b> = 11','Chỗ nào ở dòng trên có y, ta thay bằng bảy trừ x. Nhớ để trong ngoặc.'],
 ['x + 7 = 11, nên <b>x = 4</b>','Hai x trừ x còn x. x cộng bảy bằng mười một, vậy x bằng bốn.'],
 ['y = 7 − 4 = <b>3</b>','y bằng bảy trừ bốn, bằng ba. Giống hệt kết quả cách một.']],
 again:[['y và 7 − x là <b>một số</b>, chỉ khác cách viết','Thế nghĩa là thay. y và bảy trừ x là cùng một số, chỉ viết khác nhau.'],
 ['Giống như: tờ 10 nghìn = hai tờ 5 nghìn','Giống như em đổi tờ mười nghìn lấy hai tờ năm nghìn. Giá trị không đổi.'],
 ['2x + y → 2x + (7 − x)','Nên ta được phép thay y bằng bảy trừ x. Thay xong chỉ còn một chữ x để tìm.']],check:1},
{t:'Em thử cách thế',segs:[[sys('y = 2x','x + y = 12'),'Hệ này rất hợp với cách thế, vì dòng trên đã cho sẵn y bằng hai x.']],
 ask:['x = ?   y = ?','Em thay hai x vào chỗ của y ở dòng dưới, rồi tìm x và y.'],xy:[4,8],hint:'Thay vào: x + 2x = 12, tức là 3x = 12.',sol:'3x = 12 nên x = 4, y = 2·4 = 8.'},
{t:'Khi chưa trừ được ngay',segs:[
 [sys('3x + 2y = 16','x + y = 6'),'Hệ này chưa có chữ nào cùng số đứng trước. Trừ luôn thì không chữ nào mất.'],
 ['Nhân dòng dưới với 2: <b>2x + 2y = 12</b>','Ta nhân cả dòng dưới với hai. Nhớ nhân cả vế phải: sáu nhân hai là mười hai.'],
 ['Trừ: (3x − 2x) = 16 − 12, nên <b>x = 4</b>','Bây giờ cả hai dòng đều có hai y. Trừ đi, x bằng bốn.'],
 ['y = 6 − 4 = <b>2</b>','Thay vào dòng dưới, y bằng hai.']],
 ask:['Em giải: '+sys('2x + 3y = 13','x + y = 5'),'Em làm tương tự nhé. Gợi ý nhỏ: nhân dòng dưới với hai.'],xy:[2,3],hint:'Nhân dòng dưới với 2 được 2x + 2y = 10. Lấy dòng trên trừ đi.',sol:'(2x + 3y) − (2x + 2y) = 13 − 10 nên y = 3, x = 5 − 3 = 2.'},
{t:'Lỗi hay mất điểm: dấu trừ',segs:[
 [sys('2x + y = 7','2x − 3y = 3'),'Đây là chỗ nhiều bạn mất điểm nhất. Hai dòng đều có hai x nên ta trừ.'],
 ['y − <i>(−3y)</i>','Phần y: lấy y trừ đi âm ba y. Em để âm ba y trong ngoặc.'],
 ['Trừ một số âm là <b>cộng</b>','Trừ một số âm thì thành cộng.']],
 ask:['y − (−3y) = ?','Vậy y trừ âm ba y bằng bao nhiêu?'],pick:['−2y','2y','4y'],ok:2,hint:'Trừ một số âm thành cộng: y + 3y.',sol:'y + 3y = 4y. Khi đó 4y = 7 − 3 = 4, nên y = 1, x = 3.'},
{t:'Bài cuối: gà và chó',segs:[
 ['Gà và chó: 10 con, 28 chân','Bài cuối giống dạng trong đề thi. Có mười con vừa gà vừa chó, đếm được hai mươi tám chân.'],
 ['x là số gà, y là số chó','Gọi x là số gà, y là số chó.'],
 [sys('x + y = 10','2x + 4y = 28'),'Dòng một đếm số con. Dòng hai đếm số chân: gà hai chân, chó bốn chân.']],
 ask:['x = ?   y = ?','Em chọn cách nào cũng được. Có bao nhiêu gà, bao nhiêu chó?'],xy:[6,4],hint:'Nhân dòng trên với 2 được 2x + 2y = 20, rồi lấy dòng dưới trừ đi.',sol:'2y = 28 − 20 = 8 nên y = 4, x = 10 − 4 = 6. Vậy 6 gà, 4 chó.'}
];

// ---------- Hình vẽ cho Câu 4 và Câu 5 ----------
const T=(x,y,t,c='')=>`<text x="${x}" y="${y}" class="${c}">${t}</text>`,Ln=(a,b,c='')=>`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" class="${c}"/>`,Dt=(p,c='')=>`<circle cx="${p[0]}" cy="${p[1]}" r="3.5" class="dot ${c}"/>`;
const G=(id,h)=>`<g data-id="${id}">${h}</g>`,Svg=(v,h,a)=>`<svg viewBox="${v}" role="img" aria-label="${a}">${h}</svg>`;
const F4=()=>Svg('0 0 220 235',G('ho','<ellipse cx="100" cy="119" rx="80" ry="33" transform="rotate(-54.9 100 119)" class="lake"/>'+T(76,110,'hồ'))+G('AC',Ln([40,205],[160,205]))+G('CB',Ln([160,205],[160,34]))+G('AB',Ln([40,205],[160,34]))
  +G('vuong','<path d="M148 205V193H160"/>')+G('goc','<path d="M62 205A22 22 0 0 0 52.6 187"/>'+T(66,196,'55°','y'))+G('A',Dt([40,205])+T(20,212,'A'))+G('B',Dt([160,34])+T(155,24,'B'))+G('C',Dt([160,205])+T(168,212,'C'))+G('l80',T(84,226,'80 m','y'))+G('hoi',T(168,125,'?','y')),'Tam giác ABC vuông tại C, CA bằng 80 mét, góc A bằng 55 độ');
// O là tâm, R = 72 điểm ảnh ứng với 6 cm, OI = 36 ứng với 3 cm nên OK = R²/OI = 144.
function fig5(view,mx=140){
  const O=[110,100],R=72,d=36,h=Math.sqrt(R*R-d*d),I=[110,136],A=[110-h,136],B=[110+h,136],M=[110+mx,136],K=[110,244];
  const L2=mx*mx+d*d,L=Math.sqrt(L2),k=R*R/L2,H=[110+k*mx,100+k*d],c=Math.sqrt(R*R-R*R*R*R/L2),u=[d/L,-mx/L],C=[H[0]+c*u[0],H[1]+c*u[1]],D=[H[0]-c*u[0],H[1]-c*u[1]];
  const ra=(p,a,b,s=8)=>{const n=q=>{const x=q[0]-p[0],y=q[1]-p[1],l=Math.hypot(x,y);return[x/l*s,y/l*s]},a1=n(a),b1=n(b);return`<path d="M${p[0]+a1[0]} ${p[1]+a1[1]}l${b1[0]} ${b1[1]}l${-a1[0]} ${-a1[1]}"/>`};
  const out=(p,t)=>T(p[0]+(p[0]-O[0])/R*15-5,p[1]+(p[1]-O[1])/R*15+5,t),tri=(c,...p)=>`<polygon class="${c}" points="${p.join(' ')}"/>`;
  return Svg(view,G('seg',`<path class="seg" d="M${A} A72 72 0 0 0 ${B}Z"/>`)+G('quat',`<path class="quat" d="M${O}L${A}A72 72 0 0 0 ${B}Z"/>`)+G('tOIM',tri('t1',O,I,M))+G('tOHK',tri('t2',O,H,K))+G('tOCM',tri('t1',O,C,M))
   +G('tron','<circle cx="110" cy="100" r="72"/>')+G('tron2',`<circle class="dash y" cx="${110+mx/2}" cy="118" r="${L/2}"/>`)
   +G('AB',Ln(A,B))+G('BM',Ln(B,M))+G('MC',Ln(M,C))+G('MD',Ln(M,D))+G('OC',Ln(O,C))+G('OD',Ln(O,D))+G('OA',Ln(O,A,'y'))+G('OB',Ln(O,B,'y'))+G('OK',Ln(O,K,'dash'))+G('OI',Ln(O,I))+G('OM',Ln(O,M,'dash'))+G('CD',Ln(C,K,'pk'))
   +G('vI',ra(I,O,M))+G('vC',ra(C,O,M))+G('vD',ra(D,O,M))+G('vH',ra(H,O,C))+G('l6',T(66,108,'6','y'))+G('l3',T(115,124,'3','y'))
   +G('H',Dt(H)+T(H[0]+5,H[1]-6,'H'))+G('K',Dt(K,'pk')+T(118,252,'K','pk'))+G('C',Dt(C)+out(C,'C'))+G('D',Dt(D)+out(D,'D'))+G('M',Dt(M)+T(M[0]-4,M[1]+18,'M'))
   +G('I',Dt(I)+T(97,150,'I'))+G('A',Dt(A)+T(A[0]-16,A[1]+8,'A'))+G('B',Dt(B)+T(B[0]+1,B[1]+16,'B'))+G('O',Dt(O)+T(94,96,'O')),'Đường tròn tâm O, dây AB và các tiếp tuyến từ M');
}
const F5a=()=>fig5('20 15 255 180'),F5b=()=>fig5('20 20 180 165'),F5c=mx=>fig5('20 15 290 245',mx);
const HINH=[
{t:'Câu 4: nhìn hình trước',fig:F4,segs:[
 ['A và B ở hai bờ hồ','Câu bốn nhé. Cô vẽ cái hồ ở đây. Hai điểm A và B nằm ở hai bờ, không lội qua mà đo được.'],
 ['Chọn C để tam giác ABC vuông tại <b>C</b>','Nên người ta chọn thêm điểm C trên bờ, sao cho góc C vuông. Em nhìn cô nối lại thành tam giác này.'],
 ['Đo được: CA = 80 m, góc A = 55°','Đề cho C A dài tám mươi mét, và góc A bằng năm mươi lăm độ. Cô ghi luôn lên hình.'],
 ['AB: cạnh <b>huyền</b> (đối diện góc vuông)','Cạnh đối diện góc vuông là cạnh huyền, tức là A B. Đó cũng là khoảng cách qua hồ cần tìm.'],
 ['Đứng ở góc A = 55°:','Đề cho góc A, nên ta đứng ở A mà nhìn.'],
 ['CA = 80 m là cạnh <b>kề</b>','C A dính vào góc A nên là cạnh kề, bằng tám mươi mét.'],
 ['CB là cạnh <b>đối</b>','C B nằm đối diện góc A nên là cạnh đối.']],
 again:[['Đứng ở góc A, chạm vào cạnh nào?','Em tưởng tượng mình đứng ở điểm A, dang hai tay ra.'],
 ['Chạm CA và AB','Tay em chạm hai cạnh C A và A B. Cạnh dài hơn, nằm đối diện góc vuông, là cạnh huyền A B. Cạnh còn lại C A là cạnh kề.'],
 ['Không chạm được CB → CB là <b>đối</b>','Còn C B ở phía đối diện, em không chạm tới, nên gọi là cạnh đối.']],check:1},
{t:'Câu 4a: chọn công thức',fig:F4,segs:[
 ['sin = đối : huyền','Nhắc lại ba công thức. Sin bằng đối chia huyền.'],
 ['cos = kề : huyền','Cos bằng kề chia huyền.'],
 ['tan = đối : kề','Tan bằng đối chia kề.']],
 ask:['Biết <b>kề</b> CA, tìm <b>đối</b> CB. Dùng gì?','Em biết cạnh kề, cần tìm cạnh đối. Em dùng công thức nào?'],
 pick:['sin','cos','tan'],ok:2,hint:'Tìm công thức có cả đối và kề.',sol:'tan A = CB : CA, nên CB = CA · tan A.'},
{t:'Câu 4: bấm máy',fig:F4,segs:[
 ['a) CB = CA · tan A = 80 · tan 55°','Câu a. C B bằng C A nhân tan A, tức là tám mươi nhân tan năm mươi lăm độ.'],
 ['b) cos A = CA : AB','Câu b cần cạnh huyền A B. Ta đã biết cạnh kề, nên dùng cos.'],
 ['AB = CA : cos A = 80 : cos 55°','Suy ra A B bằng C A chia cos A, tức là tám mươi chia cos năm mươi lăm độ.'],
 ['Máy tính phải ở chế độ <b>độ (D)</b>','Trước khi bấm, em nhìn màn hình máy tính có chữ D nhé. Đó là chế độ độ.']],
 ask:['Làm tròn 2 chữ số thập phân','Em bấm máy rồi điền kết quả, làm tròn đến chữ số thập phân thứ hai.'],
 f:['CB','AB'],xy:[114.25,139.48],hint:'Xem máy có chữ D chưa. CB bấm 80 × tan(55), AB bấm 80 ÷ cos(55). Đừng lấy CB đã làm tròn để tính AB, vì sẽ lệch thành 139,47.',sol:'CB = 80 · tan 55° ≈ 114,25 m; AB = 80 : cos 55° ≈ 139,48 m.'},
{t:'Câu 4: chép vào vở',fig:F4,segs:[
 ['Xét tam giác ABC vuông tại C:','Đây là cách trình bày để được trọn một điểm. Em chép vào vở nhé. Mở đầu: xét tam giác A B C vuông tại C.'],
 ['a) tan A = CB : CA','Viết công thức trước.'],
 ['CB = 80 · tan 55° ≈ <b>114,25 (m)</b>','Rồi thay số, ghi dấu xấp xỉ và đơn vị mét.'],
 ['b) cos A = CA : AB','Câu b cũng vậy.'],
 ['AB = 80 : cos 55° ≈ <b>139,48 (m)</b>','A B xấp xỉ một trăm ba mươi chín phẩy bốn tám mét. Nhớ ghi đơn vị.']],
 again:[['1. Nói rõ tam giác nào, vuông ở đâu','Bài nào loại này cũng có bốn bước. Một, nói rõ tam giác nào, vuông ở đâu.'],
 ['2. Viết công thức sin, cos hoặc tan','Hai, viết công thức.'],['3. Rút cạnh cần tìm, thay số','Ba, rút cạnh cần tìm rồi thay số.'],['4. Làm tròn, ghi đơn vị','Bốn, làm tròn đúng yêu cầu và ghi đơn vị.']],check:1},
{t:'Câu 5a: năm điểm, một đường tròn',fig:F5a,segs:[
 ['Đường tròn (O), dây AB, M ở ngoài','Sang câu năm, mình vẽ hình trước nhé. Đường tròn tâm O, dây A B không đi qua O. Kéo dài về phía B, ta lấy điểm M.'],
 ['MC, MD là tiếp tuyến. I là trung điểm AB','Từ M, kẻ hai tiếp tuyến chạm đường tròn ở C và D. Rồi lấy I ở chính giữa A B.'],
 ['Ý chính: góc vuông cùng nhìn <b>OM</b>','Mẹo của câu a: tìm những góc vuông cùng nhìn một đoạn thẳng. Ở đây là đoạn O M.'],
 ['MC là tiếp tuyến → góc OCM = <b>90°</b>','M C là tiếp tuyến tại C, nên vuông góc với bán kính O C.'],
 ['MD là tiếp tuyến → góc ODM = <b>90°</b>','M D cũng là tiếp tuyến, nên góc O D M bằng chín mươi độ.'],
 ['Còn điểm I thì sao?','Còn lại điểm I, trung điểm của A B.']],
 ask:['Vì sao góc OIM = 90°?','Theo em, vì sao góc O I M cũng bằng chín mươi độ?'],
 pick:['I là trung điểm của dây AB không qua O','MI là tiếp tuyến','OI là bán kính'],ok:0,hint:'I không nằm trên đường tròn (O). Em nhớ tính chất đường nối tâm với trung điểm của dây nhé.',sol:'Đường nối tâm O với trung điểm I của dây AB (không qua O) thì vuông góc với AB. M nằm trên đường thẳng AB nên góc OIM = 90°.'},
{t:'Câu 5a: chép vào vở',fig:F5a,segs:[
 ['MC, MD là tiếp tuyến của (O) nên góc OCM = góc ODM = 90°','Em trình bày như sau. M C, M D là tiếp tuyến, nên hai góc O C M và O D M bằng chín mươi độ.'],
 ['OA = OB, I là trung điểm AB nên OI ⊥ AB, góc OIM = 90°','Tam giác O A B cân tại O, I là trung điểm A B, nên O I vuông góc A B. Suy ra góc O I M bằng chín mươi độ.'],
 ['Các tam giác OCM, ODM, OIM vuông, chung cạnh huyền OM','Ba tam giác vuông này có chung cạnh huyền O M.'],
 ['Nên C, D, I thuộc đường tròn đường kính OM','Vì vậy C, D, I cùng nằm trên đường tròn đường kính O M.'],
 ['<b>Vậy M, C, O, I, D cùng thuộc một đường tròn</b>','O và M là hai đầu đường kính nên cũng nằm trên đó. Vậy năm điểm cùng thuộc một đường tròn.']],
 again:[['Gọi N là trung điểm của OM','Cô nói kiểu khác nhé. Gọi N là trung điểm của O M.'],
 ['Tam giác vuông: trung điểm cạnh huyền <b>cách đều 3 đỉnh</b>','Trong tam giác vuông, trung điểm cạnh huyền cách đều ba đỉnh.'],
 ['NC = NO = NM, ND = NO = NM, NI = NO = NM','Áp dụng cho ba tam giác vuông, ta thấy N cách đều cả năm điểm.'],
 ['N là tâm của đường tròn vàng nét đứt','Cách đều thì nằm trên một đường tròn tâm N. Chính là đường tròn vàng nét đứt trên hình.']],check:1},
{t:'Câu 5b: tính OI và góc AOB',fig:F5b,segs:[
 ['AI = AB : 2 = <b>3√3</b>','Câu b. I là trung điểm, nên A I bằng nửa A B, tức là ba căn ba.'],
 ['Tam giác OIA vuông tại I, OA = 6','Tam giác O I A vuông tại I, cạnh huyền O A là bán kính, bằng sáu.'],
 ['OI² = OA² − AI² = 36 − 27','Dùng Py-ta-go: O I bình phương bằng ba mươi sáu trừ hai mươi bảy.'],
 ['cos AOI = OI : OA, góc AOB = <b>2 ·</b> góc AOI','Có O I rồi thì tính cos góc A O I để ra góc. Góc A O B gấp đôi góc A O I.']],
 ask:['OI = ? (cm)   AOB = ? (độ)','Em tính O I và góc A O B nhé. Chỉ cần điền số.'],f:['OI','AOB'],xy:[3,120],hint:'OI² = 9. Khi đó cos AOI = 3 : 6 = 1/2, tức là góc AOI = 60°. Nhớ nhân đôi.',sol:'OI = √9 = 3 cm. cos AOI = 3/6 = 1/2 nên góc AOI = 60°, góc AOB = 120°.'},
{t:'Câu 5b: diện tích viên phân',fig:F5b,segs:[
 ['Viên phân: phần giữa dây AB và cung nhỏ AB','Hình viên phân là phần tô vàng, nằm giữa dây A B và cung nhỏ A B.'],
 ['S quạt = π · 6² · 120/360 = <b>12π</b>','Hình quạt O A B chiếm một trăm hai mươi trên ba trăm sáu mươi hình tròn. Diện tích là mười hai pi.'],
 ['S tam giác OAB = ½ · OI · AB = ½ · 3 · 6√3 = <b>9√3</b>','Tam giác O A B có đường cao O I bằng ba, đáy A B bằng sáu căn ba. Diện tích là chín căn ba.']],
 ask:['S viên phân = ?','Nhìn hình, từ hình quạt ta phải làm gì để còn lại viên phân?'],pick:['12π + 9√3','12π − 9√3','36π − 9√3'],ok:1,hint:'Lấy miếng quạt, cắt bỏ phần tam giác đi.',sol:'S = 12π − 9√3 ≈ 22,11 cm².'},
{t:'Câu 5c: kéo thử điểm M',fig:F5c,move:1,segs:[
 ['Kéo thanh trượt dưới hình để M chạy','Câu c khó nhất đề. Trước khi chứng minh, em kéo thanh trượt để M chạy xem sao.'],
 ['Đường hồng CD luôn qua <b>K</b>, K nằm trên tia OI','Đường màu hồng là C D. Nó xoay, nhưng lúc nào cũng đi qua điểm K trên tia O I.'],
 ['Cần chứng tỏ: <b>OK không đổi</b>','Vậy chỉ cần chứng tỏ độ dài O K không đổi. K nằm trên tia cố định, cách O một khoảng cố định, thì K đứng yên.']],
 ask:['M chạy thì độ dài nào thay đổi?','Khi M di chuyển, độ dài nào trong ba độ dài này thay đổi?'],pick:['OI','R','OM'],ok:2,hint:'AB cố định nên I cố định. Đường tròn cũng cố định.',sol:'OM thay đổi vì M chạy. Còn OI và R cố định, nên ta sẽ tính OK theo OI và R.'},
{t:'Câu 5c: chứng minh',fig:F5c,move:1,segs:[
 ['CD cắt OM tại H, cắt tia OI tại K','Đặt tên trước: C D cắt O M tại H, và cắt tia O I tại K.'],
 ['OC = OD, MC = MD → OM ⊥ CD tại H','O C bằng O D, M C bằng M D, nên O M là trung trực của C D. Vậy O M vuông góc C D tại H.'],
 ['Tam giác OHK và OIM: chung góc O, góc H = góc I = 90°','Hai tam giác O H K và O I M có chung góc O, và đều có một góc vuông, nên đồng dạng.'],
 ['OH/OI = OK/OM → OI · OK = <b>OH · OM</b>','Suy ra O I nhân O K bằng O H nhân O M.'],
 ['Tam giác OCM vuông tại C, CH ⊥ OM → OH · OM = OC² = <b>R²</b>','Tam giác O C M vuông tại C, có đường cao C H. Nên O H nhân O M bằng O C bình phương, tức là R bình phương.'],
 ['<b>OK = R² : OI</b>, không đổi','Vậy O K bằng R bình phương chia O I. Hai số này cố định, nên O K không đổi.'],
 ['K thuộc tia OI cố định nên K cố định. <b>CD luôn qua K</b>','K nằm trên tia O I cố định, cách O một khoảng không đổi, nên K cố định. Vậy C D luôn đi qua K. Xong câu khó nhất!']],
 again:[['Bước 1: OI · OK = OH · OM (đồng dạng)','Cô gói lại còn ba bước. Bước một, hai tam giác đồng dạng cho O I nhân O K bằng O H nhân O M.'],
 ['Vì: OHK và OIM có chung góc O, mỗi cái một góc vuông','Chúng giống nhau vì chung góc O, và mỗi tam giác có một góc vuông.'],
 ['Bước 2: OH · OM = R²','Bước hai, O H nhân O M bằng R bình phương, nhờ tam giác vuông O C M có đường cao C H.'],
 ['Bước 3: OI · OK = R² → OK = R² : OI','Bước ba, ghép lại, O K bằng R bình phương chia O I. Không có chữ M nào trong đó, nên M chạy đâu K vẫn đứng yên.']],check:1}
];
// Cô diễn gì ở mỗi đoạn: has = phần hình có sẵn; d = vẽ thêm; h = xoá; p = chỉ vào; move = cho M chạy; done = vẽ khi trả lời xong.
const TG=['ho','A','B','C','AC','CB','AB','vuong','goc','l80'],NEN=['tron','O','A','B','AB'],HA=[...NEN,'BM','M','MC','C','MD','D','I','OM','OC','vC','OD','vD','OI','vI'],HC=[...HA,'CD','OK','K'];
[
 {has:[],segs:[{d:['ho','A','B']},{d:['C','AC','CB','AB','vuong'],p:['C']},{d:['l80','goc'],p:['l80','goc']},{p:['AB']},{p:['A']},{p:['AC']},{d:['hoi'],p:['CB']}],again:[{p:['A']},{p:['AC','AB']},{p:['CB']}]},
 {has:[...TG,'hoi'],segs:[{},{},{}],ask:{p:['AC','CB']}},
 {has:[...TG,'hoi'],segs:[{p:['CB']},{p:['AC','AB']},{p:['AB']},{}]},
 {has:TG,segs:[{p:['C']},{p:['CB','AC']},{},{p:['AC','AB']},{}]},
 {has:[],segs:[{d:['tron','O','A','B','AB','BM','M']},{d:['MC','C','MD','D','I'],p:['I']},{d:['OM'],p:['OM']},{d:['OC','vC'],p:['vC']},{d:['OD','vD'],p:['vD']},{d:['OI'],p:['I']}],ask:{p:['I']},done:['vI']},
 {has:HA,segs:[{p:['vC','vD']},{p:['vI']},{p:['OM']},{d:['tron2'],p:['C','D','I']},{p:['M','C','O','I','D']}],again:[{p:['OM']},{},{p:['C','D','I']},{p:['tron2']}]},
 {has:[...NEN,'I'],segs:[{p:['A','I']},{d:['OA','l6','OI','vI'],p:['vI','OA']},{p:['OI']},{d:['OB'],p:['O']}],ask:{p:['OI','O']},done:['l3']},
 {has:[...NEN,'I','OA','OB','OI','vI','l6','l3'],segs:[{d:['seg'],p:['seg']},{h:['seg'],d:['quat'],p:['quat']},{p:['OI','AB']}],ask:{h:['quat'],d:['seg'],p:['seg']}},
 {has:HA,segs:[{d:['CD'],p:['M']},{d:['OK','K'],move:1,p:['K']},{p:['OK','K']}],ask:{p:['M']}},
 {has:HC,segs:[{d:['H'],p:['H','K']},{d:['vH'],p:['CD','vH']},{d:['tOHK','tOIM'],p:['O','vH','vI']},{},{h:['tOHK','tOIM'],d:['tOCM'],p:['vC','H']},{h:['tOCM'],p:['OK']},{move:1,p:['K']}],again:[{p:['OI','OK']},{d:['tOHK','tOIM'],p:['O']},{h:['tOHK','tOIM'],p:['H','vC']},{move:1,p:['K']}]}
].forEach((c,i)=>{const s=HINH[i];s.has=c.has;s.done=c.done;for(const k of['segs','again'])c[k]?.forEach((q,j)=>s[k][j][2]=q);if(c.ask)s.ask[2]=c.ask;
  if(s.segs.length!==c.segs.length||(c.again&&c.again.length!==s.again.length))console.error('Lệch phần diễn ở',s.t)});
const LESSONS=[
{id:'he-phuong-trinh',name:'Hệ phương trình',key:'hpt1',steps:HPT,topic:'hệ phương trình, nghiệm nguyên',end:['Cùng dấu thì trừ, khác dấu thì cộng','Chưa khử được thì nhân trước','Trừ số âm thành cộng','Xong nhớ thay lại để kiểm tra']},
{id:'cau-4-5',name:'Câu 4, 5: lượng giác, đường tròn',key:'hinh1',steps:HINH,topic:'tỉ số lượng giác và đường tròn (tiếp tuyến, dây, viên phân)',end:['Câu 4: CB ≈ 114,25 m, AB ≈ 139,48 m','5a: góc vuông cùng nhìn OM','5b: OI = 3 cm, góc AOB = 120°, S = 12π − 9√3 ≈ 22,11 cm²','5c: OK = R² : OI không đổi']}
];
