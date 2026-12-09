---
name: api-test-generator-agent
description: Reusable AI-driven API Test Generator & Auditor Agent Skill for REST APIs (OpenAPI 3.0 / Markdown API Spec + SRS). Automates 4-dimension test generation (Domain Partitions, State Transitions, Security SEC-01..07, JSON Schema Validation), Human Audit scaffolding, Postman Collection + Newman execution, and AI Audit logging.
---

# API Test Generator Agent Skill (`api-test-generator-agent`)

## 1. Mục tiêu (Bloom-AI G9.5 — Create)
Skill tái sử dụng giúp sinh tự động bộ kiểm thử API chuyên sâu cho bất kỳ endpoint REST nào từ tài liệu đặc tả (**OpenAPI 3.0 `.yaml`** hoặc **`api_specification.md`**) kết hợp ràng buộc nghiệp vụ (**SRS `README.md`**), tuân thủ quy trình **AI-First có kiểm soát (Step-by-Step + Human Audit)**.

## 2. Đầu vào & Đầu ra
- **Inputs:**
  - `--spec`: Đường dẫn file OpenAPI 3.0 (`.yaml` / `.json`) hoặc Markdown API spec.
  - `--endpoint`: Endpoint mục tiêu (VD: `PUT /api/users/me`, `PUT /api/orders/:id/cancel`, `POST /api/products`, `POST /api/register`).
  - `--student-id`: Mã số sinh viên gắn tự động vào Pre-request Script (`X-Student-Id`).
  - `--out-dir`: Thư mục xuất kết quả.
- **Outputs:**
  1. `generated_test_cases.json`: Bộ **≥ 35 test cases** phân nhóm đủ 4 trụ cột (`Domain Partition`, `State Transition`, `Security`, `Schema Validation`).
  2. `audit_checklist.md`: Bảng Human Audit sẵn sàng điền nhãn `VALID / INVALID / INCOMPLETE` và gợi ý **≥ 5 điểm mù AI thường bỏ sót**.
  3. `generated_collection.postman_collection.json`: Postman Collection v2.1 có sẵn Pre-request `X-Student-Id`, JSON Schema validation (Ajv), và chạy trực tiếp bằng Newman.

## 3. Quy trình 5 tầng (Pipeline)
1. **Stage 1 — Spec Ingestion & Normalization:** Đọc OpenAPI/Markdown, trích xuất HTTP method, path parameters, request body schema, auth security scheme, response codes & schemas.
2. **Stage 2 — Domain & State Extractor:**
   - Áp dụng **Equivalence Partitioning (EP)** & **Boundary Value Analysis (BVA)** cho từng thuộc tính theo kiểu (`string`, `number/integer`, `enum`, `pattern`, `minLength/maxLength`, `exclusiveMinimum`).
   - Nếu endpoint thuộc máy trạng thái (VD: `pending → confirmed → shipping → delivered / canceled`), sinh ma trận chuyển đổi hợp lệ + bị cấm + trạng thái kết thúc (Final States).
3. **Stage 3 — Security Rule Mapper (SEC-01 → SEC-07 & OWASP API Top 10):**
   - Sinh tự động các ca kiểm thử: Missing JWT (`401`), Invalid JWT (`403`), Malformed Auth (`401`), Forged `alg:none` JWT (`403`), Role Escalation / Mass Assignment (`role: "admin"`), IDOR (truy cập tài nguyên user khác), SQL Injection (`SEC-05`), Stored XSS (`SEC-04`).
4. **Stage 4 — Schema & Postman Synthesizer:**
   - Biên dịch bộ test thành JSON Schema assertion (`pm.response.to.have.jsonSchema`), đính kèm Collection-level Pre-request Script `X-Student-Id: <student_id>`, và xuất Postman Collection v2.1 sẵn sàng chạy Newman.
5. **Stage 5 — Human Audit & Blind-Spot Guard:**
   - Tự động sinh bảng Audit (`VALID / INVALID / INCOMPLETE`) và cảnh báo các vùng AI dễ bỏ sót: kiểm chứng đọc lại DB (readback persistence), lỗi liên API (cross-endpoint), ghi đè `NULL` khi thiếu trường, rò rỉ dữ liệu nhạy cảm (`password`, stack trace).

## 4. Hướng dẫn chạy CLI Demo
```bash
python hw06-api-testing/skills/api-test-generator-agent/scripts/generate_api_tests.py \
  --spec hw06-api-testing/openapi/eshop_openapi.yaml \
  --endpoint "POST /api/products" \
  --student-id 23120321 \
  --out-dir hw06-api-testing/skills/api-test-generator-agent/demo-run
```

## 5. Video Demo YouTube (Unlisted)
- **Link Video Demo:** [`https://youtu.be/4Q40eyt6hZk`](https://youtu.be/4Q40eyt6hZk)
- Nội dung minh họa trong video:
1. *(0:00–0:25)* Mở đầu & mục tiêu Agent Skill (Bloom-AI G9.5).
2. *(0:25–1:10)* Giới thiệu kiến trúc 5 tầng trên `design/generator_architecture.png`, `SKILL.md`, và `design/pseudocode.py`.
3. *(1:10–2:10)* Chạy lệnh CLI `generate_api_tests.py` với đầu vào `eshop_openapi.yaml` và `--endpoint "POST /api/products"` sinh tự động 44 test cases, `audit_checklist.md`, và `generated_collection.postman_collection.json`.
4. *(2:10–3:00)* Chạy thử trực tiếp collection vừa sinh bằng `npx newman run` trên `http://localhost:3000` cho thấy header `X-Student-Id: 23120321` và phát hiện ngay các lỗi bảo mật/validation thật.
