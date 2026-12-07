"""
Publish HW06 verified bugs to GitHub Issues on LNP0806/eshop-sut
and capture screenshots of each issue into evidence/github_issues/ using Playwright.

Usage:
  $env:GITHUB_TOKEN = "<YOUR_GITHUB_PAT>"
  python hw06-api-testing/scripts/publish_hw06_github_issues.py

Or capture existing HW06 issues only (no token needed on public repo):
  python hw06-api-testing/scripts/publish_hw06_github_issues.py --capture-only
"""
import json
import os
import sys
import urllib.error
import urllib.request
from playwright.sync_api import sync_playwright

REPO = "LNP0806/eshop-sut"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_DIR = os.path.join(ROOT, "evidence", "github_issues")

ISSUES = [
    {
        "bug_id": "BUG-01",
        "title": "[HW06][Critical][SEC-06] Mass Assignment / Privilege Escalation via PUT /api/users/me (role='admin')",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-01 — Pool A: `PUT /api/users/me`)
- **Severity:** Critical (SEC-06, FR-04)
- **Source:** `backend/server.js:119-127`
- **Test Cases:** `API1-TC26`, `API1-EXT01` (Newman Full Suite on `http://localhost:3000`, `X-Student-Id: 23120321`)
- **Actual Behavior:** A normal user (`role='user'`) sending `PUT /api/users/me` with `{"role": "admin"}` gets `200 OK`. Subsequent `POST /api/login` issues a JWT with `role: "admin"`, granting full admin privileges.
- **Expected Behavior:** Reject `role` modification (`400`/`403`) or ignore `role` completely; never update `users.role` via profile endpoint.
- **Fix:** Remove `if (role) { query += ", role = ?"; }` and strictly whitelist `name`, `shipping_address`, `phone`.""",
    },
    {
        "bug_id": "BUG-02",
        "title": "[HW06][Critical][SEC-01] GET /api/users/me exposes plaintext password and reset_token (AI Missed)",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-02 — Pool A paired readback: `GET /api/users/me`)
- **Severity:** Critical (SEC-01) — **Missed by AI; detected by Human Extension `API1-EXT02`**
- **Source:** `backend/server.js:112-116`
- **Actual Behavior:** `SELECT * FROM users WHERE id = ?` returns plaintext `password` and `reset_token` in JSON response.
- **Expected Behavior:** Never store plaintext passwords (hash with bcrypt) and explicitly project safe columns only (`id, name, email, role, shipping_address, phone`).""",
    },
    {
        "bug_id": "BUG-03",
        "title": "[HW06][High][FR-04] PUT /api/users/me lacks input validation for phone format and name constraints",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-03 — Pool A: `PUT /api/users/me`)
- **Severity:** High (FR-04)
- **Source:** `backend/server.js:118-135`
- **Test Cases:** `API1-TC03..10`, `API1-TC13`, `API1-TC15`, `API1-TC17`, `API1-EXT06`
- **Actual Behavior:** Returns `200 OK` for 9-digit/12-digit phones, phones not starting with `0`, alphabetic/CRLF phones, empty/whitespace/300-char/numeric names.
- **Expected Behavior:** Validate `^0[0-9]{9,10}$` for `phone` and non-empty string (`<=255` chars) for `name`, returning `400 Bad Request` on invalid inputs.""",
    },
    {
        "bug_id": "BUG-04",
        "title": "[HW06][High][FR-04] Partial payload on PUT /api/users/me silently overwrites existing fields with NULL (AI Missed)",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-04 — Pool A: `PUT /api/users/me`)
- **Severity:** High (Data Integrity) — **Missed by AI; detected by Human Extension `API1-EXT03` & `API1-TC16`**
- **Source:** `backend/server.js:119-122`
- **Actual Behavior:** Sending `{"name": "Partial Update Only"}` or `{}` destructures omitted `phone`/`shipping_address` as `undefined` and overwrites existing values to `NULL` in SQLite.
- **Expected Behavior:** Reject incomplete PUT payloads (`400`) or preserve existing non-null columns.""",
    },
    {
        "bug_id": "BUG-05",
        "title": "[HW06][Medium][SEC-04] Stored XSS payloads accepted and malformed JSON leaks HTML stack trace",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-05 — Pool A & Pool C)
- **Severity:** Medium (SEC-04, API Contract)
- **Source:** `backend/server.js:12, 118, 167`
- **Test Cases:** `API1-TC30, TC31, TC36`, `API3-TC30..32, TC36`
- **Actual Behavior:** Raw `<script>`, `<img onerror>`, and `javascript:` payloads are stored without sanitization (`200 OK`). Malformed JSON returns `400` with `Content-Type: text/html` containing Express `SyntaxError` stack trace instead of JSON `{error}`.
- **Expected Behavior:** Sanitize/reject XSS payloads and register a JSON error handler middleware for body-parser syntax errors.""",
    },
    {
        "bug_id": "BUG-06",
        "title": "[HW06][High][FR-10] PUT /api/orders/:id/cancel allows users to cancel 'shipping' orders (AI Misjudged)",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-06 — Pool B: `PUT /api/orders/:id/cancel`)
- **Severity:** High (FR-10 State Machine Violation) — **AI initially expected 200 due to vague api_specification.md; caught by Human Audit (`API2-TC03`) & Extension (`API2-EXT01`)**
- **Source:** `backend/server.js:328-331`
- **Actual Behavior:** Only `delivered` and `canceled` are blocked; calling `PUT /api/orders/:id/cancel` on a `shipping` order returns `200 OK` and updates DB status to `canceled`.
- **Expected Behavior:** Per FR-10, users may only cancel `pending` or `confirmed` orders; canceling `shipping` must return `400 Bad Request`.""",
    },
    {
        "bug_id": "BUG-07",
        "title": "[HW06][Critical][SEC-02] Broken Authentication & IDOR on GET /api/orders/:id (AI Missed)",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-07 — Pool B paired readback: `GET /api/orders/:id`)
- **Severity:** Critical (SEC-02, FR-11 IDOR) — **Missed by AI; detected by Human Extension `API2-EXT02`**
- **Source:** `backend/server.js:344-349`
- **Actual Behavior:** `GET /api/orders/:id` has no `authenticateToken` middleware and no ownership check (`user_id`), allowing any unauthenticated visitor to view any user's order details (`200 OK`).
- **Expected Behavior:** Require valid JWT (`401` if missing) and verify `order.user_id === req.user.id` (or `role === 'admin'`).""",
    },
    {
        "bug_id": "BUG-08",
        "title": "[HW06][High][FR-10] Final state 'canceled' can illegally transition to 'delivered' (AI Missed)",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-08 — Pool B/C State Machine: `PUT /api/admin/orders/:id/status`)
- **Severity:** High (FR-10 Final State Immutability) — **Missed by AI; detected by Human Extension `API2-EXT03`**
- **Source:** `backend/server.js:550-551`
- **Actual Behavior:** After a user cancels an order (`status='canceled'`), `PUT /api/admin/orders/:id/status` with `{"status": "delivered"}` succeeds (`200 OK`) due to `if (currentStatus === "canceled" && status === "delivered") isValidTransition = true;`.
- **Expected Behavior:** `canceled` is a terminal state and must reject all outgoing transitions with `400 Bad Request`.""",
    },
    {
        "bug_id": "BUG-09",
        "title": "[HW06][Critical][SEC-02/SEC-03] Missing Auth & Admin RBAC on POST/PUT/DELETE /api/products",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-09 — Pool C: `POST /api/products` & `DELETE /api/products/:id`)
- **Severity:** Critical (FR-12, SEC-02, SEC-03)
- **Source:** `backend/server.js:167-196`
- **Test Cases:** `API3-TC26..28`, `API3-TC34`, `API3-EXT01`, `API3-EXT02`
- **Actual Behavior:** Neither `authenticateToken` nor `role === 'admin'` check is applied. Unauthenticated callers and normal users (`role='user'`) can create rogue products (catalog poisoning) and delete admin products (`200 OK`).
- **Expected Behavior:** Return `401 Unauthorized` without JWT and `403 Forbidden` for non-admin JWTs.""",
    },
    {
        "bug_id": "BUG-10",
        "title": "[HW06][High][FR-15] POST /api/products accepts price <= 0, empty/long name, and non-existent category_id",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-10 — Pool C: `POST /api/products`)
- **Severity:** High (FR-15 Input Validation & Referential Integrity)
- **Source:** `backend/server.js:167-177`
- **Test Cases:** `API3-TC04..07`, `TC09..14`, `TC16..18`, `TC21`, `API3-EXT04`, `API3-EXT06`
- **Actual Behavior:** Server returns `200 OK` and inserts rows with `price = 0`, `price = -1`, `price = "100000"`/`"abc"`/`null`, empty/256-char `name`, and non-existent `category_id` (`9999`, `0`, `-1`).
- **Expected Behavior:** Validate `name` (1..255 chars), `typeof price === 'number' && price > 0`, and verify `category_id` exists in `categories` table (`400 Bad Request` otherwise).""",
    },
    {
        "bug_id": "BUG-12",
        "title": "[HW06][Critical][SEC-05] SQL Injection and HTML 500 error leak in GET /api/products?search= (AI Missed)",
        "labels": ["bug"],
        "body": """### Bug Summary (BUG-12 — Pool C paired search: `GET /api/products?search=`)
- **Severity:** Critical (SEC-05 SQL Injection) — **Missed by AI; detected by Human Extension `API3-EXT05`**
- **Source:** `backend/server.js:144-149`
- **Actual Behavior:** Direct string interpolation `SELECT * FROM products WHERE name LIKE '%${searchQuery}%'` allows SQL injection; sending `?search='` crashes with `500 Internal Server Error` and raw HTML `<h1>Database Error</h1><p>SQLITE_ERROR...</p>`.
- **Expected Behavior:** Use parameterized query `WHERE name LIKE ?` with `['%' + searchQuery + '%']` and return JSON errors only.""",
    },
]


def create_issues(token: str):
    created = []
    api_url = f"https://api.github.com/repos/{REPO}/issues"
    for idx, issue in enumerate(ISSUES, 1):
        payload = {"title": issue["title"], "body": issue["body"], "labels": issue["labels"]}
        req = urllib.request.Request(
            api_url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "hw06-issue-publisher",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                print(f"[CREATED {issue['bug_id']} -> #{body['number']}] {body['html_url']}")
                created.append({"bug_id": issue["bug_id"], "number": body["number"], "url": body["html_url"]})
        except urllib.error.HTTPError as e:
            print(f"[ERROR {issue['bug_id']}] HTTP {e.code}: {e.read().decode('utf-8')}")
            sys.exit(1)
    with open(os.path.join(OUT_DIR, "created_issues.json"), "w", encoding="utf-8") as f:
        json.dump(created, f, indent=2)
    return created


def capture_screenshots(created=None):
    os.makedirs(OUT_DIR, exist_ok=True)
    if created is None:
        # Fetch existing HW06 issues via public GitHub API
        req = urllib.request.Request(
            f"https://api.github.com/repos/{REPO}/issues?state=all&per_page=100",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "hw06-issue-capturer"},
        )
        with urllib.request.urlopen(req) as resp:
            all_issues = json.loads(resp.read().decode("utf-8"))
        created = [
            {"bug_id": f"ISSUE_{i['number']}", "number": i["number"], "url": i["html_url"]}
            for i in all_issues
            if "[HW06]" in i.get("title", "")
        ]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1366, "height": 900})

        list_url = f"https://github.com/{REPO}/issues?q=is%3Aissue+HW06"
        page.goto(list_url, wait_until="networkidle")
        list_shot = os.path.join(OUT_DIR, "github_issues_hw06_list.png")
        page.screenshot(path=list_shot, full_page=True)
        print(f"[CAPTURED] {list_shot}")

        for item in created:
            page.goto(item["url"], wait_until="networkidle")
            shot = os.path.join(OUT_DIR, f"issue_{item['number']}.png")
            page.screenshot(path=shot, full_page=True)
            print(f"[CAPTURED] {shot}")

        browser.close()


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    if "--capture-only" in sys.argv:
        capture_screenshots()
    else:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if not token:
            print("ERROR: Please set GITHUB_TOKEN env var (or run with --capture-only).")
            sys.exit(1)
        created = create_issues(token)
        capture_screenshots(created)
