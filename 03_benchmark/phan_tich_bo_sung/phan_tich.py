#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Hai phân tích bổ sung cho Chương 3, tính lại từ kết quả quét và nhãn đã có (không quét lại):

1. Điểm tin cậy so với baseline lọc theo luật: lọc ≥ medium có hơn việc chỉ tắt các luật precision thấp không?
   Baseline được chọn trên 19 app (tập phát triển) rồi đo cả trên holdout 10–11 (10 app chưa dùng để chọn).
2. Khoảng tin cậy bootstrap theo ứng dụng (cluster bootstrap) cho precision của apiscan, của MobSF và hiệu số,
   thay cho Wilson vốn coi mỗi cảnh báo là độc lập.

Chạy:  python3 03_benchmark/phan_tich_bo_sung/phan_tich.py > 03_benchmark/phan_tich_bo_sung/ket_qua.txt
"""
import json
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "04_code", "scripts"))
from test_groundtruth import match_label  # noqa: E402

GT = os.path.join(ROOT, "03_benchmark", "ground-truth")
KQ = os.path.join(ROOT, "03_benchmark", "ket-qua-test")

DEV = {"np": "newpipe", "tu": "tusky", "k9": "k9mail", "ap": "antennapod", "nc_scope": "nextcloud",
       "cv": "conversations", "jf": "jellyfin", "dx": "davx5", "fd": "feeder", "ag": "aegis", "rr": "redreader",
       "kp": "keepassdx", "bw": "breezyweather", "gb": "gadgetbridge", "wp": "wikipedia", "briar": "briar",
       "mmex": "mmex", "termux": "termux", "catima": "catima"}
HOLDOUT = {"m3_holdout10": {"app.organicmaps": "organicmaps", "de.dennisguse.opentracks": "opentracks",
                            "dev.patrickgold.florisboard": "florisboard", "ws.xsoh.etar": "etar"},
           "m3_holdout11": {"de.markusfisch.android.binaryeye": "binaryeye", "org.kde.kdeconnect_tp": "kdeconnect",
                            "org.tasks": "tasks", "org.sufficientlysecure.keychain": "openkeychain",
                            "org.videolan.vlc": "vlc", "com.artifex.mupdf.viewer.app": None}}

RANK = {"high": 3, "medium": 2, "low": 1}
TAT_3_LUAT = {"STO-EXT", "LOG-SENS", "CRY-KEYLIT"}
B = 10000
SEED = 1


def gan_nhan(report_path, label_name):
    with open(report_path, encoding="utf-8") as f:
        issues = json.load(f)["issues"]
    if label_name is None:
        if issues:
            raise ValueError(f"{report_path}: có cảnh báo nhưng không có file nhãn")
        return []
    with open(os.path.join(GT, f"{label_name}_labels.json"), encoding="utf-8") as f:
        labels = json.load(f)["labels"]
    out, used = [], set()
    for i in issues:
        lb = match_label(i, labels, used)
        if lb is None:
            raise ValueError(f"{label_name}: cảnh báo chưa có nhãn {i['rule_id']} {i['location']}")
        used.add(id(lb))
        out.append({"app": label_name, "rule": i["rule_id"], "conf": i.get("confidence", ""),
                    "tp": lb["label"] == "TP", "borderline": bool(lb.get("borderline"))})
    return out


def tai_dev():
    rows = []
    for short, name in DEV.items():
        rows += gan_nhan(os.path.join(KQ, "final", f"{short}.json"), name)
    return rows


def tai_holdout():
    rows = []
    for folder, apps in HOLDOUT.items():
        for pkg, name in apps.items():
            rows += gan_nhan(os.path.join(KQ, folder, "v1", pkg, "report.json"), name)
    return rows


def precision_theo_luat(rows):
    by = {}
    for r in rows:
        t, n = by.get(r["rule"], (0, 0))
        by[r["rule"]] = (t + r["tp"], n + 1)
    return by


def chien_luoc(dev_rows):
    luat_thap = {k for k, (t, n) in precision_theo_luat(dev_rows).items() if t / n < 0.10}
    return luat_thap, [
        ("Mọi cảnh báo", lambda r: True),
        ("Điểm tin cậy ≥ medium", lambda r: RANK.get(r["conf"], 0) >= 2),
        ("Tắt 3 luật (STO-EXT, LOG-SENS, CRY-KEYLIT)", lambda r: r["rule"] not in TAT_3_LUAT),
        (f"Tắt mọi luật precision < 10% trên tập phát triển ({len(luat_thap)} luật)",
         lambda r: r["rule"] not in luat_thap),
        ("Tắt 3 luật VÀ ≥ medium", lambda r: r["rule"] not in TAT_3_LUAT and RANK.get(r["conf"], 0) >= 2),
    ]


def pct(a, b):
    return f"{a / b * 100:5.1f}%" if b else "   —"


def bang_chien_luoc(title, rows, strategies):
    tong_tp = sum(r["tp"] for r in rows)
    tong_fp = len(rows) - tong_tp
    print(f"\n{title}: {len(rows)} cảnh báo, {tong_tp} TP")
    print(f"  {'Chiến lược':<62} {'giữ':>5} {'TP':>4} {'mất TP':>7} {'bỏ FP':>7} {'precision':>10} {'chặt':>7}")
    for name, keep in strategies:
        k = [r for r in rows if keep(r)]
        tp = sum(r["tp"] for r in k)
        tp_chat = sum(r["tp"] and not r["borderline"] for r in k)
        bo_fp = tong_fp - (len(k) - tp)
        print(f"  {name:<62} {len(k):>5} {tp:>4} {tong_tp - tp:>7} {pct(bo_fp, tong_fp):>7} {pct(tp, len(k)):>10} "
              f"{pct(tp_chat, len(k)):>7}")


def theo_app(rows):
    apps = {}
    for r in rows:
        t, n = apps.get(r["app"], (0, 0))
        apps[r["app"]] = (t + r["tp"], n + 1)
    return apps


def bootstrap_ratio(groups, rng):
    """groups: list of (tp, n) theo cụm. Trả về danh sách precision gộp của B mẫu bootstrap theo cụm."""
    out = []
    k = len(groups)
    for _ in range(B):
        s = [groups[rng.randrange(k)] for _ in range(k)]
        n = sum(x[1] for x in s)
        out.append(sum(x[0] for x in s) / n if n else 0.0)
    return out


def ci(xs):
    xs = sorted(xs)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def wilson(tp, n, z=1.96):
    p = tp / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def phan_bootstrap(dev_rows):
    rng = random.Random(SEED)
    print("\n=== 2. KHOẢNG TIN CẬY 95%: WILSON (cảnh báo độc lập) so với BOOTSTRAP THEO ỨNG DỤNG ===")
    print(f"    B = {B}, seed = {SEED}; mỗi mẫu bootstrap rút có hoàn lại 19 ứng dụng, giữ nguyên mọi cảnh báo của app.")

    def dong(name, rows):
        tp, n = sum(r["tp"] for r in rows), len(rows)
        w = wilson(tp, n)
        b = ci(bootstrap_ratio(list(theo_app(rows).values()), rng))
        print(f"  {name:<34} {tp:>3}/{n:<4} = {tp / n * 100:5.1f}%   Wilson {w[0] * 100:5.1f}–{w[1] * 100:5.1f}%   "
              f"bootstrap theo app {b[0] * 100:5.1f}–{b[1] * 100:5.1f}%")

    dong("apiscan, mọi cảnh báo", dev_rows)
    dong("apiscan, ≥ medium", [r for r in dev_rows if RANK.get(r["conf"], 0) >= 2])

    with open(os.path.join(GT, "mobsf_sample_labels.json"), encoding="utf-8") as f:
        ms = json.load(f)["units"]
    ms_rows = [{"app": u["app"], "tp": u["label"] == "TP"} for u in ms]
    dong("MobSF, mẫu 100 cảnh báo", ms_rows)

    api = theo_app(dev_rows)
    mob = theo_app(ms_rows)
    apps = sorted(api)
    diffs, ratio_le = [], 0
    for _ in range(B):
        s = [apps[rng.randrange(len(apps))] for _ in apps]
        a_t = sum(api[x][0] for x in s)
        a_n = sum(api[x][1] for x in s)
        m_t = sum(mob.get(x, (0, 0))[0] for x in s)
        m_n = sum(mob.get(x, (0, 0))[1] for x in s)
        if not m_n:
            continue
        d = a_t / a_n - m_t / m_n
        diffs.append(d)
        ratio_le += d <= 0
    lo, hi = ci(diffs)
    p_a = sum(r["tp"] for r in dev_rows) / len(dev_rows)
    p_m = sum(r["tp"] for r in ms_rows) / len(ms_rows)
    print(f"\n  Hiệu precision apiscan − MobSF (bootstrap ghép cặp theo app, {len(diffs)} mẫu hợp lệ):")
    print(f"    ước lượng {(p_a - p_m) * 100:+.1f} điểm %, KTC 95% {lo * 100:+.1f} … {hi * 100:+.1f} điểm %; "
          f"tỉ lệ mẫu có hiệu ≤ 0: {ratio_le / len(diffs) * 100:.1f}%")
    thieu = [a for a in apps if a not in mob]
    print(f"    Mẫu ngẫu nhiên 100 cảnh báo của MobSF không rút trúng {', '.join(thieu)}; các app này chỉ góp vào phía "
          "apiscan trong mỗi mẫu bootstrap.")


def main():
    dev = tai_dev()
    hold = tai_holdout()
    assert len(dev) == 331 and sum(r["tp"] for r in dev) == 57, "không khớp số liệu Bảng 3.7"
    luat_thap, strategies = chien_luoc(dev)

    print("=== 1. ĐIỂM TIN CẬY SO VỚI BASELINE LỌC THEO LUẬT ===")
    print(f"    Luật precision < 10% trên 19 app: {', '.join(sorted(luat_thap))}")
    print("    'chặt' = borderline tính là FP. Baseline được chọn trên 19 app, nên bảng 19 app thiên vị baseline;")
    print("    bảng holdout 10–11 là phép so công bằng (cả điểm tin cậy lẫn danh sách luật đều đóng băng trước).")
    bang_chien_luoc("19 app (tập phát triển)", dev, strategies)
    bang_chien_luoc("Holdout đợt 10–11 (10 app mới, bộ luật v1)", hold, strategies)

    print("\n  Precision theo luật trên holdout 10–11 (để xem baseline có còn đúng trên app mới):")
    for k, (t, n) in sorted(precision_theo_luat(hold).items(), key=lambda kv: -kv[1][1]):
        print(f"    {k:<12} {t:>2}/{n:<3} {pct(t, n)}")

    phan_bootstrap(dev)


if __name__ == "__main__":
    main()
