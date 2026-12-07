# Postman Features, Mock Server & Monitor Configuration (HW06 — 23120321)

## 1. Danh sách các tính năng Postman đã áp dụng trong HW06

| # | Tính năng Postman | Cách áp dụng trong bộ test HW06 | File / Vị trí minh chứng |
| :-: | :--- | :--- | :--- |
| 1 | **Workspace & Collections** | Tổ chức 3 Collections chuyên biệt (`Full Suite` 126 TCs, `CI Regression Suite`, `Data-Driven Suite`) phân chia theo 4 Folders (`00_Setup_Auth_Bootstrap`, `01_PoolA`, `02_PoolB`, `03_PoolC`). | `postman/23120321_EShop_HW06*.postman_collection.json` |
| 2 | **Collection & Environment Variables** | Tách biến động (`adminToken`, `userToken`, `otherUserToken`, `order_id`, `created_id`, `invalidJwt`, `algNoneJwt`) và biến môi trường (`baseUrl`, `studentId`). | `postman/23120321_EShop_Local.postman_environment.json` & `CI.postman_environment.json` |
| 3 | **Environments (Local & CI)** | 2 cấu hình môi trường độc lập: `localhost:3000` (chạy máy cá nhân) và `127.0.0.1:3000` (chạy trên GitHub Actions CI runner). | `postman/*_environment.json` |
| 4 | **Collection-level Pre-request Script** | Tự động chèn header `X-Student-Id: 23120321` vào **100% requests** và ghi console log `"[X-Student-Id] 23120321 \| METHOD URL"` (Anti-AI-Cheat). | Collection root `event[prerequest]` + `evidence/prerequest_x_student_id_console.png` |
| 5 | **Request-level Pre-request Script (`pm.sendRequest`)** | Tự động dựng trạng thái đơn hàng FR-10 (`pending -> confirmed -> shipping -> delivered -> canceled`) trước mỗi test case của API 2 để đảm bảo tính cô lập (test isolation). | Folder `02_PoolB_PUT_orders_cancel` |
| 6 | **Test Scripts & Built-in JSON Schema Validation (Ajv)** | Dùng `pm.response.to.have.jsonSchema(SCHEMAS[...])` kiểm chứng nghiêm ngặt cấu trúc JSON (`additionalProperties: false`, kiểu dữ liệu, trường bắt buộc) + `pm.sendRequest` đọc lại DB xác minh persistence & security side-effects. | Tất cả 126 test cases |
| 7 | **Data-Driven Testing (Collection Runner / Newman `-d`)** | Chạy lặp tham số hóa bằng 3 file CSV (`api1_users_me_ddt.csv`, `api2_orders_cancel_ddt.csv`, `api3_products_create_ddt.csv`) với `pm.iterationData.get(...)`. | `postman/data/*.csv` + `results/newman_ddt_*.html` |
| 8 | **Saved Examples (Mock Server Ready)** | Đính kèm sẵn Saved Response Examples (`Mock 200 - Profile Updated`, `Mock 200 - Order Canceled`, `Mock 200 - Product Created`) để khởi tạo Postman Mock Server ngay khi import Collection. | `response[]` trong `API1-TC01`, `API2-TC01`, `API3-TC01` |
| 9 | **Scheduled Monitors (CI Equivalent + Postman Monitor)** | Định nghĩa lịch chạy tự động định kỳ (cron `0 2 * * *` trong GitHub Actions + hướng dẫn thiết lập Postman Cloud Monitor chạy hàng ngày). | `.github/workflows/hw06-api-tests.yml` |
| 10 | **Newman CLI & HTML Extra / JSON Reporters** | Tự động hóa chạy dòng lệnh, xuất báo cáo trực quan HTML Extra (`newman_report.html`), JSON thô (`newman_summary.json`) và tích hợp CI/CD. | `results/newman_report.html`, `package.json` |

---

## 2. Cấu hình Mock Server & Monitor (khi import vào Postman Desktop)
1. **Mock Server:**
   - Import `23120321_EShop_HW06.postman_collection.json` vào Postman Workspace `HW06-EShop-23120321`.
   - Click chuột phải vào Collection → **Mock collection** → đặt tên `EShop-HW06-Mock-23120321`.
   - Postman tự dùng các Saved Examples trong `API1-TC01`, `API2-TC01`, `API3-TC01` để phục vụ giả lập khi backend chưa sẵn sàng (Contract-First testing).
2. **Monitor:**
   - Click chuột phải vào `23120321_EShop_HW06_CI.postman_collection.json` → **Monitor collection** → chọn Environment & lịch chạy `Every day at 08:00 (UTC+7)` để theo dõi độ ổn định API định kỳ (kết hợp cùng `schedule` cron trong GitHub Actions).
