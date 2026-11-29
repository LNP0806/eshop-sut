"""
Phân tích chính xác raw JMeter .jtl (CSV) log cho HW05 Task 2 (Human Verification).
Tính toán: Sample Count, Error Count, Error %, Avg, Min, Median (p50), p90, p95, p99, Max,
Throughput (RPS), Avg Latency, Avg Connect, và phân rã mã lỗi HTTP theo từng endpoint.
"""
import csv
import math
import sys
from collections import defaultdict


def percentile(sorted_vals, p):
    if not sorted_vals:
        return 0.0
    n = len(sorted_vals)
    # JMeter / nearest-rank / linear interpolation (report both or standard nearest-rank)
    idx = (p / 100.0) * (n - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return float(sorted_vals[lo])
    frac = idx - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def analyze_jtl(jtl_path: str):
    rows = []
    with open(jtl_path, "r", encoding="utf-8", errors="replace") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)

    if not rows:
        print("Empty JTL:", jtl_path)
        return

    min_ts = min(int(r["timeStamp"]) for r in rows)
    max_ts = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    duration_sec = max((max_ts - min_ts) / 1000.0, 0.001)

    groups = defaultdict(list)
    for r in rows:
        groups[r["label"]].append(r)
    groups["TOTAL"] = rows

    print(f"=== JTL ANALYSIS: {jtl_path} ===")
    print(f"Total Duration: {duration_sec:.2f}s | Total Samples: {len(rows)}")
    print(
        f"{'Label':<26} {'Count':>7} {'Err':>6} {'Err%':>7} {'Avg':>8} {'Med':>8} "
        f"{'p90':>8} {'p95':>8} {'p99':>8} {'Max':>8} {'RPS':>8}"
    )
    print("-" * 108)

    order = sorted([k for k in groups.keys() if k != "TOTAL"]) + ["TOTAL"]
    for label in order:
        items = groups[label]
        elapsed = sorted(int(r["elapsed"]) for r in items)
        cnt = len(items)
        errs = sum(1 for r in items if r["success"].lower() != "true")
        err_pct = (errs / cnt) * 100.0 if cnt else 0.0
        avg = sum(elapsed) / cnt if cnt else 0.0
        med = percentile(elapsed, 50)
        p90 = percentile(elapsed, 90)
        p95 = percentile(elapsed, 95)
        p99 = percentile(elapsed, 99)
        mx = elapsed[-1] if elapsed else 0
        rps = cnt / duration_sec
        print(
            f"{label:<26} {cnt:>7} {errs:>6} {err_pct:>6.2f}% {avg:>8.2f} {med:>8.2f} "
            f"{p90:>8.2f} {p95:>8.2f} {p99:>8.2f} {mx:>8} {rps:>8.2f}"
        )

    # Breakdown of response codes & failure messages
    code_counts = defaultdict(int)
    err_details = defaultdict(int)
    for r in rows:
        code_counts[(r["label"], r["responseCode"])] += 1
        if r["success"].lower() != "true":
            msg = (r.get("failureMessage") or r.get("responseMessage") or "").strip()[:80]
            err_details[(r["label"], r["responseCode"], msg)] += 1

    print("\n--- Response Code Breakdown ---")
    for (lbl, code), c in sorted(code_counts.items()):
        print(f"  {lbl:<26} HTTP {code:<6} : {c}")

    if err_details:
        print("\n--- Error Details ---")
        for (lbl, code, msg), c in sorted(err_details.items(), key=lambda x: -x[1]):
            print(f"  [{c}x] {lbl} (HTTP {code}): {msg}")


if __name__ == "__main__":
    for path in sys.argv[1:]:
        analyze_jtl(path)
        print()
