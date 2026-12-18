# Sổ tay nâng cấp — Sinh nhật thứ 18

File này ghi lại **mọi yêu cầu của Khôi** và những gì đã làm, để không bị quên dù cuộc trò chuyện dài.
Claude: đọc file này trước mỗi lần sửa game, và cập nhật nó sau mỗi lần sửa.

## Cách gọi tên trong game (từ của Khôi → trong code)

| Khôi gọi | Trong code |
|---|---|
| Đường đỏ (sau đoạn thổi nến, bạn về, đi ngủ) | Cái vực: `build_chasm()`, `load_chasm()`, pha `JUMP` / `DUONG` |
| Đường đỏ lần 2 | `load_chasm(bridge=True)` trong `ph_nem` |
| Hướng dẫn (HD1–HD12) | `HUONG_DAN = {}` (bảng trước chương) — đã xoá hết |
| Cánh cổng ở sân nhà | `nodes['gate']` + `nodes['gate_gl']` trong `build_house()`, cảnh nói: `ph_cong`, thoại: `CONG_THOAI` |
| Đèn pin + mảnh giấy cổng ném ra | `bat_dau_nem()`, `nem_tick()`, hằng số `DEN_NEM_TOI`, `GIAY_NEM_TOI` |
| Chữ trên mảnh giấy | `GIAY_CHU` |
| Giơ giấy lên đọc | `ve_giay()` trong `class UI`, `ve_to_giay()` |
| Thanh công cụ (icon) | `_icon_ve()` (vẽ pixel 16×16), `ve_thanh_do()` |

## Yêu cầu và trạng thái

### ✅ 1. Đường đỏ lần 1 thành đường thẳng như cây cầu ở lần 2
- Yêu cầu: không phải nhảy qua lại các cột nữa, đi thẳng như cây cầu ở lần thứ 2.
- Đã làm:
  - Lần đầu vào vực dùng luôn cây cầu đá thẳng có lan can (`load_chasm(bridge=True)`).
  - Sửa lỗi: cột đá đã ẩn nhưng vẫn làm mặt đất vô hình → đi trên cầu bị nhấp nhô. Giờ có cầu thì bỏ cột.
  - Dòng hướng dẫn đổi thành "Đi thẳng qua cầu · nhấn W hai lần để chạy nhanh".
- Ghi chú: cú hù "cột cuối trượt đi" của lần 1 không còn (vì không còn cột). Nếu muốn có cú hù khác trên cầu thì báo.

### ✅ 2. Xoá hết hướng dẫn
- Xoá HD1–HD12: các bảng trước mỗi chương, chữ nhắc phím dưới màn hình, dòng nhắc ở màn vực.
- Giữ lại các dòng tương tác kiểu "[E] Nhặt …", "[E] Mở …", "Bấm E để nói tiếp" (không phải hướng dẫn, là nút bấm).
- Khung `HUONG_DAN = {}` vẫn còn để Khôi tự thiết kế lại sau.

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

### ❓ Còn để hỏi Khôi
- Cổng đòi "trái tim của hắn", nhưng trong game thứ cổng cần vẫn là "Cục đỏ" nằm trong két sắt (cùng chỗ với súng). Có muốn đổi thành: bắn chết con quái thì nó rơi ra trái tim, đem trái tim đưa cho cổng không?

### ⏳ Tiếp theo
- Khôi sẽ kể tiếp các nâng cấp cho tất cả các chương.

## Đăng game
- Trang tải: `sinhnhat18.html` (khoidoan.site/sinhnhat18.html)
- GitHub tự build `SinhNhat18.exe` khi sửa `sinhnhat18/sinhnhat18.py`; nhánh `main` thì đăng lên Releases.
