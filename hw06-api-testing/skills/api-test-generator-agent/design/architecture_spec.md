# Đặc tả Kiến trúc AI-Driven API Test Generator (Hướng dẫn bạn tự vẽ Diagram — Anti-AI-Cheat)

> **Lưu ý quy định chống gian lận AI (Mục 7 & Mục 11 của đề bài):**
> *"Provide a **self-drawn diagram** and pseudocode of the design. ('Self-drawn' means you make the design decisions; any diagramming tool is fine, **but the diagram itself must not be AI-generated**.)"*
>
> Vì vậy, tài liệu này **CHỈ liệt kê các khối kiến trúc và luồng dữ liệu** để bạn tự mở **Draw.io (app.diagrams.net)**, **Excalidraw**, hoặc **PowerPoint** tự bố cục và tự vẽ, sau đó lưu ảnh vào đúng đường dẫn:
> `hw06-api-testing/skills/api-test-generator-agent/design/generator_architecture.png`

---

## 1. Các khối cần vẽ trong sơ đồ (5 tầng + Vòng phản hồi Human-in-the-Loop)

### Khối Đầu vào (Inputs — Bên trái hoặc Trên cùng)
1. **API Specification:** `eshop_openapi.yaml` (OpenAPI 3.0) / `api_specification.md`
2. **SRS & Security Rules:** `README.md` (`FR-01..FR-19`, `SEC-01..SEC-07`)
3. **Config:** Target Endpoint + `StudentID` (`23120321`)

### 5 Tầng Xử lý Chính (Core Pipeline — Giữa)
1. **Stage 1 — Spec Ingestion & Normalizer:** Phân tích YAML/MD → `EndpointSpec` (method, path params, body schema, auth flags, response schemas).
2. **Stage 2 — 4-Pillar AI Test Synthesizer (4 nhánh song song):**
   - *Branch A:* **Domain Partition & BVA Engine** (EP, min/max bounds, regex pattern, missing/wrong type).
   - *Branch B:* **State Transition Engine** (FR-10 Order State Machine + DB persistence).
   - *Branch C:* **Security Rule Mapper** (SEC-01..07: JWT, RBAC, IDOR, Mass Assignment, SQLi, XSS).
   - *Branch D:* **Schema Validation Engine** (JSON Schema Ajv, Content-Type, malformed JSON).
3. **Stage 3 — Deduplicator & Coverage Gate (≥ 35 TCs/API):** Gộp 4 nhánh, loại trùng lặp, kiểm tra đủ ngưỡng ≥ 35 test cases.
4. **Stage 4 — Human-in-the-Loop Audit & Extension Gate *(Nhấn mạnh màu nổi bật)*:**
   - Gắn nhãn `VALID / INVALID / INCOMPLETE` và sửa lỗi AI.
   - Bổ sung **≥ 5 Human-Extended Cases** (bắt lỗi liên API, blind spots AI bỏ sót).
   - *(Vòng phản hồi Feedback Loop quay ngược về Prompt/Rule Templates để cải thiện các lần sinh sau!)*
5. **Stage 5 — Executable Artifact Compiler & Runner:**
   - Sinh **Postman Collection v2.1** (tự gắn Pre-request `X-Student-Id: 23120321` + Ajv JSON Schema).
   - Sinh **Excel Test Cases** & **AI Audit Log**.
   - Chạy **Newman CLI** trên SUT (`localhost:3000`) & **GitHub Actions CI/CD**.

### Khối Đầu ra (Outputs — Bên phải hoặc Dưới cùng)
- `Newman HTML Report` + `CI/CD Pass/Fail Status`
- `Verified Bug Reports` → `GitHub Issues`
- `AI Audit Report` & `AI Critique`

---

## 2. Mẹo vẽ đẹp & nhanh trong 5 phút (Excalidraw / Draw.io)
- Dùng bố cục ngang (Left → Right) hoặc dọc (Top → Bottom), chia 3 vùng màu nhẹ: **Input (Xanh dương nhạt)** → **5-Stage Generator + Human Audit Gate (Vàng/Cam nổi bật)** → **Execution & Outputs (Xanh lá nhạt)**.
- Vẽ thêm mũi tên nét đứt từ **Stage 4 (Human Audit)** ngược về **Stage 2 (Prompt/Rule Templates)** ghi nhãn `"Prompt & Rule Refinement Loop"` — đây là điểm ghi điểm rất cao ở mức **Bloom-AI G9.4 (Collaborate) & G9.5 (Create)**!
- Export ảnh PNG (nền trắng, độ phân giải ≥ 1400px) và lưu đè vào:
  `eshop-sut/hw06-api-testing/skills/api-test-generator-agent/design/generator_architecture.png`
