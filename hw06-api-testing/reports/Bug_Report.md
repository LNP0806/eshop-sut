# Bug Report — HW06 API Testing (EShop SUT)

- **Sinh viên:** Lâm Nhật Phong (`23120321` — Lớp `23_3`)
- **Hệ thống kiểm thử:** EShop Backend API (`http://localhost:3000`, `backend/server.js`)
- **Nguồn phát hiện:** Thực thi Newman Full Suite (`126` test cases trên 3 APIs: `PUT /api/users/me`, `PUT /api/orders/:id/cancel`, `POST /api/products`) -> **52 test cases FAIL**, phân cụm thành **12 lỗi thật (`BUG-01` → `BUG-12`)**, trong đó có **7 lỗi AI đã bỏ sót hoặc đánh giá sai** và chỉ được phát hiện nhờ bước Human Audit & Extension.
- **Trang GitHub Issues:** `https://github.com/LNP0806/eshop-sut/issues?q=is%3Aissue+HW06`

---

## 1. Bảng tổng hợp 12 lỗi phát hiện

| Bug ID | Mức độ | API & Vị trí mã nguồn | Phân loại | AI bỏ sót? | Test Case phát hiện | GitHub Issue |
| :---: | :---: | :--- | :--- | :---: | :--- | :---: |
| **BUG-01** | **Critical** | `PUT /api/users/me` (`server.js:124-127`) | Security (SEC-06 Role Escalation) | Chuỗi leo thang (EXT01) | `API1-TC26`, `API1-EXT01` | [#56](https://github.com/LNP0806/eshop-sut/issues/56) |
| **BUG-02** | **Critical** | `GET /api/users/me` (`server.js:113`) | Security (SEC-01 Plaintext Password Leak) | **Có (AI bỏ sót)** | `API1-EXT02` | [#57](https://github.com/LNP0806/eshop-sut/issues/57) |
| **BUG-03** | **High** | `PUT /api/users/me` (`server.js:118-135`) | Domain Validation (FR-04 Phone/Name) | Một phần (TC07, EXT06) | `API1-TC03..10, TC13, TC15, TC17, EXT06` | [#58](https://github.com/LNP0806/eshop-sut/issues/58) |
| **BUG-04** | **High** | `PUT /api/users/me` (`server.js:121-122`) | State Integrity (NULL Overwrite) | **Có (AI bỏ sót)** | `API1-TC16`, `API1-EXT03` | [#59](https://github.com/LNP0806/eshop-sut/issues/59) |
| **BUG-05** | **Medium** | `PUT /api/users/me`, `POST /api/products` | Security (SEC-04 XSS) & Schema (HTML 400) | Một phần (TC36 HTML leak) | `API1-TC30,31,36`, `API3-TC30..32,36` | [#60](https://github.com/LNP0806/eshop-sut/issues/60) |
| **BUG-06** | **High** | `PUT /api/orders/:id/cancel` (`server.js:328-331`) | State Machine (FR-10 Shipping Cancel) | **Có (AI kỳ vọng sai 200)** | `API2-TC03`, `API2-EXT01` | [#61](https://github.com/LNP0806/eshop-sut/issues/61) |
| **BUG-07** | **Critical** | `GET /api/orders/:id` (`server.js:344-349`) | Security (SEC-02 Broken Auth / IDOR) | **Có (AI bỏ sót)** | `API2-EXT02` | [#62](https://github.com/LNP0806/eshop-sut/issues/62) |
| **BUG-08** | **High** | `PUT /api/admin/orders/:id/status` (`server.js:550-551`) | State Machine (FR-10 Final State) | **Có (AI bỏ sót)** | `API2-EXT03` | [#63](https://github.com/LNP0806/eshop-sut/issues/63) |
| **BUG-09** | **Critical** | `POST /api/products`, `DELETE /api/products/:id` (`server.js:167-196`) | Security (SEC-02 & SEC-03 Missing Auth/RBAC) | Một phần (EXT01, EXT02) | `API3-TC26..28, TC34, EXT01, EXT02` | [#64](https://github.com/LNP0806/eshop-sut/issues/64) |
| **BUG-10** | **High** | `POST /api/products` (`server.js:167-177`) | Domain Validation (FR-15 Price/Name/FK) | Một phần (TC09, EXT04, EXT06) | `API3-TC04..07, TC09..14, TC16..18, TC21, EXT04, EXT06` | [#65](https://github.com/LNP0806/eshop-sut/issues/65) |
| **BUG-11** | **Medium** | `GET /api/products/:id` (`server.js:162`) | Schema / Data Type Coercion (Even ID) | **Có (AI bỏ sót)** | `API3-EXT03` | [#55](https://github.com/LNP0806/eshop-sut/issues/55) *(tái xác nhận từ HW05)* |
| **BUG-12** | **Critical** | `GET /api/products?search=` (`server.js:144-149`) | Security (SEC-05 SQL Injection) | **Có (AI bỏ sót)** | `API3-EXT05` | [#66](https://github.com/LNP0806/eshop-sut/issues/66) |

---

## 2. Chi tiết từng lỗi

### BUG-01 [Critical]: Mass Assignment / Role Escalation qua `PUT /api/users/me` (SEC-06)
- **Endpoint & Mã nguồn:** `PUT /api/users/me` (`backend/server.js:119-127`).
- **Tái hiện (`API1-TC26`, `API1-EXT01`):**
  1. Đăng nhập tài khoản thường (`role = 'user'`).
  2. Gửi `PUT /api/users/me` với body `{"name":"Escalated User","shipping_address":"123 Attack St","phone":"0912345678","role":"admin"}`.
  3. Gọi lại `POST /api/login` bằng tài khoản đó.
- **Kết quả thực tế:** Server trả `200 OK`, cập nhật cột `role = 'admin'` vào SQLite; lần đăng nhập kế tiếp cấp JWT có `role: "admin"`.
- **Kết quả kỳ vọng (FR-04, SEC-06):** Từ chối (`400`/`403`) hoặc bỏ qua hoàn toàn trường `role`; không cho phép user tự đổi quyền.
- **Khuyến nghị sửa:** Xóa nhánh `if (role) { query += ", role = ?"; }` khỏi `PUT /api/users/me`, chỉ whitelist 3 trường `name`, `shipping_address`, `phone`.

### BUG-02 [Critical — AI Missed]: Rò rỉ mật khẩu Plaintext và `reset_token` tại `GET /api/users/me` (SEC-01)
- **Endpoint & Mã nguồn:** `GET /api/users/me` (`backend/server.js:112-116`).
- **Tái hiện (`API1-EXT02`):** Sau khi gọi `PUT /api/users/me`, gọi `GET /api/users/me` với Bearer token hợp lệ.
- **Kết quả thực tế:** `SELECT * FROM users` trả thẳng thuộc tính `"password": "Test1234!"` (plaintext) và `"reset_token"` trong JSON response.
- **Kết quả kỳ vọng (SEC-01):** Mật khẩu phải được băm (bcrypt) và không bao giờ trả về qua API.
- **Khuyến nghị sửa:** Dùng `SELECT id, name, email, role, shipping_address, phone FROM users WHERE id = ?` và hash mật khẩu bằng `bcrypt`.

### BUG-03 [High]: Thiếu kiểm tra miền giá trị `phone` và `name` tại `PUT /api/users/me` (FR-04)
- **Endpoint & Mã nguồn:** `PUT /api/users/me` (`backend/server.js:118-135`).
- **Tái hiện (`API1-TC03..10`, `TC13`, `TC15`, `TC17`, `EXT06`):** Gửi `phone` 9 số (`091234567`), 12 số (`091234567890`), không bắt đầu bằng `0` (`1912345678`), chứa chữ (`09123abcde`), chứa `+84` hoặc CRLF (`0912345678\r\nX-Test:1`); hoặc `name` rỗng/khoảng trắng/300 ký tự/số nguyên `12345`.
- **Kết quả thực tế:** Tất cả đều trả `200 OK {"message": "Profile updated"}` và lưu dữ liệu rác vào DB.
- **Kết quả kỳ vọng (FR-04):** Trả `400 Bad Request` với `{error}`; `phone` phải khớp `^0[0-9]{9,10}$`, `name` là chuỗi không rỗng ≤ 255 ký tự.

### BUG-04 [High — AI Missed]: Partial payload trên `PUT /api/users/me` ghi đè `NULL` lên dữ liệu cũ
- **Endpoint & Mã nguồn:** `PUT /api/users/me` (`backend/server.js:121-122`).
- **Tái hiện (`API1-TC16`, `API1-EXT03`):** User đã có `phone="0912345678"`, `shipping_address="123 Le Loi"`. Gửi `PUT /api/users/me` với body `{"name": "Partial Update Only"}` (hoặc `{}`). Gọi lại `GET /api/users/me`.
- **Kết quả thực tế:** Server trả `200 OK` nhưng ghi đè `phone = null`, `shipping_address = null` vào DB vì destructuring tạo ra `undefined`.
- **Kết quả kỳ vọng:** Từ chối payload thiếu trường bắt buộc (`400`) hoặc giữ nguyên giá trị cũ (`COALESCE`).

### BUG-05 [Medium]: Chấp nhận Stored XSS thô & rò rỉ HTML Stack Trace khi JSON lỗi cú pháp (SEC-04)
- **Endpoint & Mã nguồn:** `PUT /api/users/me`, `POST /api/products`, `bodyParser.json()` (`server.js:12`).
- **Tái hiện (`API1-TC30,31,36`, `API3-TC30..32,36`):**
  1. Gửi `<script>alert('XSS')</script>`, `<img src=x onerror=alert(1)>`, `javascript:alert(1)` -> server trả `200 OK` và lưu thẳng vào DB.
  2. Gửi JSON vỡ cú pháp `{"name": "Broken",` -> server trả `400` nhưng `Content-Type: text/html; charset=utf-8` kèm `SyntaxError` stack trace.
- **Kết quả kỳ vọng:** Sanitize/từ chối payload HTML/JS độc hại và gắn Express error middleware trả JSON `{error: "Invalid JSON"}`.

### BUG-06 [High — AI Misjudged]: User hủy được đơn hàng đang ở trạng thái `shipping` (FR-10)
- **Endpoint & Mã nguồn:** `PUT /api/orders/:id/cancel` (`backend/server.js:328-331`).
- **Tái hiện (`API2-TC03`, `API2-EXT01`):** Tạo đơn (`pending`) -> Admin chuyển `confirmed` -> Admin chuyển `shipping` -> User gọi `PUT /api/orders/:id/cancel`.
- **Kết quả thực tế:** Server trả `200 OK {"message": "Order canceled successfully"}` và đổi DB thành `canceled` do code chỉ chặn `delivered || canceled` thay vì chỉ cho phép `pending || confirmed`.
- **Kết quả kỳ vọng (FR-10):** Trả `400 Bad Request` và giữ nguyên trạng thái `shipping`.

### BUG-07 [Critical — AI Missed]: Broken Authentication & IDOR tại `GET /api/orders/:id` (SEC-02)
- **Endpoint & Mã nguồn:** `GET /api/orders/:id` (`backend/server.js:344-349`).
- **Tái hiện (`API2-EXT02`):** Gửi `GET /api/orders/1` **không kèm Header Authorization**.
- **Kết quả thực tế:** Trả `200 OK` kèm toàn bộ thông tin đơn hàng (`user_id`, `total_amount`, `shipping_address`, `status`) của người dùng khác.
- **Kết quả kỳ vọng (SEC-02, FR-11):** Yêu cầu `authenticateToken` (`401` nếu thiếu JWT) và kiểm tra `order.user_id === req.user.id || req.user.role === 'admin'`.

### BUG-08 [High — AI Missed]: Vi phạm trạng thái kết thúc FR-10 (`canceled -> delivered`)
- **Endpoint & Mã nguồn:** `PUT /api/admin/orders/:id/status` (`backend/server.js:550-551`).
- **Tái hiện (`API2-EXT03`):** User hủy đơn `pending` thành `canceled`, sau đó Admin gửi `PUT /api/admin/orders/:id/status` với `{"status": "delivered"}`.
- **Kết quả thực tế:** Trả `200 OK {"message": "Order status updated"}`, hồi sinh đơn đã hủy thành đã giao!
- **Kết quả kỳ vọng (FR-10):** `canceled` là trạng thái kết thúc, mọi chuyển đổi rời khỏi `canceled` phải trả `400 Bad Request`.

### BUG-09 [Critical]: Thiếu hoàn toàn Authentication & Admin Role Check tại `POST/PUT/DELETE /api/products` (FR-12, SEC-02, SEC-03)
- **Endpoint & Mã nguồn:** `POST /api/products` (`server.js:167`), `PUT /api/products/:id` (`server.js:179`), `DELETE /api/products/:id` (`server.js:191`).
- **Tái hiện (`API3-TC26..28`, `TC34`, `EXT01`, `EXT02`):**
  1. Gửi `POST /api/products` không có JWT -> trả `200 OK` và sản phẩm giả xuất hiện công khai trên catalog (`GET /api/products`).
  2. Dùng JWT user thường (`role = 'user'`) gọi `POST /api/products` và `DELETE /api/products/:id` -> đều trả `200 OK`!
- **Kết quả kỳ vọng (FR-12, SEC-02, SEC-03):** Phải có `authenticateToken` (`401` khi thiếu token) và middleware `requireAdmin` (`403` khi `req.user.role !== 'admin'`).

### BUG-10 [High]: Thiếu kiểm tra ràng buộc miền giá trị & khóa ngoại tại `POST /api/products` (FR-15)
- **Endpoint & Mã nguồn:** `POST /api/products` (`backend/server.js:167-177`).
- **Tái hiện (`API3-TC04..07`, `TC09..14`, `TC16..18`, `TC21`, `EXT04`, `EXT06`):** Chấp nhận `price = 0`, `price = -1`, `price = "100000"`, `price = "abc"`, `price = null`, `name = ""` / `256 ký tự` / thiếu `name`, và `category_id = 9999` / `0` / `-1` đều trả `200 OK` và chèn vào SQLite!
- **Kết quả kỳ vọng (FR-15):** Trả `400 Bad Request` nếu `name` rỗng / > 255 ký tự, `typeof price !== 'number' || price <= 0`, hoặc `category_id` không tồn tại trong bảng `categories`.

### BUG-11 [Medium — AI Missed]: Ép kiểu `price` sang `string` khi ID sản phẩm chẵn tại `GET /api/products/:id`
- **Endpoint & Mã nguồn:** `GET /api/products/:id` (`backend/server.js:162`).
- **Tái hiện (`API3-EXT03`):** Đọc lại sản phẩm có ID chẵn (VD `GET /api/products/2`) sau khi tạo sản phẩm.
- **Kết quả thực tế:** `"price": "28000000"` (`typeof === 'string'`) thay vì kiểu số `number`, phá vỡ JSON Schema của OpenAPI.
- **Kết quả kỳ vọng:** Luôn trả `price` kiểu `number` nhất quán cho mọi ID.

### BUG-12 [Critical — AI Missed]: Lỗ hổng SQL Injection & rò rỉ HTML 500 tại `GET /api/products?search=` (SEC-05)
- **Endpoint & Mã nguồn:** `GET /api/products` (`backend/server.js:144-149`).
- **Tái hiện (`API3-EXT05`):** Gửi `GET /api/products?search=%27` (ký tự nháy đơn `'`).
- **Kết quả thực tế:** Trả `500 Internal Server Error` kèm HTML `<h1>Database Error</h1><p>SQLITE_ERROR: unrecognized token: "'%'"</p>` do nối chuỗi SQL trực tiếp `LIKE '%${searchQuery}%'`.
- **Kết quả kỳ vọng (SEC-05):** Sử dụng Parameterized Query (`WHERE name LIKE ?`, `['%' + searchQuery + '%']`) và trả `200 OK []`.

---

## 3. Liên kết & Ảnh chụp GitHub Issues (`#56` → `#66` & `#55`)

### 3.1 Tổng quan trang GitHub Issues (`[HW06]`)
![HW06 GitHub Issues List](../evidence/github_issues/github_issues_hw06_list.png)

### 3.2 Ảnh chụp chi tiết từng Issue trên GitHub
- **BUG-01 (`#56`):** `https://github.com/LNP0806/eshop-sut/issues/56`
  ![Issue #56](../evidence/github_issues/issue_56.png)
- **BUG-02 (`#57` — AI Missed):** `https://github.com/LNP0806/eshop-sut/issues/57`
  ![Issue #57](../evidence/github_issues/issue_57.png)
- **BUG-03 (`#58`):** `https://github.com/LNP0806/eshop-sut/issues/58`
  ![Issue #58](../evidence/github_issues/issue_58.png)
- **BUG-04 (`#59` — AI Missed):** `https://github.com/LNP0806/eshop-sut/issues/59`
  ![Issue #59](../evidence/github_issues/issue_59.png)
- **BUG-05 (`#60`):** `https://github.com/LNP0806/eshop-sut/issues/60`
  ![Issue #60](../evidence/github_issues/issue_60.png)
- **BUG-06 (`#61` — AI Misjudged):** `https://github.com/LNP0806/eshop-sut/issues/61`
  ![Issue #61](../evidence/github_issues/issue_61.png)
- **BUG-07 (`#62` — AI Missed):** `https://github.com/LNP0806/eshop-sut/issues/62`
  ![Issue #62](../evidence/github_issues/issue_62.png)
- **BUG-08 (`#63` — AI Missed):** `https://github.com/LNP0806/eshop-sut/issues/63`
  ![Issue #63](../evidence/github_issues/issue_63.png)
- **BUG-09 (`#64`):** `https://github.com/LNP0806/eshop-sut/issues/64`
  ![Issue #64](../evidence/github_issues/issue_64.png)
- **BUG-10 (`#65`):** `https://github.com/LNP0806/eshop-sut/issues/65`
  ![Issue #65](../evidence/github_issues/issue_65.png)
- **BUG-11 (`#55` — Tái xác nhận từ HW05):** `https://github.com/LNP0806/eshop-sut/issues/55`
  ![Issue #55](../evidence/github_issues/issue_55.png)
- **BUG-12 (`#66` — AI Missed):** `https://github.com/LNP0806/eshop-sut/issues/66`
  ![Issue #66](../evidence/github_issues/issue_66.png)
