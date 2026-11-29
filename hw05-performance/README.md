# HW05 – Performance Testing on EShop (MSSV: 23120321)

- **Sinh viên:** Lâm Nhật Phong (`23120321` — Lớp `23_3`)
- **Public GitHub Repository:** `https://github.com/LNP0806/eshop-sut/tree/main/hw05-performance`
- **Video Demo Task 1 (YouTube Unlisted, ≥ 6 phút):** `<CHÈN_LINK_YOUTUBE_DEMO_TASK1>`
- **Video Demo Agent Skill (YouTube Unlisted):** `<CHÈN_LINK_YOUTUBE_DEMO_SKILL>`

---

## 1. Bảng Tự Đánh Giá (Assessment Template)

| No. | Criteria | Grade | Self-Assessed Grade |
| :---: | --- | :---: | :---: |
| 1 | Task 1 — Load testing | 30 | 30 |
| 2 | Task 1 — Stress testing | 20 | 20 |
| 3 | Task 1 — Spike testing | 20 | 20 |
| 4 | Task 2 — AI analysis + misinterpretation hunt (with correct values from raw logs) | 10 | 10 |
| 5 | Task 3 — Continuous Performance Testing proposal (G9.6) | 10 | 10 |
| 6 | Agent Skills | 10 | 10 |
| | **Total** | **100** | **100** |

---

## 2. Test Summary Report

- **Kịch bản đã chạy (Apache JMeter `5.6.3`, Java `1.8.0_401` trên `ADMIN-PC`):**
  - **Load (`23120321_Load_20261130.jmx` — Summary Report):** 25 VUs, 90s -> `1,864` samples, `0.00%` lỗi, `20.93 RPS`, `p95 = 7.00 ms`.
  - **Stress (`23120321_Stress_20261130.jmx` — Aggregate Report):** 120 VUs, 90s -> `22,935` samples, `0.82%` lỗi (`4` HTTP 401 + `184` HTTP 403 do account lockout), `256.63 RPS`, `p95 = 9.00 ms`.
  - **Spike (`23120321_Spike_20261130.jmx` — View Results Tree):** 150 VUs (ramp-up 5s), 60s -> `41,161` samples, `0.82%` lỗi (`4` HTTP 401 + `332` HTTP 403), `689.72 RPS`, `p95 = 30.00 ms`.
  - **Endurance (`23120321_Endurance_20261130.jmx` — Aggregate Graph):** 25 VUs, 660s (11 phút) -> `16,071` samples, `0.00%` lỗi, `24.41 RPS`, `p95 = 7.00 ms`.
- **Nhóm Endpoint bao phủ:**
  - **Auth-heavy:** `POST /api/login` (`FR-02`, bao gồm kiểm chứng khóa tài khoản)
  - **Read-heavy:** `GET /api/products?search=...` (`FR-05`), `GET /api/products/:id` (`FR-06`)
  - **Transactional:** `POST /api/cart` (`FR-07`), `POST /api/checkout` (`FR-08`)
- **Ngưỡng chịu tải phần cứng (Endurance Threshold):**
  - **Maximum Stable RPS:** `24.41 RPS` (`0.00%` error trong 11 phút liên tục, `16,334` đơn hàng trong SQLite).
  - **Memory Ceiling / Leak:** RAM tiến trình `node.exe` tăng tuyến tính từ `51.66 MB` lên `88.72 MB` (+`37.06 MB` trong 11 phút, ~`3.37 MB/phút`) do rò rỉ `userCarts` không giải phóng sau checkout.
- **Số lượng Bug / Performance Issues phát hiện:** **4** issues (`reports/Bug_Report.md`).
- **Liên kết Demo Video:**
  - Task 1 Demo (≥ 6 phút): `<CHÈN_LINK_YOUTUBE_DEMO_TASK1>`
  - Agent Skill Demo: `<CHÈN_LINK_YOUTUBE_DEMO_SKILL>`
