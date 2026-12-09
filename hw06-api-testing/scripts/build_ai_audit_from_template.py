"""
Generate AI_Audit_Report.docx (cloned directly from official FIT@HCMUS [AI-02] template)
and matching AI_Audit_Report.md + AI_Audit_Report.pdf for HW06 API Testing (23120321).
"""
import os
import subprocess
import docx
from docx.enum.text import WD_COLOR_INDEX
from docx.shared import Pt, RGBColor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
REPORTS_DIR = os.path.join(ROOT, "reports")
TEMPLATE_DOCX = r"D:\Coding\Study - Software Testing\23120321_HW06_AI_API_100\[AI-02] - FIT@HCMUS - AI Audit Report_Vn.docx"
OUT_DOCX = os.path.join(REPORTS_DIR, "AI_Audit_Report.docx")
OUT_MD = os.path.join(REPORTS_DIR, "AI_Audit_Report.md")
OUT_PDF = os.path.join(REPORTS_DIR, "AI_Audit_Report.pdf")

STUDENT_INFO = {
    "name_upper": "LÂM NHẬT PHONG",
    "name_normal": "Lâm Nhật Phong",
    "mssv": "23120321",
    "class_cohort": "23_3 / K23",
    "hw_code": "HW#06 (HW06-AI — API Testing)",
    "date_range": "07/12/2026 – 09/12/2026",
    "date_sign": "09/12/2026",
    "ai_tools": "Gemini (Antigravity CLI)",
    "used_ai_checkbox": "[x] Có   [ ] Không",
    "lecturers": "Dr. Lam Quang Vu / Dr. Tran Duy Hoang / MSc. Tran Thi Bich Hanh / MSc. Truong Phuoc Loc / MSc. Ho Tuan Thanh",
}

# 10 audited HW06 artifacts matching exact 5-column FIT@HCMUS [AI-02] template
# Each "sv_edit" is a list of (text, is_highlighted) tuples so changes are highlighted in yellow (.docx) & <mark> (.md)
ARTIFACTS = [
    {
        "num": 1,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:25 07/12/2026",
        "prompt": 'Chuyển đổi api_specification.md của EShop sang đặc tả OpenAPI 3.0.3 (eshop_openapi.yaml) cho 3 API: PUT /api/users/me, PUT /api/orders/:id/cancel, POST /api/products.',
        "output": 'paths:\n  /api/users/me: { put: { responses: { "200": ... } } }\n  /api/orders/{id}/cancel: { put: { description: "Chỉ hủy khi đơn hàng chưa giao" } }\n  /api/products: { post: { requestBody: ProductInput } }',
        "verdict": "INCOMPLETE",
        "reason": "Đặc tả gốc api_specification.md thiếu ràng buộc bảo mật & miền giá trị; bản nháp AI chép nguyên câu mơ hồ 'chưa giao' gây xung đột SRS FR-10 và thiếu additionalProperties: false (OpenAPI 3.0.3 Spec; ISTQB FL §3.2 Static Review).",
        "sv_edit": [
            ("Bổ sung ", False),
            ('pattern: "^0[0-9]{9,10}$" cho phone, exclusiveMinimum: 0 cho price, additionalProperties: false trên UserProfile, BearerAuth + Admin RBAC cho POST /api/products, header X-Student-Id: 23120321', True),
            (", và sửa luật hủy FR-10: ", False),
            ("chỉ cho phép pending/confirmed; cấm shipping/delivered/canceled (400)", True),
            (".", False),
        ],
    },
    {
        "num": 2,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:28 07/12/2026",
        "prompt": 'Bước 1 (API 1 — PUT /api/users/me): Sinh các test case phân hoạch miền giá trị (EP & BVA) cho mọi tham số name, phone, shipping_address theo api_specification.md và FR-04.',
        "output": 'API1-TC07 (EP - Phone International Prefix):\nRequest: {"name":"Nguyen Van A","shipping_address":"123 Le Loi","phone":"+84912345678"}\nExpected: HTTP 200 OK {"message":"Profile updated"}',
        "verdict": "INVALID",
        "reason": "AI áp dụng thói quen RFC 3966 quốc tế (+84) và kỳ vọng 200 OK, trái trực tiếp với đặc tả SRS FR-04 quy định SĐT hợp lệ phải 'bắt đầu bằng số 0, từ 10–11 chữ số' (ISTQB FL §4.2.1 Equivalence Partitioning & §4.2.2 BVA).",
        "sv_edit": [
            ("Sửa API1-TC07: đổi ", False),
            ("expected_status từ 200 -> 400 và expected_schema từ message -> error", True),
            (" vì +84 vi phạm quy tắc bắt đầu bằng 0; bổ sung ", False),
            ("API1-EXT06 kiểm thử tiêm ký tự điều khiển CRLF vào phone", True),
            (".", False),
        ],
    },
    {
        "num": 3,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:30 07/12/2026",
        "prompt": 'Bước 2–3 (API 1 — PUT /api/users/me): Sinh các test case State/Persistence, Security (SEC-01..SEC-07: JWT, role escalation, SQLi, XSS) và Schema Validation (đạt >= 35 TCs).',
        "output": 'API1-TC19 (Repeated identical PUT): Expected 204 No Content.\nAPI1-TC26 (SEC-06): Body {"role":"admin"} -> Expected 403.\nAPI1-TC18 (Persistence): PUT 200 OK (không có bước gọi GET kiểm chứng DB).',
        "verdict": "INCOMPLETE",
        "reason": "AI đoán sai HTTP 204 (EShop trả 200 OK), thiếu bước đọc lại DB để chứng minh persistence/security (ISTQB FL §4.2.4 State Transition; OWASP API3:2023 BOPLA/Mass Assignment), và bỏ sót lỗi rò mật khẩu plaintext (SEC-01) cùng ghi đè NULL khi thiếu trường.",
        "sv_edit": [
            ("Sửa TC19 từ ", False),
            ("204 -> 200 OK", True),
            ("; thêm ", False),
            ("follow-up GET /api/users/me cho 10 ca INCOMPLETE", True),
            ("; bổ sung 6 Human Extensions: ", False),
            ("API1-EXT01 (chuỗi PUT role='admin' -> Re-login kiểm chứng BUG-01), API1-EXT02 (bắt lộ password plaintext BUG-02), API1-EXT03 (partial PUT ghi đè NULL BUG-04), EXT04 (JWT alg:none), EXT05", True),
            (".", False),
        ],
    },
    {
        "num": 4,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:36 07/12/2026",
        "prompt": 'Bước 1–2 (API 2 — PUT /api/orders/:id/cancel): Sinh test case máy trạng thái FR-10 (pending, confirmed, shipping, delivered, canceled) từ api_specification.md.',
        "output": 'API2-TC03 (Shipping State Cancelation):\nPrecondition: Order status = "shipping"\nRequest: PUT /api/orders/{{order_id}}/cancel\nExpected: HTTP 200 OK ("Cancel succeeds because api_specification.md states khi đơn hàng chưa giao")',
        "verdict": "INVALID",
        "reason": "AI bị đánh lừa bởi câu chữ mơ hồ trong api_specification.md ('chưa giao') nên kỳ vọng sai 200 OK, che giấu hoàn toàn lỗi thật BUG-06 tại server.js:329. SRS FR-10 quy định rõ user KHÔNG được tự hủy khi đơn ở trạng thái shipping (ISTQB FL §4.2.4 State Transition Testing).",
        "sv_edit": [
            ("Sửa API2-TC03: đổi ", False),
            ("expected_status từ 200 -> 400 và expected_schema -> error", True),
            ("; bổ sung ", False),
            ("API2-EXT01 dựng chuỗi đầy đủ pending -> confirmed -> shipping -> user cancel + đọc lại GET /api/orders/:id khẳng định DB phải giữ nguyên 'shipping'", True),
            (" (bắt trúng BUG-06).", False),
        ],
    },
    {
        "num": 5,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:38 07/12/2026",
        "prompt": 'Bước 3–4 (API 2 — PUT /api/orders/:id/cancel): Sinh test case domain partition trên :id, IDOR, SQL Injection, và Schema Validation (đạt >= 35 TCs).',
        "output": 'API2-TC08 (Duplicate cancel): Expected 409 Conflict.\nAPI2-TC36 (Method DELETE): Expected 405 Method Not Allowed + JSON error.\nAPI2-TC25 (IDOR User B): Expected 404 (chỉ check status, không check DB User A).',
        "verdict": "INCOMPLETE",
        "reason": "AI suy đoán mã REST 409/405 không khớp cài đặt Express/EShop (400 và 404), thiếu bước verify trạng thái đơn sau IDOR (ISTQB FL §4.2.2 BVA; OWASP API1:2023 BOLA/IDOR), và bỏ sót lỗ hổng liên API trên GET /api/orders/:id và chuyển trạng thái cuối canceled -> delivered.",
        "sv_edit": [
            ("Sửa ", False),
            ("TC08 (409 -> 400), TC36 (405 -> [404, 405])", True),
            ("; thêm ", False),
            ("setup trạng thái tự động + GET /api/orders/:id cho 7 ca INCOMPLETE", True),
            ("; mở rộng ", False),
            ("API2-EXT02 (phát hiện GET /api/orders/:id không có JWT -> BUG-07), API2-EXT03 (phát hiện canceled -> delivered bất hợp lệ -> BUG-08), EXT04..06", True),
            (".", False),
        ],
    },
    {
        "num": 6,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:44 07/12/2026",
        "prompt": 'Bước 1 (API 3 — POST /api/products): Sinh test case Domain Partitions & BVA cho name, price, description, imageUrl, category_id theo FR-15.',
        "output": 'API3-TC01 (Happy Path): Expected 201 Created.\nAPI3-TC09 (BVA price = 0): Body {"name":"Free Gift Item","price":0,"category_id":3} -> Expected 200 OK ("Allow price = 0 for free promotional products").',
        "verdict": "INVALID",
        "reason": "AI tự bịa ngoại lệ 'sản phẩm khuyến mãi miễn phí' cho price = 0, vi phạm trực tiếp SRS FR-15 ('Giá: bắt buộc, phải là số dương > 0'); đồng thời áp cứng HTTP 201 sai với quy ước 200 OK của EShop (ISTQB FL §4.2.2 Boundary Value Analysis; RFC 9110).",
        "sv_edit": [
            ("Sửa API3-TC09: đổi ", False),
            ("expected_status từ 200 -> 400 và expected_schema -> error", True),
            (" (bắt trúng BUG-10); sửa API3-TC01 về ", False),
            ("200 OK theo quy ước EShop", True),
            (" (và ghi khuyến nghị nâng cấp REST 201 vào báo cáo).", False),
        ],
    },
    {
        "num": 7,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:46 07/12/2026",
        "prompt": 'Bước 2–4 (API 3 — POST /api/products): Sinh test case Persistence, Security (FR-12, SEC-02..05: thiếu JWT, user thường, SQLi, XSS) và Schema Validation (đạt >= 35 TCs).',
        "output": 'API3-TC26 (No JWT -> 401), API3-TC27 (User JWT -> 403), API3-TC22 (Created readable -> 200 OK, thiếu bước GET), API3-TC36 (Malformed JSON -> 400, không check Content-Type JSON).',
        "verdict": "INCOMPLETE",
        "reason": "Thiếu kiểm chứng đọc lại GET /api/products/:id & Content-Type JSON (Express rò HTML SyntaxError); chỉ kiểm tra đơn lẻ POST nên bỏ sót quyền DELETE không bảo vệ (OWASP API5:2023 BFLA), lỗi ép price thành string khi ID chẵn, và SQLi ở GET /api/products?search= (CWE-89).",
        "sv_edit": [
            ("Bổ sung ", False),
            ("follow-up GET /api/products/:id & ?search= cho 6 ca INCOMPLETE + assert Content-Type JSON", True),
            ("; mở rộng 6 Human Extensions: ", False),
            ("API3-EXT01 (Catalog Poisoning), EXT02 (user thường DELETE /api/products/:id -> BUG-09), EXT03 (even-ID price string -> BUG-11), EXT04 (price='100000'), EXT05 (SQLi ?search=' -> BUG-12), EXT06 (category_id=0)", True),
            (".", False),
        ],
    },
    {
        "num": 8,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:50 07/12/2026",
        "prompt": 'Viết script build_postman_collection.py sinh 3 Postman Collections (Full 126 TCs, CI Baseline 74 TCs, DDT 3 CSVs), Environments Local/CI, Pre-request gắn X-Student-Id: 23120321 và JSON Schema Ajv; chạy Newman trên localhost:3000.',
        "output": 'Sinh thành công 23120321_EShop_HW06*.postman_collection.json & chạy Newman:\nCI Baseline: 74/74 PASS (338/338 assertions, 0 failed).\nFull Suite: 74 PASS / 52 FAIL (207 requests, 552 assertions, 105 failed — 100% khớp 12 bugs thật).',
        "verdict": "VALID",
        "reason": "Collection chuẩn Postman v2.1, dùng Ajv JSON Schema (JSON Schema Draft-07), gắn đúng X-Student-Id: 23120321 trên mọi request, và không có false-positive (ISTQB FL §6.1 Test Automation).",
        "sv_edit": [
            ("Giữ nguyên logic collection; SV kiểm tra ảnh chụp console phát hiện lỗi mã hóa ANSI/UTF-16 của PowerShell nên ", False),
            ("chạy lại Newman với cờ --color off --disable-unicode xuất UTF-8 sạch", True),
            (" cho ảnh prerequest_x_student_id_console.png.", False),
        ],
    },
    {
        "num": 9,
        "tool": "Gemini (Antigravity CLI)",
        "time": "11:55 07/12/2026",
        "prompt": 'Viết GitHub Actions workflow (.github/workflows/hw06-api-tests.yml) khởi chạy EShop backend trên 127.0.0.1:3000, chạy Newman CI Suite, upload HTML artifact, và tạo 2 commit mẫu (1 pass toàn bộ, 1 fail đúng 1 test case).',
        "output": 'Workflow .github/workflows/hw06-api-tests.yml chạy trên ubuntu-latest + Node 22 + cron monitor hằng ngày:\n- Commit cc130c6 -> Run #47751370310: Success (74/74 PASS).\n- Commit fb1f3c6 -> Run #47751660296: Failure (1 test fail SEC-06).',
        "verdict": "VALID",
        "reason": "Pipeline chạy thực tế thành công cả 2 trạng thái xanh/đỏ trên GitHub Actions, upload đầy đủ artifact report ngay cả khi fail (if: always()), đáp ứng đầy đủ yêu cầu CI/CD mục 6 (ISTQB FL §6.1 Continuous Integration).",
        "sv_edit": [
            ("Giữ nguyên workflow; SV kiểm tra trực tiếp 2 trang Actions run, chụp ảnh minh chứng cicd_pass_run.png & cicd_fail_run.png và ", False),
            ("khôi phục nhánh main về baseline xanh (commit 62808af)", True),
            (".", False),
        ],
    },
    {
        "num": 10,
        "tool": "Gemini (Antigravity CLI)",
        "time": "12:00 07/12/2026",
        "prompt": 'Thiết kế Agent Skill tái sử dụng api-test-generator-agent (SKILL.md, pseudocode.py, generate_api_tests.py) nhận OpenAPI spec -> sinh >= 35 TCs + Postman JSON cho 1 API; không tự vẽ ảnh sơ đồ kiến trúc (Anti-AI-Cheat).',
        "output": 'CLI generate_api_tests.py chạy thử với --endpoint "POST /api/products" sinh tự động 44 test cases, audit_checklist.md, và generated_collection.postman_collection.json.',
        "verdict": "INCOMPLETE",
        "reason": "Bản nháp đầu của skill chỉ tập trung sinh test case và Postman JSON, chưa có cơ chế ép người dùng kiểm duyệt các vùng điểm mù AI và cần tuân thủ ràng buộc Anti-AI-Cheat mục 7 & 11 về sơ đồ kiến trúc (Bloom-AI G9.5 Create).",
        "sv_edit": [
            ("Bổ sung ", False),
            ("Stage 4 Human-in-the-Loop Audit Gate & danh sách 5 Blind-Spot Checks trong audit_checklist.md", True),
            ("; SV ", False),
            ("tự tùy chỉnh & xuất ảnh generator_architecture.png, đồng thời tự quay video demo YouTube (https://youtu.be/4Q40eyt6hZk)", True),
            (".", False),
        ],
    },
]

CONCLUSION_TEXT = (
    "Qua quá trình audit 10 artifacts (108 test cases), AI mạnh ở tốc độ chuẩn hóa cấu trúc: "
    "sinh nhanh phân hoạch miền giá trị cơ bản, kiểm thử bảo mật đơn lẻ (thiếu JWT, SQLi/XSS), "
    "chuyển đổi OpenAPI và viết script Postman/Newman/CI-CD. Tuy nhiên, AI hay sai khi gặp đặc "
    "tả mơ hồ (nhầm luật hủy đơn shipping FR-10), tự áp đặt chuẩn ngoài trái SRS (SĐT +84, "
    "price=0, mã 201/204/409), và bỏ sót lỗi đa bước hoặc liên API (leo thang quyền re-login, "
    "lộ password plaintext, ghi đè NULL, IDOR/SQLi ở endpoint đi kèm). Khuyến nghị: dùng AI theo "
    "từng bước để tăng tốc bản nháp, nhưng bắt buộc kiểm duyệt chặt theo SRS và tự mở rộng kiểm "
    "thử liên API."
)

DISCLOSURE_TEXT = (
    'I use AI tools for the following tasks, bao gồm: Bộ test case ban đầu (108 test cases cho 3 APIs), '
    'bản nháp OpenAPI 3.0, các script sinh Postman Collection/Excel/CI-CD và khung Agent Skill này '
    'được sinh phiên bản đầu bởi Gemini (Antigravity CLI); tôi đã rà soát toàn bộ 108 test cases '
    '(78 VALID, 7 INVALID, 23 INCOMPLETE) và chỉnh sửa các kỳ vọng sai SRS (API1-TC07, TC19; '
    'API2-TC03, TC08, TC36; API3-TC01, TC09) cùng 23 ca thiếu bước kiểm chứng DB, bổ sung 18 edge '
    'cases nâng cao (6 ca/API phát hiện 7 lỗi AI bỏ sót: BUG-02, BUG-04, BUG-06, BUG-07, BUG-08, '
    'BUG-11, BUG-12); phần phân tích phê bình, quyết định thiết kế sơ đồ kiến trúc '
    '(generator_architecture.png), chạy thực nghiệm và quay video demo '
    '(https://youtu.be/4Q40eyt6hZk) do tôi tự thực hiện. AI Audit Report chi tiết đính kèm ở Phụ '
    'lục A. Tôi cam đoan không dùng AI để sinh bất kỳ artifact nào thuộc danh mục bị cấm.'
)


def set_cell_text(cell, text, bold=False, font_size=9.5, color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(font_size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def set_cell_highlighted_runs(cell, parts, font_size=9.5):
    cell.text = ""
    p = cell.paragraphs[0]
    for text, is_hl in parts:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(font_size)
        if is_hl:
            run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            run.bold = True


def build_docx():
    doc = docx.Document(TEMPLATE_DOCX)

    # Table 0: Student Information
    t0 = doc.tables[0]
    set_cell_text(t0.rows[1].cells[1], STUDENT_INFO["name_upper"], bold=True)
    set_cell_text(t0.rows[2].cells[1], STUDENT_INFO["mssv"], bold=True)
    set_cell_text(t0.rows[3].cells[1], STUDENT_INFO["class_cohort"])
    set_cell_text(t0.rows[4].cells[1], STUDENT_INFO["hw_code"])
    set_cell_text(t0.rows[5].cells[1], STUDENT_INFO["date_range"])
    set_cell_text(t0.rows[6].cells[1], STUDENT_INFO["ai_tools"])
    set_cell_text(t0.rows[7].cells[1], STUDENT_INFO["used_ai_checkbox"], bold=True)

    # Table 1: Audit table — remove italic sample rows (R[1] & R[2]) per instructions
    t1 = doc.tables[1]
    for row_idx in [2, 1]:
        tr = t1.rows[row_idx]._tr
        t1._tbl.remove(tr)

    # Repeat header row on each page and prevent individual artifact rows from splitting mid-row
    from docx.oxml import OxmlElement
    hdr_trPr = t1.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement("w:tblHeader"))

    # Now R[1]..R[10] correspond to Artifact #1..#10
    verdict_colors = {
        "VALID": (0x1B, 0x5E, 0x20),
        "INVALID": (0xB7, 0x1C, 0x1C),
        "INCOMPLETE": (0xE6, 0x51, 0x00),
    }
    for idx, art in enumerate(ARTIFACTS, start=1):
        row = t1.rows[idx]
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        col1 = f"Artifact #{art['num']}\nTool: {art['tool']}\nThời gian: {art['time']}\nPrompt: \"{art['prompt']}\""
        set_cell_text(row.cells[0], col1, font_size=8.5)
        set_cell_text(row.cells[1], art["output"], font_size=8.5)
        set_cell_text(row.cells[2], art["verdict"], bold=True, font_size=7.5, color=verdict_colors[art["verdict"]])
        set_cell_text(row.cells[3], art["reason"], font_size=8.5)
        set_cell_highlighted_runs(row.cells[4], art["sv_edit"], font_size=8.5)

    # Table 2: Accuracy Summary
    total = len(ARTIFACTS)
    n_valid = sum(1 for a in ARTIFACTS if a["verdict"] == "VALID")
    n_invalid = sum(1 for a in ARTIFACTS if a["verdict"] == "INVALID")
    n_incomp = sum(1 for a in ARTIFACTS if a["verdict"] == "INCOMPLETE")

    t2 = doc.tables[2]
    set_cell_text(t2.rows[1].cells[1], f"{total} artifacts (chi tiết 108 TCs)", bold=True)
    set_cell_text(t2.rows[1].cells[2], "100%", bold=True)
    set_cell_text(t2.rows[2].cells[1], f"{n_valid} (78/108 TCs)")
    set_cell_text(t2.rows[2].cells[2], f"{n_valid*100/total:.1f}% (72.2% TCs)")
    set_cell_text(t2.rows[3].cells[1], f"{n_invalid} (7/108 TCs)")
    set_cell_text(t2.rows[3].cells[2], f"{n_invalid*100/total:.1f}% (6.5% TCs)")
    set_cell_text(t2.rows[4].cells[1], f"{n_incomp} (23/108 TCs)")
    set_cell_text(t2.rows[4].cells[2], f"{n_incomp*100/total:.1f}% (21.3% TCs)")

    # Section 5: Conclusion (replace blank underline lines P[20]..P[25])
    wc = len(CONCLUSION_TEXT.split())
    print(f"[CHECK] Section 5 conclusion word count: {wc} words (target 80-150)")
    assert 80 <= wc <= 150, f"Conclusion word count {wc} outside [80, 150]"
    doc.paragraphs[20].text = CONCLUSION_TEXT
    for r in doc.paragraphs[20].runs:
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
    for pi in range(21, 26):
        doc.paragraphs[pi].text = ""

    # Section 6: Mandatory Disclosure (P[27])
    doc.paragraphs[27].text = f'"{DISCLOSURE_TEXT}"'
    for r in doc.paragraphs[27].runs:
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
        r.italic = True

    # Table 3: Signature Table
    t3 = doc.tables[3]
    set_cell_text(t3.rows[0].cells[1], STUDENT_INFO["name_upper"], bold=True)
    set_cell_text(t3.rows[1].cells[1], STUDENT_INFO["mssv"], bold=True)
    set_cell_text(t3.rows[2].cells[1], STUDENT_INFO["class_cohort"])
    set_cell_text(t3.rows[4].cells[1], STUDENT_INFO["lecturers"])
    set_cell_text(t3.rows[5].cells[1], STUDENT_INFO["date_sign"])
    set_cell_text(t3.rows[6].cells[1], STUDENT_INFO["name_normal"], bold=True)

    doc.save(OUT_DOCX)
    print(f"[SAVED DOCX] {OUT_DOCX} ({os.path.getsize(OUT_DOCX)} bytes)")


def build_md():
    total = len(ARTIFACTS)
    n_valid = sum(1 for a in ARTIFACTS if a["verdict"] == "VALID")
    n_invalid = sum(1 for a in ARTIFACTS if a["verdict"] == "INVALID")
    n_incomp = sum(1 for a in ARTIFACTS if a["verdict"] == "INCOMPLETE")

    lines = [
        "**Khoa Công nghệ Thông tin (FIT) – Trường Đại học Khoa học Tự nhiên (HCMUS)**  ",
        "**CS423 / CSC13003 – Kiểm chứng Phần mềm (AI-augmented · 2026)**  ",
        "`CHÍNH SÁCH AI · BIỂU MẪU — 2026 v1.0`",
        "",
        "# AI Audit Report — Mẫu 5 mục cho mỗi Artifact",
        "",
        "> *Phụ lục bắt buộc đính kèm cho mọi bài tập có dùng AI (HW#01–HW#06, Seminar).*  ",
        "> *Tài liệu được biên soạn lại từ Med Kharbach, PhD (2026) — Mẫu Chính sách Sử dụng AI cho Giáo dục Đại học (CC BY-NC-SA 4.0), điều chỉnh bởi FIT@HCMUS cho môn CS423 / CSC13003 Kiểm chứng Phần mềm.*",
        "",
        "## 1. Thông tin Sinh viên",
        "",
        "| Mục | Giá trị |",
        "| :--- | :--- |",
        f"| **Họ tên sinh viên (in hoa):** | **{STUDENT_INFO['name_upper']}** |",
        f"| **MSSV:** | **{STUDENT_INFO['mssv']}** |",
        f"| **Lớp / Khoá:** | {STUDENT_INFO['class_cohort']} |",
        f"| **Mã bài tập (ví dụ HW#00, HW#02):** | {STUDENT_INFO['hw_code']} |",
        f"| **Ngày làm bài:** | {STUDENT_INFO['date_range']} |",
        f"| **Công cụ AI đã dùng:** | {STUDENT_INFO['ai_tools']} |",
        f"| **Có dùng công cụ AI không:** | **{STUDENT_INFO['used_ai_checkbox']}** |",
        "",
        "## 2. Hướng dẫn (đã tuân thủ khi điền)",
        "- Thêm 1 hàng cho mỗi artifact AI sinh (`OpenAPI spec`, `test cases`, `Postman/Newman scripts`, `CI/CD workflow`, `Agent Skill`).",
        "- Dán nguyên văn prompt — KHÔNG paraphrase; trích nguyên văn output AI.",
        "- Gắn nhãn `VALID` / `INVALID` / `INCOMPLETE`; lý do dẫn chiếu ISTQB Foundation Level, RFC hoặc OWASP API Top 10.",
        "- Hiển thị bản SV sửa với phần thay đổi được tô sáng (<mark>màu vàng</mark>). Hàng mẫu in nghiêng đã được thay thế hoàn toàn.",
        "",
        "## 3. Bảng Audit — 1 hàng / artifact",
        "",
        "| (1) Prompt + Công cụ | (2) Output AI | (3) Verdict | (4) Lý do (ISTQB) | (5) Bản SV sửa |",
        "| :--- | :--- | :---: | :--- | :--- |",
    ]

    for art in ARTIFACTS:
        c1 = f"**Artifact #{art['num']}**<br>**Tool:** {art['tool']}<br>**Thời gian:** {art['time']}<br>**Prompt:** \"{art['prompt']}\""
        c2 = art["output"].replace("\n", "<br>").replace("|", "\\|")
        c3 = f"**{art['verdict']}**"
        c4 = art["reason"].replace("|", "\\|")
        c5 = "".join(f"<mark>**{t}**</mark>" if hl else t for t, hl in art["sv_edit"]).replace("|", "\\|")
        lines.append(f"| {c1} | {c2} | {c3} | {c4} | {c5} |")

    lines.extend([
        "",
        "## 4. Tổng kết Độ chính xác AI",
        "",
        "Tổng hợp verdict từ Mục 3 (và đối chiếu chi tiết 108 test cases đã audit trong 3 file JSON/Excel):",
        "",
        "| Chỉ số | Số lượng | Tỉ lệ |",
        "| :--- | :---: | :---: |",
        f"| **Tổng artifact AI sinh đã audit** | **{total} artifacts** *(108 TCs)* | **100%** |",
        f"| **VALID** (đúng, dùng nguyên) | {n_valid} *(78/108 TCs)* | {n_valid*100/total:.1f}% *(72.2% TCs)* |",
        f"| **INVALID** (sai; loại bỏ / sửa kỳ vọng) | {n_invalid} *(7/108 TCs)* | {n_invalid*100/total:.1f}% *(6.5% TCs)* |",
        f"| **INCOMPLETE** (chấp nhận sau khi sửa) | {n_incomp} *(23/108 TCs)* | {n_incomp*100/total:.1f}% *(21.3% TCs)* |",
        "",
        "## 5. Kết luận — Khi nào nên / không nên dùng AI?",
        "",
        CONCLUSION_TEXT,
        "",
        "## 6. Mandatory Disclosure (dán nguyên văn)",
        "",
        f'> "{DISCLOSURE_TEXT}"',
        "",
        "## Chữ ký",
        "",
        "| Mục | Giá trị |",
        "| :--- | :--- |",
        f"| **Họ tên sinh viên (in hoa):** | **{STUDENT_INFO['name_upper']}** |",
        f"| **MSSV:** | **{STUDENT_INFO['mssv']}** |",
        f"| **Lớp / Khoá:** | {STUDENT_INFO['class_cohort']} |",
        "| **Môn học:** | CS423 / CSC13003 – Kiểm chứng Phần mềm |",
        f"| **Giảng viên:** | {STUDENT_INFO['lecturers']} |",
        f"| **Ngày:** | {STUDENT_INFO['date_sign']} |",
        f"| **Chữ ký:** | *{STUDENT_INFO['name_normal']}* |",
        "",
        "## Tham khảo",
        "- Kharbach, M. (2026). *AI Use Policy Templates for Higher Education*. CC BY-NC-SA 4.0.",
        "- *ISTQB Foundation Level Syllabus* (latest version).",
        "- Hardman, P. (2025). *A Post-AI Learning Taxonomy*.",
        "- Fuster Rabella, M. (2025). *OECD Education Working Paper No. 338*.",
        "- Perkins, M., Roe, J., & Furze, L. (2025). *AI Assessment Scale*.",
        "- Anthropic (2025). *Building reliable AI test agents* — engineering blog.",
        "- DeepEval & Promptfoo documentation — testing frameworks for LLM systems.",
    ])

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[SAVED MD]   {OUT_MD} ({os.path.getsize(OUT_MD)} bytes)")


def export_docx_to_pdf_if_word_available():
    ps_script = f"""
    try {{
      $word = New-Object -ComObject Word.Application
      $word.Visible = $false
      $doc = $word.Documents.Open("{OUT_DOCX}")
      $doc.SaveAs([ref]"{OUT_PDF}", [ref]17)
      $doc.Close()
      $word.Quit()
      Write-Host "WORD_PDF_OK"
    }} catch {{
      Write-Host "WORD_UNAVAILABLE: $($_.Exception.Message)"
    }}
    """
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True)
    print(res.stdout.strip())
    return "WORD_PDF_OK" in res.stdout


if __name__ == "__main__":
    build_docx()
    build_md()
    if export_docx_to_pdf_if_word_available():
        print(f"[SAVED PDF via MS Word from official template] {OUT_PDF} ({os.path.getsize(OUT_PDF)} bytes)")
    else:
        print("[INFO] MS Word COM unavailable; will render AI_Audit_Report.pdf via Edge headless with FIT@HCMUS styling.")
