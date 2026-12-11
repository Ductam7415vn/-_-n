#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chấm recall của mobsfscan theo TIEU_CHI.md / anh_xa_mobsfscan.json và so với apiscan v1 trên cùng 111 mục.

Chạy:  python3 03_benchmark/recall_vuln/mobsfscan/cham_mobsfscan.py > 03_benchmark/recall_vuln/mobsfscan/ket_qua.txt
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RV = os.path.dirname(HERE)
sys.path.insert(0, RV)
from cham import CHAM_TAY  # noqa: E402

# Lớp của từng bài tập/thành phần — lấy từ bước chấm apiscan (../KET_QUA.md) hoặc tên lớp README nêu.
LOP = {
    "AG08": ["KeyboardCacheActivity"], "AG09": ["InsecureLoggingActivity"], "AG11": ["SQLinjectionActivity"],
    "AG12": ["InputValidationsWebViewURLActivity"], "AG19": ["HardCodeActivity"], "AG20": ["AIChatActivity"],
    "AG21": ["CloudServicesActivity"], "AG30": ["AccessControlIssue1Activity"],
    "OV04": ["WebViewActivity", "DeeplinkActivity"], "OV05": ["LoginActivity"], "OV09": ["DeleteFilesSerializable"],
    "OV11": ["MemoryCorruptionSerializable"], "OV12": ["TheftOverwriteProvider"],
    "OV13": ["LoginActivity", "InsecureLoggerService"], "OV14": ["WeakCrypto"],
}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def hits(raw, rules, files=None, ignore_info=False):
    for rid, r in raw.get("results", {}).items():
        if rid not in rules:
            continue
        if ignore_info and r["metadata"].get("severity") == "INFO":
            continue
        for f in r.get("files", []):
            if files is None or any(os.path.basename(f["file_path"]).startswith(c) for c in files):
                return True
    return False


def n_alerts(raw, ignore_info):
    return sum(len(r.get("files", [])) or 1 for r in raw.get("results", {}).values()
               if not (ignore_info and r["metadata"].get("severity") == "INFO") and r.get("files"))


def main():
    m = load(os.path.join(HERE, "anh_xa_mobsfscan.json"))
    dap = load(os.path.join(RV, "dap_an.json"))
    raw_dir = os.path.join(HERE, "ket_qua_raw")
    tong = {}
    print("=== mobsfscan theo ánh xạ ghi trước ===")
    rows = []
    for app, key, keymap in (("AndroGoat_v2.0.1", "androgoat", m["androgoat"]),
                             ("ovaa_1.0.0_release-unsigned", "ovaa", m["ovaa"])):
        raw = load(os.path.join(raw_dir, f"{app}.json"))
        for item in dap[key]:
            mid = item["id"]
            ms = mid in keymap and hits(raw, set(keymap[mid]), LOP.get(mid))
            msw = mid in keymap and hits(raw, set(keymap[mid]), LOP.get(mid), ignore_info=True)
            kq, _ = CHAM_TAY[app].get(mid, ("bo_sot", None))
            rows.append((key, mid, mid in keymap, ms, msw, bool(item["co_che"]), kq == "co_che"))
        tong[app] = (n_alerts(raw, False), n_alerts(raw, True))
    ap_key = dap["ghera_trong_pham_vi"]
    sec_ms = sec_ap = 0
    for b in sorted(os.listdir(os.path.join(RV, "ghera"))):
        ben = os.path.join(raw_dir, f"{b}__Benign.json")
        if not os.path.exists(ben):
            continue
        name = b.replace("_", "/", 1)
        raw = load(ben)
        rules = set(m["ghera"].get(name, []))
        ms = bool(rules) and hits(raw, rules)
        msw = bool(rules) and hits(raw, rules, ignore_info=True)
        rep = load(os.path.join(RV, "ghera", b, "Benign", "report.json"))
        ap_rules = set(ap_key.get(name, {}).get("co_che", []))
        ap = bool(ap_rules) and any(i["rule_id"] in ap_rules for i in rep["issues"])
        rows.append(("ghera", name, bool(rules), ms, msw, bool(ap_rules), ap))
        sec = os.path.join(raw_dir, f"{b}__Secure.json")
        if ms and os.path.exists(sec):
            sec_ms += hits(load(sec), rules)
        sp = os.path.join(RV, "ghera", b, "Secure", "report.json")
        if ap and os.path.exists(sp):
            sec_ap += any(i["rule_id"] in ap_rules for i in load(sp)["issues"])
        tong.setdefault("ghera", [0, 0])
        tong["ghera"][0] += n_alerts(raw, False)
        tong["ghera"][1] += n_alerts(raw, True)

    def tk(rs, label):
        ms_in = [r for r in rs if r[2]]
        ap_in = [r for r in rs if r[5]]
        print(f"\n{label}: {len(rs)} mục")
        print(f"  mobsfscan: trong phạm vi {len(ms_in)}, phát hiện {sum(r[3] for r in ms_in)} "
              f"(không tính mức INFO: {sum(r[4] for r in ms_in)})")
        print(f"  apiscan v1: trong phạm vi {len(ap_in)}, phát hiện {sum(r[6] for r in ap_in)}")
        print(f"  được ít nhất một công cụ phát hiện: {sum(1 for r in rs if r[3] or r[6])}; "
              f"cả hai: {sum(1 for r in rs if r[3] and r[6])}; chỉ mobsfscan: {sum(1 for r in rs if r[3] and not r[6])}; "
              f"chỉ apiscan: {sum(1 for r in rs if r[6] and not r[3])}")

    for key in ("androgoat", "ovaa", "ghera"):
        tk([r for r in rows if r[0] == key], key)
    tk(rows, "GỘP")
    print("\nChi tiết mục được ít nhất một công cụ phát hiện (mobsfscan / apiscan):")
    for r in rows:
        if r[3] or r[6]:
            print(f"  {r[0]:<9} {r[1]:<62} mobsfscan={'x' if r[3] else '-'} apiscan={'x' if r[6] else '-'}")
    print(f"\nGhera bản Secure còn cảnh báo cùng luật: mobsfscan {sec_ms}, apiscan {sec_ap}")
    print("\nSố cảnh báo mobsfscan (cặp luật–tệp; mọi mức / bỏ INFO):")
    for k, (a, b) in tong.items():
        print(f"  {k:<30} {a:>5} / {b:>5}")


if __name__ == "__main__":
    main()
