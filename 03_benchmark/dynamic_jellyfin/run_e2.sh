#!/bin/bash
# Một cấu hình E2 trên cặp container mới, /config khôi phục từ server/config_snapshot.tgz: ./run_e2.sh <A0|B0|A1|B1>
set -euo pipefail
CFG=$1
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
D="docker --context colima"
PY=/opt/homebrew/bin/python3.14
KEY=$(openssl rand -hex 16)
case $CFG in
  A0|A1) REPORT="$HERE/e1/m_v1/report.json" ;;
  B0|B1) REPORT="$HERE/e1/m_v1plus/report.json" ;;
  *) echo "cấu hình không hợp lệ"; exit 2 ;;
esac
HDR=()
[[ $CFG == *1 ]] && HDR=(--header "@$HERE/server/auth_userB.txt")
OUT="$HERE/e2/$CFG"
mkdir -p "$OUT"

$D rm -f jf-run zap-run >/dev/null 2>&1 || true
$D volume rm -f jfcfg-run >/dev/null 2>&1 || true
$D volume create jfcfg-run >/dev/null
$D run --rm -i -v jfcfg-run:/dst alpine tar xzf - -C /dst < "$HERE/server/config_snapshot.tgz"
$D run -d --name jf-run -p 127.0.0.1:8097:8096 -p 127.0.0.1:8099:8099 -v jfcfg-run:/config \
  apiscan/jf-snapshot:1 >/dev/null
$D run -d --name zap-run --network container:jf-run zaproxy/zap-stable \
  zap.sh -daemon -host 0.0.0.0 -port 8099 -config api.key=$KEY \
  -config api.addrs.addr.name=.* -config api.addrs.addr.regex=true >/dev/null
READY=0
for i in $(seq 1 90); do
  curl -sf http://127.0.0.1:8097/System/Info/Public >/dev/null 2>&1 && \
  curl -sf "http://127.0.0.1:8099/JSON/core/view/version/?apikey=$KEY" >/dev/null 2>&1 && READY=1 && break
  sleep 2
done
[[ $READY == 1 ]] || { echo "[$CFG] máy chủ/ZAP không sẵn sàng sau 180 s"; exit 1; }
echo "[$CFG] $(date '+%H:%M:%S') máy chủ + ZAP sẵn sàng"
T0=$(date +%s)
$PY "$ROOT/04_code/scripts/apiscan.py" dynamic "$REPORT" --target http://127.0.0.1:8096 \
  --zap http://127.0.0.1:8099 --zap-key "$KEY" --spider-minutes 10 --max-minutes 20 ${HDR[@]+"${HDR[@]}"} -o "$OUT" \
  2>&1 | tee "$OUT/log.txt" || true
T1=$(date +%s)
echo "thoi_gian_giay=$((T1-T0))" >> "$OUT/log.txt"
$PY "$HERE/e2_dem.py" http://127.0.0.1:8099 "$KEY" http://127.0.0.1:8096 "$HERE/openapi.json" "$OUT/do_phu.json" \
  | tee -a "$OUT/log.txt"
$D rm -f zap-run jf-run >/dev/null
$D volume rm -f jfcfg-run >/dev/null
echo "[$CFG] $(date '+%H:%M:%S') xong ($((T1-T0)) s)"
