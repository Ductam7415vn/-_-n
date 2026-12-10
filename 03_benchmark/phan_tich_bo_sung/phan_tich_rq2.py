#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm tra câu "precision holdout không hội tụ" (RQ2) bằng thống kê, từ số liệu holdout đã có.

Đợt 1–9: đọc số TP/tổng của từng app trong output chấm điểm lúc đo (test_output_holdout.txt, đợt 1 là test_output.txt),
tức là với bộ luật đóng băng của đợt đó. Đợt 10–11: chấm lại report.json của bộ luật v1 bằng nhãn hiện tại.

Hai phép kiểm:
1. Spearman giữa thứ tự đợt và precision của từng app, p-value bằng hoán vị (đổi chỗ nhãn đợt giữa các app).
2. Precision gộp nửa đầu (đợt 1–5) so với nửa sau (đợt 6–11), khoảng tin cậy của hiệu bằng bootstrap theo app.

Chạy:  python3 03_benchmark/phan_tich_bo_sung/phan_tich_rq2.py > 03_benchmark/phan_tich_bo_sung/ket_qua_rq2.txt
"""
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phan_tich import HOLDOUT, KQ, gan_nhan  # noqa: E402

DOT_1_9 = [(1, "m1_4apps/test_output.txt", ("Tusky", "K-9 Mail")),
           (2, "m1_holdout2/test_output_holdout.txt", None),
           (3, "m1_holdout3/test_output_holdout.txt", None),
           (4, "m1_holdout4/test_output_holdout.txt", None),
           (5, "m1_holdout5/test_output_holdout.txt", None),
           (6, "m2_holdout6/test_output_holdout.txt", None),
           (7, "m2_holdout7/test_output_holdout.txt", None),
           (8, "m2_holdout8/test_output_holdout.txt", None),
           (9, "m2_holdout9/test_output_holdout.txt", None)]
BANG_3_6 = {1: (4, 22), 2: (9, 169), 3: (13, 85), 4: (10, 25), 5: (7, 22), 6: (2, 54), 7: (3, 107), 8: (4, 16),
            9: (1, 7), 10: (2, 17), 11: (12, 84)}
B = 10000
SEED = 1

KHOI = re.compile(r"=== (.+?) — PRECISION.*?\n\s*Tổng cảnh báo: (\d+)\s*\|\s*TP: (\d+)\s+FP: (\d+)\s+chưa gán nhãn: (\d+)")


def doc_dot_1_9():
    rows = []
    for dot, path, chi_lay in DOT_1_9:
        with open(os.path.join(KQ, path), encoding="utf-8") as f:
            text = f.read()
        for app, n, tp, fp, unl in KHOI.findall(text):
            if app.startswith("InsecureBank") or (chi_lay and not app.startswith(chi_lay)):
                continue
            if int(unl):
                raise ValueError(f"đợt {dot} {app}: còn cảnh báo chưa gán nhãn")
            rows.append((dot, app, int(tp), int(tp) + int(fp)))
    return rows


def doc_dot_10_11():
    rows = []
    for dot, folder in ((10, "m3_holdout10"), (11, "m3_holdout11")):
        for pkg, name in HOLDOUT[folder].items():
            r = gan_nhan(os.path.join(KQ, folder, "v1", pkg, "report.json"), name)
            if r:
                rows.append((dot, name, sum(x["tp"] for x in r), len(r)))
    return rows


def rank(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den


def main():
    rows = doc_dot_1_9() + doc_dot_10_11()
    for dot, (tp, n) in BANG_3_6.items():
        got = [(r[2], r[3]) for r in rows if r[0] == dot]
        assert (sum(t for t, _ in got), sum(m for _, m in got)) == (tp, n), f"đợt {dot} không khớp Bảng 3.6"
    rng = random.Random(SEED)

    print(f"=== Precision từng app theo đợt holdout ({len(rows)} app có cảnh báo; khớp Bảng 3.6) ===")
    for dot, app, tp, n in rows:
        print(f"  đợt {dot:>2}  {app:<26} {tp:>3}/{n:<4} {tp / n * 100:5.1f}%")

    dots = [r[0] for r in rows]
    prec = [r[2] / r[3] for r in rows]
    rho = spearman(dots, prec)
    ge = sum(abs(spearman(rng.sample(dots, len(dots)), prec)) >= abs(rho) - 1e-12 for _ in range(B))
    print("\n=== 1. Xu hướng theo thời gian: Spearman(thứ tự đợt, precision từng app) ===")
    print(f"  rho = {rho:+.3f}, p hai phía (hoán vị nhãn đợt giữa các app, B = {B}) = {(ge + 1) / (B + 1):.3f}")

    def gop(rs):
        return sum(r[2] for r in rs) / sum(r[3] for r in rs)

    dau = [r for r in rows if r[0] <= 5]
    sau = [r for r in rows if r[0] >= 6]
    diffs = []
    for _ in range(B):
        a = [dau[rng.randrange(len(dau))] for _ in dau]
        b = [sau[rng.randrange(len(sau))] for _ in sau]
        diffs.append(gop(b) - gop(a))
    diffs.sort()
    lo, hi = diffs[int(0.025 * B)], diffs[int(0.975 * B) - 1]
    print("\n=== 2. Nửa đầu (đợt 1–5) so với nửa sau (đợt 6–11), precision gộp ===")
    print(f"  đợt 1–5 : {sum(r[2] for r in dau)}/{sum(r[3] for r in dau)} = {gop(dau) * 100:.1f}% ({len(dau)} app)")
    print(f"  đợt 6–11: {sum(r[2] for r in sau)}/{sum(r[3] for r in sau)} = {gop(sau) * 100:.1f}% ({len(sau)} app)")
    print(f"  hiệu (sau − đầu) = {(gop(sau) - gop(dau)) * 100:+.1f} điểm %, KTC 95% bootstrap theo app "
          f"{lo * 100:+.1f} … {hi * 100:+.1f} điểm %")

    macro = sorted(prec)
    print("\n=== 3. Mức chênh giữa các app ===")
    print(f"  precision từng app: thấp nhất {macro[0] * 100:.1f}%, trung vị {macro[len(macro) // 2] * 100:.1f}%, "
          f"cao nhất {macro[-1] * 100:.1f}%")


if __name__ == "__main__":
    main()
