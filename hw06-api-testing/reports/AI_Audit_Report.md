**Khoa Công nghệ Thông tin (FIT) – Trường Đại học Khoa học Tự nhiên (HCMUS)**  
**CS423 / CSC13003 – Kiểm chứng Phần mềm (AI-augmented · 2026)**  
`CHÍNH SÁCH AI · BIỂU MẪU — 2026 v1.0`

# AI Audit Report — Mẫu 5 mục cho mỗi Artifact

> *Phụ lục bắt buộc đính kèm cho mọi bài tập có dùng AI (HW#01–HW#06, Seminar).*  
> *Tài liệu được biên soạn lại từ Med Kharbach, PhD (2026) — Mẫu Chính sách Sử dụng AI cho Giáo dục Đại học (CC BY-NC-SA 4.0), điều chỉnh bởi FIT@HCMUS cho môn CS423 / CSC13003 Kiểm chứng Phần mềm.*

## 1. Thông tin Sinh viên

| Mục | Giá trị |
| :--- | :--- |
| **Họ tên sinh viên (in hoa):** | **LÂM NHẬT PHONG** |
| **MSSV:** | **23120321** |
| **Lớp / Khoá:** | 23_3 / K23 |
| **Mã bài tập (ví dụ HW#00, HW#02):** | HW#06 (HW06-AI — API Testing) |
| **Ngày làm bài:** | 07/12/2026 – 09/12/2026 |
| **Công cụ AI đã dùng:** | Gemini (Antigravity CLI) |
| **Có dùng công cụ AI không:** | **[x] Có   [ ] Không** |

## 2. Hướng dẫn (đã tuân thủ khi điền)
- Thêm 1 hàng cho mỗi artifact AI sinh (`OpenAPI spec`, `test cases`, `Postman/Newman scripts`, `CI/CD workflow`, `Agent Skill`).
- Dán nguyên văn prompt — KHÔNG paraphrase; trích nguyên văn output AI.
- Gắn nhãn `VALID` / `INVALID` / `INCOMPLETE`; lý do dẫn chiếu ISTQB Foundation Level, RFC hoặc OWASP API Top 10.
- Hiển thị bản SV sửa với phần thay đổi được tô sáng (<mark>màu vàng</mark>). Hàng mẫu in nghiêng đã được thay thế hoàn toàn.

## 3. Bảng Audit — 1 hàng / artifact

| (1) Prompt + Công cụ | (2) Output AI | (3) Verdict | (4) Lý do (ISTQB) | (5) Bản SV sửa |
| :--- | :--- | :---: | :--- | :--- |
| **Artifact #1**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:25 07/12/2026<br>**Prompt:** "Chuyển đổi api_specification.md của EShop sang đặc tả OpenAPI 3.0.3 (eshop_openapi.yaml) cho 3 API: PUT /api/users/me, PUT /api/orders/:id/cancel, POST /api/products." | paths:<br>  /api/users/me: { put: { responses: { "200": ... } } }<br>  /api/orders/{id}/cancel: { put: { description: "Chỉ hủy khi đơn hàng chưa giao" } }<br>  /api/products: { post: { requestBody: ProductInput } } | **INCOMPLETE** | Đặc tả gốc api_specification.md thiếu ràng buộc bảo mật & miền giá trị; bản nháp AI chép nguyên câu mơ hồ 'chưa giao' gây xung đột SRS FR-10 và thiếu additionalProperties: false (OpenAPI 3.0.3 Spec; ISTQB FL §3.2 Static Review). | Bổ sung <mark>**pattern: "^0[0-9]{9,10}$" cho phone, exclusiveMinimum: 0 cho price, additionalProperties: false trên UserProfile, BearerAuth + Admin RBAC cho POST /api/products, header X-Student-Id: 23120321**</mark>, và sửa luật hủy FR-10: <mark>**chỉ cho phép pending/confirmed; cấm shipping/delivered/canceled (400)**</mark>. |
| **Artifact #2**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:28 07/12/2026<br>**Prompt:** "Bước 1 (API 1 — PUT /api/users/me): Sinh các test case phân hoạch miền giá trị (EP & BVA) cho mọi tham số name, phone, shipping_address theo api_specification.md và FR-04." | API1-TC07 (EP - Phone International Prefix):<br>Request: {"name":"Nguyen Van A","shipping_address":"123 Le Loi","phone":"+84912345678"}<br>Expected: HTTP 200 OK {"message":"Profile updated"} | **INVALID** | AI áp dụng thói quen RFC 3966 quốc tế (+84) và kỳ vọng 200 OK, trái trực tiếp với đặc tả SRS FR-04 quy định SĐT hợp lệ phải 'bắt đầu bằng số 0, từ 10–11 chữ số' (ISTQB FL §4.2.1 Equivalence Partitioning & §4.2.2 BVA). | Sửa API1-TC07: đổi <mark>**expected_status từ 200 -> 400 và expected_schema từ message -> error**</mark> vì +84 vi phạm quy tắc bắt đầu bằng 0; bổ sung <mark>**API1-EXT06 kiểm thử tiêm ký tự điều khiển CRLF vào phone**</mark>. |
| **Artifact #3**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:30 07/12/2026<br>**Prompt:** "Bước 2–3 (API 1 — PUT /api/users/me): Sinh các test case State/Persistence, Security (SEC-01..SEC-07: JWT, role escalation, SQLi, XSS) và Schema Validation (đạt >= 35 TCs)." | API1-TC19 (Repeated identical PUT): Expected 204 No Content.<br>API1-TC26 (SEC-06): Body {"role":"admin"} -> Expected 403.<br>API1-TC18 (Persistence): PUT 200 OK (không có bước gọi GET kiểm chứng DB). | **INCOMPLETE** | AI đoán sai HTTP 204 (EShop trả 200 OK), thiếu bước đọc lại DB để chứng minh persistence/security (ISTQB FL §4.2.4 State Transition; OWASP API3:2023 BOPLA/Mass Assignment), và bỏ sót lỗi rò mật khẩu plaintext (SEC-01) cùng ghi đè NULL khi thiếu trường. | Sửa TC19 từ <mark>**204 -> 200 OK**</mark>; thêm <mark>**follow-up GET /api/users/me cho 10 ca INCOMPLETE**</mark>; bổ sung 6 Human Extensions: <mark>**API1-EXT01 (chuỗi PUT role='admin' -> Re-login kiểm chứng BUG-01), API1-EXT02 (bắt lộ password plaintext BUG-02), API1-EXT03 (partial PUT ghi đè NULL BUG-04), EXT04 (JWT alg:none), EXT05**</mark>. |
| **Artifact #4**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:36 07/12/2026<br>**Prompt:** "Bước 1–2 (API 2 — PUT /api/orders/:id/cancel): Sinh test case máy trạng thái FR-10 (pending, confirmed, shipping, delivered, canceled) từ api_specification.md." | API2-TC03 (Shipping State Cancelation):<br>Precondition: Order status = "shipping"<br>Request: PUT /api/orders/{{order_id}}/cancel<br>Expected: HTTP 200 OK ("Cancel succeeds because api_specification.md states khi đơn hàng chưa giao") | **INVALID** | AI bị đánh lừa bởi câu chữ mơ hồ trong api_specification.md ('chưa giao') nên kỳ vọng sai 200 OK, che giấu hoàn toàn lỗi thật BUG-06 tại server.js:329. SRS FR-10 quy định rõ user KHÔNG được tự hủy khi đơn ở trạng thái shipping (ISTQB FL §4.2.4 State Transition Testing). | Sửa API2-TC03: đổi <mark>**expected_status từ 200 -> 400 và expected_schema -> error**</mark>; bổ sung <mark>**API2-EXT01 dựng chuỗi đầy đủ pending -> confirmed -> shipping -> user cancel + đọc lại GET /api/orders/:id khẳng định DB phải giữ nguyên 'shipping'**</mark> (bắt trúng BUG-06). |
| **Artifact #5**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:38 07/12/2026<br>**Prompt:** "Bước 3–4 (API 2 — PUT /api/orders/:id/cancel): Sinh test case domain partition trên :id, IDOR, SQL Injection, và Schema Validation (đạt >= 35 TCs)." | API2-TC08 (Duplicate cancel): Expected 409 Conflict.<br>API2-TC36 (Method DELETE): Expected 405 Method Not Allowed + JSON error.<br>API2-TC25 (IDOR User B): Expected 404 (chỉ check status, không check DB User A). | **INCOMPLETE** | AI suy đoán mã REST 409/405 không khớp cài đặt Express/EShop (400 và 404), thiếu bước verify trạng thái đơn sau IDOR (ISTQB FL §4.2.2 BVA; OWASP API1:2023 BOLA/IDOR), và bỏ sót lỗ hổng liên API trên GET /api/orders/:id và chuyển trạng thái cuối canceled -> delivered. | Sửa <mark>**TC08 (409 -> 400), TC36 (405 -> [404, 405])**</mark>; thêm <mark>**setup trạng thái tự động + GET /api/orders/:id cho 7 ca INCOMPLETE**</mark>; mở rộng <mark>**API2-EXT02 (phát hiện GET /api/orders/:id không có JWT -> BUG-07), API2-EXT03 (phát hiện canceled -> delivered bất hợp lệ -> BUG-08), EXT04..06**</mark>. |
| **Artifact #6**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:44 07/12/2026<br>**Prompt:** "Bước 1 (API 3 — POST /api/products): Sinh test case Domain Partitions & BVA cho name, price, description, imageUrl, category_id theo FR-15." | API3-TC01 (Happy Path): Expected 201 Created.<br>API3-TC09 (BVA price = 0): Body {"name":"Free Gift Item","price":0,"category_id":3} -> Expected 200 OK ("Allow price = 0 for free promotional products"). | **INVALID** | AI tự bịa ngoại lệ 'sản phẩm khuyến mãi miễn phí' cho price = 0, vi phạm trực tiếp SRS FR-15 ('Giá: bắt buộc, phải là số dương > 0'); đồng thời áp cứng HTTP 201 sai với quy ước 200 OK của EShop (ISTQB FL §4.2.2 Boundary Value Analysis; RFC 9110). | Sửa API3-TC09: đổi <mark>**expected_status từ 200 -> 400 và expected_schema -> error**</mark> (bắt trúng BUG-10); sửa API3-TC01 về <mark>**200 OK theo quy ước EShop**</mark> (và ghi khuyến nghị nâng cấp REST 201 vào báo cáo). |
| **Artifact #7**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:46 07/12/2026<br>**Prompt:** "Bước 2–4 (API 3 — POST /api/products): Sinh test case Persistence, Security (FR-12, SEC-02..05: thiếu JWT, user thường, SQLi, XSS) và Schema Validation (đạt >= 35 TCs)." | API3-TC26 (No JWT -> 401), API3-TC27 (User JWT -> 403), API3-TC22 (Created readable -> 200 OK, thiếu bước GET), API3-TC36 (Malformed JSON -> 400, không check Content-Type JSON). | **INCOMPLETE** | Thiếu kiểm chứng đọc lại GET /api/products/:id & Content-Type JSON (Express rò HTML SyntaxError); chỉ kiểm tra đơn lẻ POST nên bỏ sót quyền DELETE không bảo vệ (OWASP API5:2023 BFLA), lỗi ép price thành string khi ID chẵn, và SQLi ở GET /api/products?search= (CWE-89). | Bổ sung <mark>**follow-up GET /api/products/:id & ?search= cho 6 ca INCOMPLETE + assert Content-Type JSON**</mark>; mở rộng 6 Human Extensions: <mark>**API3-EXT01 (Catalog Poisoning), EXT02 (user thường DELETE /api/products/:id -> BUG-09), EXT03 (even-ID price string -> BUG-11), EXT04 (price='100000'), EXT05 (SQLi ?search=' -> BUG-12), EXT06 (category_id=0)**</mark>. |
| **Artifact #8**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:50 07/12/2026<br>**Prompt:** "Viết script build_postman_collection.py sinh 3 Postman Collections (Full 126 TCs, CI Baseline 74 TCs, DDT 3 CSVs), Environments Local/CI, Pre-request gắn X-Student-Id: 23120321 và JSON Schema Ajv; chạy Newman trên localhost:3000." | Sinh thành công 23120321_EShop_HW06*.postman_collection.json & chạy Newman:<br>CI Baseline: 74/74 PASS (338/338 assertions, 0 failed).<br>Full Suite: 74 PASS / 52 FAIL (207 requests, 552 assertions, 105 failed — 100% khớp 12 bugs thật). | **VALID** | Collection chuẩn Postman v2.1, dùng Ajv JSON Schema (JSON Schema Draft-07), gắn đúng X-Student-Id: 23120321 trên mọi request, và không có false-positive (ISTQB FL §6.1 Test Automation). | Giữ nguyên logic collection; SV kiểm tra ảnh chụp console phát hiện lỗi mã hóa ANSI/UTF-16 của PowerShell nên <mark>**chạy lại Newman với cờ --color off --disable-unicode xuất UTF-8 sạch**</mark> cho ảnh prerequest_x_student_id_console.png. |
| **Artifact #9**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 11:55 07/12/2026<br>**Prompt:** "Viết GitHub Actions workflow (.github/workflows/hw06-api-tests.yml) khởi chạy EShop backend trên 127.0.0.1:3000, chạy Newman CI Suite, upload HTML artifact, và tạo 2 commit mẫu (1 pass toàn bộ, 1 fail đúng 1 test case)." | Workflow .github/workflows/hw06-api-tests.yml chạy trên ubuntu-latest + Node 22 + cron monitor hằng ngày:<br>- Commit cc130c6 -> Run #47751370310: Success (74/74 PASS).<br>- Commit fb1f3c6 -> Run #47751660296: Failure (1 test fail SEC-06). | **VALID** | Pipeline chạy thực tế thành công cả 2 trạng thái xanh/đỏ trên GitHub Actions, upload đầy đủ artifact report ngay cả khi fail (if: always()), đáp ứng đầy đủ yêu cầu CI/CD mục 6 (ISTQB FL §6.1 Continuous Integration). | Giữ nguyên workflow; SV kiểm tra trực tiếp 2 trang Actions run, chụp ảnh minh chứng cicd_pass_run.png & cicd_fail_run.png và <mark>**khôi phục nhánh main về baseline xanh (commit 62808af)**</mark>. |
| **Artifact #10**<br>**Tool:** Gemini (Antigravity CLI)<br>**Thời gian:** 12:00 07/12/2026<br>**Prompt:** "Thiết kế Agent Skill tái sử dụng api-test-generator-agent (SKILL.md, pseudocode.py, generate_api_tests.py) nhận OpenAPI spec -> sinh >= 35 TCs + Postman JSON cho 1 API; không tự vẽ ảnh sơ đồ kiến trúc (Anti-AI-Cheat)." | CLI generate_api_tests.py chạy thử với --endpoint "POST /api/products" sinh tự động 44 test cases, audit_checklist.md, và generated_collection.postman_collection.json. | **INCOMPLETE** | Bản nháp đầu của skill chỉ tập trung sinh test case và Postman JSON, chưa có cơ chế ép người dùng kiểm duyệt các vùng điểm mù AI và cần tuân thủ ràng buộc Anti-AI-Cheat mục 7 & 11 về sơ đồ kiến trúc (Bloom-AI G9.5 Create). | Bổ sung <mark>**Stage 4 Human-in-the-Loop Audit Gate & danh sách 5 Blind-Spot Checks trong audit_checklist.md**</mark>; SV <mark>**tự tùy chỉnh & xuất ảnh generator_architecture.png, đồng thời tự quay video demo YouTube (https://youtu.be/4Q40eyt6hZk)**</mark>. |

## 4. Tổng kết Độ chính xác AI

Tổng hợp verdict từ Mục 3 (và đối chiếu chi tiết 108 test cases đã audit trong 3 file JSON/Excel):

| Chỉ số | Số lượng | Tỉ lệ |
| :--- | :---: | :---: |
| **Tổng artifact AI sinh đã audit** | **10 artifacts** *(108 TCs)* | **100%** |
| **VALID** (đúng, dùng nguyên) | 2 *(78/108 TCs)* | 20.0% *(72.2% TCs)* |
| **INVALID** (sai; loại bỏ / sửa kỳ vọng) | 3 *(7/108 TCs)* | 30.0% *(6.5% TCs)* |
| **INCOMPLETE** (chấp nhận sau khi sửa) | 5 *(23/108 TCs)* | 50.0% *(21.3% TCs)* |

## 5. Kết luận — Khi nào nên / không nên dùng AI?

Qua quá trình audit 10 artifacts (108 test cases), AI mạnh ở tốc độ chuẩn hóa cấu trúc: sinh nhanh phân hoạch miền giá trị cơ bản, kiểm thử bảo mật đơn lẻ (thiếu JWT, SQLi/XSS), chuyển đổi OpenAPI và viết script Postman/Newman/CI-CD. Tuy nhiên, AI hay sai khi gặp đặc tả mơ hồ (nhầm luật hủy đơn shipping FR-10), tự áp đặt chuẩn ngoài trái SRS (SĐT +84, price=0, mã 201/204/409), và bỏ sót lỗi đa bước hoặc liên API (leo thang quyền re-login, lộ password plaintext, ghi đè NULL, IDOR/SQLi ở endpoint đi kèm). Khuyến nghị: dùng AI theo từng bước để tăng tốc bản nháp, nhưng bắt buộc kiểm duyệt chặt theo SRS và tự mở rộng kiểm thử liên API.

## 6. Mandatory Disclosure (dán nguyên văn)

> "I use AI tools for the following tasks, bao gồm: Bộ test case ban đầu (108 test cases cho 3 APIs), bản nháp OpenAPI 3.0, các script sinh Postman Collection/Excel/CI-CD và khung Agent Skill này được sinh phiên bản đầu bởi Gemini (Antigravity CLI); tôi đã rà soát toàn bộ 108 test cases (78 VALID, 7 INVALID, 23 INCOMPLETE) và chỉnh sửa các kỳ vọng sai SRS (API1-TC07, TC19; API2-TC03, TC08, TC36; API3-TC01, TC09) cùng 23 ca thiếu bước kiểm chứng DB, bổ sung 18 edge cases nâng cao (6 ca/API phát hiện 7 lỗi AI bỏ sót: BUG-02, BUG-04, BUG-06, BUG-07, BUG-08, BUG-11, BUG-12); phần phân tích phê bình, quyết định thiết kế sơ đồ kiến trúc (generator_architecture.png), chạy thực nghiệm và quay video demo (https://youtu.be/4Q40eyt6hZk) do tôi tự thực hiện. AI Audit Report chi tiết đính kèm ở Phụ lục A. Tôi cam đoan không dùng AI để sinh bất kỳ artifact nào thuộc danh mục bị cấm."

## Chữ ký

| Mục | Giá trị |
| :--- | :--- |
| **Họ tên sinh viên (in hoa):** | **LÂM NHẬT PHONG** |
| **MSSV:** | **23120321** |
| **Lớp / Khoá:** | 23_3 / K23 |
| **Môn học:** | CS423 / CSC13003 – Kiểm chứng Phần mềm |
| **Giảng viên:** | Dr. Lam Quang Vu / Dr. Tran Duy Hoang / MSc. Tran Thi Bich Hanh / MSc. Truong Phuoc Loc / MSc. Ho Tuan Thanh |
| **Ngày:** | 09/12/2026 |
| **Chữ ký:** | *Lâm Nhật Phong* |

## Tham khảo
- Kharbach, M. (2026). *AI Use Policy Templates for Higher Education*. CC BY-NC-SA 4.0.
- *ISTQB Foundation Level Syllabus* (latest version).
- Hardman, P. (2025). *A Post-AI Learning Taxonomy*.
- Fuster Rabella, M. (2025). *OECD Education Working Paper No. 338*.
- Perkins, M., Roe, J., & Furze, L. (2025). *AI Assessment Scale*.
- Anthropic (2025). *Building reliable AI test agents* — engineering blog.
- DeepEval & Promptfoo documentation — testing frameworks for LLM systems.
