"""E2: đọc lịch sử ZAP, đếm đường dẫn OpenAPI đã gửi yêu cầu và đã nhận 2xx (TIEU_CHI.md).

python3 e2_dem.py <zap_url> <api_key> <target> openapi.json <tệp ra .json>
"""
import json
import re
import sys
import urllib.parse
import urllib.request

from e1_khop import norm

zap, key, target, spec_path, out_path = sys.argv[1:6]
spec = json.load(open(spec_path))["paths"]
pats = []
for p in {norm(x): x for x in spec}.values():
    rx = "^" + re.sub(r"\\\{[^}]*\\\}", "[^/]+", re.escape(p.rstrip("/"))) + "/?$"
    pats.append((p, re.compile(rx, re.I), p.count("{")))
pats.sort(key=lambda x: x[2])


def api(path, **q):
    q["apikey"] = key
    with urllib.request.urlopen(f"{zap}/JSON/core/view/{path}/?{urllib.parse.urlencode(q)}", timeout=120) as r:
        return json.loads(r.read().decode())


total = int(api("numberOfMessages", baseurl=target)["numberOfMessages"])
sent: dict[str, set] = {}
ok: set[str] = set()
statuses: dict[str, int] = {}
authed = 0
start = 0
while start < total:
    for m in api("messages", baseurl=target, start=str(start), count="500")["messages"]:
        first = m["requestHeader"].split("\r\n", 1)[0].split(" ")
        if len(first) < 2:
            continue
        method, url = first[0], first[1]
        authed += 'Token="' in m["requestHeader"]
        path = urllib.parse.urlsplit(url).path
        code = m["responseHeader"].split(" ", 2)[1] if m.get("responseHeader") else "0"
        statuses[code[:1] + "xx"] = statuses.get(code[:1] + "xx", 0) + 1
        for p, rx, _ in pats:
            if rx.match(path):
                sent.setdefault(p, set()).add(method)
                if code.startswith("2"):
                    ok.add(p)
                break
    start += 500

res = {"so_thong_diep": total, "theo_ma": dict(sorted(statuses.items())), "co_token": authed,
       "openapi_da_gui": len(sent), "openapi_2xx": len(ok), "openapi_tong": len({norm(x) for x in spec}),
       "danh_sach_2xx": sorted(ok), "danh_sach_da_gui": sorted(sent)}
json.dump(res, open(out_path, "w"), ensure_ascii=False, indent=1)
print({k: v for k, v in res.items() if not k.startswith("danh_sach")})
