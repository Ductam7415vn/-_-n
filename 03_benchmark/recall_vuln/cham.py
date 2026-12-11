#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chấm recall theo TIEU_CHI.md và dap_an.json (đã khoá trước khi quét, xem KHOA_TRUOC_QUET.txt).

A. AndroGoat, OVAA: mỗi mục có kết quả chấm tay ở CHAM_TAY (vị trí của cảnh báo hoặc thành phần), script kiểm lại rằng
   cảnh báo được viện dẫn thực sự có trong report.json rồi tổng hợp.
B. Ghera: chấm tự động — benchmark trong phạm vi "phát hiện" nếu bản Benign có cảnh báo của một luật co_che; "không phân
   biệt được bản đã sửa" nếu bản Secure vẫn có cảnh báo cùng luật.

Chạy:  python3 03_benchmark/recall_vuln/cham.py > 03_benchmark/recall_vuln/ket_qua.txt
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RANK = {"high": 3, "medium": 2, "low": 1}

# (muc, phan_loai, bang_chung): phan_loai ∈ {"co_che", "dieu_kien", "bo_sot"}; bang_chung = (luật, chuỗi trong location)
# hoặc ("be-mat", tên thành phần). Chấm sau khi quét, đối chiếu mã dịch ngược; lý do ghi ở KET_QUA.md.
CHAM_TAY = {
    "AndroGoat_v2.0.1": {
        "AG03": ("bo_sot", None), "AG04": ("bo_sot", None), "AG07": ("bo_sot", None), "AG09": ("bo_sot", None),
        "AG10": ("dieu_kien", ("WEB-JS", "XSSActivity.java")),
        "AG12": ("dieu_kien", ("WEB-JS", "InputValidationsWebViewURLActivity.java")),
        "AG14": ("dieu_kien", ("be-mat", "owasp.sat.agoat.AccessControl1ViewActivity")),
        "AG15": ("co_che", ("CFG-EXPORT", "AndroidManifest.xml:48")),
        "AG16": ("co_che", ("CFG-EXPORT", "AndroidManifest.xml:38")),
        "AG17": ("co_che", ("CFG-EXPORT", "AndroidManifest.xml:43")),
        "AG19": ("bo_sot", None),
        "AG20": ("co_che", ("CRY-KEYLIT", "AIChatActivity.java")),
        "AG21": ("co_che", ("CRY-KEYLIT", "CloudServicesActivity.java")),
        "AG22": ("co_che", ("NET-HTTP", "TrafficActivity.java")),
        "AG26": ("co_che", ("NET-NSC", "network_security_config.xml")),
        "AG27": ("co_che", ("CFG-DEBUG", "AndroidManifest.xml")),
        "AG28": ("co_che", ("CFG-BACKUP", "AndroidManifest.xml")),
        "AG29": ("dieu_kien", ("be-mat", "owasp.sat.agoat.AccessControl1ViewActivity")),
        "AG30": ("co_che", ("CRY-HASH", "AccessControlIssue1Activity.java")),
    },
    "ovaa_1.0.0_release-unsigned": {
        "OV01": ("dieu_kien", ("be-mat", "oversecured.ovaa.activities.DeeplinkActivity")),
        "OV02": ("dieu_kien", ("be-mat", "oversecured.ovaa.activities.DeeplinkActivity")),
        "OV03": ("dieu_kien", ("be-mat", "oversecured.ovaa.activities.DeeplinkActivity")),
        "OV04": ("dieu_kien", ("WEB-JS", "WebViewActivity.java")),
        "OV05": ("dieu_kien", ("CFG-EXPORT", "AndroidManifest.xml:23")),
        "OV12": ("dieu_kien", ("CFG-EXPORT", "AndroidManifest.xml:52")),
        "OV13": ("dieu_kien", ("be-mat", "oversecured.ovaa.services.InsecureLoggerService")),
        "OV14": ("co_che", ("CRY-KEYHARD", "WeakCrypto.java")),
        "OV17": ("bo_sot", None),
    },
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def kiem_bang_chung(rep, bc):
    luat, cho = bc
    if luat == "be-mat":
        return any(s.get("component") == cho for s in rep.get("attack_surface", [])), None
    hits = [i for i in rep["issues"] if i["rule_id"] == luat and cho in i["location"]]
    return bool(hits), max((RANK.get(i.get("confidence"), 0) for i in hits), default=0)


def phan_a(dap_an):
    print("=== A. Ứng dụng có lỗ hổng cố ý (chưa dùng để chỉnh luật) ===")
    for app, key in (("AndroGoat_v2.0.1", "androgoat"), ("ovaa_1.0.0_release-unsigned", "ovaa")):
        rep = load(os.path.join(HERE, "bao_cao", app, "report.json"))
        items = dap_an[key]
        trong = [m for m in items if m["co_che"]]
        c1 = c1m = c2 = 0
        c2_trong = 0
        for m in items:
            kq, bc = CHAM_TAY[app].get(m["id"], ("bo_sot", None))
            if bc:
                ok, conf = kiem_bang_chung(rep, bc)
                assert ok, f"{app} {m['id']}: không thấy bằng chứng {bc} trong report.json"
            if kq == "co_che":
                assert m["co_che"] and bc[0] in m["co_che"], f"{m['id']}: luật {bc[0]} không thuộc co_che"
                c1 += 1
                c1m += conf >= 2
            elif kq == "dieu_kien":
                c2 += 1
                c2_trong += bool(m["co_che"])
            print(f"  {m['id']} {'trong' if m['co_che'] else 'ngoài':<5} {kq:<9} {m['mo_ta'][:70]}")
        n = len(trong)
        print(f"  → {app}: trong phạm vi {n} mục; đúng cơ chế {c1}/{n} ({c1 / n * 100:.1f}%), ở ≥ medium {c1m}/{n}; "
              f"chỉ đúng điều kiện/thành phần {c2_trong}/{n}; bỏ sót {n - c1 - c2_trong}/{n}")
        print(f"     toàn danh sách {len(items)} mục: được chỉ ra (mức 1 hoặc 2) {c1 + c2}/{len(items)}\n")


def phan_b(dap_an):
    print("=== B. Ghera (snapshot ea1dbe2) ===")
    gdir = os.path.join(HERE, "ghera")
    benches = sorted(d for d in os.listdir(gdir) if os.path.isdir(os.path.join(gdir, d)))
    trong = dap_an["ghera_trong_pham_vi"]
    det = det_m = sec_fp = sec_n = 0
    rows = []
    for b in benches:
        name = b.replace("_", "/", 1)
        ben = os.path.join(gdir, b, "Benign", "report.json")
        sec = os.path.join(gdir, b, "Secure", "report.json")
        if not os.path.exists(ben):
            rows.append((name, "không có báo cáo Benign"))
            continue
        rb = load(ben)
        rules_b = {i["rule_id"] for i in rb["issues"]}
        if name in trong:
            cc = trong[name]["co_che"]
            hits = [i for i in rb["issues"] if i["rule_id"] in cc]
            ok = bool(hits)
            okm = any(RANK.get(i.get("confidence"), 0) >= 2 for i in hits)
            det += ok
            det_m += okm
            s_txt = "—"
            if os.path.exists(sec):
                rs = load(sec)
                still = [i for i in rs["issues"] if i["rule_id"] in cc]
                sec_n += 1
                sec_fp += bool(still)
                s_txt = "vẫn cảnh báo" if still else "hết cảnh báo"
            rows.append((name, f"TRONG  {'phát hiện' if ok else 'BỎ SÓT'}{' (≥medium)' if okm else ''}; Secure: {s_txt}"))
        else:
            rows.append((name, f"ngoài  luật xuất hiện ở Benign: {', '.join(sorted(rules_b)) or '—'}"))
    for n, t in rows:
        print(f"  {n:<66} {t}")
    n = len(trong)
    print(f"\n  → benchmark có báo cáo Benign: {sum(1 for _, t in rows if not t.startswith('không'))}")
    print(f"  → trong phạm vi: phát hiện {det}/{n} ({det / n * 100:.1f}%), ở ≥ medium {det_m}/{n}")
    print(f"  → bản Secure của các benchmark trong phạm vi vẫn còn cảnh báo cùng luật: {sec_fp}/{sec_n}")


def main():
    dap_an = load(os.path.join(HERE, "dap_an.json"))
    phan_a(dap_an)
    if os.path.isdir(os.path.join(HERE, "ghera")):
        phan_b(dap_an)


if __name__ == "__main__":
    main()
