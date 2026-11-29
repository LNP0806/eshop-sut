---
name: jmeter-perf-testing-agent
description: Quy trình tự động hóa kiểm thử hiệu năng REST API với Apache JMeter (Load, Stress, Spike, Endurance), đối chiếu raw .jtl chống ảo giác AI và xuất nhật ký AI Audit chuẩn [AI-02] FIT@HCMUS.
---

# JMeter Performance Testing Agent Skill

Skill này chuẩn hóa quy trình kiểm thử hiệu năng end-to-end cho bất kỳ nhóm endpoint REST API nào, đảm bảo tuân thủ chiến lược **AI-First + Human Review** và các ràng buộc **Anti-AI-Cheat**.

## Cấu trúc Skill
- `SKILL.md`: Hướng dẫn quy trình 5 bước.
- `scripts/generate_jmx_from_spec.py`: Sinh 3 kịch bản JMeter (`Load`, `Stress`, `Spike`) chuẩn tên `{StudentID}_{ScenarioType}_{YYYYMMDD}.jmx` với 3 listener khác nhau hoàn toàn.
- `scripts/analyze_jtl.py`: Tính toán chính xác `Count`, `Err%`, `Avg`, `Median`, `p90`, `p95`, `p99`, `Max`, `RPS` trực tiếp từ raw `.jtl` để kiểm chứng phân tích AI.
- `templates/ai_audit_row_template.md`: Khung ghi nhận 5 cột theo mẫu `[AI-02]`.

## Quy trình thực thi (5 Bước)

### Bước 1: Khảo sát Endpoint & Dữ liệu CSV
1. Đọc đặc tả API hoặc mã nguồn backend để xác định:
   - Base URL (`HOST`, `PORT`), cơ chế xác thực (JWT/Session), và quy tắc khóa tài khoản/rate-limit.
   - Nhóm endpoint mục tiêu (Auth-heavy, Read-heavy, Transactional).
2. Tạo file CSV đầu vào (`users.csv`, `data.csv`) và script reset trạng thái DB giữa các lần chạy Stress/Spike.

### Bước 2: Sinh & Rà soát Test Plan (.jmx)
Chạy script sinh khung `.jmx` chuẩn:
```bash
python scripts/generate_jmx_from_spec.py --student-id <MSSV> --date <YYYYMMDD> --out-dir test-plans
```
**Checklist Human Review bắt buộc trước khi chạy:**
- Kiểm tra `ResponseAssertion` dùng `test_type=16` (Substring) cho ký tự đặc biệt như `[` thay vì `test_type=2` (Regex) để tránh `MalformedCachePatternException`.
- Kiểm tra `JSONPostProcessor` trích xuất token và `IfController` chặn bước sau khi login thất bại/bị khóa.
- Đảm bảo 3 kịch bản dùng **3 Listener khác nhau** (`SummaryReport`, `StatVisualizer`, `ViewResultsFullVisualizer`).

### Bước 3: Chạy JMeter Non-GUI & Thu thập bằng chứng
```bash
jmeter -n -t test-plans/<StudentID>_Load_<YYYYMMDD>.jmx -l results/load/raw.jtl -e -o results/load/html-report
```
- Chụp ảnh JMeter cùng Resource Monitor/Task Manager trong cùng khung hình.
- Reset trạng thái (account lockout / DB) giữa Stress và Spike.

### Bước 4: Kiểm chứng Raw `.jtl` & Săn lỗi suy diễn AI
Chạy `analyze_jtl.py` để lấy số liệu chuẩn xác từ log gốc:
```bash
python scripts/analyze_jtl.py results/load/raw.jtl results/stress/raw.jtl results/spike/raw.jtl
```
Đối chiếu kết quả AI phân tích với bảng số liệu thật để phát hiện: nhầm `elapsed` vs `Latency`, gộp nhầm HTTP `401/403` nghiệp vụ thành lỗi server, hoặc đề xuất tối ưu không khớp tech stack (hallucination).

### Bước 5: Ghi nhận AI Audit Report (`[AI-02]`)
Dùng `templates/ai_audit_row_template.md` để ghi lại nguyên văn Prompt, Output, Verdict (`VALID`/`INVALID`/`INCOMPLETE`), lý do ISTQB/RFC và bản sinh viên sửa.
