#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Thực nghiệm 3 (TIEU_CHI.md): mã của app bị R8 dời ra ngoài phạm vi tự suy.

Dấu hiệu ghi trước (A): tệp ngoài phạm vi import/tham chiếu lớp R của một package trong phạm vi.
Dấu hiệu thăm dò (B, thêm sau khi ghi tiêu chí vì R8 thường thay tham chiếu R bằng hằng): tệp nằm trong package làm rối
(mọi đoạn tên ≤ 2 ký tự) ngoài phạm vi, được mã trong phạm vi import trực tiếp.
Với mỗi tập tệp, đếm số cảnh báo v1 sinh ra nếu quét các tệp đó.

    python3 03_benchmark/ablation/r8_pham_vi.py <work_real> <work_vuln>
"""
import glob
import json
import os
import re
import shutil
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "04_code", "scripts"))
import static_scan as ss  # noqa: E402

IMPORT = re.compile(r'^import\s+([\w.]+)\s*;', re.M)


def files_under(src, pkgs):
    out = set()
    for p in pkgs:
        out.update(glob.glob(os.path.join(src, *p.split("."), "**", "*.java"), recursive=True))
    return out


def obfuscated(rel_pkg):
    parts = rel_pkg.split("/")
    return bool(parts) and all(0 < len(x) <= 2 for x in parts)


def alerts_on(files, src):
    if not files:
        return []
    with tempfile.TemporaryDirectory() as tmp:
        for f in files:
            dst = os.path.join(tmp, "sources", os.path.relpath(f, src))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(f, dst)
        issues, _ = ss.scan_code(tmp, None)
    return issues


def analyse(work, scope, label):
    src = os.path.join(work, "jadx", "sources")
    inside = files_under(src, scope)
    allf = set(glob.glob(os.path.join(src, "**", "*.java"), recursive=True))
    outside = allf - inside
    r_refs = re.compile("|".join(rf'\b{re.escape(p)}\.R\b' for p in scope))
    a = {f for f in outside if r_refs.search(open(f, encoding="utf-8", errors="ignore").read())}
    imported = set()
    for f in inside:
        for m in IMPORT.finditer(open(f, encoding="utf-8", errors="ignore").read()):
            path = os.path.join(src, *m.group(1).split(".")) + ".java"
            if path in outside and obfuscated(os.path.relpath(os.path.dirname(path), src)):
                imported.add(path)
    ia, ib = alerts_on(a, src), alerts_on(imported, src)
    return {"app": label, "trong_pham_vi": len(inside), "ngoai_pham_vi": len(outside),
            "A_tep": len(a), "A_canh_bao": len(ia), "B_tep": len(imported), "B_canh_bao": len(ib),
            "B_vi_du": [f"{i.rule_id} {i.location} | {i.evidence[:70]}" for i in ib[:5]]}


def main(w_real, w_vuln):
    rows = []
    for rep in sorted(glob.glob(os.path.join(w_real, "..", "out", "*", "report.json"))):
        m = json.load(open(rep))["meta"]
        rows.append(analyse(os.path.join(w_real, m["apk_sha256"][:16]), m["scope"], m["app"]))
    for rep in sorted(glob.glob(os.path.join(ROOT, "03_benchmark", "recall_vuln", "bao_cao", "*", "report.json"))
                      + glob.glob(os.path.join(ROOT, "03_benchmark", "recall_vuln", "v2", "bao_cao", "*", "v1",
                                               "report.json"))):
        m = json.load(open(rep))["meta"]
        rows.append(analyse(os.path.join(w_vuln, m["apk_sha256"][:16]), m["scope"], m["app"]))
    json.dump(rows, open(os.path.join(os.path.dirname(__file__), "r8_ket_qua.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(f"{'App':<40} {'trong':>6} {'ngoài':>7} {'A tệp':>6} {'A cb':>5} {'B tệp':>6} {'B cb':>5}")
    for r in rows:
        print(f"{r['app']:<40} {r['trong_pham_vi']:>6} {r['ngoai_pham_vi']:>7} {r['A_tep']:>6} {r['A_canh_bao']:>5} "
              f"{r['B_tep']:>6} {r['B_canh_bao']:>5}")
    print(f"\nTổng: A {sum(r['A_tep'] for r in rows)} tệp / {sum(r['A_canh_bao'] for r in rows)} cảnh báo; "
          f"B {sum(r['B_tep'] for r in rows)} tệp / {sum(r['B_canh_bao'] for r in rows)} cảnh báo; "
          f"app có B > 0: {sum(1 for r in rows if r['B_tep'])}/{len(rows)}")
    for r in rows:
        for v in r["B_vi_du"]:
            print(f"  [{r['app']}] {v}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
