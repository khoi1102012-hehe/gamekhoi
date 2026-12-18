# Sổ tay nâng cấp — Sinh nhật thứ 18

File này ghi lại **mọi yêu cầu của Khôi** và những gì đã làm, để không bị quên dù cuộc trò chuyện dài.
Claude: đọc file này trước mỗi lần sửa game, và cập nhật nó sau mỗi lần sửa.

## Cách gọi tên trong game (từ của Khôi → trong code)

| Khôi gọi | Trong code |
|---|---|
| Đường đỏ (sau đoạn thổi nến, bạn về, đi ngủ) | Cái vực: `build_chasm()`, `load_chasm()`, pha `JUMP` / `DUONG` |
| Đường đỏ lần 2 | `load_chasm(bridge=True)` trong `ph_nem` |

## Yêu cầu và trạng thái

### ✅ 1. Đường đỏ lần 1 thành đường thẳng như cây cầu ở lần 2
- Yêu cầu: không phải nhảy qua lại các cột nữa, đi thẳng như cây cầu ở lần thứ 2.
- Đã làm:
  - Lần đầu vào vực dùng luôn cây cầu đá thẳng có lan can (`load_chasm(bridge=True)`).
  - Sửa lỗi: cột đá đã ẩn nhưng vẫn làm mặt đất vô hình → đi trên cầu bị nhấp nhô. Giờ có cầu thì bỏ cột.
  - Dòng hướng dẫn đổi thành "Đi thẳng qua cầu · nhấn W hai lần để chạy nhanh".
- Ghi chú: cú hù "cột cuối trượt đi" của lần 1 không còn (vì không còn cột). Nếu muốn có cú hù khác trên cầu thì báo.

### ⏳ Tiếp theo
- Khôi sẽ kể tiếp các nâng cấp cho tất cả các chương.

## Đăng game
- Trang tải: `sinhnhat18.html` (khoidoan.site/sinhnhat18.html)
- GitHub tự build `SinhNhat18.exe` khi sửa `sinhnhat18/sinhnhat18.py`; nhánh `main` thì đăng lên Releases.
