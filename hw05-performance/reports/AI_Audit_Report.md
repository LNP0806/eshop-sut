# AI Audit Report — Mẫu 5 mục cho mỗi Artifact (`[AI-02] FIT@HCMUS`)

> Phụ lục bắt buộc đính kèm theo mẫu `[AI-02] - FIT@HCMUS - AI Audit Report_Vn (1).docx`.

## 1. Thông tin Sinh viên

| Mục | Giá trị |
| --- | --- |
| **Họ tên sinh viên (in hoa):** | LÂM NHẬT PHONG |
| **MSSV:** | 23120321 |
| **Lớp / Khoá:** | 23_3 |
| **Mã bài tập:** | HW#05 – Performance Testing on EShop |
| **Ngày làm bài:** | 30/11/2026 |
| **Công cụ AI đã dùng:** | Antigravity CLI / Assistant |
| **Có sử dụng AI:** | [X] Có &nbsp;&nbsp; [ ] Không |

---

## 2. Hướng dẫn

- Mỗi artifact AI sinh được ghi 1 hàng gồm nguyên văn Prompt + Tool + Thời gian, Output AI, Verdict (`VALID` / `INVALID` / `INCOMPLETE`), lý do dẫn chiếu ISTQB/RFC/mã nguồn SUT, và phần sinh viên trực tiếp sửa.

---

## 3. Bảng Audit — 1 hàng / artifact

| (1) Prompt + Công cụ | (2) Output AI | (3) Verdict | (4) Lý do (ISTQB / RFC / SUT) | (5) Bản SV sửa |
| --- | --- | :---: | --- | --- |
| **Artifact #1**<br>Tool: Antigravity<br>Thời gian: 04:43 30/11/2026<br>Prompt: `"Viết script scripts/seed_and_reset.js tạo 50 user perf_user_001..050 và hỗ trợ --reset-lockout trên SQLite của eshop-sut, kèm 2 file CSV users.csv, users_stress.csv và products_orders.csv."` | Script `seed_and_reset.js` dùng `sqlite3` từ `backend/node_modules`, chế độ `--seed`, `--reset-lockout`, `--status` và 3 file CSV chuẩn định dạng. | **VALID** | Đáp ứng nguyên tắc Data-Driven Testing (ISTQB Test Automation Architecture) và đặc tả `database.js` (`initDatabase()` xóa/tạo lại bảng mỗi lần start server nên cần seed động). | Giữ nguyên và thực thi thành công (`Seeded 50 perf users. Total users in DB: 52`). |
| **Artifact #2**<br>Tool: Antigravity<br>Thời gian: 04:44 30/11/2026<br>Prompt: `"Sinh script generate_jmx.py tạo 4 file JMeter .jmx (Load, Stress, Spike, Endurance) đặt tên 23120321_<Scenario>_20261130.jmx cho luồng Login -> Search -> Detail -> AddToCart -> Checkout, dùng 3 listener khác nhau."` | Script `generate_jmx.py` sinh 4 file `.jmx` với `SummaryReport`, `StatVisualizer`, `ViewResultsFullVisualizer`, `StatGraphVisualizer`, có `JSONPostProcessor` trích `$.token` và `ResponseAssertion`. | **INCOMPLETE** | Theo ISTQB FL §4.2 & cấu hình Apache JMeter 5.6.3: `ResponseAssertion` dùng `test_type=2` (Contains/Regex) với ký tự `[` gây lỗi `MalformedCachePatternException` (100% lỗi giả trên `02_Read_SearchProducts` ở lần chạy đầu: 383/383). | Sinh viên phát hiện khi chạy thực nghiệm Load lần 1, sửa `test_type=2` thành `test_type=16` (Substring) cho toàn bộ body assertion, giảm lỗi từ `20.29%` xuống `0.00%` (commit `d4359dd`). |
| **Artifact #3**<br>Tool: Antigravity<br>Thời gian: 04:44 30/11/2026<br>Prompt: `"Viết script scripts/analyze_jtl.py đọc raw .jtl tính chính xác Count, Err%, Avg, Median, p90, p95, p99, Max, RPS và phân rã mã lỗi HTTP theo từng endpoint."` | File `scripts/analyze_jtl.py` dùng `csv.DictReader` tính nội suy phân vị p50/p90/p95/p99, Throughput theo `max_ts - min_ts` và thống kê `responseCode` + `failureMessage`. | **VALID** | Khớp hoàn toàn công thức tính metrics chuẩn của JMeter Dashboard (`statistics.json`) và giúp kiểm chứng độc lập không phụ thuộc AI. | Dùng nguyên bản để kiểm chứng toàn bộ 4 file `.jtl` (`Load`, `Stress`, `Spike`, `Endurance`). |
| **Artifact #4**<br>Tool: Antigravity<br>Thời gian: 04:51 30/11/2026<br>Prompt: `"Phân tích kết quả Spike Test (150 VUs) và Stress Test từ tóm tắt log, chỉ ra nguyên nhân lỗi và đề xuất tối ưu backend EShop."` | AI nhận định 336 lỗi ở Spike là lỗi server `SQLITE_BUSY`/HTTP 500, cho rằng account lockout xảy ra sau 3 lần sai (6 mã `401`), gán `p95 = 40 ms` cho toàn hệ thống, và đề xuất tối ưu `bcrypt` + `pg-pool`. | **INVALID** | Đối chiếu trực tiếp raw `.jtl` (`analyze_jtl.py`) và `server.js`: (1) 336 lỗi đều là `401` (4 lần) và `403` (332 lần) do 2 user sai mật khẩu, không có HTTP 500; (2) `TOTAL p95 = 30.00 ms`, chỉ `Checkout` là `40.00 ms`; (3) `server.js:54` cộng `+2` nên khóa sau 2 lần sai; (4) SUT dùng SQLite3 & plaintext password, không có `bcrypt` hay `pg-pool`. | Loại bỏ các nhận định sai & đề xuất ảo giác (`bcrypt`, `pg-pool`); giữ lại 3 đề xuất khả thi (`SQLite WAL`, `CREATE INDEX`, giải phóng `userCarts`) và lập bảng Misinterpretation Hunt ở Task 2. |
| **Artifact #5**<br>Tool: Antigravity<br>Thời gian: 04:51 30/11/2026<br>Prompt: `"Xây dựng Agent Skill jmeter-perf-testing-agent (SKILL.md, generate_jmx_from_spec.py, analyze_jtl.py, template AI Audit) để tái sử dụng cho các nhóm endpoint khác."` | Bộ Skill hoàn chỉnh tại `skills/jmeter-perf-testing-agent/` hỗ trợ sinh `.jmx` từ JSON spec hoặc mặc định Categories/Coupons và chạy kiểm chứng `.jtl`. | **VALID** | Tuân thủ đúng kiến trúc đóng gói Agent Skill và đã kiểm chứng thực thi end-to-end thành công (`415 samples, 0.00% lỗi, 21.68 RPS`). | Sử dụng trực tiếp và commit tại `858303c`, sẵn sàng quay video demo end-to-end. |
| **Artifact #6**<br>Tool: Antigravity<br>Thời gian: 05:03 30/11/2026<br>Prompt: `"Đề xuất mô hình Continuous Performance Testing theo dõi commit GitHub, phát hiện p95 regression kèm Flowchart Mermaid và phân tích trade-offs chi phí vs false alarms."` | Mục 5 trong `Main_Report.md` gồm Flowchart phân tầng (PR Smoke -> Main Load -> Nightly Stress/Endurance) và phân tích chi phí/noisy neighbor. | **INCOMPLETE** | Bản nháp ban đầu chỉ dùng ngưỡng phần trăm (>15%) dễ gây báo động giả khi latency nền rất nhỏ (~2–7 ms trên localhost). | Sinh viên bổ sung điều kiện kép (tăng >15% **VÀ** chênh lệch tuyệt đối >10 ms) cùng bước warm-up 10s và auto re-run 1 lần. |

---

## 4. Tổng kết Độ chính xác AI

| Chỉ số | Số lượng | Tỉ lệ |
| --- | :---: | :---: |
| **Tổng artifact AI sinh đã audit** | 6 | 100% |
| **VALID (đúng, dùng nguyên)** | 3 | 50.0% |
| **INVALID (sai; loại bỏ)** | 1 | 16.7% |
| **INCOMPLETE (chấp nhận sau khi sửa)** | 2 | 33.3% |

---

## 5. Kết luận — Khi nào nên / không nên dùng AI?

Qua quá trình thực hiện đồ án HW05, AI tỏ ra rất hiệu quả trong việc dựng nhanh khung XML JMeter `.jmx`, viết script Python xử lý CSV/JTL và đóng gói quy trình thành Agent Skill tái sử dụng. Ngược lại, AI dễ mắc sai sót ở các chi tiết cấu hình đặc thù của công cụ (mã enum `test_type` trong JMeter `ResponseAssertion`) và thường xuyên "ảo giác" khi suy diễn log hiệu năng hoặc kiến trúc hệ thống nếu không đọc trực tiếp mã nguồn (nhầm `401/403` nghiệp vụ thành `SQLITE_BUSY`, bịa đặt `bcrypt` và `pg-pool`). Khuyến nghị: chỉ nên dùng AI làm trợ lý dựng khung và gợi ý giả thuyết; kỹ sư kiểm thử bắt buộc phải kiểm chứng mọi con số bằng script trên raw `.jtl` và đối chiếu trực tiếp mã nguồn SUT.

---

## 6. Mandatory Disclosure

"I use AI tools for the following tasks: designing initial JMeter test plans (Load, Stress, Spike, Endurance) and CSV parameterization scripts, building the JTL verification script and reusable `jmeter-perf-testing-agent` Agent Skill, drafting the Continuous Performance Testing proposal, and structuring the final documentation. Toàn bộ 4 kịch bản JMeter (`23120321_Load_20261130.jmx`, `23120321_Stress_20261130.jmx`, `23120321_Spike_20261130.jmx`, `23120321_Endurance_20261130.jmx`), script kiểm chứng `analyze_jtl.py` và Agent Skill được khởi tạo với sự hỗ trợ của Antigravity; tôi đã trực tiếp chạy thực nghiệm trên máy `ADMIN-PC`, phát hiện và sửa lỗi `ResponseAssertion` (`test_type=16`), bổ sung `IfController` tránh nhiễu lỗi sau lockout, tự kiểm chứng toàn bộ số liệu từ raw `.jtl`, loại bỏ các suy diễn và đề xuất ảo giác (`bcrypt`, `pg-pool`) của AI. AI Audit Report chi tiết đính kèm ở Phụ lục. Tôi cam đoan không dùng AI để giả mạo raw `.jtl` logs, kết quả đo tài nguyên hay video thuyết minh."

### Chữ ký

| Mục | Thông tin |
| --- | --- |
| **Họ tên sinh viên (in hoa):** | LÂM NHẬT PHONG |
| **MSSV:** | 23120321 |
| **Lớp / Khoá:** | 23_3 |
| **Môn học:** | Kiểm thử phần mềm |
| **Giảng viên:** | TS. Lâm Quang Vũ |
| **Ngày:** | 30/11/2026 |
| **Chữ ký:** | Lâm Nhật Phong (Ký số điện tử) |
