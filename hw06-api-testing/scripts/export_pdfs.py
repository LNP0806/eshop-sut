"""Convert Main_Report.md, AI_Audit_Report.md, AI_Critique.md, and CICD_Report.md to PDF via Edge headless."""
import os
import re
import subprocess
import markdown

REPORTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
REPO_ROOT = os.path.abspath(os.path.join(REPORTS_DIR, "..", ".."))
GITHUB_BLOB_BASE = "https://github.com/LNP0806/eshop-sut/blob/main/"
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

CSS = """
@page { margin: 16mm 14mm; }
body { font-family: "Segoe UI", Arial, sans-serif; line-height: 1.55; max-width: 920px; margin: 0 auto; color: #1f2328; font-size: 13px; }
h1 { font-size: 22px; border-bottom: 2px solid #0969da; padding-bottom: 6px; color: #0969da; }
h2 { font-size: 17px; border-bottom: 1px solid #d0d7de; padding-bottom: 4px; margin-top: 22px; }
h3 { font-size: 14px; margin-top: 16px; }
table { border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 11.5px; }
th, td { border: 1px solid #d0d7de; padding: 6px 8px; text-align: left; vertical-align: top; }
th { background: #f6f8fa; font-weight: 600; }
code { background: #f6f8fa; padding: 1px 4px; border-radius: 3px; font-family: Consolas, monospace; font-size: 11.5px; }
pre { background: #f6f8fa; padding: 10px; border-radius: 6px; overflow-x: auto; border: 1px solid #d0d7de; }
blockquote { border-left: 4px solid #0969da; margin: 10px 0; padding: 4px 12px; color: #57606a; background: #f6f8fa; }
img { max-width: 100%; height: auto; border: 1px solid #d0d7de; border-radius: 6px; margin: 8px 0; }
"""


def rewrite_relative_links_to_github(html_text: str) -> str:
    def repl(match):
        href = match.group(1)
        if href.startswith(("http://", "https://", "#", "mailto:")):
            return match.group(0)
        abs_target = os.path.normpath(os.path.join(REPORTS_DIR, href))
        rel_repo = os.path.relpath(abs_target, REPO_ROOT).replace("\\", "/")
        return f'href="{GITHUB_BLOB_BASE}{rel_repo}"'
    return re.sub(r'href="([^"]+)"', repl, html_text)


TITLES = {
    "Main_Report": "HW06 - API Testing Main Report (23120321)",
    "AI_Critique": "HW06 - AI Critique (23120321)",
    "CICD_Report": "HW06 - CI/CD Integration Report (23120321)",
    "Bug_Report": "HW06 - Bug Report (23120321)",
}

# Note: AI_Audit_Report.pdf is generated directly from the official FIT@HCMUS [AI-02] .docx template via build_ai_audit_from_template.py
for name in ["Main_Report", "AI_Critique", "CICD_Report", "Bug_Report"]:
    md_path = os.path.join(REPORTS_DIR, f"{name}.md")
    html_path = os.path.join(REPORTS_DIR, f"{name}.tmp.html")
    pdf_path = os.path.join(REPORTS_DIR, f"{name}.pdf")

    with open(md_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    body_html = rewrite_relative_links_to_github(
        markdown.markdown(md_text, extensions=["tables", "fenced_code"])
    )
    full_html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{TITLES[name]}</title><style>{CSS}</style></head><body>{body_html}</body></html>'

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)

    url = "file:///" + html_path.replace("\\", "/")
    subprocess.run(
        [EDGE_PATH, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf_path}", url],
        check=True,
    )
    os.remove(html_path)
    print(f"Generated PDF: {pdf_path} ({os.path.getsize(pdf_path)} bytes)")
