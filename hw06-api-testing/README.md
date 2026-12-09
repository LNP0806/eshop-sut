# HW06 – API Testing on EShop (MSSV: 23120321)

- **Sinh viên:** Lâm Nhật Phong (`23120321` — Lớp `23_3`)
- **Public GitHub Repository:** `https://github.com/LNP0806/eshop-sut/tree/main/hw06-api-testing`
- **Video Demo Agent Skill (YouTube Unlisted):** `https://youtu.be/4Q40eyt6hZk`
- **GitHub Actions CI/CD:** `https://github.com/LNP0806/eshop-sut/actions`
  - Sample Commit 1 (**All Passing**): [`cc130c6`](https://github.com/LNP0806/eshop-sut/commit/cc130c6) — [Run #47751370310](https://github.com/LNP0806/eshop-sut/actions/runs/47751370310)
  - Sample Commit 2 (**1 Failing Test**): [`fb1f3c6`](https://github.com/LNP0806/eshop-sut/commit/fb1f3c6) — [Run #47751660296](https://github.com/LNP0806/eshop-sut/actions/runs/47751660296)
- **GitHub Issues (HW06 Bugs):** `https://github.com/LNP0806/eshop-sut/issues?q=is%3Aissue+HW06`

---

## 1. Bảng Tự Đánh Giá (Assessment Template)

| No. | Criteria | Grade | Self-Assessed Grade |
| :---: | :--- | :---: | :---: |
| 1 | API 1 (`PUT /api/users/me`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | 30 |
| 2 | API 2 (`PUT /api/orders/:id/cancel`) — full pipeline (same criteria) | 30 | 30 |
| 3 | API 3 (`POST /api/products`) — full pipeline (same criteria) | 30 | 30 |
| 4 | Agent Skills (AI-driven API test generator + self-drawn diagram + pseudocode) | 10 | 10 |
| | **Total** | **100** | **100** |

---

## 2. Test Summary Report

- **Số lượng APIs kiểm thử:** **3** (Pool A: `PUT /api/users/me`; Pool B: `PUT /api/orders/:id/cancel`; Pool C: `POST /api/products`) — không trùng lặp với thành viên khác trong nhóm.
- **Tổng số test cases AI sinh ra (Generated):** **108** (36 / API — vượt mục tiêu ≥ 35 / API).
  - Kết quả Human Audit: **78 `VALID`**, **7 `INVALID`** (đã sửa), **23 `INCOMPLETE`** (đã bổ sung).
- **Tổng số test cases sinh viên bổ sung (Added / Extended):** **18** (6 / API — vượt mục tiêu ≥ 5 / API).
- **Tổng số test cases đã thực thi (Executed):** **126** (`207` HTTP executions, `552` assertions trên `http://localhost:3000` kèm header `X-Student-Id: 23120321`).
  - **Passed:** **74** (`API1: 22`, `API2: 38`, `API3: 14`).
  - **Failed:** **52** (`API1: 20`, `API2: 4`, `API3: 28`) — **100% tương ứng với lỗi thật của SUT**.
  - **CI Regression Baseline:** **74/74 Passed** (`0` failed) trên GitHub Actions; **1 Failed** khi kích hoạt cổng SEC-06.
- **Tổng số lỗi thật phát hiện (Bugs):** **12 bugs** (`BUG-01` → `BUG-12`: 5 Critical, 5 High, 2 Medium), trong đó có **7 bugs AI bỏ sót hoặc đánh giá sai**.

---

## 3. Cấu trúc Deliverables chính
- **Báo cáo chính:** `reports/Main_Report.md` & `reports/Main_Report.pdf`
- **Báo cáo AI Audit & AI Critique:** `reports/AI_Audit_Report.{md,pdf}`, `reports/AI_Critique.{md,pdf}`
- **Báo cáo CI/CD & Bug Report:** `reports/CICD_Report.md`, `reports/Bug_Report.md`
- **Excel Test Cases & Summary:** `test-cases/23120321_HW06_TestCases.xlsx`
- **Postman Collections, Environments & DDT CSVs:** `postman/`
- **Newman HTML & JSON Reports:** `results/newman_report.html`, `results/newman_ci_report.html`, `results/newman_ddt_api{1,2,3}.html`
- **OpenAPI 3.0 & Audit (Tùy chọn):** `openapi/eshop_openapi.yaml`, `openapi/OpenAPI_Audit_Report.md`
- **Agent Skill (G9.5):** `skills/api-test-generator-agent/` (`SKILL.md`, `design/pseudocode.py`, `design/generator_architecture.png`, `scripts/generate_api_tests.py`, `demo-run/`)
- **Git Commit Log:** `reports/git_commit_log.txt`

---

## 4. Lệnh chạy nhanh tại máy cục bộ
```bash
# 1. Khởi chạy EShop Backend (terminal 1)
cd eshop-sut/backend && npm install && node server.js

# 2. Chạy toàn bộ 126 test cases bằng Newman (terminal 2)
cd eshop-sut/hw06-api-testing && npm ci && npm run test:full

# 3. Chạy thử Agent Skill CLI cho 1 API
python skills/api-test-generator-agent/scripts/generate_api_tests.py \
  --spec openapi/eshop_openapi.yaml \
  --endpoint "POST /api/products" \
  --student-id 23120321 \
  --out-dir skills/api-test-generator-agent/demo-run
```
