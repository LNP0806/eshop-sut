# OpenAPI 3.0 Conversion & Human Audit Report (HW06 Optional Deliverable)

- **Sinh viên:** Lâm Nhật Phong (`23120321`)
- **File OpenAPI:** [eshop_openapi.yaml](./eshop_openapi.yaml)
- **Tài liệu nguồn đối chiếu:** `api_specification.md` (API Spec) & `README.md` (SRS — FR-01..FR-19, SEC-01..SEC-07)

---

## 1. Mục đích chuyển đổi
Chuyển đặc tả Markdown tự do (`api_specification.md`) sang chuẩn máy đọc được **OpenAPI 3.0.3** nhằm:
1. Chuẩn hóa kiểu dữ liệu, ràng buộc miền giá trị (`pattern`, `minLength`, `exclusiveMinimum`, `enum`, `additionalProperties: false`) cho bước sinh test case và kiểm chứng JSON Schema trong Postman.
2. Làm đầu vào trực tiếp cho **Agent Skill (`api-test-generator-agent`)** ở mục 7.

---

## 2. Kết quả Audit (Human Review đối chiếu OpenAPI AI sinh ra với đặc tả gốc)

| # | Mục / Endpoint | Điểm thiếu/sai trong `api_specification.md` hoặc bản nháp AI | Kết quả Audit | Hành động chỉnh sửa trong `eshop_openapi.yaml` |
| :-: | :--- | :--- | :---: | :--- |
| 1 | `PUT /api/users/me` | `api_specification.md` chỉ ghi ví dụ JSON body, **không ghi** ràng buộc định dạng `phone`, không nêu `role`/`email` bị cấm sửa, không ghi mã lỗi `400/401/403`. | **INCOMPLETE** | Bổ sung `pattern: "^0[0-9]{9,10}$"` (FR-04), `additionalProperties: false` (SEC-06), và đầy đủ response `200/400/401/403`. |
| 2 | `GET /api/users/me` | Bản nháp đầu không đặt `additionalProperties: false` trên `UserProfile`, khiến schema không bắt được lỗi lộ trường `password` và `reset_token` (SEC-01). | **INCOMPLETE** | Đặt `additionalProperties: false` trên `UserProfile` để schema validator phát hiện ngay rò rỉ trường nhạy cảm. |
| 3 | `PUT /api/orders/{id}/cancel` | `api_specification.md` ghi mơ hồ *"Chỉ được thực hiện khi đơn hàng chưa giao"*, dễ gây hiểu nhầm là `shipping` vẫn hủy được (khác với FR-10!). | **INVALID** (nếu chỉ theo `api_specification.md`) | Đối chiếu chéo với `README.md` (FR-10): chỉ cho phép user hủy khi `pending` hoặc `confirmed`; từ chối `shipping`, `delivered`, `canceled` bằng `400`. |
| 4 | `POST /api/products` | `api_specification.md` ghi *"Dành cho Admin"* nhưng không khai báo rõ `Authorization: Bearer <token>`, không có ràng buộc `price > 0`, `name <= 255`, và thiếu response `201/400/401/403`. | **INCOMPLETE** | Bổ sung `security: [BearerAuth]`, `exclusiveMinimum: 0` cho `price`, `maxLength: 255` cho `name`, và tách rõ chuẩn REST `201` (ghi chú SUT trả `200`). |
| 5 | `GET /api/orders/{id}` | `api_specification.md` nằm trong mục 4 (*Yêu cầu `Authorization: Bearer <token>`*), nhưng không chỉ rõ cơ chế chống IDOR. | **INCOMPLETE** | Thêm `security: [BearerAuth]` và ghi nhận kiểm chứng sở hữu đơn hàng theo FR-11. |
| 6 | Toàn bộ 3 API mục tiêu | Bản nháp OpenAPI không có header bắt buộc của bài tập `X-Student-Id`. | **INCOMPLETE** | Bổ sung reusable parameter `StudentIdHeader` (`X-Student-Id: 23120321`) vào 3 endpoints mục tiêu. |

---

## 3. Kết luận Audit
Việc kết hợp **cả `api_specification.md` lẫn `README.md` (SRS)** khi audit bản OpenAPI đã phát hiện sớm **1 điểm mơ hồ cực kỳ nguy hiểm** ở `PUT /api/orders/:id/cancel` (*"khi đơn hàng chưa giao"* vs quy tắc chặt FR-10 cấm user hủy ở trạng thái `shipping`) và **5 điểm thiếu ràng buộc bảo mật/schema**. Bản `eshop_openapi.yaml` sau audit đủ chuẩn làm Single Source of Truth cho toàn bộ quá trình sinh test case và Agent Skill.
