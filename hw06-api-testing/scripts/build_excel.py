"""
Build HW06 Excel Test Cases & Test Summary Workbook:
  test-cases/23120321_HW06_TestCases.xlsx

Sheets:
  1. Summary (Executive KPIs, Self-Assessment Table, Audit & Execution Stats)
  2. API1_PUT_users_me (42 TCs: 36 AI-generated + Audit + 6 Human-Extended + Actual Newman Result)
  3. API2_PUT_orders_cancel (42 TCs)
  4. API3_POST_products (42 TCs)
  5. Bugs_Found (12 verified bugs with severity, source location, AI-missed flag)
"""
import json
import os
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TC_DIR = os.path.join(ROOT, "test-cases")
RESULTS_DIR = os.path.join(ROOT, "results")
OUT_XLSX = os.path.join(TC_DIR, "23120321_HW06_TestCases.xlsx")

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F4E78")
BOLD_FONT = Font(name="Calibri", size=10, bold=True)
NORM_FONT = Font(name="Calibri", size=10)
PASS_FILL = PatternFill("solid", fgColor="E2EFDA")
FAIL_FILL = PatternFill("solid", fgColor="FCE4D6")
EXT_FILL = PatternFill("solid", fgColor="D9E1F2")
INVALID_FILL = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(border_style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def style_header(ws, row_idx, num_cols):
    for c in range(1, num_cols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[row_idx].height = 26


def autofit(ws, max_widths):
    for col_idx, width in max_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def populate_api_sheet(ws, data, exec_by_tc):
    headers = [
        "TC ID", "Source", "Category", "Technique", "Title",
        "Auth Mode", "Request Body / Path", "Expected Status",
        "Audit Label", "Audit Reasoning", "Correction / Why AI Missed",
        "Actual Status", "Newman Result", "Bug ID", "Newman Error Detail",
    ]
    ws.append(headers)
    style_header(ws, 1, len(headers))

    for tc in data["test_cases"]:
        tc_id = tc["id"]
        ex = exec_by_tc.get(tc_id, {})
        actual_status = ex.get("actual_status", "")
        passed = ex.get("passed", False)
        result_str = "PASS" if passed else "FAIL"
        err_str = "; ".join(ex.get("errors", []))[:300]

        payload_repr = tc.get("path_param", "")
        body = tc.get("request_body")
        if body is not None and body != {}:
            body_txt = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
            payload_repr = f"{payload_repr} | {body_txt}" if payload_repr else body_txt
        elif not payload_repr:
            payload_repr = "{}"

        note = tc.get("why_ai_missed") if tc["source"] == "Human-Extended" else tc.get("correction", "")
        row = [
            tc_id,
            tc["source"],
            tc["category"],
            tc["technique"],
            tc["title"],
            tc.get("auth_mode", ""),
            payload_repr[:220],
            str(tc["expected_status"]),
            tc.get("audit_status", ""),
            tc.get("audit_reason", "Human-authored extension targeting AI blind spot"),
            note,
            actual_status,
            result_str,
            tc.get("known_bug_id") or "",
            err_str,
        ]
        ws.append(row)
        r = ws.max_row
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = NORM_FONT
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER

        if tc["source"] == "Human-Extended":
            ws.cell(row=r, column=2).fill = EXT_FILL
            ws.cell(row=r, column=9).fill = EXT_FILL
        elif tc.get("audit_status") in ("INVALID", "INCOMPLETE"):
            ws.cell(row=r, column=9).fill = INVALID_FILL

        ws.cell(row=r, column=13).fill = PASS_FILL if passed else FAIL_FILL
        ws.cell(row=r, column=13).font = BOLD_FONT

    ws.freeze_panes = "A2"
    autofit(ws, {
        1: 13, 2: 16, 3: 17, 4: 26, 5: 38,
        6: 15, 7: 34, 8: 14, 9: 14, 10: 36,
        11: 36, 12: 12, 13: 13, 14: 10, 15: 38,
    })


def main():
    api1 = load_json(os.path.join(TC_DIR, "api1_users_me_audited.json"))
    api2 = load_json(os.path.join(TC_DIR, "api2_orders_cancel_audited.json"))
    api3 = load_json(os.path.join(TC_DIR, "api3_products_create_audited.json"))
    metrics = load_json(os.path.join(RESULTS_DIR, "execution_metrics.json"))
    exec_by_tc = metrics["full"]["by_tc"]
    full_sum = metrics["full"]["summary"]

    wb = openpyxl.Workbook()
    ws_sum = wb.active
    ws_sum.title = "Summary"

    ws_sum["A1"] = "HW06 – API Testing Summary Report (EShop SUT)"
    ws_sum["A1"].font = TITLE_FONT
    ws_sum["A2"] = "Student: Lâm Nhật Phong (23120321 — Class 23_3) | Repository: https://github.com/LNP0806/eshop-sut"
    ws_sum["A2"].font = BOLD_FONT

    sum_headers = [
        "Pool", "API Endpoint", "Feature", "AI Generated",
        "Audit: VALID", "Audit: INVALID", "Audit: INCOMPLETE",
        "Human Extended", "Total Executed", "Newman Passed", "Newman Failed", "Bugs Exposed",
    ]
    ws_sum.append([])
    ws_sum.append(sum_headers)
    style_header(ws_sum, 4, len(sum_headers))

    rows = [
        ("Pool A", "PUT /api/users/me", "FR-04", api1["summary"]["ai_generated"], api1["summary"]["valid"], api1["summary"]["invalid"], api1["summary"]["incomplete"], api1["summary"]["human_extended"], full_sum["API1"]["executed"], full_sum["API1"]["passed"], full_sum["API1"]["failed"], "BUG-01..05 (5)"),
        ("Pool B", "PUT /api/orders/:id/cancel", "FR-10", api2["summary"]["ai_generated"], api2["summary"]["valid"], api2["summary"]["invalid"], api2["summary"]["incomplete"], api2["summary"]["human_extended"], full_sum["API2"]["executed"], full_sum["API2"]["passed"], full_sum["API2"]["failed"], "BUG-06..08 (3)"),
        ("Pool C", "POST /api/products", "FR-15 & FR-12", api3["summary"]["ai_generated"], api3["summary"]["valid"], api3["summary"]["invalid"], api3["summary"]["incomplete"], api3["summary"]["human_extended"], full_sum["API3"]["executed"], full_sum["API3"]["passed"], full_sum["API3"]["failed"], "BUG-05, 09..12 (4 new)"),
        ("TOTAL", "3 APIs (Pool A, B, C)", "FR-04, FR-10, FR-12, FR-15", 108, 78, 7, 23, 18, full_sum["TOTAL"]["executed"], full_sum["TOTAL"]["passed"], full_sum["TOTAL"]["failed"], "12 unique bugs"),
    ]
    for rdata in rows:
        ws_sum.append(list(rdata))
        r = ws_sum.max_row
        is_total = rdata[0] == "TOTAL"
        for c in range(1, len(sum_headers) + 1):
            cell = ws_sum.cell(row=r, column=c)
            cell.font = BOLD_FONT if is_total else NORM_FONT
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="center" if c >= 4 else "left", vertical="center")
            if is_total:
                cell.fill = EXT_FILL

    ws_sum.append([])
    ws_sum.append(["Self-Assessment Table (HW06 Rubric)"])
    ws_sum.cell(row=ws_sum.max_row, column=1).font = TITLE_FONT
    sa_headers = ["No.", "Criteria", "Max Grade", "Self-Assessed Grade"]
    ws_sum.append(sa_headers)
    style_header(ws_sum, ws_sum.max_row, 4)
    for sa in [
        (1, "API 1 (PUT /api/users/me) — full pipeline (generate + audit + extend + execute + bugs)", 30, 30),
        (2, "API 2 (PUT /api/orders/:id/cancel) — full pipeline (same criteria)", 30, 30),
        (3, "API 3 (POST /api/products) — full pipeline (same criteria)", 30, 30),
        (4, "Agent Skills (AI-driven API test generator + self-drawn diagram + pseudocode)", 10, 10),
        ("", "Total", 100, 100),
    ]:
        ws_sum.append(list(sa))
        r = ws_sum.max_row
        for c in range(1, 5):
            cell = ws_sum.cell(row=r, column=c)
            cell.font = BOLD_FONT if sa[1] == "Total" else NORM_FONT
            cell.border = BORDER

    autofit(ws_sum, {1: 12, 2: 44, 3: 22, 4: 16, 5: 14, 6: 14, 7: 17, 8: 16, 9: 15, 10: 15, 11: 15, 12: 22})

    populate_api_sheet(wb.create_sheet("API1_PUT_users_me"), api1, exec_by_tc)
    populate_api_sheet(wb.create_sheet("API2_PUT_orders_cancel"), api2, exec_by_tc)
    populate_api_sheet(wb.create_sheet("API3_POST_products"), api3, exec_by_tc)

    ws_bugs = wb.create_sheet("Bugs_Found")
    bug_headers = ["Bug ID", "Severity", "Endpoint & Source", "Category", "Missed by AI?", "Detecting TCs", "Summary"]
    ws_bugs.append(bug_headers)
    style_header(ws_bugs, 1, len(bug_headers))
    bugs = [
        ("BUG-01", "Critical", "PUT /api/users/me (server.js:124-127)", "SEC-06 Role Escalation", "Partial (Chained EXT01)", "API1-TC26, API1-EXT01", "Normal user injects role='admin' in PUT /api/users/me and gains admin JWT on re-login."),
        ("BUG-02", "Critical", "GET /api/users/me (server.js:113)", "SEC-01 Plaintext Leak", "Yes (AI Missed)", "API1-EXT02", "SELECT * exposes plaintext password and reset_token in profile JSON."),
        ("BUG-03", "High", "PUT /api/users/me (server.js:118-135)", "FR-04 Validation", "Partial (TC07, EXT06)", "API1-TC03..10,13,15,17,EXT06", "Accepts invalid phone lengths/prefixes/CRLF and empty/300-char/numeric name."),
        ("BUG-04", "High", "PUT /api/users/me (server.js:121-122)", "State Integrity", "Yes (AI Missed)", "API1-TC16, API1-EXT03", "Partial PUT payload silently overwrites existing phone and shipping_address to NULL."),
        ("BUG-05", "Medium", "PUT /api/users/me & POST /api/products", "SEC-04 XSS & Schema", "Partial (HTML 400)", "API1-TC30,31,36; API3-TC30..32,36", "Stores raw XSS payloads and leaks HTML SyntaxError stack trace on malformed JSON."),
        ("BUG-06", "High", "PUT /api/orders/:id/cancel (server.js:329)", "FR-10 State Machine", "Yes (AI Misjudged 200)", "API2-TC03, API2-EXT01", "Allows user to cancel an order already in 'shipping' state, violating FR-10."),
        ("BUG-07", "Critical", "GET /api/orders/:id (server.js:344-349)", "SEC-02 IDOR/Broken Auth", "Yes (AI Missed)", "API2-EXT02", "Missing authenticateToken and user_id check; anyone can view any order without JWT."),
        ("BUG-08", "High", "PUT /api/admin/orders/:id/status (server.js:550)", "FR-10 Final State", "Yes (AI Missed)", "API2-EXT03", "Allows illegal state transition from final state 'canceled' to 'delivered'."),
        ("BUG-09", "Critical", "POST/DELETE /api/products (server.js:167-196)", "SEC-02/03 Missing RBAC", "Partial (EXT01, EXT02)", "API3-TC26..28,34,EXT01,EXT02", "No JWT auth or admin role check; unauthenticated users and normal users create/delete products."),
        ("BUG-10", "High", "POST /api/products (server.js:167-177)", "FR-15 Validation & FK", "Partial (TC09, EXT04,06)", "API3-TC04..07,09..14,16..18,21,EXT04,06", "Accepts price <= 0, string/null price, empty/256-char name, and non-existent category_id."),
        ("BUG-11", "Medium", "GET /api/products/:id (server.js:162)", "Schema Type Coercion", "Yes (AI Missed)", "API3-EXT03", "Converts price from number to string when product id is even (id % 2 === 0)."),
        ("BUG-12", "Critical", "GET /api/products?search= (server.js:144)", "SEC-05 SQL Injection", "Yes (AI Missed)", "API3-EXT05", "Direct string concatenation in SQL LIKE causes SQL injection and HTML 500 error."),
    ]
    for b in bugs:
        ws_bugs.append(list(b))
        r = ws_bugs.max_row
        for c in range(1, len(bug_headers) + 1):
            cell = ws_bugs.cell(row=r, column=c)
            cell.font = NORM_FONT
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
        if b[1] == "Critical":
            ws_bugs.cell(row=r, column=2).fill = FAIL_FILL
            ws_bugs.cell(row=r, column=2).font = BOLD_FONT
    autofit(ws_bugs, {1: 10, 2: 12, 3: 38, 4: 24, 5: 22, 6: 28, 7: 55})

    wb.save(OUT_XLSX)
    print(f"[DONE] Saved Excel workbook: {OUT_XLSX}")


if __name__ == "__main__":
    main()
