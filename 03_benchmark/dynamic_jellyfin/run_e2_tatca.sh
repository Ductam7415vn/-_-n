#!/bin/bash
# Bốn cấu hình E2 lần lượt (TIEU_CHI.md): ./run_e2_tatca.sh > e2_chay.log 2>&1
HERE="$(cd "$(dirname "$0")" && pwd)"
for c in A0 B0 A1 B1; do "$HERE/run_e2.sh" "$c"; done
