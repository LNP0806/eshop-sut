"""
Tự động tạo 4 GitHub Issues cho HW05 trên LNP0806/eshop-sut và chụp ảnh màn hình
vào evidence/github_issues/ bằng Playwright.

Cách dùng:
  $env:GITHUB_TOKEN = "<YOUR_GITHUB_PAT_WITH_REPO_SCOPE>"
  python hw05-performance/scripts/publish_hw05_github_issues.py

Hoặc chỉ chụp ảnh các Issues đã tạo trên GitHub (không cần token nếu repo public):
  python hw05-performance/scripts/publish_hw05_github_issues.py --capture-only
"""
import json
import os
import sys
import urllib.request
import urllib.error
from playwright.sync_api import sync_playwright

REPO = "LNP0806/eshop-sut"
OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "evidence", "github_issues"))

ISSUES = [
    {
        "title": "[HW05][Bug] Account lockout triggers after 2 failed attempts instead of 3 (server.js:54)",
        "labels": ["bug"],
        "body": """### Mô tả lỗi (FR-02: Login & Account Lockout)
- **Vị trí mã nguồn:** `backend/server.js` (dòng 54–58)
- **Hiện trạng:** Khi đăng nhập sai mật khẩu tại `POST /api/login`, backend thực hiện `const newAttempts = user.login_attempts + 2;` và khóa tài khoản khi `newAttempts >= 3`. Do cộng `+2` mỗi lần sai, tài khoản bị khóa (`HTTP 403`) ngay ở lần sai thứ **2** (`0 -> 2 -> 4 >= 3`), vi phạm quy tắc khóa sau 3 lần sai.
- **Bằng chứng thực nghiệm (Apache JMeter 5.6.3 - Stress & Spike JTL):**
  - Với 2 tài khoản sai mật khẩu (`perf_user_049@eshop.com`, `perf_user_050@eshop.com`), log raw `.jtl` ghi nhận chính xác **4** phản hồi `HTTP 401` (2 tài khoản × 2 lần thử) trước khi chuyển hoàn toàn sang `HTTP 403` (`184` lần ở Stress, `332` lần ở Spike).
- **Khuyến nghị sửa:** Đổi `user.login_attempts + 2` thành `user.login_attempts + 1`.""",
    },
    {
        "title": "[HW05][Perf] Unbounded RAM memory leak in userCarts after POST /api/checkout",
        "labels": ["bug"],
        "body": """### Mô tả vấn đề hiệu năng (FR-07, FR-08)
- **Vị trí mã nguồn:** `backend/server.js` (dòng 14, 290–295, 297–309)
- **Hiện trạng:** `POST /api/cart` lưu sản phẩm vào object trong bộ nhớ RAM (`userCarts[userId].push(req.body)`), nhưng `POST /api/checkout` chỉ ghi đơn hàng vào SQLite mà **không xóa** `userCarts[userId]`.
- **Bằng chứng thực nghiệm (Endurance Test 11 phút - 25 VUs - 24.41 RPS):**
  - Trong 658.37s chạy ổn định (`16,071` requests, `0.00%` lỗi), bộ nhớ `node.exe` tăng tuyến tính từ `51.66 MB` -> `61.45 MB` (phút 1) -> `88.72 MB` (phút 11), tốc độ rò rỉ ~`3.37 MB/phút`.
- **Khuyến nghị sửa:** Reset `userCarts[userId] = []` ngay sau khi `INSERT INTO orders` thành công.""",
    },
    {
        "title": "[HW05][Perf] High tail latency (p99=130ms, Max=252ms) under Spike load due to missing SQLite WAL & indexes",
        "labels": ["enhancement"],
        "body": """### Mô tả điểm nghẽn hiệu năng
- **Vị trí mã nguồn:** `backend/database.js` & `backend/server.js`
- **Hiện trạng:** SQLite chạy ở chế độ journal mặc định (chưa bật WAL, chưa đặt `busy_timeout`) và bảng `users` chưa có index trên cột `email` (dùng trong `POST /api/login`).
- **Bằng chứng thực nghiệm (JMeter Load vs Spike):**
  - **Load (25 VUs, 20.93 RPS):** `05_Tx_Checkout` p95 = `8.00 ms`, p99 = `9.38 ms`, Max = `13 ms`.
  - **Spike (150 VUs, ramp-up 5s, 689.72 RPS):** `05_Tx_Checkout` p95 = `40.00 ms` (tăng 5×), p99 = `130.62 ms` (tăng ~14×), Max = `206 ms`; `01_Auth_Login` p99 = `131.72 ms`, Max = `252 ms`.
- **Khuyến nghị sửa:** Bật `PRAGMA journal_mode = WAL;`, `PRAGMA busy_timeout = 5000;` và tạo `CREATE INDEX idx_users_email ON users(email);`.""",
    },
    {
        "title": "[HW05][Bug] GET /api/products/:id returns string price on even IDs and HTTP 200 {} when not found",
        "labels": ["bug"],
        "body": """### Mô tả lỗi API Contract (FR-06)
- **Vị trí mã nguồn:** `backend/server.js` (dòng 160–163)
- **Hiện trạng:**
  1. Khi `row.id % 2 === 0`, backend ép `row.price = row.price.toString()` làm thay đổi kiểu dữ liệu từ `number` sang `string`.
  2. Khi không tìm thấy sản phẩm (`!row`), API trả về `HTTP 200 {}` thay vì `HTTP 404`.
- **Khuyến nghị sửa:** Trả về `res.status(404).json({ error: "Product not found" })` khi `!row` và giữ nguyên kiểu số `price`.""",
    },
]


def create_issues(token: str):
    created_urls = []
    api_url = f"https://api.github.com/repos/{REPO}/issues"
    for idx, issue in enumerate(ISSUES, 1):
        data = json.dumps(issue).encode("utf-8")
        req = urllib.request.Request(
            api_url,
            data=data,
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "hw05-issue-publisher",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                print(f"[CREATED #{body['number']}] {body['html_url']}")
                created_urls.append((body["number"], body["html_url"]))
        except urllib.error.HTTPError as e:
            print(f"[ERROR Issue {idx}] HTTP {e.code}: {e.read().decode('utf-8')}")
            sys.exit(1)
    return created_urls


def capture_screenshots(issue_urls=None):
    os.makedirs(OUT_DIR, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1366, "height": 900})

        list_url = f"https://github.com/{REPO}/issues?q=is%3Aissue+HW05"
        page.goto(list_url, wait_until="networkidle")
        list_shot = os.path.join(OUT_DIR, "github_issues_list.png")
        page.screenshot(path=list_shot, full_page=True)
        print(f"[CAPTURED] {list_shot}")

        if issue_urls:
            for num, url in issue_urls:
                page.goto(url, wait_until="networkidle")
                shot = os.path.join(OUT_DIR, f"issue_{num}.png")
                page.screenshot(path=shot, full_page=True)
                print(f"[CAPTURED] {shot}")

        browser.close()


if __name__ == "__main__":
    capture_only = "--capture-only" in sys.argv
    if capture_only:
        capture_screenshots()
    else:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if not token:
            print("ERROR: Vui lòng đặt biến môi trường GITHUB_TOKEN (hoặc chạy với --capture-only).")
            sys.exit(1)
        urls = create_issues(token)
        capture_screenshots(urls)
