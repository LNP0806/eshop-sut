# HW06 – API Testing Main Report (EShop SUT)

- **Sinh viên:** Lâm Nhật Phong (`23120321` — Lớp `23_3`)
- **Môn học:** Kiểm thử Phần mềm (Software Testing) — Bài tập **HW06-AI**
- **Hệ thống kiểm thử (SUT):** EShop Backend API (`http://localhost:3000`, Node.js + Express + SQLite)
- **Public GitHub Repository:** `https://github.com/LNP0806/eshop-sut/tree/main/hw06-api-testing`
- **Video Demo Agent Skill (YouTube Unlisted):** `https://youtu.be/4Q40eyt6hZk`
- **Bloom-AI Competencies:** G9.2 (Apply), G9.3 (Analyse), G9.4 (Collaborate), G9.5 (Create)

---

## 1. Tổng quan & Lựa chọn 3 API (Không trùng nhóm)

Loại trừ 3 API thành viên khác trong nhóm đã chọn (`POST /api/login`, `POST /api/apply-coupon`, `PUT /api/admin/orders/:id/status`), báo cáo này thực hiện đầy đủ quy trình 5 bước trên 3 API đại diện cho 3 Pool:

| Pool | API đã chọn | Feature (SRS) | Trọng tâm kiểm thử |
| :---: | :--- | :--- | :--- |
| **Pool A** | `PUT /api/users/me` | FR-04: Personal profile management | Domain partitions (`phone`, `name`, `shipping_address`), SEC-06 Role Escalation, SEC-02 JWT, SEC-01 readback, NULL overwrite |
| **Pool B** | `PUT /api/orders/:id/cancel` | FR-10: Order state machine | Đầy đủ 5 trạng thái (`pending`, `confirmed`, `shipping`, `delivered`, `canceled`), IDOR, SEC-02/05, path `:id` BVA |
| **Pool C** | `POST /api/products` | FR-15 & FR-12: Admin Product CRUD & RBAC | SEC-02/03 Missing Auth & Admin RBAC, FR-15 (`name <= 255`, `price > 0`, FK `category_id`), SEC-04/05, Schema |

### Bảng tổng hợp kết quả thực thi thực tế (Newman trên `http://localhost:3000`)

| API | AI Generated | Audit: VALID | Audit: INVALID | Audit: INCOMPLETE | Human Extended | Tổng Executed | Newman Passed | Newman Failed | Bugs phát hiện |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1:** `PUT /api/users/me` | 36 | 24 | 2 | 10 | 6 | **42** | 22 | 20 | `BUG-01..05` |
| **API 2:** `PUT /api/orders/:id/cancel` | 36 | 26 | 3 | 7 | 6 | **42** | 38 | 4 | `BUG-06..08` |
| **API 3:** `POST /api/products` | 36 | 28 | 2 | 6 | 6 | **42** | 14 | 28 | `BUG-05, 09..12` |
| **TỔNG CỘNG (3 APIs)** | **108** | **78** | **7** | **23** | **18** | **126** | **74** | **52** | **12 bugs** |

> *Ghi chú:* Trong **126** test cases chạy thực tế qua Newman (`207` HTTP requests bao gồm setup/follow-up verify, `552` assertions), toàn bộ **52** test cases FAIL (`105` assertion failures) đều bắt trúng **12 lỗi thật** của SUT (tỷ lệ báo động giả = `0%`). Bộ **CI Regression Baseline** gồm **74/74** test cases hợp đồng ổn định đạt **100% PASS** (`338/338` assertions).

---

## 2. Chuyển đổi & Audit OpenAPI 3.0 (Tùy chọn)

File [`openapi/eshop_openapi.yaml`](../openapi/eshop_openapi.yaml) chuyển đổi đặc tả Markdown tự do sang chuẩn **OpenAPI 3.0.3** và được đối chiếu audit trong [`openapi/OpenAPI_Audit_Report.md`](../openapi/OpenAPI_Audit_Report.md):
- Phát hiện sớm mâu thuẫn nghiêm trọng giữa mô tả mơ hồ của `api_specification.md` (*"chỉ được hủy khi đơn hàng chưa giao"*) và quy tắc chặt FR-10 trong `README.md` (*cấm User tự hủy khi `shipping`*).
- Bổ sung `additionalProperties: false` trên `UserProfile`, `pattern: "^0[0-9]{9,10}$"` cho `phone`, `exclusiveMinimum: 0` cho `price`, `BearerAuth` + RBAC cho `POST /api/products`, và header bắt buộc `X-Student-Id: 23120321`.

---

## 3. Quy trình 5 bước chi tiết cho 3 API

### 3.1 API 1 — `PUT /api/users/me` (Pool A, FR-04)
- **Bước 1 — Generate with AI (`api1_users_me_generated.json`):** Dẫn dắt AI theo 4 pass (Domain Partitions → State/Persistence → Security SEC-01..07 → Schema Validation), sinh **36 test cases** (`API1-TC01` → `API1-TC36`).
- **Bước 2 — Audit (`api1_users_me_audited.json`):**
  - `VALID`: **24** | `INVALID`: **2** | `INCOMPLETE`: **10**.
  - Các lỗi AI nổi bật được sửa:
    - `API1-TC07` (**INVALID**): AI kỳ vọng `200` cho SĐT `+84912345678`, vi phạm FR-04 (*bắt đầu bằng `0`, 10–11 chữ số*) → sửa thành `400`.
    - `API1-TC19` (**INVALID**): AI đoán `204 No Content` cho lần PUT lặp lại, sai với spec EShop (`200 OK {message}`) → sửa thành `200`.
    - `API1-TC12, 16, 18, 20, 21, 26, 27, 28, 32, 36` (**INCOMPLETE**): AI chỉ kiểm tra status của PUT mà không đọc lại `GET /api/users/me` để xác minh persistence/isolation/role/email hoặc thiếu check `Content-Type: application/json` khi JSON lỗi cú pháp.
- **Bước 3 — Extend (+6 Human-Extended Cases):**
  - `API1-EXT01`: Chuỗi leo thang quyền đa bước (`PUT role:'admin'` → `POST /api/login` → xác nhận JWT mới bị nâng lên `admin` — bắt **BUG-01**). *AI bỏ sót vì giới hạn phạm vi 1 request.*
  - `API1-EXT02`: Kiểm chứng đọc lại `GET /api/users/me` không được lộ `password`/`reset_token` (bắt **BUG-02 Critical SEC-01**). *AI bỏ sót vì chỉ kiểm tra schema PUT.*
  - `API1-EXT03`: Partial PUT chỉ gửi `{"name": "..."}` làm server ghi đè `NULL` lên `phone` và `shipping_address` cũ (bắt **BUG-04**). *AI bỏ sót do giả định PATCH semantics.*
  - `API1-EXT04`: Tấn công giả mạo JWT `alg: none` không chữ ký.
  - `API1-EXT05`: Mass Assignment trên các cột nội bộ khác (`password`, `login_attempts`, `locked_until`).
  - `API1-EXT06`: Tiêm ký tự điều khiển CRLF vào `phone` (`0912345678\r\nX-Test:1`).
- **Bước 4 & 5 — Execute & Bugs:** Chạy Newman trên `localhost:3000`: **22 PASS / 20 FAIL**, phát hiện **5 bugs (`BUG-01` → `BUG-05`)**.

### 3.2 API 2 — `PUT /api/orders/:id/cancel` (Pool B, FR-10)
- **Bước 1 — Generate with AI (`api2_orders_cancel_generated.json`):** Sinh **36 test cases** (`API2-TC01` → `API2-TC36`) phủ 5 trạng thái đơn hàng, domain partition `:id`, IDOR, SQLi, và JSON schema.
- **Bước 2 — Audit (`api2_orders_cancel_audited.json`):**
  - `VALID`: **26** | `INVALID`: **3** | `INCOMPLETE`: **7**.
  - Các lỗi AI nổi bật được sửa:
    - `API2-TC03` (**INVALID — Phát hiện quan trọng nhất**): AI đọc `api_specification.md` (*"khi đơn hàng chưa giao"*) và kỳ vọng `200 OK` khi user hủy đơn `shipping`! Audit đối chiếu `README.md` FR-10 sửa thành `400 Bad Request` → trực tiếp phanh phui **BUG-06** (`server.js:329`).
    - `API2-TC08` (**INVALID**): AI đoán `409 Conflict` thay vì `400` theo quy ước EShop.
    - `API2-TC36` (**INVALID**): AI ép `405` + JSON cho method `DELETE` trong khi Express trả `404`.
    - `API2-TC01, 02, 06, 07, 25, 26, 30` (**INCOMPLETE**): Bổ sung setup tự động trạng thái đơn (`pm.sendRequest`) và đọc lại `GET /api/orders/:id` xác minh trạng thái DB.
- **Bước 3 — Extend (+6 Human-Extended Cases):**
  - `API2-EXT01`: Chuỗi đầy đủ `pending → confirmed → shipping → user cancel` + xác minh DB phải giữ nguyên `shipping` (chứng minh **BUG-06**).
  - `API2-EXT02`: Kiểm thử bảo mật trên API đọc đơn đi kèm `GET /api/orders/:id` không có JWT → phát hiện **BUG-07 Critical (Broken Auth / IDOR)** hoàn toàn thiếu `authenticateToken`.
  - `API2-EXT03`: Kiểm chứng tính bất biến trạng thái kết thúc `canceled` bằng cách thử chuyển `canceled → delivered` qua Admin API → phát hiện **BUG-08** (`server.js:550`).
  - `API2-EXT04`: Token Admin gọi nhầm endpoint user-scoped cho đơn của User A (`404`).
  - `API2-EXT05`: Frame condition — hủy đơn không làm thay đổi `total_amount` hay `shipping_address`.
  - `API2-EXT06`: Tấn công giả mạo JWT `alg: none` mạo danh chủ đơn hàng.
- **Bước 4 & 5 — Execute & Bugs:** Chạy Newman trên `localhost:3000`: **38 PASS / 4 FAIL**, phát hiện **3 bugs (`BUG-06` → `BUG-08`)** — cả 3 đều là lỗi AI đã bỏ sót hoặc đánh giá sai!

### 3.3 API 3 — `POST /api/products` (Pool C, FR-15 & FR-12)
- **Bước 1 — Generate with AI (`api3_products_create_generated.json`):** Sinh **36 test cases** (`API3-TC01` → `API3-TC36`) phủ BVA `name` (1/255/256), `price` (1/0/-1/null/string), `category_id`, persistence, SEC-02..05 và schema.
- **Bước 2 — Audit (`api3_products_create_audited.json`):**
  - `VALID`: **28** | `INVALID`: **2** | `INCOMPLETE`: **6**.
  - Các lỗi AI nổi bật được sửa:
    - `API3-TC01` (**INVALID**): AI kỳ vọng `201 Created` trong khi quy ước EShop trả `200 OK {message, id}` (ghi nhận cải thiện REST 201 trong khuyến nghị).
    - `API3-TC09` (**INVALID**): AI tự bịa ngoại lệ cho phép `price = 0` ("sản phẩm khuyến mãi miễn phí"), trái ngược SRS FR-15 (`price > 0`) → sửa thành `400`.
    - `API3-TC22, 24, 25, 29, 35, 36` (**INCOMPLETE**): Bổ sung follow-up `GET /api/products/:id` / `?search=`, kiểm tra `id !== 99999`, và check `Content-Type: application/json` khi JSON lỗi.
- **Bước 3 — Extend (+6 Human-Extended Cases):**
  - `API3-EXT01`: Chứng minh Catalog Poisoning — khách không có JWT gọi `POST /api/products` tạo sản phẩm giả thành công (**BUG-09 Critical SEC-02**).
  - `API3-EXT02`: Mở rộng sang cùng tài nguyên `DELETE /api/products/:id` bằng JWT user thường → xóa được sản phẩm Admin (**BUG-09 Critical SEC-03**).
  - `API3-EXT03`: Kiểm tra kiểu dữ liệu `price` khi đọc lại `GET /api/products/2` (ID chẵn) → phát hiện **BUG-11** (`price` bị ép kiểu thành `string` ở `server.js:162`).
  - `API3-EXT04`: Gửi chuỗi số `"100000"` cho `price` kiểm tra SQLite type affinity bypass (**BUG-10**).
  - `API3-EXT05`: Kiểm tra SQL Injection trên endpoint tìm kiếm đi kèm `GET /api/products?search=%27` → phát hiện **BUG-12 Critical SEC-05** (HTML 500 `SQLITE_ERROR`).
  - `API3-EXT06`: Kiểm tra biên `category_id = 0` phơi bày việc SQLite tắt `PRAGMA foreign_keys` (**BUG-10**).
- **Bước 4 & 5 — Execute & Bugs:** Chạy Newman trên `localhost:3000`: **14 PASS / 28 FAIL**, phát hiện **5 bugs (`BUG-05`, `BUG-09` → `BUG-12`)**.

---

## 4. Bằng chứng Thực thi & Anti-AI-Cheat Verification

### 4.1 Console Pre-request Script `X-Student-Id: 23120321` trên `localhost:3000`
![Newman Console X-Student-Id 23120321](../evidence/prerequest_x_student_id_console.png)

### 4.2 Báo cáo Newman HTML Extra (`results/newman_report.html` — Hostname `localhost:3000`)
![Newman HTML Extra Report](../evidence/newman_local_run.png)

### 4.3 Chạy Data-Driven Testing bằng CSV (`results/newman_ddt_api1.html`)
![Newman Data-Driven Report](../evidence/newman_ddt_api1.png)

---

## 5. Danh sách các Tính năng Postman đã Sử dụng (10 tính năng)

1. **Workspace & Multi-Collections:** 3 Collections chuyên biệt (`Full Suite`, `CI Regression`, `Data-Driven`) tổ chức theo 4 folders (`00_Setup_Auth_Bootstrap`, `01_PoolA`, `02_PoolB`, `03_PoolC`).
2. **Collection & Environment Variables:** Quản lý động JWT tokens (`adminToken`, `userToken`, `otherUserToken`, `disposableUserToken`, `escalationUserToken`), `order_id`, `created_id`, `invalidJwt`, `algNoneJwt`, `studentId`.
3. **Multi-Environments:** Tách biệt `23120321_EShop_Local.postman_environment.json` (`localhost:3000`) và `23120321_EShop_CI.postman_environment.json` (`127.0.0.1:3000`).
4. **Collection-level Pre-request Script:** Tự động chèn `X-Student-Id: 23120321` vào 100% requests và ghi console log.
5. **Request-level Pre-request Script (`pm.sendRequest`):** Tự động tạo đơn hàng và chuyển đúng trạng thái FR-10 (`pending/confirmed/shipping/delivered/canceled`) trước mỗi test case API 2.
6. **Test Scripts & Built-in JSON Schema Validation (Ajv):** Dùng `pm.response.to.have.jsonSchema(...)` kiểm chứng schema nghiêm ngặt + follow-up `pm.sendRequest` xác minh DB persistence & security.
7. **Data-Driven Testing (Collection Runner / Newman `-d`):** 3 file CSV (`postman/data/api{1,2,3}_*_ddt.csv`) chạy lặp tham số hóa bằng `pm.iterationData`.
8. **Saved Examples (Mock Server Ready):** Đính kèm sẵn Saved Response Examples trong `API1-TC01`, `API2-TC01`, `API3-TC01` để tạo Mock Server ngay khi import (chi tiết trong `postman/mock/mock_examples_and_monitor_config.md`).
9. **Scheduled Monitor:** Cấu hình chạy kiểm thử định kỳ hàng ngày qua cron (`0 2 * * *` trong GitHub Actions) tương đương Postman Cloud Monitor.
10. **Newman CLI + HTML Extra & JSON Reporters:** Xuất báo cáo HTML trực quan, JSON số liệu thô, và tích hợp CI/CD.

---

## 6. Tích hợp CI/CD (GitHub Actions + Newman)

Chi tiết đầy đủ xem tại [`reports/CICD_Report.md`](./CICD_Report.md) và workflow [`.github/workflows/hw06-api-tests.yml`](../../.github/workflows/hw06-api-tests.yml).
- **Sample Commit 1 (All Passing):** Commit [`cc130c6`](https://github.com/LNP0806/eshop-sut/commit/cc130c6) → [Run #47751370310](https://github.com/LNP0806/eshop-sut/actions/runs/47751370310) — **74/74 test cases PASS (`338/338` assertions)**.
- **Sample Commit 2 (1 Test Failing):** Commit [`fb1f3c6`](https://github.com/LNP0806/eshop-sut/commit/fb1f3c6) → [Run #47751660296](https://github.com/LNP0806/eshop-sut/actions/runs/47751660296) — Bật cổng bảo mật **SEC-06 (`API1-CI-FAIL-DEMO`)**, pipeline **FAIL chính xác 1 test case** và xuất artifact report.

![CI/CD Pass Run](../evidence/cicd_pass_run.png)
![CI/CD Fail Run](../evidence/cicd_fail_run.png)

---

## 7. Agent Skill — AI-Driven API Test Generator (Bloom-AI G9.5 Create)

- **Thư mục triển khai:** `hw06-api-testing/skills/api-test-generator-agent/`
  - [`SKILL.md`](../skills/api-test-generator-agent/SKILL.md): Đặc tả Agent Skill tái sử dụng.
  - [`design/pseudocode.py`](../skills/api-test-generator-agent/design/pseudocode.py): Pseudocode đầy đủ 5 tầng (`Spec Ingestion` → `Domain/BVA Extractor` → `State Transition Generator` → `Security Rule Mapper SEC-01..07` → `Schema & Postman Synthesizer + Human Audit Gate`).
  - [`scripts/generate_api_tests.py`](../skills/api-test-generator-agent/scripts/generate_api_tests.py): CLI thực thi thật, đã chạy thử trên `POST /api/products` sinh tự động **44 test cases**, `audit_checklist.md`, và `generated_collection.postman_collection.json` tại `demo-run/`.
  - **Video Demo YouTube (Unlisted):** [`https://youtu.be/4Q40eyt6hZk`](https://youtu.be/4Q40eyt6hZk) — minh họa kiến trúc 5 tầng, chạy CLI sinh tự động 44 test cases từ `eshop_openapi.yaml` cho `POST /api/products`, và thực thi ngay bằng Newman trên `http://localhost:3000`.
- **Sơ đồ Kiến trúc (Diagram):**
  ![AI-Driven API Test Generator Architecture](../skills/api-test-generator-agent/design/generator_architecture.png)

---

## 8. Tổng hợp Lỗi (GitHub Issues `#56` → `#66` & `#55`) & Tài liệu Đính kèm
- **Bug Report chi tiết (12 bugs):** [`reports/Bug_Report.md`](./Bug_Report.md) — gồm 5 Critical, 5 High, 2 Medium; có **7 lỗi AI bỏ sót/đánh giá sai** được tìm ra nhờ Human Audit & Extension.
- **GitHub Issues đã đăng:** [#56](https://github.com/LNP0806/eshop-sut/issues/56) (BUG-01), [#57](https://github.com/LNP0806/eshop-sut/issues/57) (BUG-02), [#58](https://github.com/LNP0806/eshop-sut/issues/58) (BUG-03), [#59](https://github.com/LNP0806/eshop-sut/issues/59) (BUG-04), [#60](https://github.com/LNP0806/eshop-sut/issues/60) (BUG-05), [#61](https://github.com/LNP0806/eshop-sut/issues/61) (BUG-06), [#62](https://github.com/LNP0806/eshop-sut/issues/62) (BUG-07), [#63](https://github.com/LNP0806/eshop-sut/issues/63) (BUG-08), [#64](https://github.com/LNP0806/eshop-sut/issues/64) (BUG-09), [#65](https://github.com/LNP0806/eshop-sut/issues/65) (BUG-10), [#55](https://github.com/LNP0806/eshop-sut/issues/55) (BUG-11), [#66](https://github.com/LNP0806/eshop-sut/issues/66) (BUG-12).

![HW06 GitHub Issues List](../evidence/github_issues/github_issues_hw06_list.png)

- **Excel Test Cases & Summary:** [`test-cases/23120321_HW06_TestCases.xlsx`](../test-cases/23120321_HW06_TestCases.xlsx).
- **AI Audit Report:** [`reports/AI_Audit_Report.md`](./AI_Audit_Report.md) (`.pdf`).
- **AI Critique (200–300 từ):** [`reports/AI_Critique.md`](./AI_Critique.md) (`.pdf`).
- **Git Commit Log:** [`reports/git_commit_log.txt`](./git_commit_log.txt).
