#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
cham.py — Chấm holdout đợt 11 (bộ luật CFG-EXPORT v1, v2, v3) và số liệu gộp với đợt 10.

    python3 cham.py holdout                  # 6 app holdout: v1/ v2/ v3/
    python3 cham.py gop                      # gộp đợt 10 + 11 cho hai thay đổi của v2
    python3 cham.py tham_khao dev            # 19 app tập phát triển: v1/v2 của đợt 10 + tham_khao/dev_v3
    python3 cham.py tham_khao cve            # 5 bản lỗi của phép đo CVE: v1/v2 của đợt 10 + tham_khao/cve_v3

Ghép báo cáo với tệp nhãn theo SHA-256 của APK, dùng lại hàm của ../m3_holdout10/cham.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
H10 = os.path.normpath(os.path.join(HERE, "..", "m3_holdout10"))
sys.path.insert(0, H10)
import cham as c10  # noqa: E402


def collect(dir_a, dir_b):
    """Trả về (điểm bản a, điểm bản b, đổi tầng, chỉ có ở b, chỉ có ở a) cho hai thư mục báo cáo cùng APK."""
    gts = c10.labels_by_sha()
    ra, rb = c10.reports(dir_a), c10.reports(dir_b)
    all_a, all_b, retier, new, gone = [], [], [], [], []
    for sha in sorted(ra, key=lambda s: ra[s]["meta"]["app"]):
        gt = gts.get(sha)
        app = gt["app"] if gt else ra[sha]["meta"]["app"]
        sa, sb = c10.score(ra[sha], gt), c10.score(rb[sha], gt)
        all_a += sa
        all_b += sb
        ma = {c10.key(i): (i, lb) for i, lb in sa}
        mb = {c10.key(i): (i, lb) for i, lb in sb}
        for k, (i, lb) in mb.items():
            if k not in ma:
                new.append((app, i, lb))
            elif ma[k][0].get("confidence") != i.get("confidence"):
                retier.append((app, ma[k][0].get("confidence"), i, lb))
        gone += [(app, i, lb) for k, (i, lb) in ma.items() if k not in mb]
    return all_a, all_b, retier, new, gone


def label_text(lb):
    if not lb:
        return "chưa nhãn"
    return lb["label"] + (" (borderline)" if lb.get("borderline") else "")


def group(title, rows):
    labeled = [lb for *_, lb in rows if lb]
    tp = sum(c10.is_tp(lb, False) for lb in labeled)
    print(f"\n{title}: {len(rows)} cảnh báo, TP {tp}/{len(labeled)} có nhãn")
    for row in rows:
        app, i, lb = row[0], row[-2], row[-1]
        tier = f"{row[1]} → {i.get('confidence')}" if len(row) == 4 else i.get("confidence")
        print(f"  {app}: {i['rule_id']} {i.get('evidence', '')[:70]} | {tier} | {label_text(lb)}")


def three_way(d1, d2, d3):
    a1, a2, retier, new, gone12 = collect(d1, d2)
    _, a3, retier23, new23, gone23 = collect(d2, d3)
    print(f"Số app: {len(c10.reports(d1))}")
    c10.summarize("v1", a1)
    c10.summarize("v2", a2)
    c10.summarize("v3", a3)
    group("Thay đổi 1 — cảnh báo đổi tầng tin cậy (v1 → v2)", retier)
    group("Thay đổi 2 — cảnh báo chỉ có ở v2 (so với v1)", new)
    group("v3 — cảnh báo của v2 bị v3 bỏ", gone23)
    for name, rows in (("v1 có, v2 mất", gone12), ("v3 có, v2 không", new23), ("đổi tầng v2 → v3", retier23)):
        if rows:
            group(f"Bất thường — {name}", rows)
    return a1, retier, new


def main():
    if sys.argv[1:] == ["holdout"]:
        three_way(*(os.path.join(HERE, v) for v in ("v1", "v2", "v3")))
    elif sys.argv[1:] == ["gop"]:
        a1, retier, new = [], [], []
        for base in (H10, HERE):
            x1, _, r, n, _ = collect(os.path.join(base, "v1"), os.path.join(base, "v2"))
            a1 += x1
            retier += r
            new += n
        print("Gộp đợt 10 + 11 (10 app)")
        c10.summarize("v1", a1)
        group("Thay đổi 1 — cảnh báo đổi tầng tin cậy", retier)
        group("Thay đổi 2 — cảnh báo chỉ có ở v2", new)
    elif len(sys.argv) == 3 and sys.argv[1] == "tham_khao" and sys.argv[2] in ("dev", "cve"):
        base10 = os.path.join(H10, "tham_khao", sys.argv[2])
        three_way(base10 + "_v1", base10 + "_v2", os.path.join(HERE, "tham_khao", sys.argv[2] + "_v3"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
