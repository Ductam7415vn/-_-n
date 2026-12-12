#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Chấm độ nhất quán của chính người gán nhãn (intra-rater): đổi mã S### của phiếu xáo thứ tự về M### rồi so với nhãn gốc
bằng dong_thuan.py score.

    python3 03_benchmark/ground-truth/dong_thuan/tu_gan_lai/cham_tu_gan_lai.py phieu_tu_gan_lai.csv
"""
import csv
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))


def main(filled):
    mp = json.load(open(os.path.join(HERE, "anh_xa_S_M.json"), encoding="utf-8"))
    with open(filled, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["item"] = mp[r["item"]]
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8-sig", newline="") as t:
        w = csv.DictWriter(t, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    subprocess.run([sys.executable, os.path.join(ROOT, "04_code", "scripts", "dong_thuan.py"), "score",
                    "--out", os.path.dirname(HERE), "--filled", t.name], check=True)
    os.unlink(t.name)


if __name__ == "__main__":
    main(sys.argv[1])
