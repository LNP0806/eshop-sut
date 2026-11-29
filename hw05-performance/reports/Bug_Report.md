# Báo Cáo Lỗi & Vấn Đề Hiệu Năng (Bug & Performance Issues Report)

> **Hệ thống kiểm thử:** EShop (`eshop-sut/backend`)  
> **Trang GitHub Issues:** `https://github.com/LNP0806/eshop-sut/issues`  
> **Ghi chú:** Các lỗi dưới đây được phát hiện trực tiếp trong quá trình đọc mã nguồn SUT và thực thi 4 kịch bản kiểm thử hiệu năng bằng Apache JMeter `5.6.3`. Ảnh chụp màn hình các GitHub Issues đính kèm tại `evidence/github_issues/`.

---

## 1. Danh sách Lỗi & Vấn đề Hiệu năng phát hiện được

### Issue #1: Sai logic đếm số lần đăng nhập sai — Khóa tài khoản sau 2 lần thay vì 3 lần (`FR-02`)
- **Mức độ:** High (Functional / Security Logic Bug)
- **Vị trí mã nguồn:** `eshop-sut/backend/server.js` (dòng 54–58)
- **Mô tả:** Khi người dùng nhập sai mật khẩu tại `POST /api/login`, backend thực hiện `const newAttempts = user.login_attempts + 2;` và kiểm tra `if (newAttempts >= 3)`. Do cộng `+2` mỗi lần sai, tài khoản bị khóa (`HTTP 403`) ngay ở lần sai thứ **2** (`0 -> 2 -> 4 >= 3`), vi phạm đặc tả khóa sau 3 lần sai.
- **Bằng chứng thực nghiệm (Stress & Spike JTL):** Trong kịch bản Stress và Spike với 2 tài khoản sai mật khẩu (`perf_user_049@eshop.com`, `perf_user_050@eshop.com`), log raw `.jtl` ghi nhận chính xác **4** phản hồi `HTTP 401` (2 tài khoản × 2 lần thử) trước khi chuyển toàn bộ sang `HTTP 403`.
- **Khuyến nghị sửa:** Đổi `user.login_attempts + 2` thành `user.login_attempts + 1`.

---

### Issue #2: Rò rỉ bộ nhớ (Memory Leak) không giải phóng `userCarts` sau khi Checkout (`FR-07`, `FR-08`)
- **Mức độ:** High (Performance / Resource Exhaustion)
- **Vị trí mã nguồn:** `eshop-sut/backend/server.js` (dòng 14, 290–295, 297–309)
- **Mô tả:** `POST /api/cart` đẩy item vào mảng trong bộ nhớ RAM (`userCarts[userId].push(req.body)`), nhưng `POST /api/checkout` chỉ ghi đơn hàng vào SQLite mà **không xóa** `userCarts[userId]`. Với tải liên tục, kích thước mảng trong RAM tăng tuyến tính không giới hạn.
- **Bằng chứng thực nghiệm:** Bộ nhớ tiến trình `node.exe` tăng liên tục trong quá trình chạy Spike và Endurance Test dù số lượng VUs cố định.
- **Khuyến nghị sửa:** Giải phóng `userCarts[userId] = []` (hoặc lưu giỏ hàng vào bảng SQLite có TTL) ngay khi `POST /api/checkout` thành công.

---

### Issue #3: Tăng vọt Tail Latency (p99/Max) khi tải đột biến do thiếu SQLite WAL & Index
- **Mức độ:** Medium (Performance Bottleneck)
- **Vị trí mã nguồn:** `eshop-sut/backend/database.js` & `server.js`
- **Mô tả:** Cơ sở dữ liệu SQLite chạy ở chế độ journal mặc định (`DELETE`), chưa bật `PRAGMA journal_mode = WAL;`, chưa cấu hình `busy_timeout`, và thiếu secondary index trên `users(email)` (truy vấn mỗi lần `POST /api/login`).
- **Bằng chứng thực nghiệm:**
  - Load Test (25 VUs): `05_Tx_Checkout` p95 = `8.00 ms`, p99 = `9.38 ms`, Max = `13 ms`.
  - Spike Test (150 VUs, ramp-up 5s): `05_Tx_Checkout` p95 = `40.00 ms` (tăng 5×), p99 = `130.62 ms` (tăng ~14×), Max = `206 ms`; `01_Auth_Login` p99 = `131.72 ms`, Max = `252 ms`.
- **Khuyến nghị sửa:** Bật `PRAGMA journal_mode = WAL;`, `PRAGMA busy_timeout = 5000;` và thêm `CREATE INDEX idx_users_email ON users(email);`.

---

### Issue #4: API `GET /api/products/:id` trả sai kiểu dữ liệu `price` và sai HTTP Status khi không tìm thấy (`FR-06`)
- **Mức độ:** Low / Medium (API Contract Regression)
- **Vị trí mã nguồn:** `eshop-sut/backend/server.js` (dòng 160–163)
- **Mô tả:** Khi `row.id % 2 === 0`, backend ép `row.price = row.price.toString()` (trả về string thay vì integer); khi không tìm thấy sản phẩm lại trả về `HTTP 200 {}` thay vì `HTTP 404`.
- **Khuyến nghị sửa:** Trả về `res.status(404).json({ error: "Product not found" })` khi `!row` và giữ nguyên kiểu số `price`.
