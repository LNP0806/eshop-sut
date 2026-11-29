# Báo Cáo Kiểm Thử Hiệu Năng Hệ Thống EShop (HW05-AI)

- **Sinh viên thực hiện:** Lâm Nhật Phong — **MSSV:** `23120321` — **Lớp:** `23_3`
- **Môn học:** Kiểm thử phần mềm (FIT@HCMUS)
- **Hệ thống kiểm thử (SUT):** EShop (`eshop-sut/backend`, Node.js + Express `5.2.1` + SQLite3 `6.0.1`)
- **Công cụ kiểm thử:** Apache JMeter `5.6.3` (Java `1.8.0_401`)
- **Public GitHub Repository:** `https://github.com/LNP0806/eshop-sut/tree/main/hw05-performance`
- **Video Demo Task 1 (YouTube Unlisted, ≥ 6 phút):** `<CHÈN_LINK_YOUTUBE_DEMO_TASK1>`
- **Video Demo Agent Skill (YouTube Unlisted):** `<CHÈN_LINK_YOUTUBE_DEMO_SKILL>`

---

## 1. Cấu Hình Phần Cứng Thực Nghiệm (Hardware Report)

Ảnh chụp `dxdiag` đính kèm tại `evidence/dxdiag_hardware.png` (trùng khớp hostname `ADMIN-PC` với các bài tập trước).

| Thành phần | Thông số thực tế |
| --- | --- |
| **Hostname** | `ADMIN-PC` |
| **Thiết bị** | ASUSTeK COMPUTER INC. Vivobook_ASUSLaptop X1505VA_A1505VA |
| **CPU** | 13th Gen Intel(R) Core(TM) i5-13500H (12 Cores / 16 Logical Processors) |
| **RAM** | 15.64 GB |
| **Hệ điều hành** | Microsoft Windows 11 Home Single Language (10.0.26200 Build 26200) |
| **Ổ cứng (D:)** | 296.8 GB trống / 585.94 GB |
| **Mạng** | Localhost loopback (`http://localhost:3000`) |

---

## 2. Phạm Vi & End-to-End Workflow (Mục 5)

Toàn bộ các kịch bản (`Load`, `Stress`, `Spike`, `Endurance`) đều chạy cùng một **End-to-End Workflow 5 bước** phủ đủ 3 nhóm endpoint bắt buộc:

| Bước | Nhóm Endpoint | API Endpoint | Dữ liệu CSV & Correlation |
| :---: | --- | --- | --- |
| 1 | **Auth-heavy** | `POST /api/login` (`FR-02`) | Đọc `email, password` từ `users.csv` / `users_stress.csv`. Trích xuất `$.token` -> `${authToken}`. Có cơ chế account lockout khi sai mật khẩu. |
| 2 | **Read-heavy** | `GET /api/products?search=${keyword}` (`FR-05`) | Đọc `keyword` từ `products_orders.csv`. |
| 3 | **Read-heavy** | `GET /api/products/${productId}` (`FR-06`) | Đọc `productId` từ `products_orders.csv`. |
| 4 | **Transactional** | `POST /api/cart` (`FR-07`) | Truyền `Authorization: Bearer ${authToken}` + payload từ `products_orders.csv`. |
| 5 | **Transactional** | `POST /api/checkout` (`FR-08`) | Truyền `Authorization: Bearer ${authToken}` + `totalAmount`, `shipping_address`. |

---

## 3. Task 1 — Thiết Kế, Human Review & Thực Thi Kiểm Thử Hiệu Năng

### 3.1 Cấu hình 4 kịch bản & 3 Report Views khác nhau

| Kịch bản | Tên file Test Plan | Threads (VUs) | Ramp-up | Thời lượng | Think Time | CSV Users | Listener / Report View riêng biệt |
| --- | --- | :---: | :---: | :---: | :---: | --- | --- |
| **Load** | `23120321_Load_20261130.jmx` | 25 | 30s | 90s | 500–1500ms | `users.csv` (50 valid) | **Summary Report** |
| **Stress** | `23120321_Stress_20261130.jmx` | 120 | 45s | 90s | 200–500ms | `users_stress.csv` (48 valid + 2 invalid) | **Aggregate Report** |
| **Spike** | `23120321_Spike_20261130.jmx` | 150 | 5s | 60s | 100–300ms | `users_stress.csv` (48 valid + 2 invalid) | **View Results Tree** |
| **Endurance** | `23120321_Endurance_20261130.jmx` | 25 | 30s | 660s (11p) | 500–1500ms | `users.csv` (50 valid) | **Aggregate Graph** |

### 3.2 Human Review & Fix (Những điểm AI làm sai / thiếu sót)
1. **Lỗi `ResponseAssertion` dùng `test_type=2` (Regex) cho ký tự `[`:** Khi chạy thử Load Test lần đầu, `02_Read_SearchProducts` lỗi **100% (383/383 samples)** do `MalformedCachePatternException` của Apache ORO (vì `[` là ký tự mở character-class trong Regex). **Lý do AI sai:** AI nhầm lẫn mã enum nội bộ của JMeter (`2 = Contains/Regex` thay vì `16 = Substring`). **Sửa:** Chuyển toàn bộ body assertion sang `test_type=16` (Substring) — giảm lỗi Load Test từ `20.29%` xuống `0.00%`.
2. **Thiếu `IfController` chặn bước sau khi Login bị khóa:** Trong Stress/Spike, nếu `01_Auth_Login` bị `401/403` (account lockout) mà vẫn gọi tiếp `04_Tx_AddToCart` và `05_Tx_Checkout` với `${authToken} = NOT_FOUND`, kết quả sẽ bị nhiễu bởi các lỗi `403` giả tạo ở tầng Cart/Checkout. **Sửa:** Bổ sung `IfController` kiểm tra `${__jexl3("${authToken}" != "NOT_FOUND")}`.
3. **Chưa tính đến đặc thù `initDatabase()` của SUT:** `database.js` tự động `DROP TABLE` mỗi lần khởi động `server.js`, nên dữ liệu CSV mặc định 2 tài khoản sẽ nhanh chóng bị khóa. **Sửa:** Viết `scripts/seed_and_reset.js --seed` tạo 50 tài khoản thực nghiệm sau khi backend khởi động.

### 3.3 Kết quả Thực nghiệm (Raw `.jtl` + Resource Monitor)

| Kịch bản | Tổng Samples | Lỗi (Err%) | Avg (ms) | Med (ms) | p90 (ms) | p95 (ms) | p99 (ms) | Max (ms) | Throughput (RPS) | RAM `node.exe` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Load** | 1,864 | 0 (0.00%) | 2.26 | 1.00 | 6.00 | 7.00 | 8.00 | 21 | **20.93** | 80.90 MB |
| **Stress** | 22,935 | 188 (0.82%) | 3.34 | 1.00 | 7.00 | 9.00 | 22.00 | 191 | **256.63** | 49.36 MB |
| **Spike** | 41,161 | 336 (0.82%) | 9.49 | 5.00 | 20.00 | 30.00 | 118.00 | 252 | **689.72** | 51.66 MB |
| **Endurance (11p)** | 16,071 | 0 (0.00%) | 2.19 | 1.00 | 6.00 | 7.00 | 8.00 | 140 | **24.41** | 51.66 -> **88.72 MB** |

*(Ghi chú: Ảnh chụp JMeter + Task Manager cho từng kịch bản lưu tại `evidence/resource_*.png`; dữ liệu gốc lưu đầy đủ tại `results/<scenario>/`.)*

### 3.4 Quy trình Reset Account Lockout giữa Stress & Spike
Sau khi Stress Test kích hoạt khóa 2 tài khoản sai mật khẩu (`perf_user_049`, `perf_user_050`), trước khi chạy Spike và Endurance đều thực thi:
```powershell
node hw05-performance/scripts/seed_and_reset.js --status
node hw05-performance/scripts/seed_and_reset.js --reset-lockout
```
Kết quả thực tế ghi nhận: `Users with login_attempts > 0 or locked_until before reset: 2` -> `Reset lockout completed. Rows affected: 52` -> `lockedUsers: 0`.

### 3.5 Ngưỡng chịu tải phần cứng (Endurance Threshold)
Qua bài test Endurance kéo dài **11 phút (658.37s)** ở mức tải duy trì 25 VUs:
- **Maximum Stable RPS:** `24.41 RPS` với `0.00%` lỗi trên `16,071` requests (`16,334` đơn hàng tích lũy trong SQLite).
- **Latency ổn định:** `05_Tx_Checkout` duy trì p95 = `8.00 ms`, p99 = `13.00 ms` (chỉ có 1–2 lần đỉnh `140 ms` do SQLite checkpoint/GC).
- **Memory Ceiling & Leak:** RAM của `node.exe` tăng tuyến tính từ `51.66 MB` -> `61.45 MB` (phút 1) -> `88.72 MB` (phút 11), tốc độ rò rỉ ước tính **~3.37 MB/phút** ở 24.41 RPS do `userCarts` (`server.js:14`) không được giải phóng sau checkout. Với giới hạn heap mặc định của Node.js (~1.4–2 GB) trên máy 15.64 GB RAM, tiến trình sẽ ổn định trong nhiều giờ ở mức tải 25 RPS nhưng sẽ chạm ngưỡng suy giảm/OOM nếu duy trì tải cao hơn trong thời gian dài mà không vá leak.

---

## 4. Task 2 — Phân Tích AI & Săn Lỗi Suy Diễn (Misinterpretation Hunt)

### 4.1 Các lỗi AI đọc sai / suy diễn nhầm (đối chiếu trực tiếp Raw `.jtl`)

| STT | Nhận định sai của AI | Giá trị chính xác từ Raw `.jtl` (`scripts/analyze_jtl.py`) | Giải thích nguyên nhân sai |
| :---: | --- | --- | --- |
| 1 | *"Spike Test có 336 lỗi server (0.82%) chứng tỏ hệ thống bắt đầu trả HTTP 500 / `SQLITE_BUSY` dưới tải đột biến 150 VUs."* | `01_Auth_Login`: **HTTP 401 = 4**, **HTTP 403 = 332**. Toàn bộ `02_Read_*`, `04_Tx_AddToCart`, `05_Tx_Checkout` có **0 lỗi (0.00% HTTP 500)**. | AI gộp chung mọi sample `success=false` là lỗi server/SQLite mà không kiểm tra cột `responseCode` trong `.jtl`. Thực tế `401/403` là hành vi khóa tài khoản có chủ đích với 2 user sai mật khẩu trong `users_stress.csv`. |
| 2 | *"Cơ chế khóa tài khoản sau 3 lần sai hoạt động đúng nên xuất hiện 6 mã 401 trên 2 user."* | Trong cả Stress và Spike, `01_Auth_Login` chỉ ghi nhận **4 mã `HTTP 401`** (2 user × **2 lần**), sau đó chuyển thẳng sang `HTTP 403`. | AI suy đoán theo đặc tả lý thuyết (3 lần) thay vì đếm trực tiếp cột `responseCode` trong `.jtl` và kiểm tra `server.js:54` (`login_attempts + 2` khóa sau 2 lần). |
| 3 | *"Latency của toàn hệ thống Spike ở mức p95 = 40 ms."* | `TOTAL p95 = 30.00 ms` (chỉ riêng `05_Tx_Checkout` có `p95 = 40.00 ms`, còn `01_Auth_Login` p95 = `33.00 ms`, `04_Tx_AddToCart` p95 = `10.00 ms`). | AI lấy nhầm p95 của endpoint chậm nhất (`Checkout`) gán cho toàn cục (`TOTAL`), và nhầm lẫn giữa `elapsed` (tổng thời gian) với `Latency` (TTFB) trong file `.jtl`. |

### 4.2 Đánh giá đề xuất tối ưu của AI (`Feasible` vs `Hallucinated`)

| Đề xuất tối ưu của AI | Phân loại | Lập luận kỹ thuật dựa trên mã nguồn SUT |
| --- | :---: | --- |
| Bật `PRAGMA journal_mode = WAL;` và `busy_timeout` cho SQLite | **Feasible** | SUT sử dụng `sqlite3 6.0.1` (`database.js`). Bật WAL giúp tách đọc/ghi đồng thời, giảm mạnh tail latency `p99 = 130.62 ms` của `Checkout` khi Spike. |
| Thêm index `CREATE INDEX idx_users_email ON users(email)` | **Feasible** | `POST /api/login` (`server.js:35`) truy vấn `WHERE email = ?` trên bảng `users` chưa có index. Index giúp loại bỏ full-table scan. |
| Giải phóng `userCarts[userId] = []` sau khi `POST /api/checkout` | **Feasible** | Vá trực tiếp lỗi memory leak quan sát được trong Endurance Test (`51.66 MB -> 88.72 MB`). |
| Thay `bcrypt` bằng thuật toán nhẹ hơn / tăng số round worker để giảm CPU Login | **Hallucinated** | Kiểm tra `backend/package.json` và `server.js:46` cho thấy SUT **không dùng `bcrypt`** mà so sánh mật khẩu plaintext (`user.password === password`). |
| Cấu hình Connection Pool (10–20 connections) cho PostgreSQL / `pg-pool` | **Hallucinated** | SUT sử dụng file-based `sqlite3` đơn tiến trình, không phải PostgreSQL. `pg-pool` không tồn tại trong kiến trúc hệ thống. |

---

## 5. Task 3 — Đề Xuất Mô Hình Continuous Performance Testing (G9.6)

### 5.1 Kiến trúc & Flowchart

```mermaid
flowchart TD
    A["Git Push / Pull Request lên GitHub"] --> B{"Thay đổi thuộc backend/** hoặc database.js?"}
    B -- "Không (Docs / CSS / UI)" --> C["Bỏ qua Performance Test (Tiết kiệm CI)"]
    B -- "Có" --> D{"Loại sự kiện Git?"}
    D -- "Pull Request" --> E["Chạy Smoke Perf Test (10 VUs, 30s)"]
    D -- "Merge vào main" --> F["Chạy Load Test chuẩn (25 VUs, 90s)"]
    D -- "Nightly Cron / Release Tag" --> G["Chạy Stress + Endurance (15p)"]
    E --> H["analyze_jtl.py trích xuất p95, Error%"]
    F --> H
    G --> H
    H --> I{"So sánh với Baseline lịch sử:<br/>p95 tăng > 15% hoặc Err > 1%?"}
    I -- "Không" --> J["Pass & Cập nhật Rolling Baseline"]
    I -- "Có" --> K["Gắn cờ p95 Regression, Comment PR & Chặn Merge"]
```

### 5.2 Phân tích Trade-offs (Chi phí vs Báo động giả)
- **Chi phí hạ tầng & Thời gian CI:** Chạy Load/Endurance trên mỗi commit sẽ làm chậm vòng phản hồi PR (10–15 phút) và tiêu tốn quota runner. Giải pháp phân tầng (`paths-filter` + Smoke 30s trên PR + Load trên `main` + Endurance chạy đêm) giúp tối ưu chi phí mà vẫn bắt được regression sớm.
- **Báo động giả (False Alarms):** Trên shared CI runner (GitHub-hosted), nhiễu hàng xóm (*noisy neighbor*), cold start của SQLite/OS cache hoặc GC pause dễ đẩy `p95` vượt ngưỡng tạm thời. Để giảm false alarm: (1) thêm giai đoạn warm-up 10s trước khi tính `p95`, (2) dùng **tỉ lệ tương đối + ngưỡng tuyệt đối tối thiểu** (ví dụ chỉ báo động khi `p95` tăng >15% **và** chênh lệch >10ms), và (3) tự động re-run 1 lần trước khi block merge.

---

## 6. Agent Skill Tái Sử Dụng (`jmeter-perf-testing-agent`)

- **Vị trí:** `hw05-performance/skills/jmeter-perf-testing-agent/` (`SKILL.md`, `scripts/generate_jmx_from_spec.py`, `scripts/analyze_jtl.py`, `templates/ai_audit_row_template.md`).
- **Kiểm chứng thực tế end-to-end:** Đã áp dụng Skill lên nhóm endpoint Categories & Coupons (`GET /api/categories`, `POST /api/apply-coupon`), tự động sinh đủ 3 test plan (`Load`, `Stress`, `Spike`) với 3 listener riêng biệt, chạy Load demo thu được **415 samples, 0.00% lỗi, 21.68 RPS, p95 = 2.00 ms** (`skills/jmeter-perf-testing-agent/demo-run/`).
