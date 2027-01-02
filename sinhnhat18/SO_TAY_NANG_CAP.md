# Sổ tay nâng cấp — Sinh nhật thứ 18

File này ghi lại **mọi yêu cầu của Khôi** và những gì đã làm, để không bị quên dù cuộc trò chuyện dài.
Claude: đọc file này trước mỗi lần sửa game, và cập nhật nó sau mỗi lần sửa.

## Cách gọi tên trong game (từ của Khôi → trong code)

| Khôi gọi | Trong code |
|---|---|
| **Cửa 1, cửa 2, … cửa 5** (Khôi gọi "cửa", KHÔNG gọi "chương" nữa — báo cáo cho Khôi cũng dùng "cửa") | `Chapter` (cửa 1), `Chapter2` … `Chapter5`; đoạn tiệc sinh nhật là `Game` (mở đầu) |
| Chữ thoại chạy từng chữ | `go_so_chu()`, `GO_CPS`, `GO_NGHI` (ngắt ở dấu câu), vẽ trong `UI.ve_thoai()` |
| Đường đỏ (sau đoạn thổi nến, bạn về, đi ngủ) | Cái vực: `build_chasm()`, `load_chasm()`, pha `JUMP` / `DUONG` |
| Đường đỏ lần 2 | `load_chasm(bridge=True)` trong `ph_nem` |
| Hướng dẫn | **Là các mảnh giấy vàng trong game** (`GIAY_DOC`). Bảng hướng dẫn cũ đã xoá hẳn. |
| Cánh cổng ở sân nhà | `nodes['gate']` + `nodes['gate_gl']` trong `build_house()`, cảnh nói: `ph_cong`, thoại: `CONG_THOAI` |
| Đèn pin + mảnh giấy cổng ném ra | `bat_dau_nem()`, `nem_tick()`, hằng số `DEN_NEM_TOI`, `GIAY_NEM_TOI` |
| Chữ trên các mảnh giấy | `GIAY_DOC` (giay = Shift, ma_cua = mật mã cửa, ma_ket = mật mã két) |
| Mật mã cửa cầu thang / két | `MA_CUA = "18"`, `CODE = "7 4 1 9"` |
| Ổ khoá số + két phóng to | `mo_zoom()`, `zoom_tick()`, `xong_zoom()`; vẽ: `ve_zoom()` |
| Trần nhà | `WALL_H`, `FLOOR2_Y`, `WALL_H2`; chạm trần: `tran_at()` |
| Tranh, đèn ngủ | `add_tranh()`, `build_den_ngu()`, cuối phần đồ đạc trong `build_house()` |
| Thằng mù chết / lật xác / moi tim | `xac_tick()`, `xac_pose()`, `moi_tick()`, `vet_tick()`; tim: `build_tim()` |
| Tương tác (phải nhìn vào vật) | `interact()`: hàm `nhin()` + `them()` — tầm với, độ lệch tâm, tường chắn |
| Két báo động | `bao_dong_ket()`, `bao_dong_tick()`, `BAO_DONG_LAU`; tiếng `coi`, `tach` |
| Bấm chuột vào két / ổ khoá | `zoom_tick()`; kích thước chung `ZK`, `ZT`, `zk_banh()` |
| Cổng sân cảm ơn + cho bước qua | nhánh `gate` trong `interact()`, `mo_loi_cong()`, `ph_house` |
| Mở đầu nghĩa trang (cổng đỏ → cổng sắt, mũi tên máu) | `Chapter2.mo_dau()`, `NG_MO_DAU`, `NG_MO_Z`; khói: `khoi_tick()` |
| Đầu lâu dưới đất / đặt lên bệ | `NG_DAU_DAT`, `NG_KEU_XA`, `dat_dau_len_be()`, `cam_dau()` |
| Thần chú chữ chạy | `"{CHU}"` trong `start_ritual()`, thay ở `Chapter2.draw_hud()` |
| Chương 3: đường đỏ đi cùng bộ xương | `DnWorld.build_cau()`, phase `'CAU'`, `DN_CAU_Z1`, `DN_CAU_SPAWN` |
| Chương 3: bản đồ đền | `DN_X0/X1/Z0/Z1`, `DN_GIUA`, `DN_PHONG_Z`, `build_chapels()`, `build_throne()` |
| Chương 3: 4 cột quỷ | `DN_SEALS`, `dn_build_cot_quy()` |
| Chương 3: con quái (nhìn thì đứng im) | `class DnQuyHon`, `DN_QUY_SPD`, `DN_QUY_SPD_XA`, `DN_QUY_BAT`, `DN_NHIN_DU`, `DN_QUY_LUI` |
| Chương 3: có đang nhìn quái không | `Chapter3.nhin_quy()`, `thay_xuyen()`, `DN_NHIN_COS` |
| Chương 3: bẻ cổ | `be_co()`, `be_co_tick()` |
| Chương 3: tia sáng gộp, cột bùa | `bat_dau_cuon()` (giờ là cảnh gộp), `hop_tick()`, `DN_CIRCLE` |
| Chương 3: dán bùa, tan biến, chìa, cổng | `dan_bua()`, `tan_tick()`, nhánh trong `Chapter3.interact()` |
| Chương 3: tờ giấy vàng có hình | `DN_GIAY_QUY`, `ve_to_giay_hinh()` |
| Câu nhân vật nói (mới) | lần đầu gần quái: `GAN_QUAI_LAN_DAU`; bắn gục: trong `xac_tick()` |
| Giơ giấy lên đọc | `ve_giay()` trong `class UI`, `ve_to_giay()` |
| Thanh công cụ (icon) | `_icon_ve()` (vẽ pixel 16×16), `ve_thanh_do()` |

## Nguyên tắc làm việc
- Chỉ đổi đúng những gì Khôi nói. Không tự đổi ngoại hình, tên, nội dung khác. Muốn đổi thêm thì HỎI trước.

## Yêu cầu và trạng thái

### ✅ 1. Đường đỏ lần 1 thành đường thẳng như cây cầu ở lần 2
- Yêu cầu: không phải nhảy qua lại các cột nữa, đi thẳng như cây cầu ở lần thứ 2.
- Đã làm:
  - Lần đầu vào vực dùng luôn cây cầu đá thẳng có lan can (`load_chasm(bridge=True)`).
  - Sửa lỗi: cột đá đã ẩn nhưng vẫn làm mặt đất vô hình → đi trên cầu bị nhấp nhô. Giờ có cầu thì bỏ cột.
  - (Dòng nhắc ở màn vực sau đó đã xoá cùng các hướng dẫn khác — xem mục 2.)
- Ghi chú: cú hù "cột cuối trượt đi" của lần 1 không còn (vì không còn cột). Nếu muốn có cú hù khác trên cầu thì báo.

### ✅ 2. Xoá hết hướng dẫn
- Xoá HD1–HD12: các bảng trước mỗi chương, chữ nhắc phím dưới màn hình, dòng nhắc ở màn vực.
- Giữ lại các dòng tương tác kiểu "[E] Nhặt …", "[E] Mở …", "Bấm E để nói tiếp" (không phải hướng dẫn, là nút bấm).
- (Sau đó Khôi nói rõ: hướng dẫn = mảnh giấy vàng → đã xoá hẳn khung `HUONG_DAN`.)

### ✅ 3. Cánh cổng ở sân nhà
- Cổng thanh sắt → cổng đá giống cổng ở đường đỏ (thu nhỏ cho vừa lối ra hàng rào), ký tự đỏ thở nhịp, con mắt nằm giữa vòng ký tự và biết nói.
- Người chơi bước ra đứng xa cổng hơn (4,2 m) để nhìn thấy cả cổng.
- Thoại mới (`CONG_THOAI`):
  1. (mình) Mình vừa... bước ra từ trong cánh cổng đó à.
  2. Muốn sống và rời khỏi nơi đây thì đưa cho ta trái tim của hắn.
  3. Gợi ý cho ngươi là hắn bị mù, nên cứ yên tâm.
  4. Hắn ăn kẹo đồng là nằm thôi ấy mà.
  5. Ngươi chỉ việc mở két sắt là sẽ thấy khẩu dân chủ thích phát kẹo cho bé ngoan luôn ấy mà.
- Bỏ các câu cũ (tên cổng chạy chạy, "ba mươi giây", dặn giữ Shift…) và cái xúc tu đưa đèn.
- Nói xong cổng ném ra: **đèn pin đang bật** (lộn 2 vòng trên không, rơi xuống xoay vài vòng trên sàn, ánh đèn quét quanh sân) và **mảnh giấy nhàu vàng**. Camera cúi nhìn theo đèn pin.
- Phải tự nhặt (E). Nhặt đèn → cầm tay phải, đèn vẫn sáng. Nhặt giấy → cầm tay phải, đèn sang tay trái.
- Cầm giấy: tờ giấy thập thò góc dưới màn hình; bấm **E hoặc chuột trái** → giơ lên giữa màn hình (kiểu cầm bản đồ Minecraft), bấm lần nữa → hạ xuống. Giấy ghi "Shift / để đi rón rén".
- Lưu game giữa chừng rồi vào lại: đèn + giấy nằm sẵn dưới sân nếu chưa nhặt.

### ✅ 4. Thanh công cụ có icon
- Mỗi ô đồ có icon vẽ kiểu pixel như Minecraft: đèn pin, mảnh giấy nhàu vàng, súng, súng sốt, thánh giá, cuộn giấy, chìa khoá, kiếm. Dùng cho mọi chương.
- Ô thứ 4 trong nhà (trước để trống "thanhgia") giờ là Mảnh giấy.

### ✅ 5. Thanh đồ gọn
- Bỏ hộp TAY TRÁI / TAY PHẢI, bỏ chữ. Chỉ còn ô số + icon. Ô cầm tay phải viền trắng, tay trái viền xanh.
- 8 ô: tay không, đèn pin, súng, giấy Shift, mật mã cửa, mật mã két, chìa két, trái tim.

### ✅ 6. Xoá độc thoại từ lúc đi ngủ đến hết game
- Xoá mọi câu nhân vật tự nói một mình (nằm giường, vực, nhà, nghĩa trang, đền, con pet, kết).
- GIỮ câu nhân vật trả lời khi nói chuyện với Bộ Xương / Chúa Quỷ (không phải nói một mình).
- Đoạn hội thoại nào rỗng thì game chạy tiếp luôn — Khôi điền câu mới vào chỗ `self.start_dialog([ ... ])` rỗng là được.
- Câu mới: lần đầu thằng mù lại gần (< 5,5 m): "Cảm giác như có bước chân và tiếng thở của ai đó."; bắn gục nó: "Eo ơi, mình phải moi tim nó sao? Kinh quá."

### ✅ 7. Căn nhà
- Trần tầng 1: 2,7 → 3,2 m; tầng 2 cao 3,0 m. Nhảy trong nhà đầu chạm trần là dừng (không xuyên).
- Không mở rộng mặt bằng (phòng vẫn cùng kích thước) — trần cao làm phòng đỡ bí. Muốn phòng rộng hơn thì báo.
- Tủ: có kệ gỗ ngay dưới mỗi món đồ. Ngăn kéo là cái khay, kéo ra thì đồ nằm trong khay.
- 7 bức tranh (trăng đỏ, chân dung mắt đỏ, ảnh gia đình bị cào mặt) + 3 đèn ngủ có ánh sáng vàng.

### ✅ 8. Tiến trình mới trong nhà
1. Tủ bếp tầng 1: mảnh giấy mật mã cửa (18).
2. Cửa lên cầu thang có ổ khoá số 2 bánh: E → phóng to, A/D chọn bánh, W/S hoặc lăn chuột đổi số, E mở. Đoán được (18 = tuổi).
3. Tầng 2: tủ quần áo có chìa khoá két, ngăn kéo bàn có mảnh giấy mật mã két (7 4 1 9).
4. Két: E → mặt két phóng to; E cắm chìa (chìa trượt vào rồi xoay); A/D hoặc lăn chuột xoay núm, E chốt từng số. Sai thì kêu cạch, thằng mù nghe thấy.
5. Trong két: súng + hộp đạn (bỏ "cục đỏ").
6. Bắn thằng mù: máu phun nhiều, nó giật ngửa, hiện vết đạn rỉ máu. Chết thì đổ sấp xuống, vũng máu loang dần.
7. E "Lật xác lên" → cúi xuống, xác lăn ngửa. E "Moi tim" → ngồi xuống từ từ, thọc tay vào ngực, giật giật, máu phun, rút trái tim đang đập ra; ngực để lại lỗ toác. Tim cầm trên tay vẫn đập.
8. Đưa trái tim cho cổng → cổng mở.

### ✅ 9. Đợt sửa tiếp theo
- Bỏ dòng nhắc phím trong màn ổ khoá / két (Khôi: người chơi đã biết điều khiển từ đầu).
- Két nhập sai đủ 4 số: "tạch" một cái → đứng bật dậy → chữ **TRỐN ĐI!** nháy đỏ → két hú còi 9 giây, đèn đỏ nhấp nháy → thằng mù nghe thấy, tỉnh dậy, lao tới chỗ két.
- Két / ổ khoá dùng chuột được: hiện con trỏ; bấm nửa phải/trái núm = xoay 1 số, giữ chuột = tự xoay liên tục; bấm giữa núm = chốt số; bấm lỗ khoá = cắm chìa. Ổ khoá số: bấm nửa trên/dưới bánh số; bấm càng khoá để mở. Bấm ra ngoài / chuột phải / Space = buông ra. Phím vẫn dùng được.
- Xoá chức năng vào thẳng chương (VAO_THANG, cờ --ch1…, mục "Chọn chỗ bắt đầu"). Menu: Tiếp tục / Chơi mới / Cài đặt / Thoát.
- Tương tác phải **nhìn vào vật**: tâm màn hình chĩa vào, trong tầm tay (~2,3 m), không có tường chắn. Hết cảnh đi hành lang lúc nào cũng hiện "E mở cửa", hết mở tủ xuyên tường.
- CHƯA làm to nhà (mặt bằng giữ nguyên, chỉ nâng trần). Khôi bảo "làm cả hai càng tốt" — để sau nếu vẫn thấy chật.

### ✅ 10. Cuối chương 1 → chương 2 (nghĩa trang)
- Dòng mục tiêu: GIỮ (Khôi: như cái đèn soi cho người chơi biết làm gì tiếp) → luôn cập nhật cho mọi đoạn mới.
- Đưa tim → cổng nói "Cảm ơn vì đã giúp ta." → mục tiêu "Bước vào cánh cổng" → tự bước vào → đường đỏ → nghĩa trang.
- Mở đầu nghĩa trang (khoảng 17 giây, đèn pin bật, chưa điều khiển được):
  quay lại thấy cổng đỏ (lòng cổng xoáy đỏ, khói cuộn quanh viền) → khói dày lên, cổng đỏ hoá thành cổng sắt nghĩa trang,
  Cổng: "Cảm ơn đã giúp ta được giải thoát." → quay lại cúi nhìn mũi tên vẽ bằng máu: "Máu à! Chỉ đi đâu vậy?" →
  tự bước vài bước, nhìn quanh: "Nghĩa trang?" → trả quyền điều khiển.
- Sửa lỗi cũ: cổng sắt lối vào trước giờ nằm lọt trong bức tường nên không ai thấy.
- Bệ đá chỉ còn bệ trống + cổng phong ấn. Đầu lâu lăn dưới đất (có mũi tên máu thứ hai chỉ tới).
  Lại gần: "???: Hình như có người đến hả. Cứuu!!" → E nhặt đầu lâu (cầm trước mặt) → E đặt lên bệ → đầu lâu nói như cũ.
- Tìm xương + lời thoại giữ nguyên. Câu thần chú "Ael'thar..." → ký tự loằng ngoằng chạy liên tục (như tên cổng lúc đầu).
- Lúc đọc phép, ký tự trên cổng phong ấn sáng dần. Xong thì cổng hoá khói rồi biến mất, để lại cổng trắng.
- Bộ xương đi ra đứng chờ trước cổng trắng; người chơi lại gần thì cả hai cùng đi vào.

### ✅ 11. Chương 3 (đền) làm lại
- Qua cổng trắng: cùng bộ xương đi trên con đường đỏ (cầu đá + lan can như 2 lần trước), bộ xương đi cạnh/đi trước một chút.
  Hết cầu là cổng trắng của tiền phòng → giữ nguyên đoạn hai cánh cổng, mỗi người vào một cánh.
- Lời bộ xương mới: "Thứ ở trong đó… ngày xưa cũng từng là người." / "Mọi người xa lánh nó, coi nó như không hề tồn tại." /
  "Chuyện đó tích tụ mãi, tích tụ mãi, rồi nó bị quỷ hoá." / "Ta chỉ biết thế thôi."
- Bản đồ mới, rộng hơn (60 × 62 m, trước 44 × 50): gian giữa có hai hàng cột lớn; hai bên 6 gian phòng tối, mỗi gian một lối vào;
  4 gian có CỘT QUỶ (cao, sừng, mắt đỏ, nhe răng, tấm bảng phủ bụi); cuối đền là bức tượng lớn, sau tượng là cổng khổng lồ.
- Vào đền: dưới đất có tờ giấy vàng cũ khoanh vòng máu, không phát sáng (tối thì khó thấy), phải nhìn trúng mới nhặt được.
  Giơ lên xem (E / chuột trái): bên ✓ người nhìn thẳng vào con quái, bên ✗ người quay lưng, con quái áp sát sau lưng.
- Con quái: GIỮ NGUYÊN NGOẠI HÌNH CŨ (con Chúa Tể to, chùm mắt đỏ, miệng dọc, xúc tu) — Khôi chỉ đổi cách hoạt động, KHÔNG đổi hình.
  (Có lúc Claude lỡ tự vẽ con mới, Khôi nhắc nên đã trả lại hình cũ.)
  ĐANG NHÌN thì đứng im như tượng, cả xúc tu cũng đứng; quay đi thì nó lướt lại gần (có tiếng lê bước khi ở gần).
  Sát lưng mà không nhìn → camera bị bẻ ngoặt ra sau, nó cúi chùm mắt/miệng xuống ngoạm → chết.
  Lau cột / giơ giấy đọc / đang nói chuyện = tính là KHÔNG nhìn.
- Cân bằng (đã cho máy tự chơi thử): tốc độ 2,0 m/s khi gần, 3,4 m/s khi còn xa >15 m.
  Thêm luật: nhìn chằm chằm vào nó ≥1,5 giây thì lúc quay đi nó chùn lại, lùi vào bóng tối 1,6 giây (hợp truyện: nó ghét bị nhìn thấy).
  → Nhịp chơi được: lau 2–3 giây, quay lại nhìn chằm chằm ~1,5 giây, lau tiếp. Lau tham quá là chết.
  Thánh giá vẫn dùng được: đẩy nó lùi 2,5 m. Súng bắn không ăn thua.
- Lau đủ 4 cột: mỗi cột bắn một tia sáng xuống đất, bốn tia từ từ trôi về giữa đền gộp lại, lóe sáng, rồi một cột mới mọc lên, trên đỉnh là lá bùa.
- Lấy bùa → đến sát con quái, nhìn thẳng vào nó, E "Dán lá bùa" → bùa dính lên mặt nó, nhân vật tự lùi vài bước,
  nó tan thành khói từ đầu xuống chân (khoảng 5 giây), nói "Cảm ơn… đã giải thoát tôi." → còn lại chiếc chìa khoá.
- Nhặt chìa → E ở cổng khổng lồ sau bức tượng → cổng tụt xuống đất, ánh sáng trắng → bước qua → hết chương.
- Bỏ: cuộn giấy, 8 chữ bay, "NÓ ĐANG THẤY BẠN", dòng nhắc phím chương 3. Chương 5 vẫn tự có kiếm (không cần cuộn giấy).

### ✅ 12. Sửa sau lần chơi thử đầu tiên của Khôi
- VĂNG GAME khi bắn con quái ở đền → đã sửa (bắn trúng giờ không tác dụng, không văng).
- Bỏ thánh giá trong đền (chương 5 vẫn có thánh giá riêng của nó).
- Đền: vòng ma pháp dưới đất ẩn lúc đầu, chỉ hiện ra cùng lúc cột bùa mọc lên.
- Nghĩa trang: bỏ vòng ma pháp dưới đất; bỏ HẾT cột đèn + đèn lồng (phải dựa vào đèn pin).
  Bệ đá → một cây cột đá khắc chữ cổ (sáng mờ). Đầu lâu nằm ngay dưới chân cột; nhặt rồi đặt lên đỉnh cột.
- Đầu lâu và xương giờ là VẬT PHẨM trong thanh đồ (icon đầu lâu / khúc xương, ô xương có số lượng), không cầm trước mặt nữa.

### ✅ 13. Hai lỗi nặng (Khôi chơi thử)
- Cổng ở sân: BỎ con mắt (Khôi không yêu cầu). Cổng nói bằng ánh đỏ toả ra, ký tự sáng lên khi nói.
- Thiết kế lại nội thất căn nhà như nhà thật (tủ/ngăn kéo giờ quay được 4 hướng: `tu(..., huong=)`, `keo(..., huong=)`):
  - Phòng khách: sofa sát tường tây, bàn trà, thảm, kệ TV + TV sát tường đông, tủ sách sát tường bắc.
  - Bếp: quầy bếp dọc tường bắc (bồn rửa, vòi, bếp nấu), tủ bếp TREO TƯỜNG ngay trên quầy, tủ lạnh ở góc, bàn ăn 4 ghế.
  - Phòng tắm: bồn tắm sát tường tây, bồn cầu ở góc, bồn rửa sát tường đông, TỦ GƯƠNG TREO TRÊN TƯỜNG phía trên bồn rửa (cánh tủ là tấm gương).
  - Phòng làm việc: bàn sát tường nam (đèn bàn, giấy tờ), ghế, NGĂN KÉO NẰM GỌN DƯỚI MẶT BÀN kéo ra về phía ghế,
    kệ sách đầy sách sát tường tây, KÉT SẮT dựa lưng tường đông, cửa quay ra phòng.
  - Phòng ngủ: đầu giường áp tường, tủ đầu giường + đèn ngủ, thảm, tủ quần áo sát tường tây quay ra phòng (xác treo bên trong).
  - Tầng 2: phòng ngủ trên (giường áp tường bắc, tủ đầu giường + đèn, bàn học sát tường đông có ngăn kéo, ghế, tủ áo);
    phòng ngủ sau (giường áp tường, tủ đầu giường); buồng kho (tủ hồ sơ quay ra phòng); gác xép (rương sát tường).
  - Tranh treo lại cho không đè lên tủ.
- Thằng mù LÊN ĐƯỢC TẦNG 2: mỗi tầng một lưới tìm đường; tiếng động ở tầng khác → nó đi tới chân/đầu cầu thang rồi leo
  (cao độ đổi theo bậc). Tiếng động qua sàn nghe nhỏ đi một nửa. Lang thang thỉnh thoảng tự lên/xuống tầng.
  Cửa cầu thang còn khoá thì nó không qua được (mở khoá rồi mới lên được). Chỉ tóm/bắn được khi cùng tầng.
  Xác/máu nằm đúng sàn tầng nó chết.
- Sửa lỗi cũ: tiếng động liên tục làm thằng mù đứng tính đường mãi không đi.

### ✅ 14. Căn nhà MỚI HOÀN TOÀN (Khôi: "thay map mới đi")
- Bỏ hẳn mặt bằng cũ chật chội. Nhà mới 20m x 14m, 2 tầng, trần 3.2m. Cửa trước ở đầu đông, một HÀNH LANG rộng 2.4m chạy dọc giữa nhà;
  mọi phòng mở cửa ra hành lang (không phòng nào phải đi xuyên phòng khác).
- Tầng 1 — phía bắc: sảnh cầu thang (tây) | bếp + bàn ăn 6 ghế | phòng khách. Phía nam: phòng ngủ | phòng làm việc (két sắt) | phòng tắm.
- Tầng 2 — phía bắc: sảnh cầu thang | gác xép | phòng ngủ trên (chìa + mật mã két). Phía nam: phòng ngủ sau | buồng trống | buồng kho.
- Cửa cầu thang (khoá số 18) nằm ở hành lang, đầu tây. Thằng mù vẫn lên xuống được 2 tầng.
- Đồ đạc đặt sát tường, không chắn cửa, ngăn kéo nằm dưới mặt bàn, két dựa lưng tường quay ra phòng.

### ✅ 15. Cửa sổ, ban công, nhà giữa rừng
- Tường ngoài 2 tầng có cửa sổ khung gỗ chữ thập (để trống, nhìn ra ngoài được nhưng không chui qua được). Nhà tắm cửa sổ đặt cao.
  Cửa sổ né hết tủ, tranh, kệ.
- Ban công tầng 2 phía trước, ngay trên cửa chính: cửa ban công ở cuối hành lang tầng 2, lan can gỗ 3 mặt, 2 cột đỡ xuống sân
  (thành mái hiên cho cửa chính). Thằng mù đi ra ban công được.
- Nhà nằm giữa rừng: đất rừng quanh sân, ~170 cây (thông + cây chết trơ cành) mọc dày sát rào, càng xa càng thưa,
  chừa lối mòn đất từ cổng đi vào rừng. Trong sân: 3 cây thông, 1 cây chết, bụi cây hai bên cửa chính, gốc cây, đá.
- Rào xi măng cao 2,2m → rào gỗ thưa ngang ngực để nhìn ra rừng (vẫn không trèo qua được).
- Màu sương ngoài trời hơi xanh xám hơn để bóng cây nổi lên. Cây ở xa/sau lưng không vẽ cho nhẹ máy.

### ✅ 16. Thằng mù trúng đạn / chết / moi tim
- Trúng đạn KHÔNG đứng im nữa: chỉ giật người rồi vẫn lao tới.
- Phát chết: đứng im 2 giây, tay chân từ từ thu về thẳng (chân hết dạng, tay xuôi), rồi mới từ từ đổ xuống.
- Nằm xuống: tay xuôi thẳng dọc người (trước bị đan chéo), hai chân khép.
- Moi tim: bỏ rung màn hình, bỏ máu văng, bỏ chớp đỏ; thay bằng vũng máu chảy ra từ ngực, loang rộng dần trên sàn.

### ✅ 17. Nghĩa trang: 8 khúc xương, xếp xương bằng tay
- Thêm khúc thứ 8: **Xương đòn**, nằm ở góc tường xa phía sau bên phải.
- Bỏ cột sáng nhỏ (wisp) ở chỗ xương.
- Mang xương về thì bỏ vào **một đống** cạnh cột đá (vẫn bấm E).
- Đủ 8 khúc thì sang màn **xếp xương**: cầm từng khúc trên tay, đất ở chỗ cần đặt sáng nhẹ lên, nhìn vào đó và **bấm chuột** thì tay từ từ đặt khúc xương xuống.
- Khúc cuối luôn là **cánh tay trái**: bấm đâu cũng bị "đặt nhầm" vào giữa hai chân, đầu lâu nói "Ể. Đặt nhầm rồi kìa. Chân giữa?". Sau đó bấm vào chỗ sáng để đặt lại cho đúng.
- Xếp xong thì nhân vật **tự đi ra xa** (khoảng 4,8 m) rồi quay lại nhìn bộ xương, sau đó mới đọc phép.
- Đọc phép xong, bộ xương quay mặt sang người chơi và chỉ nói "Cảm ơn cậu rất nhiều.", rồi cùng người chơi đi vào cổng trắng.

### ✅ 18. Ch3: con đường đỏ giống ch1, bảng chữ la tinh, thoại mới
- Con đường đỏ ở chương 3 giờ **dùng lại y nguyên vực + cầu đá của chương 1** (`build_chasm(bridge=True, tuong_sau=False)`): cầu, lan can, máu, xương, sọ, hai tượng thần bát lửa, vách đá, cả ánh sáng và sương của chương 1. Chỉ bỏ cột đá, cổng đỏ và vách sau cổng; cuối đường là cổng trắng vào tiền phòng. (Có lúc đã thử làm giống chương 4/5, Khôi bảo thích chương 1 hơn.)
- **Chữ la tinh** là tên gọi cho loại kí tự đặc biệt chạy loạn lúc đầu lâu đọc phép (Λ Δ Ξ Ψ Ω Σ Γ Φ Θ Π …). Trong code: `LA_TINH_NET`, `dn_build_bang_la_tinh`, node `bang_la_tinh`.
- Tiền phòng: có **bảng chữ la tinh** đứng (không chạy) sát tường giữa hai cổng. Vừa tới thì bộ xương đang đứng nhìn bảng, khoảng 2,4 s sau thì quay mặt về phía người chơi.
- Thoại cũ thay toàn bộ bằng 2 câu: "Bên đây là cánh cổng dẫn đến một nơi có cả ngàn con thây ma đang ở đó." / "Đối với một thằng 71 phép thần thông như ta thì dễ như ăn kẹo ấy mà." Sau đó bộ xương đi vào cổng của nó.
- Phần sau của chương 3 Khôi sẽ thiết kế lại.

### ✅ 19. Ch3: bên trong đền làm lại hoàn toàn (đến đoạn bắn đầu con quái)
- Vừa vào đền: xúc tu từ sâu trong đền túm đầu, kéo tới trước mặt con quái. Nó nói "Là anh sao.. Anh đến đón em sao.." rồi "Không. Không phải anh..", quăng người chơi vô cột. Cột đổ, vỡ vụn (để lại gốc cột), người chơi chống tay xuống sàn rồi đứng dậy.
- Con quái đuổi theo. Súng lục bắn vào nghe "coong coong", 7 viên mới choáng. Shotgun 1 phát là choáng (choáng 3 s).
- Lại gần quá thì bị xúc tu đâm: 1 giây 1 lần, mỗi lần mất 10 máu. Người chơi có 100 máu, thanh MÁU ở góc trên bên phải (chỉ màn này).
- Cột quỷ thay bằng cần gạt cạnh cửa mỗi gian phòng; gạt thì cửa sập xuống. Quái đập cửa (cửa thường vỡ sau ~6 s).
- Phòng đầu tiên người chơi chạy vào có cái xác thối rữa. Đóng cửa, lại gần thì nó nói, rồi lật người lộ khẩu shotgun nằm dưới + 6 viên đạn. Nói hết 3 câu mới nhặt được súng. Nhặt xong thì cửa nổ văng ra. Các phòng khác trống, chỉ có bàn thờ nhỏ cắm 3 nén nhang.
- Sau ghế (ngai) có cuốn nhật kí, chỉ hiện khi đã có shotgun. Bấm vô là mở, mọi thứ đứng yên. Gồm 3 trang chữ, 5 trang trống, rồi trang "Chắc thời gian đã làm anh thay đổi. Nói yêu em đi."
- Lật thêm thì gấp sách, ngẩng lên thấy con quái dạng kinh dị ở xa đang từ từ tiến lại. Hiện chuột, bấm vô ô độc thoại để gõ chữ. Đúng chữ thì quái đứng im, game tự nạp đạn shotgun bắn vỡ đầu, máu văng tung toé. Gõ sai thì ô rung và xoá chữ. Chữ bí mật chỉ lưu dưới dạng mã băm, không hiện ở đâu.
- Chết thì chơi lại từ mốc: sau khi đứng dậy, hoặc sau khi nhặt shotgun.
- (Đoạn mở cổng tạm thời đã thay bằng mục 20.)

### ✅ 20. Ch3: chìa khoá, đốm lửa, kí ức con quái, tỉnh dậy, đá cổng
- Nổ đầu xong thì con quái đổ xuống, một xúc tua đưa chìa khoá ra rồi thả xuống sàn. Thân nó chớp tắt, bốc khói rồi tan thành **một đốm lửa nhỏ**. Có mốc lưu ở đây.
- Nhặt chìa rồi ra cổng sau ghế mà chưa xem kí ức thì cổng báo **"LỖI. Cánh cổng không nhận chìa."** (đèn đỏ nháy). Bắt buộc phải chạm vào đốm lửa (E).
- **Kí ức** (camera tự chạy, người chơi chỉ đứng nhìn; màu phim cũ, viền tối, nhạc hộp nhạc):
  1. Đôi nam nữ dắt tay đi trong công viên (có tiếng chim). Hai người đi cách nhau vừa phải, hai bàn tay chỉ chạm nhau ở giữa.
  2. Vẫn công viên: đứng cách nhau 1 m tặng quà cho nhau (tay không dính vào nhau), tặng xong chàng trai bước lại gần, xoa lên đỉnh đầu cô gái.
  3. Ngồi ghế ngắm hoàng hôn, cô gái dựa đầu vào vai.
  4. Lễ cưới đông khách, cha làm phép, chuông nhà thờ, khách vỗ tay.
  5. Dắt tay đi ngoài đường → camera quay sang hai gã núp bụi: "Hai con mồi này ngon này." → quay lại, một toán người từ bụi hai bên ra bắt cả hai.
  6. Phòng giam: tên cai ngục đứng gác ngay cạnh phòng từ đầu. Chàng trai nói câu thề, rồi dụ: "Tao có mẹo cho mày kiếm được nhiều hơn cả công việc này gấp ba lần cơ." Tên gác sịch lại gần, ghé vào song sắt. "Mẹo mày bé rồi." → túm đầu đập vô song sắt, nó khuỵu gối gục vào song sắt (bất tỉnh). Chàng trai quỳ xuống thò tay vào túi quần nó lục lấy chùm chìa (leng keng), giơ lên trước mặt (camera cận cảnh), rồi thò tay ra mở khoá và chạy.
  7. Phòng nghi lễ: vòng tròn đỏ quanh cô gái, 3 bàn thờ (tim, gan, trống). "Mày đến đúng lúc ghê, đang tiện thiếu đôi mắt."
  8. Người chơi điều khiển chàng trai, túi đồ có **gậy sắt**. Đánh thì bọn nó toé máu và ngã (không chết, 3–5 s sau đứng dậy), người mới từ cửa kéo vào. Sau 26 s hoặc 10 cú trúng thì bị vây kín, màn hình dính máu, mờ dần, một tên thò tay vô màn hình rồi tối đen.
- **Tỉnh dậy**: bộ xương vỗ mặt 2 cái, nói "Mày mệt quá ngủ quên à hay say mê nhan sắc con mụ đó". Cùng đứng dậy, người chơi độc thoại "Thì ra chúng có liên quan tới nhau".
- Đi tới cổng cùng bộ xương (nếu chìa còn dưới sàn thì bộ xương tự cúi nhặt). Nó nói "Lỗi à?", lấy đà đá vô cổng, "Lỗi này.", lấy chìa từ người chơi cắm vô, cổng mở, nó bước sang bên. Đi qua cổng là hết chương như cũ.

### ✅ 21. Ch4: cổng đỏ ở tiền phòng (đã bỏ)
- Từng đổi cổng chính tiền phòng chương 4 sang mẫu cổng đỏ chương 1/2. Sau đó cả tiền phòng đã bị xoá (xem mục 23).

### ✅ 22. Ch4 + Ch5: con đường đỏ giống chương 1
- Bỏ con đường lát gạch đỏ + chậu lửa ở chương 4 và chương 5. Thay bằng đúng vực + cầu đá chương 1 (xương, máu, sọ, hai tượng thần bát lửa, ánh sáng như ch1), giống chương 3 (`dung_duong_chuong1`).
- Chương 4: đi hết cầu thì sang khoảng không như cũ.
- Chương 5: đi quá giữa cầu một chút thì Chúa Quỷ hiện ra phía sau (đứng trên bờ xuất phát), mọi thứ sau đó như cũ.

### ✅ 23. Ch4: bỏ tiền phòng, cảnh vòng ma pháp phù phép hai khẩu súng
- Bước qua cổng cuối chương 3 là đứng ngay đầu con đường đỏ. Không còn tiền phòng, không còn đoạn bộ xương đưa súng phù phép.
- Camera tự quay sang trái: bộ xương đang **ngồi khoanh chân**, nhìn vòng tròn ma pháp đỏ dưới đất. "Ta nhớ ra cái này là cái gì rồi." / "Đưa hết súng của ngươi đây cho ta."
- Bộ xương đứng dậy, lại gần. Người chơi bấm E (hoặc click) **một lần** là đưa liền **từng khẩu một bằng hai tay**: súng lục trước, shotgun sau.
- Bộ xương quay lại ngồi khoanh chân, đặt hai khẩu vào vòng, đọc phép bằng kí tự chạy không đọc được. Vòng sáng dần, rung, rồi **nổ bùm**: cả hai văng ra xa, người chơi nằm ngửa choáng rồi đứng dậy, bộ xương cũng gượng dậy.
- Bộ xương nhặt hai khẩu súng đã phù phép, cầm ngang trước ngực đưa cho người chơi: "Đó, phù phép xong rồi." / "Ta cũng chả biết nó làm được gì nữa. Chắc là vô hạn đạn, hoặc là tăng dam, hoặc cũng có thể cả hai đó." Rồi đi tiếp con đường như mọi khi.
- **Hai khẩu súng phù phép (ch4 + ch5)**: không bao giờ hết đạn, không cần nạp (bấm R chỉ hiện "Súng đã phù phép, không cần nạp đạn.").
  - **Súng lục bạc**: bấm nhanh bắn nhanh (0,06 s giữa hai phát). Sát thương giữ nguyên, KHÔNG tăng.
  - **Shotgun**: 0,8 s một phát. Ch4: 12 (30 nếu trúng mồm). Ch5: tóe mảnh như súng sốt (6 mảnh × 2).
- Thanh đồ ch5 có thêm ô Shotgun ngay sau súng lục (các ô sau lùi một số).
- Bản lưu chương 4 đã có súng phù phép thì tải lên là bỏ qua cảnh này, có sẵn cả hai súng.

### ✅ 24. Ch4: Vật Tế thay cho con pet
- Vừa qua cổng sang khoảng không: người chơi quay sang hỏi ông Xương "sao ông lại chỉ còn mỗi bộ xương vậy?" và "người đàn ông trong kí ức lúc nãy… là sao?". Ông Xương mới nói "Ta từng là—" thì không báo trước gì cả: khói đen phụt ra sau lưng ông, con quái trong khói chồm ra, dùng bốn tay ôm lấy ông, siết càng lúc càng chặt (xương kêu răng rắc) rồi bóp vỡ tung: chỉ có xương vụn bay toé khắp nơi (ông là bộ xương nên không có máu). Ông Xương chết hẳn.
- **Vật Tế**: xác người khâu vá, đầu dê, 4 tay người bò như nhện, 2 chân người lê lết phía sau, bụng bị khoét rỗng (chỗ tim gan bị moi ra) rỉ sáng đỏ.
- Đánh 3 giai đoạn, mạnh và nhanh dần (thanh máu quái có vạch ở 2/3 và 1/3):
  1. Bò bằng 4 tay. Vồ (vòng đỏ dưới đất báo chỗ rơi) rồi chồm lên gào, lộ cái lỗ ở bụng: lúc đó bắn ăn gấp 3. Lại gần thì cào.
  2. Tự giật đầu dê ra (đầu lăn dưới đất), từ cổ trồi ra chùm xúc tu. Nhanh hơn. Xúc tu quét vòng quanh (vòng đỏ, lùi ra xa) và đâm thẳng (vệt đỏ dưới đất, né sang bên). Đâm xong xúc tu kẹt dưới đất: bắn ăn gấp 3.
  3. Giật đứt hết tay chân người, thân nhổng lên trên 6 xúc tu làm chân. Nhanh nhất, đâm 3 vệt toé quạt, đòn đau hơn.
- Người chơi có 100 máu (vồ 25, cào 15, quét 20, đâm 22; giai đoạn 3 đau hơn 1/4). Còn nửa máu thì màn hình sáng nhẹ, mặt ông Xương hiện giữa màn hình: "Ta sẽ giúp ngươi." Hồi đầy máu, chạy nhanh gấp 1,5 trong 35 giây. Chỉ một lần.
- Chết: hoá tro từ từ (tàn lửa bay), còn lại đống tro, quả tim còn đập thoi thóp, lá gan và chìa khoá. Nhặt chìa thì người chơi độc thoại: "Thì ra đây là tim với gan của con vật bị moi ra, rồi đặt lên bàn thờ trong kí ức của cô gái kia." Cổng mới mọc lên như cũ.
- Lúc chuyển giai đoạn nó **bất tử** (thanh máu xám, dòng "NÓ ĐANG TỰ XÉ XÁC MÌNH — ĐẠN KHÔNG XI NHÊ") và làm chậm cho thấy rõ:
  - Sang giai đoạn 2 (~5 giây): chồm lên, hai tay trước nắm lấy đầu dê của chính nó, kéo căng (dải thịt giãn ra), giật đứt, ném xuống đất, rồi xúc tu tuôn ra từ cổ.
  - Sang giai đoạn 3 (~6,5 giây): xúc tu quấn lấy từng chân, từng tay người, kéo căng rồi giật đứt ném đi, lần lượt sáu cái. Mất hết chân thì thân sụp xuống, rồi sáu xúc tu mọc ra nhấc nó lên cao.
  - Mỗi lần giật đứt: nháy đỏ, rung, máu toé màn hình.
- Ông Xương giúp: rìa màn hình sáng trắng như tinh linh bao quanh (đốm sáng trôi quanh viền), giữa màn hình không bị trắng. Mặt ông Xương nhỏ, rõ, ở trên cùng, có số giây đếm ngược và thanh vàng. Sức mạnh (chạy nhanh) kéo dài 35 giây, 3 giây cuối nhấp nháy, hết thì báo "Sức mạnh của ông Xương đã tan." Máu hồi đầy giữ nguyên.
- Sân đánh là **đồng cỏ** ban đêm, rộng hơn trước (bán kính 40 m thay vì 27 m): cỏ xanh lốm đốm cỏ khô, khóm cỏ mọc lên, vài bông hoa dại trắng. Quanh rìa có **hàng rào gỗ** (cọc + hai thanh ngang) khép kín làm giới hạn.
- Cuối con đường đỏ có **cánh cổng đá với màn sáng đỏ**; bước xuyên qua thì loé trắng rồi ra đồng cỏ. Trong đồng cỏ, cánh cổng đó (đã tắt sáng) đứng ngay sau lưng chỗ người chơi xuất hiện. Đoạn đường nối cũ và hai bức tường đỏ đã bỏ.
- Con pet cũ đã xoá khỏi code. Chìa khoá trong túi đồ chương 5 đổi tên thành "Chìa khoá Vật Tế rớt ra".

### ✅ 25. Mọi cánh cổng giống nhau, một màu trắng
- Tất cả cánh cổng từ đầu nghĩa trang trở đi dùng chung một kiểu: khung đá + màn sáng **trắng** ở giữa + đèn trắng chiếu ra.
  - Chương 3: hai cánh cổng ở sân (trước là màu xanh tím) giờ trắng.
  - Chương 4: cổng cuối đường đỏ (trước là đỏ) giờ trắng; cổng đứng sau lưng chỗ xuất hiện trong đồng cỏ sáng trắng rồi tắt dần trong 3 giây (cổng đóng lại sau lưng); cổng mới mọc lên cuối đồng cỏ cũng dùng chung kiểu.
  - Chương 5: cổng về thế giới thực trước chỉ có khung đá, giờ có thêm màn trắng.
- Ngoại lệ giữ nguyên: các cánh cổng ở chương 1 cho tới lúc bước vào nghĩa trang (cánh cổng nói cảm ơn đã giải thoát).
- Không đụng: cổng phép tím sau lưng Chúa Quỷ ở chương 5 (đó là phép của nó, không phải lối đi), cổng công viên trong kí ức.

### ✅ 26. Thanh đồ: hiện icon shotgun
- Ô shotgun trên thanh đồ trước để trống (vẫn cầm, vẫn bắn được). Giờ hiện icon như các món khác.

### ✅ 27. Chương 5 làm lại: hư không + con mắt (phần 1)
- **Chương 5 cũ đã xoá hết**: con đường đỏ, Chúa Quỷ cao 9 m, trận Quỷ Tướng, kiếm, súng sốt, cổng về thế giới thực, cảnh phòng ngủ thật… Chỉ giữ lại **ba cảnh hồi tưởng** (mẹ vẽ bùa → bố bị xe tông → mẹ đeo vàng ngồi cạnh người đàn ông khác).
- Bước qua cổng trắng cuối đồng cỏ → **hư không**: đen ngòm, không sàn, không tường, đi mãi không hết (chỉ có vài hạt bụi li ti mờ để biết mình đang đi).
- Đi chừng 6 giây thì **Chúa Quỷ hiện ra: chỉ là một con mắt khổng lồ** (lòng trắng vàng đục, gân máu, mống đỏ, con ngươi xẻ dọc như mắt rắn, dây thần kinh lủng lẳng phía sau). Nó mở mắt ra từ từ, thỉnh thoảng chớp, lúc nói thì phập phồng.
- **Không bắt người chơi đứng im**: vừa nói chuyện vừa đi lại, quay người được. Đi đến đâu con mắt trôi theo đến đó, quay đi đâu nó trôi vòng lại trước mặt.
- Lời thoại theo đúng kịch bản của Khôi: đội trưởng / đội phó → "Dell." → trở lại nhân gian → "Ủa… đây không phải là mơ sao?" → có kẻ dùng ngươi làm vật trao đổi → "Vậy hắn là ai?" → **hồi tưởng** → "Biết hết được chưa?" → chọn.
- **Chọn**: hai ô "Được" / "Có con cak" (A/D hoặc rê chuột để chọn, E hoặc bấm chuột để trả lời).
  - **Có con cak**: vòng ma pháp đỏ hiện dưới chân, loé tím, bị ném vào **ngục tù** (phòng giam đá, song sắt, rơm, xích, đuốc ngoài hành lang, cửa sổ nhỏ lọt ánh trăng). Đi lại được 10 giây, rồi nhân vật tự ngồi xuống, cúi gục mặt, hiện dòng chữ "Tôi đã bị giam cầm ở đây mãi mãi." → chơi lại chương 5 từ đầu (không hiện bảng "BẠN ĐÃ CHẾT").
  - **Được**: con mắt kể về thiên thần Pha Sa (sẹo bên mắt phải), quỷ không lên được thiên đàng, con người giả dạng được… → "Loài quỷ như mày mà cũng đáng nói chuyện như bạn ta đấy à?" → một cái tay nhỏ thò ra từ con mắt bóp cổ, nhấc bổng lên, màn hình rung và mờ dần, con mắt áp sát lại → "Được… / Được… được… / Được rồi!" → thả ra → "Chờ một chút đã. Cánh cổng đó chưa mở." → "Thế ngươi có thể cho ta biết một chút thông tin về những thử thách ta đã trải qua không?" → màn "CÒN TIẾP…".
- Trong hư không không hiện tay, súng, thanh đồ; đồ trong túi vẫn giữ nguyên để mang sang đoạn sau.

### ✅ 28. Hồi tưởng chương 5: người đẹp hơn + mẹ cắt tay lấy máu vẽ bùa
- Người trong ba cảnh hồi tưởng làm lại hẳn (riêng cho chương 5, không đụng người ở chương 1): đầu tròn, tóc phủ đầu, mắt có lòng trắng + con ngươi, lông mày, mũi, môi, tai; mẹ tóc dài. Thân thon từ vai xuống eo, tay chân tròn, có bàn tay, giày. Bố giờ có hai tay (trước chỉ có thân). Đứa bé ngủ trên giường cũng có đầu mới.
- Sửa: đầu mẹ lúc vẽ bùa trước bị ngửa lên trần (đầu hộp cũ nên không ai thấy), giờ cúi nhìn xuống vòng bùa.
- Làm lại tư thế mẹ lúc vẽ (Khôi chê tay dài ngoằng, cổ ngẩng lên trời): mẹ quỳ ngồi lên gót ở MỘT chỗ cạnh vòng bùa (không đi vòng quanh nữa, không lấn vào giường). Lúc cắt tay lưng thẳng; lúc vẽ cả thân gập về trước, đầu cúi nhìn sàn. Tay có hai khúc, gập ở khuỷu, dài như tay người thật (trước là một thanh thẳng dài hơn 1 m cắm từ vai xuống sàn).
- Đoạn cắt tay máy quay đặt gần mẹ cho thấy rõ; lúc mẹ cúi xuống vẽ thì chuyển về góc rộng như cũ.
- Vòng bùa (Khôi chê vòng to đùng tự hiện ra là vô lý): giờ là vòng NHỎ (bán kính 25 cm) ngay trước gối mẹ. Ngón tay mẹ đi tới đâu thì vết máu hiện tới đó: vòng ngoài, vòng trong, ngôi sao năm cánh vẽ một nét liền, rồi sáu nét khắc. Giữa hai nét ngón tay nhấc lên. Hàm `c5_duong_bua()` là đường đi của ngón tay; `c5_khung_me()` là chỗ mẹ quỳ và hướng mặt (dùng chung cho mẹ và vòng). Khói và số 18 thu nhỏ theo; số 18 nổi cao hơn đầu mẹ cho khỏi bị che. Tay trái (tay bị cắt) chống xuống sàn để lại vết máu.
- Theo Khôi (lần sau): BỎ lời thoại của mẹ trong cảnh vẽ bùa, BỎ số 18 và khói. Tay phải cầm dao cắt vào lòng tay trái; rồi CHÍNH TAY TRÁI đang chảy máu đi vẽ (trước là cắt tay trái mà vẽ bằng tay phải, vô lý), tay phải buông dao rồi chống sàn. Vẽ vòng xong mẹ ghi tên con trai vào dải giữa hai vòng, phía mẹ ngồi: chữ viết tay nguệch ngoạc, cố ý không đọc ra được. Ghi xong thì cả vòng bừng đỏ, chập chờn (`bua_sang_len`, `C5_BUA_SANG`). Hết.
- Xe tông bố (Khôi chê xe lẫn vào người): bố đi bộ từ lề băng ra giữa đường, đúng lúc đó MŨI xe húc trúng (tính theo vị trí mũi xe, không phải tâm xe). Bố bị hất văng về phía trước xe, bay lên rồi rơi, ngã nằm trên mặt đường, có vũng máu; xe phanh gấp, trượt thêm khoảng 4,6 m rồi dừng sau lưng bố. Hằng số `C5_XE_DAU`, `C5_BO_*`, `C5_BAY_*`, `C5_PHANH`.
- Cảnh sofa (Khôi chê cổ thò ra ngoài): đầu cũ là một khối nghiêng sẵn đặt rời nên tách khỏi cổ. Giờ đầu gắn đúng đầu cổ, nghiêng sang đặt lên vai người kia, thân mẹ cũng nghiêng nhẹ theo; nắm tiền đi theo tay.
- Cảnh vẽ bùa có thêm đoạn mở đầu ~3 giây: mẹ quỳ, giơ tay trái ra trước ngực, tay phải cầm dao rạch ngang lòng bàn tay (tiếng vung dao + tiếng cứa, nháy đỏ), máu nhỏ giọt thành vũng dưới sàn, thả dao rơi leng keng, chấm ngón tay vào máu rồi mới bắt đầu vẽ. Tay trái hạ xuống chống sàn. Đầu ngón tay vẽ giờ là màu máu (trước là cam phát sáng). Lời của mẹ lùi lại theo.

### ✅ 29. Chương 5: sau hồi tưởng + bay lên cánh cổng xám
- Vì cảnh vẽ bùa không còn lời của mẹ, giờ Chúa Quỷ nói ngay sau hồi tưởng (`C5_LOI_THAY`): "Đó. Ngươi thấy rồi chứ?" / "Mẹ ngươi đã dùng mạng sống của ngươi để giết bố ngươi. Một cách hoàn hảo."
- Người chơi tự gục đầu xuống (khoá nhìn, cảnh `CUI`), thì thầm "Con xin lỗi…" rồi "…xin lỗi."; con mắt lơ lửng đứng đợi ~7 giây (`C5_CUI_LAU`), rồi người chơi ngẩng đầu lên và quỷ nói "Thôi. Đừng buồn." trước câu "Biết hết được chưa?" và chọn như cũ.
- Cuối nhánh "Được" (Khôi chọn đặt ở đây, nối tiếp câu "Cánh cổng đó chưa mở"): sau câu người chơi hỏi về thử thách, máy quay ngửa lên trời (cảnh `NGUOC`), rồi bay thẳng lên (cảnh `BAY`, ~7 giây, tăng tốc rồi hãm lại) xuyên qua 8 tầng đá; mỗi tầng có lỗ vuông viền sáng, càng lên cao đá càng xám nhạt, viền từ đỏ thẫm chuyển dần sang xám bạc; mỗi lần lướt qua một tầng có tiếng vụt. Gần tới nơi máy hạ mặt nhìn thẳng.
- Trên cùng là sân đá cũ có vài cột gãy, giữa là cánh cổng đá xám cũ (không sáng không tối, có vết nứt, mẻ góc), hai cánh gỗ xám đai sắt. Cổng rung, hai cánh từ từ mở vào trong, ánh sáng xám nhạt lọt ra (cảnh `CONG`). Chúa Quỷ nói "Nó mở rồi đó." (`C5_LOI_MO`) → CÒN TIẾP.
- Khu mới `tang` ở `C5_TANG`; hằng số `C5_TANG_*`, `C5_BAY_*`, `C5_CONG_*`. Để thử: `nhay_vao('cui')`, `nhay_vao('bay')`.

### ✅ 30. Qua cổng là qua, không hiện gì thêm
- Khôi coi các màn chữ lúc hết chương là lỗi. Đã xoá hết: hết chương 2, 3, 4 màn hình chỉ trắng dần rồi TỰ sang chương mới (không còn "CHƯA BỎ CUỘC SAO?", "Chúa Tể đang đợi ở phía trước…", "Số lần chết", "Nhấn E để tiếp"). Chương 1 vốn đã tối dần rồi sang thẳng; bỏ luôn đoạn code chết hiện chữ cuối chương 1.
- Hết chương 5: chữ "CÒN TIẾP…" đổi thành "Xem có ai chơi không đã rồi làm tiếp ^^" (`C5_HET_CHU`), vẫn có "[E] để ra menu".

### ✅ 31. Rà chính tả / lời thoại
- Khôi bảo sửa: "Mẹo mày bé rồi" → "Mẹo mày bé"; Chúa Quỷ "thấy cực kỳ vui. Cực kỳ thú vị"; người chơi ở chương 5 xưng mày/tao cho đều; "tăng dame"; "Máu à! Mũi tên này chỉ đi đâu vậy?"; dấu ba chấm thống nhất "…"; "kí" → "ký" (ký ức, nhật ký).
- Giữ nguyên cố ý: "71 phép thần thông", "Cứuu!!", "Có con cak", "Dell.".
- Sửa thêm: "Hai mươi hai giờ", "tao đang thiếu đôi mắt", "người đến sau" (cái xác), bỏ "đang ở đó" thừa (Bộ Xương nói về cổng thây ma).

### ✅ 32. Bỏ chữ "đang diễn", sửa đi xuyên cổng, chữ thoại chạy từng chữ
- Bỏ hẳn dòng "( đang diễn — chờ một chút )" lúc tỉnh dậy ở cửa 1 (hàm `nhac_cho` đã xoá).
- Đi xuyên cổng: hai cổng ở cái vực cửa 1 (cuối cầu cột đá + cuối đường thẳng) trước chỉ nhận khi đang chạm đất và sát tâm cổng → chạy lệch hoặc nhảy qua là xuyên luôn rồi rơi vực. Giờ dùng `vao_cong_vuc()`: bước qua mặt cổng ở bất kỳ chỗ nào trong lòng cổng, đang nhảy cũng tính. Cổng cuối đường đỏ cửa 4 nới ra hết bề ngang đường. Cổng cửa 2, 3, 5 vốn đã kiểu mặt phẳng / bấm E nên không bị.
- Chữ thoại chạy từng chữ ~22 chữ cái/giây, ngừng ngắn ở dấu phẩy, ngừng lâu hơn ở chấm / chấm hỏi / chấm than / ba chấm. Chữ đặt sẵn chỗ nên không bị xô. Bấm E khi chữ đang chạy → hiện hết câu; bấm lần nữa mới sang câu. "[E] tiếp" chỉ hiện khi câu đã chạy xong. Câu thần chú chữ cổ vẫn hiện ngay như cũ.
- Để kịp chạy hết chữ: đoạn đồng hồ ở tiệc, câu "Nãy giờ chưa đứa nào hỏi bố mẹ mình đi đâu." lùi 11.0 → 11.4 giây, bạn bè đứng dậy về lùi 12.0 → 13.2 giây.

### ✅ 33. Làm lại trang web
- Khôi chê trang tải tẻ nhạt và lộ hết game (mục "Hành trình" ghi tên từng đoạn). Bỏ hẳn mục đó.
- Trang chính thành cửa vào bí ẩn kiểu tin nhắn; trang tải chuyển sang `sinhnhat18-tai.html`, làm lại kiểu kinh dị (đèn pin theo chuột, đồng hồ chạy tới 22:00, chữ chạy, 5 cánh cửa khoá, ảnh mờ).
- Khôi muốn hé lộ chút cảnh đáng sợ: dùng ảnh con quái đền dạng 2 và Vật Tế dạng 2/3.

### ✅ 34. Trang tải: bỏ "Chuyện gì đang xảy ra", thêm giới thiệu bản thân + xúc tu
- Xoá mục "CHUYỆN GÌ ĐANG XẢY RA".
- Cuối trang: mục "NGƯỜI LÀM GAME" — khoichide9A8, 2k12, làm game 6 tháng, game thứ 12, làm một mình, xưng "em", giọng vui. Nút TikTok @nhantin123, "Báo lỗi cho em" (→ TikTok), "Trang của em" (→ index.html). Ảnh đại diện: `sinhnhat18/web/avatar.jpg` (ảnh Khôi gửi, đã cắt vuông chỉ lấy người, bỏ biển số xe). Thiếu file thì hiện mặt khối vuông chớp mắt.
- Lướt trang thì xúc tu đỏ mọc ra từ hai mép màn hình, ngừng lướt thì rút dần vào (canvas `#xuc-tu`).

### ✅ 35. Ba việc "nên làm sớm"
- **Không đăng `sinhnhat18.py` lên Releases nữa** (workflow chỉ đăng `SinhNhat18.exe`). Khôi đã xoá hẳn 3 bản cũ b44/b47/b49 (phiên Claude không được sửa Releases). "Source code (zip/tar.gz)" GitHub tự thêm, không xoá được — chỉ hết khi repo riêng tư.
- **File lỗi khi game văng**: `chay()` bọc `main()`; lỗi thì `ghi_loi()` ghi `loi.txt` cạnh .exe (không ghi được thì ra Desktop / thư mục nhà) gồm giờ, máy, bản pygame/numpy, traceback; `bao_loi()` hiện màn "Game gặp lỗi rồi :(" kèm đường dẫn file + nhờ gửi qua TikTok @nhantin123 (cửa sổ hỏng thì hộp thoại Windows).
- **Trang tải**: mục `#mo-game` "WINDOWS CHẶN KHÔNG CHO MỞ?" vẽ lại 2 hộp SmartScreen (More info → Run anyway), thêm cách xử lý trình duyệt chặn, diệt virus xoá nhầm, và gửi `loi.txt`. Dưới nút tải đầu trang có link tới mục này.

### ✅ 36. Bỏ trang nhắn tin
- Khôi thấy trang nhắn tin chưa đủ cuốn (10 giây đầu bình thường quá, dài, người xem điện thoại không chơi được) → xoá hẳn. Trang tải về lại `sinhnhat18.html`; `sinhnhat18-tai.html` chuyển hướng.

### ✅ 37. Nâng cấp sau góp ý
- **Độ nhạy chuột** trong Cài đặt (`OPT['chuot']`, 0.3–2.5, mặc định 1.0), nhân vào mọi `*_MOUSE_SENS` của cả 5 cửa. Cột giá trị trong menu Cài đặt giờ canh phải gọn trong khung (trước bị lòi ra ngoài).
- **Độ nét**: đã có sẵn từ trước (Thấp / Hơi thấp / Vừa / Cao + tự hạ khi máy yếu) — không phải làm thêm.
- **Cuối cửa 5**: giữ câu của Khôi "Xem có ai chơi không đã rồi làm tiếp ^^", thêm chữ máu to "CÒN TIẾP…" ở trên (`C5_CON_TIEP`) và dòng "Theo dõi TikTok @nhantin123 để biết khi nào có cửa 6" (`C5_THEO_DOI`).
- **Gợi ý phím ở cửa 1** (`Chapter.nhac_phim`, mỗi loại hiện một lần): vào nhà → "[Shift] đi rón rén"; nhặt đèn → "[F] bật / tắt đèn"; nhặt pin đầu tiên → "[G] thay pin khi đèn yếu"; đèn còn < 25 giây mà có pin → "Đèn sắp hết pin — bấm [G] để thay".

### ✅ 38. Cổng cuối cửa 5: ngoài xám, trong ánh trắng
- Khôi chọn "ngoài xám trong có ánh trắng". Khung + 2 cánh giữ màu đá xám. Lòng cổng (`c5_build_sang_trong`) đổi sang trắng, sáng dần theo độ mở (E = 1.9·k).
- Thêm vệt sáng trắng loang ra mặt sàn (`c5_build_sang_san`, node `cong_san`): khúc đầu nằm trên bậc thềm, nở rộng theo khe cổng; và đèn trắng `Chapter5.cong_trang` hắt ra (2.4·k, hơi chập chờn).

### ✅ 39. Âm thanh thu thật + nhạc nền kiểu Minecraft
- Thư mục `sinhnhat18/am/` (51 file .ogg, 2 MB, đều CC0; nguồn ghi trong `am/NGUON.txt`). Build tự gói vào .exe (`--add-data "sinhnhat18/am;am"`), vẫn 1 file.
- `nap_am_that(bang, tien_to)` thay tiếng tự tổng hợp bằng file thật nếu có (`<tiếng>.ogg` hoặc `<tiếng>_1.ogg`, `_2`… chọn ngẫu nhiên; `c2.` = riêng cửa 2, `c3.` = cửa 3 trở đi). Thiếu file thì vẫn dùng tiếng code như cũ.
- Đã thay: quái gừ/gầm/hét, súng lục (`shot`, `ban`), shotgun, cửa mở/đóng (cửa 1), kính vỡ, đèn pin, thì thầm, giọng quỷ (cửa 5), chuông, chim, vỗ tay (cảnh lễ cưới trong kí ức), tai nạn xe (`tong`, cửa 5), bước chân (cỏ ở cửa 2, đá ở cửa 3–5).
- Bỏ tiếng nền chạy suốt (gió/ù ù cửa 1–2, nhạc nền đền cửa 3–5). Thay bằng `NhacNen`: im 30–60 giây mới vang bài đầu, giữa hai bài im 80–160 giây; 2 bài piano (`nhac_1`, `nhac_2`). Có tiếng lớn (quái, súng, quái lại gần, nhạc kí ức) thì nhạc nhỏ dần rồi tắt, phải yên 25 giây mới chơi lại.
- Giữ nguyên: lớp nhạc căng thẳng khi quái lại gần, nhạc kí ức, tiếng rung chuyển, tiếng phép.
- Chưa dùng: tiếng thở dốc (game chưa có chỗ nào cần).
- Tiếng hù (Khôi chọn bản số 8 "hút vào rồi gào"): `scream.ogg` cho cửa 1 (gừ khẽ → hít ngược vào → đúng lúc lao vào thì gào), `hu.ogg` cho cửa 3 (bẻ cổ, chết vì xúc tu) và cửa 4 (Vật Tế giết), chỉ phần gào.

### ✅ 40. Cửa 1: bị thằng mù tóm không chết ngay nữa
- `scare_tick` mới: 0–0.28 giây nó giật lùi ra (`HU_LUI`), đầu mình bị kéo quay về phía nó; tới 1.0 giây (`HU_DUNG`) nó đứng nhìn chòng chọc; tới 2.2 giây (`HU_LAO`) nó bước từng bước lại gần; rồi cái đầu lao áp vào mặt như cũ (1.55 giây).
- `hu_cho_dung()` dò tường bằng `blocked()` để nó lùi ra tối đa 2.9 m mà không chui vào tường; phòng chật thì xoay sang hướng rộng hơn. Dò cả mặt đất (`ground_at`): không lùi qua mép lỗ cầu thang; trên cầu thang thì nó đứng đúng bậc (xuống bậc dưới rồi bước lên). Đã thử: đứng, cầu thang, đang quỳ, góc nhà, tầng 2 sát lỗ cầu thang.
- Viền đen mới (`UI.ve_vien_den`, kiểu HUD `vien_den`) thay viền đỏ `dread` trong cảnh này: hé lúc nó đứng nhìn, siết dần khi nó bước lại, gần kín lúc lao vào.

### ✅ 41. Thằng mù gớm hơn: hàm cử động + máu chảy thật
- Đầu mới (`build_monster`): mắt khâu chảy 2 vệt máu dài xuống má, miệng rách toạc sang hai bên má, răng trên nhọn lởm chởm (tam giác dài ngắn khác nhau), họng đen ngòm.
- Hàm dưới tách riêng (`build_ham_quai`, node `mon_ham`, bản lề `HAM_KHOP`): có răng dưới, lưỡi thè ra, máu đọng chảy xuống cằm. `Chapter.ham_mo()` quyết độ há: ngủ gần như ngậm; đi lang thang thì phập phồng, thỉnh thoảng giật há ra; đang săn thì cắp cắp liên hồi; cảnh bị tóm thì há dần rộng bất thường rồi há toác lúc lao vào; xác thì há trễ.
- Máu chảy (`quai_tick`, gọi trong `frame()`): giọt máu (`mau_g0..17`) rơi từ miệng, vết toạc ở bụng, đầu ngón tay, có trọng lực, kéo dài ra khi rơi nhanh; chạm sàn thành vũng (`mau_v0..13`, 3 đĩa lệch nhau cho méo) loang ra 0.3 giây, đọng 2.3 giây, teo dần 2 giây rồi biến mất. Đang săn thì nhỏ dày hơn, lúc bị tóm thì xối từ miệng → để lại vệt máu theo đường nó đi.
- Thân (Khôi: "chú tâm quá vào đầu"): bụng moi toạc thành hốc đen đỏ, 3 xương sườn gãy cong + xương ức lộ ra, ruột cuộn trong bụng, mép da rách loe ra; 3 khúc ruột lòng thòng (`ruot()`, dùng chỗ `tents` nên lắc theo nhịp; xác nằm thì giấu); đường khâu to ngang ngực; máu chảy dọc thân và hai mặt chân; vai lệch u lên một bên; lưng: xương sống nhô từng đốt, xương bả vai đâm thủng da, 3 vết cào chéo; gáy sọ bị đập lõm. Tay: cẳng tay phải gãy, xương đâm xuyên ra; 4 ngón tay dài lênh khênh, vuốt đen, tay dính máu. Chân: ống quyển phải toác lộ xương, ngón chân dài móng đen.
- Lúc lao vào mặt: đầu hất cằm lên (`pitch .30`), camera cúi xuống (-0.16) cho thấy trọn cái mồm há.

### ⏳ Tiếp theo
- Chương 5 phần tiếp: bước qua cánh cổng xám (chờ Khôi kể tiếp).

## Đăng game
- `sinhnhat18.html` (khoidoan.site/sinhnhat18.html) = **trang tải** (nút tải, cách mở khi Windows chặn, phím, 5 cánh cửa khoá không lộ tên, ảnh mờ, người làm game, xúc tu khi lướt).
- `sinhnhat18-tai.html` chỉ còn tự chuyển sang `sinhnhat18.html` (giữ cho link cũ khỏi chết).
- Ảnh hé lộ ở `sinhnhat18/web/` (chụp thẳng trong game): `tiec.jpg`, `quai_den.jpg` (con quái ở đền dạng 2), `vat_te.jpg` (Vật Tế dạng 2), `vat_te3.jpg` (dạng 3).
- GitHub tự build `SinhNhat18.exe` khi sửa `sinhnhat18/sinhnhat18.py`; nhánh `main` thì đăng lên Releases.

## §42. Bốn chỗ Khôi thấy chưa ổn (xác ở đền, bị quăng vào cột, súng phù phép, bị bóp cổ)

- **Xác ở đền (cửa 3)** `dn_build_xac()`: bỏ da xanh ô liu và mặt kiểu hoạt hình. Giờ da đen sạm teo khô, áo rách nát; ngực khoét thủng lộ sườn gãy lởm chởm + nội tạng thối; bụng xẹp nhầy nhụa; giòi lúc nhúc. Mặt: má hóp, hốc mắt sâu hoắm lệch nhau, một con mắt teo rớt ra lủng lẳng, mũi sụp còn lỗ, môi teo mất nên nhe trọn hàm răng lởm chởm, hàm dưới lỏng lệch, mảng da bong lộ gò má; tóc bết xổ ra sàn. Lưng: lộ xương sống, vết thối. Một cẳng tay chỉ còn xương, ngón tay co quắp; ống quyển toác lộ xương. Thêm `dn_build_vung_xac()`: vũng nước thối đen sạm loang dưới xác (node `W.vung_xac`, đặt trong `dat_xac`).
- **Bị quăng vào cột** (`keo_tick`, sau t=11.6): bay thẳng vào cột (0.4 s) → **xuyên qua**, cột vỡ vụn ngay (bỏ hộp va chạm, còn gốc cột, mảnh đá bay + bụi) → lộn nhào rơi xuống sàn phía sau cột (`DN_NGA_O` mới = (8.72, −21.3), cũng là chỗ hồi sinh mốc A) → trượt thêm một đoạn → nằm ngửa choáng váng ~3 s (nhịp tim, ù tai) → chống tay ngồi dậy, ngoảnh về phía nó → gồng người đứng lên → quay lưng bỏ chạy tới `DN_CHAY_TOI` rồi mới trả quyền điều khiển (t=20.4).
  - Choáng: `self.choang` (0..1) + hàm `ve_choang()` (mờ nhoè + nhìn đôi lệch qua lại + tối nhấp nháy + viền đen `ui.ve_vien_den`). Vẽ đầu `Chapter3.draw_hud`.
  - Tiếng mới trong `DnSfx`: `heart`, `breath`, `u_tai`.
- **Súng phù phép (cửa 4/5)**: `_rong_vang()` — con rồng vàng nằm uốn chữ S dọc lưng nòng (nhìn từ sau vẫn rõ), vảy gai dọc sống lưng, 4 vuốt bám quanh nòng, đầu ngóc lên ở mũi nòng: sừng dựng cong ra sau, mắt đỏ rực, râu, mồm há có nanh + lửa trong mồm. Lục bạc: chỉ vàng giữa lưng, ốp báng vàng, ngọc đỏ. Shotgun: gỗ đỏ sẫm, đai vàng quanh báng, ốp vàng hộp khoá, ngọc đỏ. Áp cho cả súng cầm tay (`c4_vm_luc_bac`, `c4_vm_sg_phep`) lẫn súng nằm ngoài thế giới trong cảnh phù phép (`c4_mesh_sung_luc(True)`, `c4_mesh_shotgun(True)`).
- **Bị bóp cổ (cửa 5)**: trước kia cánh tay vươn tới rồi bàn tay chìa ra trước mặt (như xin ăn). Giờ: lúc vươn tới vẫn là bàn tay quỷ cũ; khi tới cổ (`tay_k > .8`) đổi sang `c5_build_bop_co()` gắn theo camera: mu bàn tay ngay dưới cằm, 4 ngón xương xẩu quắp vòng ra hai góc dưới, móng đen cắm vào da rớm máu, ngón cái một bên. Cánh tay nối từ con mắt xuống cổ tay. Hai tay người chơi (`c5_build_tay_vung()`, chỉ ống tay áo + nắm tay khối, không vẽ ngón — Khôi bảo không cần) nắm chặt cánh tay nó, giãy giụa. Bị nhấc bổng cao hơn (`nhac` tới .55), rung giật, đỏ nhấp nháy, viền đen siết dần, tiếng `nghet` (khặc khặc, nghẹn hơi) 3 lần. Đặt vị trí trong `dat_bop()` gọi ở `frame()` (dùng yaw/pitch đã rung).
- **Sửa lại cảnh bóp cổ theo Khôi** ("tay con quỷ lúc đầu nắm đẹp mà giờ xấu", "tiếng nghe như cức", "nhấc bổng lên cho ngầu"): bỏ bàn tay gắn camera (`c5_build_bop_co` đã xoá) và tiếng `nghet`. Giữ nguyên bàn tay quỷ cũ (`c5_build_ban_tay_quy`) cả lúc siết, đặt dưới cằm (`dat_bop`, camera (0, −.25, −.46)), siết theo nhịp. Bị nhấc bổng cao dần tới 1.45 m trong 2.4 s (con mắt chỉ nâng theo 0.2 nên thấy rõ mình bị nhấc lên). Buông tay thì rơi tự do, đập đất (`dap` + `step`, rung, đỏ), khuỵu gối rồi đứng lên (`eye_h_giat`). Cảnh dài hơn: lời nói ở 1.9/3.9/5.9 s, buông ở 7.6 s, hết cảnh ở 9.2 s. Tiếng nền chỉ còn tim đập.
- **Cảnh bóp cổ, bản theo mô tả của Khôi** (tay thò ra chậm, vươn ngang chứ không móc từ dưới lên, không có tiếng gì, tay mình túm tay nó để gỡ, màn hình mờ dần siêu mờ):
  - `C5_TAY_RA = 2.8` s, tay vươn đều (smoothstep), từ cạnh dưới bên phải con mắt, **ngang tầm cổ** người chơi (`co_y = mắt − .24`), tới cổ ở `rot_y(yaw) @ (0, −.24, −.13)`.
  - Bàn tay mới `c5_build_tay_bop()`: lòng bàn tay dựng đứng, mở hình chữ C (4 ngón xếp chồng vòng một bên, ngón cái bên kia, móng đen). Bàn tay cũ `ban_tay` không dùng trong cảnh này nữa.
  - Lúc tay đang tới: camera cúi xuống nhìn theo bàn tay. Siết xong: bị nhấc bổng (tới 1.45 m), camera nhìn xuống cánh tay nó; hai nắm tay mình (`c5_build_nam_tay`, không vẽ ngón) túm cổ tay/cánh tay nó, giật ra từng cú; ống tay áo (`c5_build_ong_tay`) kéo từ hai góc dưới màn hình (`dat_bop`).
  - Màn hình mờ dần trong 5 s tới siêu mờ (`self.mo`, `ve_mo_bop()`), buông ra thì tan dần.
  - **Không có tiếng gì** suốt cảnh (bỏ cả growl, dap, crack, tim đập, tiếng rơi đất).
  - Thứ tự: tay ra (0 → 2.85 s), siết, "Được…" +1.6 s, "Được… được…" +3.6 s, "Được rồi!" +5.6 s, buông +7.2 s, hết +9.0 s.
- **Chốt cảnh bóp cổ** (Khôi: "ổn rồi, thiếu tiếng khó thở, cánh tay đẹp lên chút, giữ nguyên tư thế"):
  - Tiếng duy nhất trong cảnh: `am/kho_tho.ogg` (8 s), lấy tiếng thở nam thật trong Meta Oculus Audio Pack (CC0), tăng tốc, nâng giọng, lọc hẹp như cổ họng bị bóp, rung khò khè, lặp 2 lần nhỏ dần. Phát lúc siết (`bi_bop`), tắt dần 0.5 s khi buông (`tha_ra`). Trong `C5Sfx` có tiếng tạm `kho_tho` để file thật thay vào. `AmThat` thêm `fadeout()`.
  - Cánh tay `c5_build_tay_dai()` vẽ lại, tư thế giữ nguyên: bắp tay trên, khuỷu tay có mỏm xương lộ, cẳng tay thon dần tới cổ tay, xương cổ tay u lên, gân guốc nổi dọc tay, mạch máu ngoằn ngoèo, gai xương dọc mặt dưới, vài chỗ da rách lộ thịt đỏ.

## 43. Một bộ người chung cho cả game
Khôi nhận xét: người trong cảnh mẹ bán người chơi cho quỷ và các cảnh khác có người "khác nhau, xấu". Lý do: game có 3 kiểu người riêng. Bạn bè ở cửa 1 (`build_person`) và người trong kí ức ở cửa 3 (`ku_build_nguoi`) là khối vuông; người trong hồi tưởng ở cửa 5 (`c5_*`) bo tròn, vai phồng, mặt có vệt tối như râu.
- Bộ chung `nk_*` (đặt ngay trước `build_person`):
  - `nk_dau`: đầu bo tròn có cằm, mắt có lòng trắng và con ngươi, mí, lông mày, mũi, môi. Nữ có má hồng. Kiểu tóc `ngan`, `dai`, `buoi`, `bac`, `vuot`; có mũ trùm (`mat_na`), mũ lưỡi trai (`mu`), râu.
  - `nk_than`: thân từ hông, có thắt lưng; tùy chọn váy ngắn, áo dài tới đất, cổ áo sơ mi.
  - Tay chân: `nk_tay` (tay buông xuôi, có bàn tay và ngón cái), `nk_dui`, `nk_cang`, `nk_chan`, `nk_canh_tay` (tay gập), `nk_ngoi` (dáng ngồi: tay để lên đùi, vươn lên bàn, hoặc cầm tiền).
  - Mỗi hàm giữ đúng gốc khớp và kích thước cũ của từng nơi, nên các cử động có sẵn không phải sửa.
- Đổi sang bộ chung:
  - `build_person` (cửa 1, có `nk_mieng` ngậm/há);
  - `ku_build_nguoi` (cửa 3, giữ chú rể, cô dâu, cha xứ, khách, kẻ bịt mặt, lính gác);
  - `c5_dau_nguoi`, `c5_than_dung`, `c5_chan`, `c5_than_ngoi`, `c5_me_than`, `c5_tay_tren`, `c5_tay_duoi`, `c5_me_chan_quy` (cửa 5).
  - Đứa bé ngủ trên giường giờ có đầu riêng (`'be'`), không dùng đầu của bố nữa.
- Mặt sáng đều: `em` .60 và bù phần `c5_elip` làm tối nửa dưới (hàm `deu`), nên hết vệt tối như râu.
- Giữ máy chạy nhẹ:
  - người chính khoảng 600–850 mặt;
  - đám đông (`khach`, `ac`, `gac`) vẽ thô qua `NK_THO`, khoảng 250 mặt;
  - mặt khối tròn (`nk_e`, `nk_vong`) đánh dấu `dac=True` để bộ vẽ bỏ mặt sau.
  - Đo thời gian vẽ một khung (giây): công viên .031 → .041, đám cưới .066 → .065, nghi lễ .057 → .082.

## 44. Vẽ bằng card đồ họa (thử nghiệm)
Khôi hỏi: người đẹp hơn (ví dụ làm bằng Blender) thì có lag không. Có lag: chỗ chậm là `Renderer.raster`, một vòng lặp Python tô từng tam giác. Càng nhiều mặt càng chậm, ai vẽ cũng vậy.
- `_CardDoHoa` + `_KhungCard` (ngay trước `class Renderer`):
  - Ánh sáng, sương, mặt sau vẫn tính như cũ bằng numpy. Chỉ khâu tô tam giác được đẩy sang card đồ họa (OpenGL qua `moderngl`, khung vẽ riêng không đụng cửa sổ pygame).
  - Đọc ảnh về rồi `finish()` như cũ (viền tối, hạt nhiễu), nên hình giống hệt: chênh trung bình 0,19/255.
- Không có card hoặc thiếu `moderngl` thì game tự quay về cách vẽ cũ. Lỗi giữa chừng cũng tự quay về. Đặt biến môi trường `SN18_CPU=1` để ép dùng cách cũ.
- Đo trên card giả lập (llvmpipe), cảnh đám cưới: 0,098 → 0,015 giây/khung. Card thật trên máy Windows còn nhanh hơn.
- Thêm mức độ nét "Rất cao" (768×432). Lần đầu chơi trên máy có card thì để sẵn mức "Cao". Phần tự hạ độ nét khi giật vẫn giữ.
- Đóng gói: workflow cài thêm `moderngl`, PyInstaller thêm `--collect-all moderngl --collect-all glcontext`.
- Bước sau, khi Khôi muốn: người và cảnh nhiều chi tiết hơn, hoặc đọc mẫu 3D `.obj`/`.glb`. Bộ vẽ chỉ có màu theo mặt, không có ảnh dán bề mặt (texture).

## 45. Chúa Quỷ có hai mắt hình tam giác
Khôi chưa ưng con mắt cũ (một nhãn cầu tròn), muốn 2 mắt dạng tam giác.
- `c5_vien_mat(sx)`: viền một mắt. Góc trong thấp, sát sống mũi. Góc ngoài vểnh lên. Cạnh trên thẳng, xếch xuống phía trong như đang cau mày. Cạnh dưới cong sâu xuống, nên cả mắt thành hình tam giác.
- `c5_build_mat()` vẽ lại thành hai mắt, gốc ở giữa hai mắt, nhìn về +Z như cũ:
  - hốc thịt sẫm khoét sâu vào;
  - lòng mắt vàng cam phát sáng (giữa vàng, rìa cam), gân máu bò từ rìa vào;
  - mống đỏ nhỏ hơi lệch vào trong, con ngươi xẻ dọc như mắt rắn;
  - gờ mày cau chạy dọc cạnh trên;
  - dây thần kinh lủng lẳng phía sau mỗi mắt.
- Các cử động không đổi: mở mắt, chớp mắt (co theo trục y), nhìn theo người chơi, tay thò ra từ phía dưới bên phải.
- **Đổi sang kiểu 4** (Khôi chọn trong 4 mẫu): hai **hốc đen hình tam giác**, đỉnh chĩa xuống, viền đỏ âm ỉ phát sáng. Lòng hốc đen lõm sâu, giữa mỗi hốc có một đốm đỏ rực (quầng đỏ, lõi trắng nóng). Phía sau vẫn có dây thần kinh sẫm.
- **Mắt khi cười:**
  - `c5_build_mat(k)`: `k=0` là bình thường; `k=1` là đang cười (cạnh trên cong vồng lên, cạnh dưới rút lên ôm sát, thành mắt cười híp hình vòng cung; đốm đỏ nheo thành vệt). Hai dạng cùng số tam giác, cùng thứ tự.
  - `Chapter5` giữ `mat_V0` / `mat_V1` và trộn đỉnh theo `self.cuoi` (chạy mượt). Khi cười, hai mắt nảy lên xuống theo từng nhịp và nghiêng qua lại.
  - Các câu làm Chúa Quỷ vừa nói vừa cười nằm trong `C5_CAU_CUOI`: "Ngươi làm ta thấy cực kỳ vui…", "Đó. Ngươi thấy rồi chứ?", "Biết hết được chưa?", "Vậy thì được thôi.", "Nó mở rồi đó."
  - Cười kéo dài `max(talk, số chữ × .075) + 1.6` giây. Không thêm tiếng cười.

## 46. Số phiên bản trên trang web
- Trang `sinhnhat18.html`, dưới nút tải, có dòng "Bản <b id="phien-ban">x.xx</b>".
- **Luật của Khôi:** mỗi lần đăng lên `main`, tăng thêm 0.01. Sửa số đó ngay trong lần đẩy lên `main`.
- Khôi đính chính: số đúng là **1.8x**, không phải 0.8x (lúc đầu gõ nhầm 1 thành 0). Bản 0.86 trước đó thật ra là 1.86.
- Hiện tại: **1.87** (sửa lỗi cửa 5/1/3, mặt không trắng, dáng đi váy).

## 47. Sửa lỗi Khôi chơi bản 0.86
- **Cửa 5, hồi tưởng mẹ bán người chơi:**
  - góc trên trái hiện dòng chữ nhỏ "Quá khứ" (mờ dần khi vào cảnh);
  - **im lặng hoàn toàn**: bỏ hết tiếng trong hồi tưởng (nhac_bong lúc vào, vung, xeo, bua, holy, leng con dao rơi, xe, tong). Vào hồi tưởng thì nhạc nền im 90 giây.
- **Bóp cổ:** tiếng khó thở bắt đầu muộn hơn, `C5_KHO_THO_TRE` = 1.3 giây sau khi bị siết.
- **Cửa 1, vừa tỉnh dậy dưới vực** (`ph_wake`): đứng dậy, nói "Cái giấc mơ quái quỷ gì thế này?", giơ hai tay trần lên trước mặt (`vm_tay_tran`, `dat_tay_tran`), lật qua mu bàn tay rồi lật lại, tay hơi run, sau đó buông xuống rồi mới cho đi. Đây là ngoại lệ, Khôi tự yêu cầu, của luật "không độc thoại từ lúc đi ngủ".
- **Cửa 3, ký ức đi dạo:** người mặc váy ngắn (`KuNguoi.co_vay`) bước ngắn lại (đùi đánh 42%). Váy xoè rộng hơn phía trước và sau, nên đùi không còn đâm xuyên qua váy.

- **Mặt không còn trắng như đánh phấn:** da mặt trước tự sáng `em=.60`, nên trong cảnh tối mặt trắng bệch, nổi hẳn so với người. Đã giảm xuống `NK_DA_EM = .34` (vẫn giữ phần bù `deu` để không lại hiện vệt tối dưới cằm). Má hồng của nhân vật nữ đổi sang màu gần màu da (212, 154, 128).
- **Dáng đi người mặc váy, sửa lần 2** (Khôi chê lần 1 vẫn chưa ổn):
  - đùi đánh 50%, đầu gối chỉ gập .38 (trước là .7, nên cẳng chân đá hất ra sau);
  - bước mau hơn ×1.35 và theo nhịp riêng (trước bị ép cùng nhịp chàng trai, nên chân như trượt trên đất);
  - tay dang ra thêm .13 để bàn tay không chìm vào váy;
  - đùi bắt đầu thấp hơn và thon hơn (`nk_dui(..., tren=-.07, r=.068)`), đầu đùi không còn lòi ra ở hai bên hông.

## 49. Dễ hơn: ô ghi chữ ở đền + hướng dẫn ở két sắt
Khôi thấy nhiều người không biết phải bấm chuột vào ô ghi chữ ở đền, cũng không biết dùng két sắt.
- **Đền (cửa 3):** đọc xong nhật ký là gõ được ngay (`go_focus` luôn bật), không cần bấm chuột vào ô. Trên ô có dòng chữ nhỏ, mờ `DN_GO_GOI_Y` = "Hãy ghi chữ ở trang cuối".
- **Két sắt (cửa 1):** dưới mặt két có dòng chữ nhỏ, mờ (`KET_GOI_Y`), đổi theo bước:
  1. Chưa cắm chìa: "Cắm chìa khoá vào mới mở được két sắt (bấm vào ổ khoá)".
  2. Cắm chìa xong, dòng trên mất và thay bằng: "Xoay núm bằng A / D hoặc bấm vào hai bên núm — đúng số thì bấm nút ở giữa".
  - Nút giữa núm xoay có chữ mờ "Bấm" (chỉ hiện sau khi đã cắm chìa).

## 50. Bản điện thoại Android (.apk)
Bạn của Khôi chỉ có điện thoại. Khôi chọn cách "đóng gói chính game này thành app Android".

**Đóng gói** (`.github/workflows/build-sinhnhat18-android.yml`, thư mục `sinhnhat18/android/`):
- Dùng buildozer + python-for-android: Python 3.14, numpy, pygame-ce.
- Công thức riêng `android/recipes/pygame`:
  - dùng **pygame-ce 2.5.6**, vì pygame 2.1.0 có sẵn của p4a không dịch được với Python mới;
  - sửa `pyproject.toml` sang setuptools để pip không gọi meson.
- Dùng Android SDK có sẵn trên máy GitHub (`android.skip_update`), vì buildozer tự tải build-tools bản thử nghiệm và hỏng.
- Bản có cả arm64-v8a (điện thoại thật) và x86_64 (điện thoại ảo).
- Job `thu` chạy app trên điện thoại ảo Pixel 6: chạm menu, đẩy cần gạt, chụp màn hình in ra log (base64), FPS ghi vào log (`[fps]`).
- Đẩy lên `main` thì đăng `SinhNhat18.apk` lên Release cố định `sinhnhat18-android`. Trang web trỏ vào `releases/download/sinhnhat18-android/SinhNhat18.apk`.
- Khoá ký (debug keystore) được giữ trong cache, để bản mới cài đè được lên bản cũ.

**Trong game** (`DIEN_THOAI`: chạy trên Android, hoặc đặt `SN18_DT=1` để thử trên máy tính):
- Lần đầu mở game: màn **MÁY CỦA BẠN** (`man_chon_may`):
  - "Máy tôi yếu" → hiện chữ **"Nhịn."** rồi quay lại chọn;
  - "Máy tôi bình thường" → net "Hơi thấp", tắt vạch quét, tự giảm khi giật;
  - "Máy tôi khoẻ" → net "Rất cao", không tự giảm;
  - đổi lại được ở mục "Máy của bạn" trong menu chính.
- Nút cảm ứng `CamUng`:
  - nửa trái màn hình là cần gạt (đẩy sát mép trên = chạy), nửa phải vuốt để nhìn, gõ nhẹ = bấm chuột (lật trang, qua thoại), không bắn;
  - nút Bắn, Dùng (E), Nhảy, Ngồi (bật/tắt), Đèn, Pin, Đổi, Túi, II (tạm dừng); chạm ô thanh đồ để cầm;
  - lúc ở ổ khoá / két: chạm thẳng vào chỗ cần bấm, có nút Thoát;
  - nút Back của Android = ESC.
- Chữ nhắc phím đổi thành tên nút (`doi_phim`): "[E]" → "[Dùng]", "chuột trái" → "chạm"…
- Font: dùng Roboto của Android, có đủ dấu tiếng Việt.
- Trên điện thoại ảo (máy GitHub, không có card đồ hoạ) chỉ được khoảng 3–14 FPS ở độ nét thấp nhất. Điện thoại thật thường mạnh hơn, nhưng chưa đo.

- **Sửa theo ý Khôi (ít nút hơn):**
  - Bỏ nút Đèn, Pin, Đổi, Túi; chỉ còn cần gạt, vuốt nhìn, Bắn, Dùng, Nhảy, Ngồi, II.
  - Thanh đồ: ô có đồ có viền sáng lên xuống nhẹ. Chạm vào ô thì cầm lên tay phải, ô đó viền **đỏ**.
  - Chạm lại vào ô đèn đang cầm: bật / tắt (gần hết pin mà còn pin dự phòng thì thay pin). Chạm lại vào ô súng đang cầm: nạp đạn.
  - Ô **xanh** có hai mũi tên xoay vòng (`ve_mui_xoay`) nằm cuối thanh đồ: đổi đồ giữa hai tay (phím C).
  - Thanh đồ tự **tụt xuống** sau `THANH_DO_AN` = 4 giây không chạm. Thay vào đó là mũi tên đôi nhấp nháy ở giữa đáy màn hình. **Vuốt lên** hoặc **chạm** vào mũi tên thì thanh hiện lại. Nhặt được đồ mới hay đổi tay thì thanh cũng tự hiện lên.

## §51. Điện thoại chạy bằng card đồ hoạ (OpenGL ES)

- Khôi thử trên điện thoại thật: dưới 5 FPS ngay đoạn đầu. Lý do: trên Android không có moderngl, nên game tô từng tam giác bằng vòng lặp Python (`Renderer.raster`), chiếm khoảng 70% thời gian mỗi khung.
- Thêm `_Gles` + `_KhungGles`: gọi thẳng `libEGL.so` / `libGLESv2.so` của điện thoại bằng `ctypes`. Game tạo một context riêng (pbuffer 1x1), tô vào khung ẩn có bộ đệm độ sâu, rồi đọc ảnh về. Vẽ xong thì trả context lại cho SDL. Ánh sáng vẫn tính bằng numpy như cũ.
- Chỉ bật trên Android (hoặc khi đặt `SN18_GLES=1` để thử). Nếu lỗi thì tự quay về cách vẽ cũ.
- Thử ở máy dựng (EGL_PLATFORM=surfaceless, card giả llvmpipe): 22 → 145 FPS ở 352x198, ảnh gần như y hệt cách cũ.

## §52. Bản thử Godot (cửa 1) — thư mục `sinhnhat18_godot/`

- Lý do: bản Python trên điện thoại chỉ được 1–10 FPS, vá mãi không đủ. Khôi đồng ý làm thử cửa 1 bằng Godot 4.4 (công cụ làm game miễn phí).
- `cong_cu/xuat_nha.py` chạy hàm `build_house()` + `build_viewmodel()` của bản Python rồi xuất ra `du_lieu/nha.bin` (tam giác) + `nha.json` (tường, sàn, cửa, tủ, đồ, đèn). Nhờ vậy căn nhà y hệt bản cũ. Sửa nhà bên Python xong thì chạy lại công cụ này.
- `the_gioi.gdshader`: công thức ánh sáng y như `Renderer.render` của Python (ánh sáng mặt phẳng, đèn điểm, đèn pin hình nón, sương, viền tối, hạt) nhưng tính trên card đồ hoạ, từng điểm ảnh.
- `chinh.gd`: dựng nhà, đi lại / va chạm / nhảy / trần nhà chép từ `move()`, `ground_at()`, `blocked()`, `tran_at()`; tương tác (cửa, tủ, nhặt pin) chép từ `interact()`; đèn pin, tay cầm đèn.
- `hud.gd`: chữ, thanh đồ (viền đỏ, nhấp nháy, ô xanh đổi tay, tự tụt sau 4 giây + mũi tên), cần gạt, vuốt nhìn, nút Bắn / Dùng / Nhảy / Ngồi / II.
- Chưa có: con quái, ổ khoá số, két sắt, cổng, cảnh mở đầu, âm thanh, lưu game.
- Dựng `.apk`: `.github/workflows/build-sinhnhat18-godot.yml` (tải Godot + mẫu xuất, ký bằng khoá riêng có cache). Nhánh main đăng lên Release `sinhnhat18-godot`. Điện thoại ảo phải dùng `-gpu angle_indirect` (card giả mặc định không chạy được Godot).
- Thử ở máy dựng: `SN18_DT=1 SN18_THU=/duong/dan xvfb-run godot --rendering-driver opengl3 res://chinh.tscn` (tự đi, mở cửa, mở tủ, nhặt pin, chụp ảnh).

## §53. Godot: làm đủ cửa 1

- `cong_cu/xuat_nha.py` giờ tạo hẳn một `Chapter` của bản Python rồi xuất:
  - `vuc.bin/json`: cái vực (có cầu, hai bàn tay không lúc tỉnh dậy, 4 đèn);
  - `nha.bin/json`: mọi vật của cửa 1 sau `load_house()`: nhà, sân, cổng, thằng mù, hàm, xúc tu, giọt / vũng máu, vết đạn, tay moi tim, trái tim, lỗ ngực, tay cầm đồ…;
  - `chung.json`: hằng số + lời thoại (CONG_THOAI, GIAY_DOC, ZK, ZT, HU_*, STAIR…);
  - `am/*.ogg` + `am.json`: tiếng tổng hợp bằng numpy được ghi ra ogg; có tiếng thu thật trong `sinhnhat18/am` thì chép tiếng thật; thêm 2 bài nhạc nền;
  - `hinh/`: icon thanh đồ (16x16) và tờ giấy cầm tay.
- Godot chia file:
  - `nut.gd` (NutP): giống Node của Python (pos, yaw, pitch, Rm, gone, visible), có `dat_em()` để đổi độ tự sáng cả vật (chữ trên cổng thở nhịp);
  - `khu.gd`: dựng một khu từ file xuất;
  - `quai.gd`: Nav (dùng AStarGrid2D) + Monster chép y nguyên;
  - `am.gd`: phát tiếng theo tên sự kiện, nhạc nền piano im lâu rồi mới vang;
  - `chinh.gd`: chép class Chapter, cùng tên hàm: ph_nam, ph_wake, ph_jump, ph_portal, ph_cong, nem_tick, ph_house, house_tick, zoom_tick, bao_dong, shoot, xac_tick, moi_tick, scare_tick, sync_viewmodel, frame…;
  - `hud.gd`: chữ thoại chạy từng chữ, mục tiêu, nhắc phím (đổi tên nút trên điện thoại), viền đỏ khi quái gần, màn ổ khoá số + két sắt, tờ giấy giơ lên đọc, TRỐN ĐI!, viền đen lúc bị hù, màn BẠN ĐÃ CHẾT, màn HẾT CỬA 1.
- Cửa 1 chơi được từ đầu tới cuối: tỉnh dậy ở vực → cầu → cổng vực → cổng ở sân nói chuyện (Dùng / E để nói tiếp) → ném đèn + giấy → nhà → ổ khoá số → chìa + mật mã két → két (sai mã thì còi hú) → súng → bắn thằng mù → lật xác → moi tim → đưa tim cho cổng → quay lại vực → HẾT CỬA 1. Bị tóm thì có màn hù rồi chết, chơi lại từ đầu.
- Điện thoại: lúc cổng nói chỉ hiện nút Dùng; ở ổ khoá / két chạm thẳng vào chỗ cần bấm, nút Dùng thành "Chốt", nút II thành "✕" để buông.
- Thử tự động ở máy dựng:
  - `SN18_THU=/duong/dan` : tự chơi hết cửa 1, in kết quả từng bước, chụp 14 ảnh;
  - `SN18_CHET=/duong/dan` : vào thẳng nhà cho quái lao tới, chụp màn hù + màn chết;
  - thêm `SN18_DT=1` để chạy giao diện điện thoại.
- Chưa có: cảnh mở đầu sinh nhật, menu, lưu game, bản Windows, cửa 2–5.

## 54. Giữ bản Python làm kỷ niệm (Khôi dặn)

- KHÔNG xoá bản Python (`sinhnhat18/sinhnhat18.py`, bản .exe, bản APK Python). Cứ giữ nguyên ở đó.
- Sau này khi bản Godot đã xịn hơn và thay hẳn, trang web phải có một phần kiểu
  "Bạn có muốn chơi thử bản 1.8 không?" để tải bản Python cũ:
  kỷ niệm đẹp và khó khăn của Khôi sau rất nhiều tháng làm game.

## §55. Godot: đủ cả game, từ mở đầu tới hết cửa 5

- Đã chuyển hết: cảnh mở đầu sinh nhật, menu, lưu game, cửa 1 → cửa 5. Hết cửa nào tự vào cửa sau, mang theo đồ (giống bản Python).
- Mỗi cửa một file: `chinh.gd` (cửa 1), `cua2.gd`, `cua3.gd` (+ `ki_uc.gd`, `dn_mu.gd`), `cua4.gd` (+ `ghep4.gd`: quái đầu dê), `cua5.gd`.
- `cong_cu/xuat_nha.py <tên>`: xuất dữ liệu từng cửa từ chính code Python (`mo_dau`, `c2`, `c3`, `c4`, `c5`, `hang`, `icon`, `ku`). Sửa bên Python xong thì chạy lại.
- Cửa 5: hư không, con mắt Chúa Quỷ (lúc cười thì mắt cong lại như bản Python), ba cảnh quá khứ, chọn "Được" / "Có con cak":
  - "Có con cak": bị giam ở ngục, 10 giây sau ngồi gục, chơi lại cửa 5 luôn (không hiện bảng chết);
  - "Được": bị bóp cổ (mờ mắt dần), rồi bay lên cột trời, cổng xám mở ra, CÒN TIẾP… Hết game thì xoá bản lưu, về menu.
- Cửa 1: lưu giữa chừng trong căn nhà (bấm tạm dừng là lưu: vị trí, đồ, cửa, tủ, két, cổng, xác quái).
- Sửa chung: lớp làm mờ màn hình (choáng, kí ức, bóp cổ) trước đây kích thước 0 nên không hiện; điện thoại ở cửa 3, 4 hiện lại nút cảm ứng.
- Thử tự động: `SN18_C5=/duong/dan` (thêm `SN18_C5_NGUC=1` để thử nhánh ngục, `SN18_C5_VAO=noi|chon|duoc|nguc|cui|bay|hoi` để nhảy vào giữa). Cửa 1: `SN18_LUU_O=buoc:file.json` lưu ở một bước, `SN18_NAP=file.json` nạp lại.
- Giữ nguyên như Python (chưa sửa): đoạn cúi đầu xin lỗi và đoạn cổng mở chạy nhanh gấp đôi vì đồng hồ cộng hai lần; sau khi bị bóp cổ mắt vẫn hơi mờ tới cuối.

## §56. Godot: rà lỗi trước bản 1.94
- Màn BẠN ĐÃ CHẾT / HẾT CỬA bấm không ăn: hud dùng `game.total` (dừng khi đã chết) để chờ 0,8 s → đổi sang đồng hồ thật `Time.get_ticks_msec()`.
- Điện thoại: lúc bị khoá (thoại, cảnh diễn) vẫn hiện nút II để tạm dừng.
- Điện thoại: nút Quay lại của máy = tạm dừng (ở menu chính thì thoát); chuyển app / tắt màn hình thì tự tạm dừng + lưu.
- Cửa 5 màn CÒN TIẾP: chạm nhanh cũng ra menu (`vua_cham` do hud đặt, xoá sau mỗi khung).
- Chạy thử tự động cả game ở chế độ điện thoại (mở đầu, cửa 1→5, kí ức, nhánh ngục): không lỗi script.

## §57. Logo game (bản 1.95)
- Logo: chữ 十 + 八 ghép làm một, lộn ngược, khắc trên ấn đỏ (mẫu 2). Nguồn vẽ: `sinhnhat18_godot/logo/nguon_logo.html` + `chu_ghep.svgpart`.
- Android: icon thường + thích ứng (lớp trước/nền) + đơn sắc (Android 13+). Màn khởi động: `logo/khoi_dong.png`.
- Exe Windows: Godot trên Linux cần rcedit + wine mới đổi icon → CI chạy `cong_cu/doi_icon_exe.py` ghi đè thẳng icon có sẵn trong exe (cùng cỡ, không xê dịch .pck). CI in màu icon trong apk/exe để kiểm tra.

## §58. Sửa mở đầu + cửa 1 theo Khôi (bản 1.96, chỉ bản Godot)
- Mở đầu: đứng trong phòng ngủ nhìn ra không còn ẩn phòng khách (bỏ `in_br`).
- Lên giường: câu "Sinh nhật 18 này… không khác gì mỗi năm." (ph_lie, t = 2,6 s).
- Màn "MÀY LÀ VẬT HIẾN TẾ CỦA TA": thay viền đỏ ô vuông bằng `vien_quy` (hud.gd `_ve_vien_quy`): máu chảy từ mép trên, hai bàn tay vuốt bám mép màn hình bóp lại, màn hình nứt ở đầu móng khi bóp chặt.
- Cửa 1 tỉnh dậy: chỉ giơ tay phải, không run; giơ lên → lật → lật lại → cất xuống.
- Cổng ở sân: chỉ còn một câu "Ta cần trái tim của hắn." (ghi đè `H["CONG_THOAI"]` trong chinh.gd bat_dau; json gốc vẫn giữ 4 câu cũ).
- Quái mù lúc hù giết: hàm há tối đa ~0,6 rad (trước 1,1–1,18) để không cắm xuống dính vào thân.

## §59. Chai thủy tinh lừa quái mù (bản 1.97, chỉ bản Godot)
- Màn "MÀY LÀ VẬT HIẾN TẾ CỦA TA": chữ tan hết là sang cảnh luôn (bỏ 1,2 s chờ thêm).
- Cửa 1 có 4 chai thủy tinh (`chai.gd`: hình chai, mảnh vỡ, chỗ đặt `CHO`): bàn bếp, bàn phòng ăn, bàn trà phòng khách, tầng 2.
- Nhặt vào ô mới cuối thanh đồ (ô "chai", có đếm số chai). Đang cầm đèn thì chai lên tay phải, đèn sang tay trái.
- Cầm chai: PC bấm chuột trái, điện thoại nút "Bắn" đổi thành "Ném". Chai bay vòng cung, đập tường/sàn/mặt bàn thì vỡ: tiếng kính vỡ + quái nghe trong bán kính 24 (súng 30), chạy tới chỗ vỡ. Mảnh vỡ nằm lại trên sàn (giữ tối đa 6 đống).
- Mỗi chai dùng 1 lần. Ném gần mình thì quái vẫn tới chỗ mình. Quái đã lao vào hù giết thì chai vô dụng.
- Thử tự động: `SN18_CHAI=/duong/dan` (nhặt chai, ném, xem quái đổi hướng).

## §60. Bản 1.98 (chỉ bản Godot)
- Cửa 1 tỉnh dậy ở đường đỏ: tay phải giơ lên gần giữa màn hình, đứng thẳng (bỏ nghiêng), lật nửa vòng quanh trục cổ tay rồi lật lại.
- Chai thủy tinh cầm trên tay hạ thấp và đẩy xa hơn chút cho đỡ che màn hình.
- Quay video kiểm tra: `SN18_QUAY_CHAI=1` + `--write-movie x.avi --fixed-fps 30` (cảnh nhặt chai, ném lừa quái). `SN18_DO_NEM=x,z` in chỗ chai rơi theo nhiều hướng ném.

## §61. Bản 1.99: sửa nghĩa trang, đền, kí ức (chỉ bản Godot)
- Nghĩa trang mở đầu: bộ đếm bước bị trừ 2 lần mỗi khung (cảnh diễn + vòng đi chung) → tiếng bước dồn dập. Giờ cảnh INTRO/LUI tự đếm; đi 2 m kêu đúng 3 bước.
- Xếp xương đặt nhầm "chân giữa": chỉ còn nửa khúc, sát xương chậu (`xep_bat_dau` thêm `dai0/dai1` co theo trục z). Đặt lại đúng thì dài lại.
- Đền: bị ném vào cột, đứng dậy là tự điều khiển (bỏ đoạn tự chạy tới DN_CHAY_TOI), con mụ đứng thêm 1,2 s.
- Đền: cái xác nói thì tự quay mặt vào xác (`nhin_xac`).
- Đền: ghế con mụ thêm khối chặn (bệ + hai cột hai bên) – trước đi xuyên được, quái cũng vậy. Dò bằng cách so tam giác tường với `W.boxes`.
- Đền: cổng không nhận chìa chỉ hiện chữ LỖI (bỏ rung, đèn đỏ nháy, tiếng cồng).
- Kí ức "đường": nhạc `kiuc` → `cang` to dần; bọn cướp vây rồi siết vòng, 4 đứa tóm vai hai người; bỏ rung màn hình ở các cảnh đứng xem.
- Kí ức "giam": lao tới đập hai tay vào song sắt 2 lần rồi mới nói; đầu cai ngục bị giữ ngoài song (z ≥ -0,78); bỏ đoạn giơ chìa lên xem (leng keng lần 2), cảnh mở khoá dời sớm 1 s.
- Thử: `SN18_C3_QUAY=1` (quay lưng với xác trước khi nói), `SN18_KU_TU=<số cảnh>` vào thẳng một cảnh kí ức.

## §62. Bản 2.00: cửa 4 – phù phép súng, Vật Tế mới (chỉ bản Godot)
- Ông Xương đọc phép: bỏ rung; gần đọc xong (4 s) nổ như bom – lóe trắng, cầu lửa cam, khói cam ngả xám (`khoi4_tick`, `_khoi_to`), choáng mờ kiểu văng vào cột (`choang4`, `mo_kieu "choang"`), tim đập, thở, đứng dậy.
- Súng lục bạc bắn chậm một nửa: `C4_BAN_CD_BAC` 0,06 → 0,12.
- Bỏ câu của ông Xương "Đường này ta đi một lần rồi…" (bản Python vẫn còn).
- Hình Vật Tế làm lại từ đầu (`vat_te_hinh.gd`, `VatTeHinh.ap_dung`): xác gầy trơ sườn, khâu vá, trói dây thừng, vải đỏ, đinh gỉ, dấu ấn sau lưng; đầu dê trơ sọ, sừng xoắn, mắt đỏ lõm trong hốc; bụng là miệng răng; mắt ở vết cụt cổ là nhãn cầu (`mat_mesh`). Xem 3D: `SN18_C4_XUAT=<thư mục>` xuất quai_gd1..3.bin.
- Vật Tế kiểu sát thủ (ghep4.gd): nhanh gần gấp đôi (`C4G_SPD` 5,6/6,6/7,6, `C4G_CD` 0,85/0,65/0,45), gồng ngắn lại; chiêu mới `luot` (lướt né, cả khi trúng đạn), `tron`→`rinh`→`tap_bao`→`tap` (chạy khỏi tầm mắt, rình sau lưng, vồ), cào liên hoàn rồi `lui` (đánh xong rút), `gao_toi` (giai đoạn 2–3: sân tối đen 6–7,5 s, cua4 đọc `pet.toi` làm tối ánh sáng + sương). cua4 đặt `P.nhin_ng` (hướng nhìn) mỗi khung.
- Sát thương giảm ~một nửa: vồ 14, cào 7, quét 11, đâm 12, lao 12, phun 8, sóng 10, vồ sau lưng 10.
- Thử: `SN18_C4_DANH=1` vào thẳng trận đánh.

## §63. Bản 2.01: Chúa Quỷ mặt mới, nhân vật người, Thằng Mù mới; chỉ đăng bản PC (chỉ bản Godot)
- Chúa Quỷ (cửa 5): mặt gầy dài tạc theo bề mặt, mắt hổ phách xếch nằm trên da (không bị hốc mắt che), hốc mũi sọ, miệng cười răng kim, mắt thứ ba mở khi cười, sừng mới; cánh tay bóp cổ thò ra từ miệng.
- Nhân vật người (kí ức, hồi tưởng…): đầu anime dựng liền một khối, mắt to tròng nhiều vòng màu, má hồng, tóc mái; bắp vai nối thân với tay; bàn tay có ngón, đầu gối, giày. Kẻ ác giữ mặt nạ. Tô bóng mượt: UV.y = 1 → shader dùng NORMAL từng đỉnh; pháp tuyến mượt ghi ra file `.nrm` cho các nút `muot=True` (`nk_muot`, gãy cạnh ở 62°).
- Thằng Mù (cửa 1) làm lại (`build_monster_min`, bảng `MT_CZ/MT_RX/MT_RZ`, `mt_ct`, `mt_p`): đầu trọc tai nhọn, hai hốc mắt bị móc thủng (lưới đầu chỉ bỏ mặt trước – `mu_luoi(bo=…)`, trước đây đục xuyên ra gáy), miệng rách tới mang tai lộ răng, thân tạc liền một khối gầy gù trơ sườn, gân đen, gai xương sống đâm thủng lưng, bụng toác (bỏ ruột thòng), quần rách sẫm liền một khối từ hông xuống quá gối, tay dài móng đen.
- Khớp vai/hông riêng cho bản Godot: `MON_SHO_MIN`, `MON_HIP_MIN` (bản Python giữ `MON_SHO`, `MON_HIP`). Xuất: `xuat_nha.py c1` (lưới) **và** `xuat_nha.py chung` (ghi `chung.json` có `MON_HIP/MON_SHO` – thiếu bước này thì game vẫn dùng khớp cũ). `xuat_nha.py` tách `xuat_chung()`, `xuat_am()`; sửa lỗi biến cũ khi chạy không tham số.
- Thằng Mù đi mượt không giật (quai.gd): `Luoi.thong` (nhìn xa cắt góc, có kiểm tra bề rộng thân ±0,14), vận tốc `vel` tăng/giảm từ từ, quay người từ từ, chặn lấn vào ô tường. Vết đạn bám sát da ngực mới (trước lơ lửng trước ngực).
- CI chỉ dựng + đăng bản Windows .exe (bỏ .apk, bỏ chạy thử điện thoại ảo). Nút tải Android trên trang vẫn trỏ tới file .apk cũ (2.00) còn trên Release.

## §64. Bản 2.02: chơi 2 người qua mạng LAN (chỉ bản Godot, chỉ đăng bản PC)
- Menu chính thêm "Chơi 2 người": **Tạo phòng** (hiện địa chỉ máy, ưu tiên 192.168.x rồi 26.x của Radmin VPN) / **Vào phòng** (gõ địa chỉ, nhớ địa chỉ cũ `ip_cu`). Nối xong chủ phòng chọn "Chơi từ đầu" hoặc "Chơi tiếp (cửa N)" theo bản lưu của chủ phòng. Cổng ENet 24518 (Windows sẽ hỏi tường lửa: bấm Cho phép).
- Autoload `Mang` (mang.gd): `tao_phong/vao_phong/thoat_phong`, `gui_tu_the` (20 lần/giây: vị trí, hướng, ngồi, khu, cảnh, chết, đèn pin + `mang_trang_thai()` riêng của cảnh), `gui(ten, d)` → cảnh nhận ở `mang_su_kien`, `gui_quai` → `mang_quai` (chủ phòng gửi trạng thái quái). Chuyển cảnh cùng nhau: `Luu.vao` → `Mang.xin_vao` (chờ bạn cùng xin, hoặc bạn đã chết) → chủ phòng gọi `_di` cho cả hai (`Luu.vao_that`). Chơi 2 người không ghi đè bản lưu, tạm dừng không dừng game (đứng yên khi đang mở menu).
- Nhân vật bạn: `ban_hinh.gd` (BanHinh) dùng người kiểu anime xuất từ Python (`xuat_nha.py ban` → du_lieu/ban.*; chủ phòng là `ban.1`, khách là `ban.0` theo hình người kia). Đèn pin của bạn chiếu sáng thật (`Canh.den_ban`). Ẩn ở mở đầu và cửa 5 (`hien_ban()` = false), ẩn khi camera quá gần. Khách vào cảnh đứng lệch 0,8 m sang phải.
- Chết: `Canh.mang_xet_chet` – còn bạn sống thì `xong = "xem"` (xem bằng mắt bạn, `mang_chet_tick` cho chủ phòng chạy quái tiếp); cả hai chết → chủ phòng cho cả hai chơi lại cửa sau 4 s. Cửa 5 chọn sai (bị nhốt) tính là chết. Bạn thoát giữa chừng → chơi tiếp một mình, quái tự chạy lại.
- Quái chạy ở máy chủ phòng, săn người gần hơn; máy khách chỉ vẽ theo; khách bắn trúng → gửi sang chủ trừ máu:
  - Cửa 1 Thằng Mù: nhanh ×1,3 (`Quai.nhanh`), 9 máu; tiếng động của khách gửi sang (`nghe`), tóm khách thì đứng lại 3 s; chết → hai máy cùng có xác, mỗi người tự moi tim.
  - Cửa 3 quái xúc tu: nhanh ×1,3, đánh ×1,5 (`MANG_NHANH`, `MANG_DAM`), đánh khách gửi `dam`.
  - Cửa 4 Vật Tế: nhanh ×1,25 (`Ghep4.mang_k`), đánh ×1,5, đạn chỉ ăn 65% (`MANG_GIAP`); chủ gửi cả trạng thái (`chup_mang`/`dat_mang`) + tiếng.
- Đồ đạc, phù phép, súng, shotgun là của riêng từng máy → mỗi người lấy được một lần (két, súng, shotgun, phù phép đều có cho cả hai).
- Thử 2 máy trên một máy: `SN18_MANG=chu:<stage>[:moc]` / `SN18_MANG=khach:127.0.0.1`; cửa 1 `SN18_MANG_NHA=x,z,yaw[,di|h][,q|q2][,b]` (vào thẳng nhà; h = hết cửa sau 3 s; q = thả quái săn, q2 = quái bỏ qua chủ; b = tự bắn); cửa 3 `chu:temple:A`; cửa 4 `SN18_C4=… SN18_C4_DANH=1`; menu `SN18_MENU_HAI=menu|tao|vao`.

## 65. Bản 2.03: thân ông Xương mới, giữ đầu cũ (chỉ đăng bản PC)

- Khôi thấy ông Xương bị vẩu: hàm dưới cũ là hộp vuông, răng dưới chìa ra trước mặt sọ.
- Dựng lại toàn bộ bộ xương trong `sinhnhat18.py` (bản Godot lấy theo khi xuất c2 c3 c4 c5):
  - **Sọ** (`x_so`, làm lại lần 2 vì Khôi chê lần 1 như bóng đèn): "nặn" từ khối đặc bằng hàm khoảng cách (`xs_sdf`). Gồm hộp sọ, mặt, gò má, hàm trên và mày gồ nối mềm với nhau, rồi khoét hốc mắt, hốc mũi và thái dương. Lấy mặt ngoài bằng cách bắn tia từ tâm sọ ra (`xs_ban`, 80×52 tia). Chỗ bị khoét tô tối dần, có lòng hốc mắt tối và đốm sáng xanh. Dựng một lần rồi chép lại (`_XS_CACHE`, mất khoảng 0,8 s).
  - **Hàm dưới** (`x_ham`): cung chữ U nhỏ gọn, cành hàm ôm sát mặt chạy lên dưới tai. Răng dưới nằm sau răng trên, nên hết vẩu. Tâm xoay hàm vẫn ở chỗ cũ.
  - **Tay, chân, cột sống, xương sườn, chậu, xương đòn, đốt cổ**: tròn, có khớp, có xương bánh chè, ngón tay ngón chân, xương bả vai.
- Xương rơi lẻ ở nghĩa trang được nâng lên trong toạ độ riêng (`NG_XUONG_NANG`) để khỏi lún xuống đất. `NG_SKEL` trừ bù lại, nên lúc ráp thành người vẫn đúng chỗ.
- Hàm dưới nằm dưới đất lúc đầu cửa 2 được nâng y từ .03 lên .09.
- Đã chạy thử Godot: cửa 2 tự chơi (nhặt đầu lâu, xếp xương, đọc phép, bộ xương đứng dậy, cổng trắng) và cửa 3 (đi cùng ông Xương, nói chuyện) đều hiện đúng, không lỗi.
- **Chốt lại:** Khôi chê đầu nặn to quá (người cao chỉ khoảng 4,5 đầu), rồi chọn **giữ đầu cũ hình hộp** (`ng_build_skull`/`ng_build_jaw` như trước) trên thân xương mới. Hàm dưới nằm đất trả về y .03.
- Đầu nặn vẫn còn trong code: `ng_build_skull_moi`/`ng_build_jaw_moi`, đã thu nhỏ `XS_CO = 0.75`. Muốn dùng lại thì đổi tên hai hàm cho nhau.

## 66. Viết lại cuốn nhật ký của con quái trong đền (cửa 3)

- Khôi thấy lời cũ không hợp lý: "quá chủ quan", "người đàn ông to lớn", "vượt qua thử thách" đều không có trong truyện.
- Lời mới (`DN_NK_TRANG`) đi theo đúng các cảnh ký ức: bị phục kích, bị nhốt hai phòng, nghe anh hét (lúc bị móc mắt), đêm nay lên bàn thờ.
  - Trang 2 là chữ nguệch ngoạc lúc đang biến thành quái (Khôi đặt lời): "Anh có ổn không. Nó như đắp lửa vào da vậy, đau quá".
  - Trang 3: "em sẽ đợi anh".
  - 5 trang trống, rồi trang cuối **giữ nguyên** (gợi ý cho đoạn gõ chữ).
- Trang có `~` ở đầu được vẽ kiểu chữ nguệch ngoạc: từng chữ xoay lệch, to nhỏ khác nhau, màu nâu đỏ. Làm ở cả bản Godot (`cua3.gd`) lẫn bản Python (`trang_nk`).
- Thử: `SN18_NK=<tiền tố>` trên cua3.tscn mở thẳng cuốn sổ, chụp từng trang `<tiền tố>_1.png`… rồi thoát.
- **Sửa lần 2 (Khôi):** các trang có chữ đều viết nguệch ngoạc, chia 3 mức bằng số dấu `~` ở đầu (`_ve_nguech` trong Godot, `dn_ve_nguech` trong Python):
  - Trang 1 `~~~`: không đọc nổi. Chữ xoay tứ tung, viết đè, gạch ngoằn ngoèo cả dòng, có vết mực.
  - Trang 2 `~~`: lệch nhiều, vài vết gạch, vẫn đọc được.
  - Trang 3 và trang cuối `~`: xiêu vẹo nhẹ, đọc rõ. Trang cuối phải rõ vì là gợi ý cho đoạn gõ chữ.
  - Trang 4 đến 8 vẫn trống.

## 67. Sửa đoạn gõ chữ để giết con quái dạng 2 (cửa 3)

- **Lỗi trên điện thoại:** gõ sai lần đầu xong, bàn phím không hiện lại nữa, chỉ còn chờ chết. Lý do: bấm Enter làm ô gõ ẩn (LineEdit) thôi soạn thảo, bàn phím đóng, và `grab_focus()` không mở lại được.
  - Sửa: mỗi lần gõ sai thì xoá ô cũ, tạo ô mới giống lúc đầu (`dong_o_go()` + `mo_o_go.call_deferred()`). Ô mới bật `keep_editing_on_text_submit` và gọi `edit()` nếu bản Godot có.
  - Ngoài ra, nếu ô đang không soạn thảo mà người chơi chạm màn hình thì gọi `edit()` để mở lại bàn phím.
- **Cả PC lẫn điện thoại:** con quái dạng 2 lại gần (`DN_MU_DAM_R`) là chết luôn, không trừ máu từ từ nữa. Sửa cả ở Godot (`go_tick`) và Python (`go_tick`).
- Thử: `SN18_GO=<tiền tố>` trên cua3.tscn tự mở sổ, gấp sổ, gõ sai 2 lần (in ra là có ô mới và đang focus), rồi đứng im chờ quái tới. Chụp `<tiền tố>_go.png` và `<tiền tố>_chet.png`.

## 68. Bản 2.04 (PC + điện thoại)

- Gồm: cuốn nhật ký mới (§66), sửa bàn phím điện thoại và quái dạng 2 chạm là chết (§67).
- Khôi cho đăng cả điện thoại lần này. Thêm luồng `.github/workflows/build-sinhnhat18-godot-android.yml`, **chỉ chạy khi bấm tay**.
  - Dựng `SinhNhat18-Godot.apk` (bản Godot) và đăng lên Release `sinhnhat18-godot`, file .exe ở đó giữ nguyên.
  - Dùng lại khoá ký cũ (cache `godot-debug-keystore`) để điện thoại cài đè được.
  - `version/code` trong export_presets.cfg lên 3, `version/name` là "2.04".
- Luồng Android cũ của bản Python (`build-sinhnhat18-android.yml`, bản kỷ niệm 1.8) không chạy.
- **Đã đăng 2.04** (main 38e30e4). Godot Windows, Python PC, Pages và Godot Android đều success. Release `sinhnhat18-godot` có cả .apk lẫn .exe.
- **Lưu ý khoá ký:** cache khoá cũ đã bị GitHub xoá (lâu không dùng), nên lần này tạo khoá mới. Điện thoại đang có bản Godot cũ phải **gỡ app cũ rồi mới cài được**. Khoá mới chỉ nằm trong cache, quá 7 ngày không chạy là lại mất.

## 69. Cửa 4: 4 cột đá quanh sân đánh Vật Tế (Khôi thiết kế, chỉ bản Godot)

- 4 cột đá lục giác có chữ cổ rực sáng, đặt ở 4 góc chéo, cách tâm sân 15 m. Người chơi không đi xuyên qua cột, Vật Tế cũng bị đẩy ra.
- Trong trận, lại gần cột (2.4 m) và bấm **[E]** để kích hoạt. Kích hoạt rồi thì chữ tắt. Hiệu ứng tính theo **thứ tự kích hoạt**, cột nào trước cũng được:
  1. Chạy nhanh hơn 20% trong 5 giây, viền màn hình đỏ nhấp nháy.
  2. Một cột đá từ trời giáng trúng Vật Tế, choáng 5 giây (vẫn ăn đạn bình thường). Cột rơi nằm đó rồi chìm xuống đất.
  3. +25 máu ngay (tối đa 100).
  4. Vật Tế nổi điên lao vào phá nát cái cột vừa kích hoạt: đá văng tung, đứng gần (2.6 m) thì bị trúng như cú lao. Đâm xong nó choáng 4 giây và lộ chỗ yếu (đạn x3). Đây là lúc người chơi nhân cơ hội.
- Vật Tế thêm 350 máu (2000 lên 2350) vì người chơi được giúp sức. Cộng vào `K["C4G_HP"]` lúc vào cửa, các mốc 2/3 và 1/3 tính theo máu mới.
- Nếu Vật Tế đang biến hình khi kích hoạt cột 2 hoặc 4, hiệu ứng chờ nó biến xong mới xảy ra (`cot_cho`).
- Code: hình ở `quai4_them.gd` (`mesh_cot`, `mesh_cot_chu`, `mesh_manh_da`). Trạng thái mới của Vật Tế ở `ghep4.gd`: `choang`, `pha_cot`. Logic cột ở cuối `cua4.gd` (`tao_cot4`, `kich_cot`, `cot4_tick`, `vo_cot`).
- Chơi 2 người: hiệu ứng lên Vật Tế (cột 2, 4) chỉ chạy ở máy chủ phòng.
- Thử: `SN18_C4=<tiền tố> SN18_C4_COT=1` trên cua4.tscn vào thẳng trận, kích hoạt lần lượt 4 cột, chụp ảnh từng hiệu ứng.
- Bản Python chưa có cột đá.
- **Thử cân bằng bằng bot** (`SN18_C4=<tiền tố> SN18_C4_BOT=cot|khong`, thêm `SN18_C4_HP=<máu>` để đổi máu Vật Tế): bot ngắm chuẩn tuyệt đối, né theo dòng cảnh báo, không bất tử. Chạy nhanh gấp đôi, in ra mỗi đòn trúng và kết quả THẮNG/THUA.
  - Kết quả lần đầu: thua 16/16 trận ở mọi mức máu (2350, 2000, 1500, 1200). Trúng nhiều nhất là "tap" (rình sau lưng vồ) và "vo" (vồ nhảy).
  - Cái khó nằm ở sát thương người chơi nhận, không phải máu quái. Đang chờ Khôi chọn cách cân bằng.

## 70. Làm lại trận Vật Tế (cửa 4) theo các bài thiết kế boss, chỉ bản Godot

- Khôi bảo "đừng tự nghĩ, tham khảo trên mạng", cho phép thay đổi trong phạm vi cửa 4. Bản cũ cất ở `sinhnhat18_godot_ban_cu/cua4_truoc_lam_lai/` (có hướng dẫn lấy lại).
- Các nguyên tắc lấy từ bài viết (Dark Souls 3 anatomy, boss phases, telegraphing, RE Requiem…):
  1. **Đánh theo bài cố định** (`BAI` trong `ghep4.gd`), không chọn ngẫu nhiên nữa:
     - Giai đoạn 1: vồ → lao → (gần thì cào, xa thì vồ) → lao.
     - Giai đoạn 2: đâm xúc tu → phun máu → vồ → rình sau lưng → lao → gần/xa.
     - Giai đoạn 3: dậm đất → lao → đâm → phun 3 cục → gào tắt đèn → vồ → gần/xa.
  2. **Báo trước đủ lâu** (`BAO`): vồ, lao, đâm khoảng 0,85 / 0,78 / 0,7 giây theo giai đoạn. Lao và rình vồ **khoá hướng** 0,3 và 0,25 giây cuối, để vệt đỏ báo đúng đường đi.
  3. **Nghỉ thở sau mỗi chiêu** (trạng thái `tho`, 1,7 / 1,5 / 1,35 giây). Màn hình hiện "NÓ ĐANG THỞ — BẮN ĐI".
  4. **Lao húc trúng cột đá hoặc rào thì nằm ngửa 2,6 giây**, lộ bụng (đạn x3). Vồ xong nằm ngửa 1,2 giây.
  5. **Giai đoạn sau thêm cơ chế, không tăng chỉ số:** tốc độ chỉ x1,08 và x1,15 (trước là x1,25 và x1,55), bỏ phần đánh đau hơn 25% ở giai đoạn 3. Giai đoạn 3 thêm **vòng lửa co dần** từ 38 m xuống 21 m. Đứng ngoài vòng mất 8 máu mỗi nửa giây.
  6. **Mũi tên đỏ** ở mép màn hình chỉ hướng Vật Tế khi nó lẻn ra ngoài tầm mắt (rình, vồ, rút lui).
- Máu gốc 1700, cộng 350 vì cột đá là 2050 (`HP_GOC` trong `cua4.gd`). 4 cột đá giữ nguyên như §69.
- **Đo bằng bot** (`SN18_C4_LECH=<radian>` cho bot ngắm lệch giống tay người):
  - Ngắm chuẩn: thắng 3/3, khoảng 2 phút 20 giây.
  - Lệch 0,25 (người chơi trung bình): thắng 3/3 nhưng phải cố, máu thấp nhất còn 34–53.
  - Lệch 0,4 (ngắm kém): thắng 1/3.
  - Bản cũ: thua 16/16.
- `SN18_C4_CHUP=1` cùng với bot sẽ chụp các khoảnh khắc (thở, lao, nằm ngửa sau khi đâm cột, mũi tên, vòng lửa).

## 71. Chết rồi không phải xem lại đoạn mở đầu + cửa 4 máu gấp 3 (bản 2.05, chỉ bản Godot)

- Khôi: chết xong phải xem lại cảnh tỉnh dậy, nhìn tay, tiếng đi qua cổng rất lâu và chán.
- `Luu.da_chet` được bật khi chết hoặc bấm chơi lại (`lam_lai_that`), và tắt khi vào cửa mới hoặc về menu.
- **Cửa 1:**
  - Lúc xong cảnh cổng ở sân nói chuyện, game tự lưu một điểm lưu. Chết trong nhà thì sống lại ngay ở sân, có đèn pin và tờ giấy vẫn nằm đó.
  - Nếu vẫn phải bắt đầu từ vực (chơi lại khi còn ở vực) thì không nằm, không nhìn tay, không có tiếng "warp", cổng không nói lại.
- **Cửa 4:** chết trong trận thì lần sau vào thẳng trận (`vao_thang_tran`). Không phải xem lại cảnh phù phép súng, đi con đường và Ông Xương bị nuốt.
- Cửa 2 không có chỗ chết. Cửa 3 và cửa 5 đã có điểm lưu giữa chừng từ trước nên không đổi.
- **Cửa 4, máu người chơi:** 100 thành 300 (`MAU_NG`).
  - Ông Xương giúp lúc còn nửa máu: chỉ hồi 10 máu (`GIUP_MAU`) và chạy nhanh thêm 15% (`GIUP_NHANH`). Trước đây là hồi đầy và chạy nhanh hơn 50%.
  - Cột đá 3 vẫn hồi 25 máu.
- **Bot đánh thử với 300 máu:**
  - Ngắm lệch 0,25: thắng 2/2, thấp nhất còn 132–192 máu.
  - Ngắm lệch 0,4: thắng 2/2, thấp nhất còn 136–164 máu.
  - Trận giờ dễ hơn nhiều so với §70.
- Thử tự động:
  - `SN18_HOI=1` (chinh.tscn): vào nhà, để quái giết, xem lần sau sống lại ở đâu.
  - `SN18_C4_CHET=1` (cua4.tscn): tương tự cho cửa 4.
- Sau 2.05: Khôi bảo bỏ dòng "NÓ ĐANG THỞ — BẮN ĐI". Lúc Vật Tế đứng thở, màn hình không hiện chữ gì nữa (vẫn nghỉ như cũ).

## 72. Cửa 4 hỏi độ khó khi chết (bản 2.06, chỉ bản Godot)

- Máu Vật Tế mặc định là **2400** (`HP_MAC_DINH`, đã tính cả phần cộng thêm vì cột đá).
- **Chết lần đầu:** lúc vào lại trận, game hỏi "Bạn có thấy game khó quá không?" bằng bảng `BangChon` (cùng loại với menu, bấm được bằng chuột, chạm hoặc phím):
  - "Quá khó": 2000 máu.
  - "Ổn mà": 2500 máu.
  - "Dễ mà": 3000 máu.
- **Chết lần thứ 3:** game hỏi lại một lần, thêm dòng đầu "Quá khó rồi" là 1500 máu.
- Lựa chọn được lưu (`kho_hp`, `hoi3` trong snap) nên chết tiếp không hỏi lại. Bắt đầu lại cửa 4 từ đầu (vào cửa từ cửa 3) thì quay về 2400.
- Bỏ dòng "NÓ ĐANG THỞ — BẮN ĐI" (xem cuối §71).
- Thử tự động: `SN18_C4_CHET=<tiền tố> SN18_C4_CHET_N=3 SN18_C4_CHON=2,1,1` (thêm `SN18_DT=1` để giả lập điện thoại). Đoạn này chết 3 lần và chạm hoặc bấm chuột thật vào dòng đã chọn.
- Nút `Button` của Godot không bấm được bằng chạm vì `emulate_mouse_from_touch=false`. Muốn hiện bảng chọn thì dùng `BangChon`.
