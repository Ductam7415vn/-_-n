#!/usr/bin/env python3
"""So precision của MobSF và apiscan chỉ trên các nhóm luật mà cả hai công cụ cùng có.

Phân tích làm sau khi đã có kết quả đối chứng (không nằm trong tiêu chí ghi trước). Đầu vào là mẫu 100 cảnh báo MobSF
đã gán nhãn và số TP/tổng theo luật của apiscan trên 19 ứng dụng (Bảng 3.9).

    python3 04_code/scripts/mobsf_cung_pham_vi.py
"""
import json
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAU = os.path.join(ROOT, "03_benchmark", "ground-truth", "mobsf_sample_labels.json")

MOBSF_CO_LUAT_TUONG_UNG = {
    "android_hardcoded": "CRY-KEYLIT",
    "explicitly_exported": "CFG-EXPORT",
    "exported_protected_permission_not_defined": "CFG-EXPORT",
    "exported_protected_permission_dangerous": "CFG-EXPORT",
    "android_read_write_external": "STO-EXT",
    "nsc": "NET-NSC, NET-TRUST",
    "clear_text_traffic": "NET-CLEAR",
    "android_sha1": "CRY-HASH",
    "android_aes_ecb": "CRY-WEAK",
    "android_webview": "WEB-JS, WEB-IFACE",
}

APISCAN_THEO_LUAT = {
    "NET-NSC": (7, 7), "NET-TRUST": (7, 7), "NET-CLEAR": (5, 5), "CFG-BACKUP": (6, 11), "CFG-EXPORT": (12, 43),
    "NET-HTTP": (9, 39), "WEB-IFACE": (5, 22), "CRY-KEYLIT": (2, 36), "LOG-SENS": (2, 40), "STO-EXT": (2, 75),
    "WEB-JS, CRY-HASH, CRY-WEAK, CRY-IV0, CRY-KEYHARD": (0, 46),
}
APISCAN_KHONG_CO_O_MOBSF = {"NET-HTTP", "LOG-SENS"}


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return 100 * (c - h) / d, 100 * (c + h) / d


def dong(ten, k, n):
    lo, hi = wilson(k, n)
    print(f"{ten:62} {k:>3}/{n:<3} = {100 * k / n:5.1f}%   KTC 95% Wilson {lo:4.1f}–{hi:4.1f}%")


def main():
    units = json.load(open(MAU, encoding="utf-8"))["units"]
    tp = lambda xs: sum(x["label"] == "TP" for x in xs)
    chung = [x for x in units if x["rule"] in MOBSF_CO_LUAT_TUONG_UNG]
    rieng = [x for x in units if x["rule"] not in MOBSF_CO_LUAT_TUONG_UNG]
    dong("MobSF, toàn bộ mẫu", tp(units), len(units))
    dong("MobSF, nhóm luật apiscan cũng có", tp(chung), len(chung))
    dong("MobSF, nhóm luật apiscan không có", tp(rieng), len(rieng))
    print("  luật MobSF không có luật tương ứng:", ", ".join(sorted({x["rule"] for x in rieng})))
    k = sum(v[0] for v in APISCAN_THEO_LUAT.values())
    n = sum(v[1] for v in APISCAN_THEO_LUAT.values())
    dong("apiscan, mọi luật", k, n)
    k2 = sum(v[0] for r, v in APISCAN_THEO_LUAT.items() if r not in APISCAN_KHONG_CO_O_MOBSF)
    n2 = sum(v[1] for r, v in APISCAN_THEO_LUAT.items() if r not in APISCAN_KHONG_CO_O_MOBSF)
    dong("apiscan, bỏ luật MobSF không báo ở mức high/warning", k2, n2)


if __name__ == "__main__":
    main()
