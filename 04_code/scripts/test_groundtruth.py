#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_groundtruth.py — Bài test tự chấm cho vòng lặp phát triển APIScan.

Khẳng định hai điều sau mỗi lần sửa công cụ:
  1) RECALL trên InsecureBankv2 = 100% trên nhóm lỗ hổng tĩnh (ràng buộc cứng).
  2) Theo dõi PRECISION trên NewPipe (app thật) — in ra để so với vòng trước.

Cách dùng (sau khi đã chạy static_scan.py tạo 2 file JSON):
    python3 static_scan.py --apktool OUT_IB/apktool --jadx OUT_IB/jadx \
        --app-pkg com.android.insecurebankv2 --out-json ib.json
    python3 static_scan.py --apktool OUT_NP/apktool --jadx OUT_NP/jadx \
        --app-pkg org.schabi.newpipe --out-json np.json
    python3 test_groundtruth.py --ib-json ib.json --newpipe-json np.json

Trả về mã thoát != 0 nếu recall InsecureBankv2 < 100% (để dùng trong CI / vòng lặp).
"""
import argparse
import json
import sys

# Nhóm lỗ hổng TĨNH bắt buộc phát hiện trên InsecureBankv2.
# Mỗi mục: mã V + hàm kiểm tra (dựa trên rule_id và/hoặc chuỗi trong location).
IB_GROUND_TRUTH = {
    "V01 khoá cứng":        lambda i: i["rule_id"] == "CRY-KEYLIT" and "CryptoClass" in i["location"],
    "V02 cleartext":        lambda i: i["rule_id"] in ("NET-SDK", "NET-HTTP", "NET-CLEAR"),
    "V05 mật mã yếu (IV)":  lambda i: i["rule_id"] in ("CRY-IV0", "CRY-WEAK"),
    "V06 exported":         lambda i: i["rule_id"] == "CFG-EXPORT",
    "V07 cửa hậu devlogin": lambda i: i["rule_id"] == "API-HIDDEN" or "devlogin" in i.get("evidence", ""),
    "V11 allowBackup":      lambda i: i["rule_id"] == "CFG-BACKUP",
}

# Các cảnh báo trên NewPipe ĐÃ XÁC MINH là báo nhầm (cần công cụ lọc dần).
# Dùng để tính precision = (tổng - FP) / tổng. Khi rule tốt lên, các FP này biến mất.
def is_known_fp_newpipe(i: dict) -> bool:
    loc, ev, rid = i["location"], i.get("evidence", ""), i["rule_id"]
    # 1) NET-HTTP trên mã nâng cấp http->https (startsWith/replace)
    if rid == "NET-HTTP" and ("startsWith" in ev or "replace" in ev):
        return True
    # 2) Log easter egg không nhạy cảm
    if rid == "LOG-SENS" and "unicorn" in ev.lower():
        return True
    # 3) Component buộc phải exported (được coi là FP khi có intent-filter chuẩn)
    if rid == "CFG-EXPORT" and any(x in loc for x in ("MainActivity", "RouterActivity",
                                                      "MediaButtonReceiver", "PanicResponder")):
        return True
    # 4) Truy cập bộ nhớ ngoài là chức năng chính của app tải file
    if rid == "STO-EXT":
        return True
    return False


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["issues"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ib-json", required=True)
    ap.add_argument("--newpipe-json")
    a = ap.parse_args()

    ib = load(a.ib_json)
    print("=== InsecureBankv2 — RECALL (ràng buộc cứng = 100%) ===")
    missed = []
    for name, pred in IB_GROUND_TRUTH.items():
        hit = any(pred(i) for i in ib)
        print(f"  [{'OK ' if hit else 'MISS'}] {name}")
        if not hit:
            missed.append(name)
    recall = (len(IB_GROUND_TRUTH) - len(missed)) / len(IB_GROUND_TRUTH) * 100
    print(f"  => Recall tĩnh: {recall:.0f}%  ({len(IB_GROUND_TRUTH)-len(missed)}/{len(IB_GROUND_TRUTH)})")

    if a.newpipe_json:
        np = load(a.newpipe_json)
        fp = [i for i in np if is_known_fp_newpipe(i)]
        prec = (len(np) - len(fp)) / len(np) * 100 if np else 0
        print("\n=== NewPipe — PRECISION (theo dõi, cần tăng) ===")
        print(f"  Tổng cảnh báo: {len(np)}  |  báo nhầm đã biết còn lại: {len(fp)}")
        print(f"  => Precision ước lượng: {prec:.0f}%")

    if missed:
        print(f"\nFAIL: recall InsecureBankv2 < 100% (thiếu: {missed})")
        return 1
    print("\nPASS: recall InsecureBankv2 = 100%.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
