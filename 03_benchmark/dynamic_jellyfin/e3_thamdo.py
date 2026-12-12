"""Thăm dò sau E3 (không thuộc ca ghi trước): tên trường trong phản hồi T7a/T7b/T8b khi dùng token userB.

python3 e3_thamdo.py http://127.0.0.1:8098 server/state.json e3/tham_do.json
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE, STATE, OUT = sys.argv[1:4]
assert urllib.parse.urlsplit(BASE).hostname in ("127.0.0.1", "localhost")
st = json.load(open(STATE))
A, B = st["userA"], st["userB"]


def get(path, token):
    auth = 'MediaBrowser Client="apiscan-lab", Device="lab", DeviceId="lab-userB", Version="1.0"'
    if token:
        auth += f', Token="{token}"'
    r = urllib.request.Request(BASE + path, headers={"Authorization": auth})
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            return resp.status, json.loads(resp.read() or b"null")
    except urllib.error.HTTPError as e:
        return e.code, None


out = {}
s, u = get(f"/Users/{A['id']}", B["token"])
out["T7a"] = {"ma": s, "truong": sorted(u) if u else None,
              "policy_truong": sorted(u["Policy"]) if u and "Policy" in u else None,
              "policy_IsAdministrator": u["Policy"].get("IsAdministrator") if u and "Policy" in u else None,
              "policy_EnabledFolders_so": len(u["Policy"].get("EnabledFolders", [])) if u and "Policy" in u else None}
s, us = get("/Users", B["token"])
out["T7b"] = {"ma": s, "so_nguoi_dung": len(us) if us else 0,
              "ten": sorted(x["Name"] for x in us) if us else None,
              "co_policy": all("Policy" in x for x in us) if us else None}
s, pub = get("/Users/Public", None)
out["Users_Public_khong_token"] = {"ma": s, "so_nguoi_dung": len(pub) if pub else 0}
s, info = get("/System/Info", B["token"])
out["T8b"] = {"ma": s, "truong": sorted(info) if info else None}
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
