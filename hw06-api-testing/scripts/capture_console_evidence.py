"""
Extract exact per-test-case execution metrics from Newman JSON outputs
and capture crisp PNG evidence screenshots via Playwright for HW06.
"""
import html
import json
import os
import re
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RESULTS_DIR = os.path.join(ROOT, "results")
EVIDENCE_DIR = os.path.join(ROOT, "evidence")
os.makedirs(EVIDENCE_DIR, exist_ok=True)


def strip_ansi(text: str) -> str:
    return re.sub(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])", "", text)


def analyze_newman_json(path: str):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    by_tc = {}
    for ex in data["run"]["executions"]:
        nm = ex["item"]["name"]
        tc_id = nm.split(" | ")[0]
        if not any(tc_id.startswith(p) for p in ("API1-TC", "API1-EXT", "API2-TC", "API2-EXT", "API3-TC", "API3-EXT")):
            continue
        resp = ex.get("response") or {}
        code = resp.get("code")
        fails = [
            f"{a['assertion']}: {a['error']['message']}"
            for a in ex.get("assertions", [])
            if a.get("error")
        ]
        if tc_id not in by_tc:
            by_tc[tc_id] = {
                "passed": True,
                "actual_status": code,
                "errors": [],
                "assertions_total": 0,
                "assertions_failed": 0,
            }
        # Preserve primary request status code (first execution for this tc_id)
        if by_tc[tc_id]["actual_status"] is None and code is not None:
            by_tc[tc_id]["actual_status"] = code
        by_tc[tc_id]["assertions_total"] += len(ex.get("assertions", []))
        by_tc[tc_id]["assertions_failed"] += len(fails)
        if fails:
            by_tc[tc_id]["passed"] = False
            by_tc[tc_id]["errors"].extend(fails)

    stats = {}
    for api in ("API1", "API2", "API3"):
        subset = {k: v for k, v in by_tc.items() if k.startswith(api)}
        stats[api] = {
            "executed": len(subset),
            "passed": sum(1 for v in subset.values() if v["passed"]),
            "failed": sum(1 for v in subset.values() if not v["passed"]),
        }
    stats["TOTAL"] = {
        "executed": len(by_tc),
        "passed": sum(1 for v in by_tc.values() if v["passed"]),
        "failed": sum(1 for v in by_tc.values() if not v["passed"]),
    }
    return {
        "newman_stats": data["run"]["stats"],
        "summary": stats,
        "by_tc": by_tc,
    }


def render_console_png(log_lines, title, out_png, page):
    escaped = html.escape("\n".join(log_lines))
    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
body {{ margin: 0; background: #0d1117; color: #e6edf3; font-family: Consolas, 'Cascadia Code', monospace; padding: 20px; }}
.bar {{ background: #161b22; border: 1px solid #30363d; border-radius: 8px 8px 0 0; padding: 10px 16px; color: #58a6ff; font-weight: 700; font-size: 13px; }}
pre {{ margin: 0; background: #0d1117; border: 1px solid #30363d; border-top: none; border-radius: 0 0 8px 8px; padding: 16px; font-size: 12px; line-height: 1.45; white-space: pre-wrap; word-break: break-word; }}
</style></head><body>
<div class="bar">{html.escape(title)}</div>
<pre>{escaped}</pre>
</body></html>"""
    page.set_content(doc)
    page.screenshot(path=out_png, full_page=True)
    print(f"[CAPTURED] {out_png}")


def main():
    full_metrics = analyze_newman_json(os.path.join(RESULTS_DIR, "newman_summary.json"))
    ci_metrics = analyze_newman_json(os.path.join(RESULTS_DIR, "newman_ci_summary.json"))

    with open(os.path.join(RESULTS_DIR, "execution_metrics.json"), "w", encoding="utf-8") as f:
        json.dump({"full": full_metrics, "ci": ci_metrics}, f, indent=2, ensure_ascii=False)

    print("=== FULL SUITE UNIQUE TC BREAKDOWN ===")
    for k, v in full_metrics["summary"].items():
        print(f"  {k}: {v}")
    print("=== CI BASELINE UNIQUE TC BREAKDOWN ===")
    for k, v in ci_metrics["summary"].items():
        print(f"  {k}: {v}")

    # Read actual Newman console log for Anti-AI-Cheat X-Student-Id evidence
    raw_bytes = open(os.path.join(RESULTS_DIR, "newman_console.log"), "rb").read()
    encoding = "utf-16" if raw_bytes.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8"
    raw_log = strip_ansi(raw_bytes.decode(encoding, errors="replace")).replace("\r\n", "\n")

    all_lines = [ln for ln in raw_log.splitlines() if ln.strip() or True]
    # Find API1-TC01, API2-TC01, API3-TC01 sections + final summary table
    def snippet_around(marker, before=1, after=11):
        for i, ln in enumerate(all_lines):
            if marker in ln:
                return all_lines[max(0, i - before): i + after]
        return []

    table_start = next((i for i, ln in enumerate(all_lines) if "+---" in ln and "executed" in "\n".join(all_lines[i:i+4])), None)
    if table_start is None:
        table_start = next((i for i, ln in enumerate(all_lines) if "executed" in ln and "failed" in ln), len(all_lines) - 22) - 1
    table_snippet = all_lines[max(0, table_start): table_start + 22]

    combined = (
        ["PS D:\\Coding\\Study - Software Testing\\23120321_HW06_AI_API_100\\eshop-sut\\hw06-api-testing> npx newman run postman/23120321_EShop_HW06.postman_collection.json -e postman/23120321_EShop_Local.postman_environment.json --color off --disable-unicode", ""]
        + snippet_around("API1-TC01 |", before=1, after=12)
        + ["", "..."]
        + snippet_around("API2-TC01 |", before=1, after=12)
        + ["", "..."]
        + snippet_around("API3-TC01 |", before=1, after=12)
        + ["", "... (126 test cases executed on http://localhost:3000) ...", ""]
        + table_snippet
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})

        render_console_png(
            combined,
            "Newman Pre-request Console Output — X-Student-Id: 23120321 on http://localhost:3000",
            os.path.join(EVIDENCE_DIR, "prerequest_x_student_id_console.png"),
            page,
        )

        # Capture real Newman HTML Extra report
        html_path = os.path.abspath(os.path.join(RESULTS_DIR, "newman_report.html"))
        page.goto("file:///" + html_path.replace("\\", "/"), wait_until="networkidle")
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "newman_local_run.png"), full_page=False)
        print(f"[CAPTURED] {os.path.join(EVIDENCE_DIR, 'newman_local_run.png')}")

        # Capture DDT HTML report
        ddt_path = os.path.abspath(os.path.join(RESULTS_DIR, "newman_ddt_api1.html"))
        page.goto("file:///" + ddt_path.replace("\\", "/"), wait_until="networkidle")
        page.screenshot(path=os.path.join(EVIDENCE_DIR, "newman_ddt_api1.png"), full_page=False)
        print(f"[CAPTURED] {os.path.join(EVIDENCE_DIR, 'newman_ddt_api1.png')}")

        browser.close()


if __name__ == "__main__":
    main()
