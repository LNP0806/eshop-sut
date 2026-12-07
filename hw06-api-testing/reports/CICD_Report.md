# CI/CD Integration Report — HW06 API Testing (GitHub Actions + Newman)

- **Sinh viên:** Lâm Nhật Phong (`23120321` — Lớp `23_3`)
- **Repository:** `https://github.com/LNP0806/eshop-sut`
- **Workflow File:** [`.github/workflows/hw06-api-tests.yml`](../../.github/workflows/hw06-api-tests.yml)
- **Actions Dashboard:** `https://github.com/LNP0806/eshop-sut/actions`

---

## 1. Cấu hình Pipeline CI/CD

Pipeline được cấu hình chạy trên runner **`ubuntu-latest`** (Node.js 22) và kích hoạt tự động khi:
1. Có `push` hoặc `pull_request` lên nhánh `main` làm thay đổi `backend/**`, `hw06-api-testing/**`, hoặc chính file workflow.
2. Chạy định kỳ hàng ngày theo lịch **Monitor (`cron: '0 2 * * *'`)** tương đương Postman Monitor.
3. Chạy thủ công qua `workflow_dispatch`.

### Các bước thực thi trong Job `api-tests`
1. **Checkout & Setup Node.js 22:** Tải mã nguồn và thiết lập Node 22.
2. **Install Dependencies:** Cài đặt dependencies của `backend/` (`npm install`) và `hw06-api-testing/` (`npm ci` cài `newman` & `newman-reporter-htmlextra`).
3. **Start EShop Backend (`127.0.0.1:3000`):** Khởi chạy `node server.js` ở nền (tự động khởi tạo lại SQLite sạch) và health-check `curl -s -f http://127.0.0.1:3000/api/products` tối đa 20 giây.
4. **Run Newman CI Suite:** Chạy `postman/23120321_EShop_HW06_CI.postman_collection.json` với `postman/23120321_EShop_CI.postman_environment.json` (gửi header `X-Student-Id: 23120321` trên mọi request) và xuất đồng thời `cli`, `htmlextra` (`newman_ci_report.html`), `json` (`newman_ci_summary.json`).
5. **Upload Artifacts (`if: always()`):** Lưu trữ `newman_ci_report.html` và `newman_ci_summary.json` (30 ngày) kể cả khi pipeline FAIL để phục vụ điều tra lỗi.
6. **Cleanup (`if: always()`):** Dừng tiến trình `node server.js`.

---

## 2. Hai lần chạy mẫu (Sample Commits: All Passing vs 1 Failing)

| Sample | Commit SHA & Link | GitHub Actions Run Link | Kết quả | Chi tiết thực thi Newman |
| :--- | :--- | :--- | :---: | :--- |
| **Commit 1 (All Passing)** | [`cc130c6`](https://github.com/LNP0806/eshop-sut/commit/cc130c6) | [Run #47751370310](https://github.com/LNP0806/eshop-sut/actions/runs/47751370310) | **PASS (Green)** | **74/74** API regression test cases pass (`138` requests, `338/338` assertions passed, `0` failed) trên `http://127.0.0.1:3000`. |
| **Commit 2 (1 Failing Test)** | [`fb1f3c6`](https://github.com/LNP0806/eshop-sut/commit/fb1f3c6) | [Run #47751660296](https://github.com/LNP0806/eshop-sut/actions/runs/47751660296) | **FAIL (Red — 1 fail)** | Bật strict security gate `API1-CI-FAIL-DEMO` kiểm tra **SEC-06 Role Escalation** (`PUT /api/users/me` với `{"role":"admin"}` phải trả `403`, thực tế SUT trả `200`) → pipeline phát hiện **chính xác 1 test case fail** và chặn merge! |

---

## 3. Ảnh chụp minh chứng từ GitHub Actions

### 3.1 Tổng quan lịch sử chạy CI/CD (Pass & Fail Runs)
![GitHub Actions Runs List](../evidence/cicd_actions_list.png)

### 3.2 Sample Commit 1 (`cc130c6`) — All API Test Cases Passing
![CI/CD Pass Run #47751370310](../evidence/cicd_pass_run.png)

### 3.3 Sample Commit 2 (`fb1f3c6`) — 1 API Test Case Failing (SEC-06 Security Gate)
![CI/CD Fail Run #47751660296](../evidence/cicd_fail_run.png)

---

## 4. Ý nghĩa thực tiễn trong quy trình kiểm thử liên tục
Việc mô phỏng 2 commit mẫu chứng minh pipeline CI/CD hoạt động thực chất:
- Ở trạng thái baseline (`cc130c6`), mọi hợp đồng ổn định của 3 API đều xanh (`0` lỗi giả).
- Ngay khi kích hoạt cổng kiểm tra bảo mật chặt SEC-06 (`fb1f3c6`), Newman trả mã thoát `1`, GitHub Actions lập tức đánh dấu đỏ build và upload artifact `hw06-newman-ci-report-23120321` giúp developer xem chi tiết lỗi ngay mà không cần tái hiện thủ công.
- Sau khi ghi nhận bằng chứng, nhánh `main` được khôi phục về trạng thái CI baseline xanh để sẵn sàng phát triển tiếp khi các bug `BUG-01..BUG-12` được sửa.
