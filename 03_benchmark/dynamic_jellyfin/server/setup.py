"""Dựng dữ liệu thử cho Jellyfin cục bộ (TIEU_CHI.md, E3) và ghi id/token ra state.json.

Chỉ chạy với máy chủ ở 127.0.0.1. Tài khoản và mật khẩu dưới đây là giá trị thử của phòng lab.
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8096"
OUT = sys.argv[2] if len(sys.argv) > 2 else "state.json"
assert urllib.parse.urlsplit(BASE).hostname in ("127.0.0.1", "localhost")

ADMIN = ("labadmin", "lab-admin-pass-1")
USERS = {"userA": "lab-user-a-pass", "userB": "lab-user-b-pass"}
CLIENT = 'MediaBrowser Client="apiscan-lab", Device="lab", DeviceId="{dev}", Version="1.0"'


def call(method, path, body=None, token=None, dev="lab-setup", raw=False):
    auth = CLIENT.format(dev=dev) + (f', Token="{token}"' if token else "")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Authorization": auth, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        txt = r.read().decode()
        return txt if raw else (json.loads(txt) if txt else None)


def login(name, pw, dev):
    r = call("POST", "/Users/AuthenticateByName", {"Username": name, "Pw": pw}, dev=dev)
    return r["User"]["Id"], r["AccessToken"]


call("POST", "/Startup/Configuration",
     {"UICulture": "en-US", "MetadataCountryCode": "US", "PreferredMetadataLanguage": "en"})
call("GET", "/Startup/User")
call("POST", "/Startup/User", {"Name": ADMIN[0], "Password": ADMIN[1]})
call("POST", "/Startup/RemoteAccess", {"EnableRemoteAccess": False})
call("POST", "/Startup/Complete")
admin_id, admin_tok = login(*ADMIN, dev="lab-admin")

for lib in ("ThuVienA", "ThuVienB"):
    q = urllib.parse.urlencode({"name": lib, "collectionType": "homevideos", "paths": f"/media/{lib}",
                                "refreshLibrary": "true"})
    call("POST", f"/Library/VirtualFolders?{q}", {"LibraryOptions": {}}, token=admin_tok)
for _ in range(60):
    folders = call("GET", "/Library/VirtualFolders", token=admin_tok)
    items = call("GET", "/Items?recursive=true&includeItemTypes=Photo", token=admin_tok, dev="lab-admin")
    if len(folders) == 2 and items["TotalRecordCount"] >= 6:
        break
    time.sleep(2)
lib_id = {f["Name"]: f["ItemId"] for f in folders}

state = {"base": BASE, "admin": {"id": admin_id}, "libraries": lib_id}
for name, pw in USERS.items():
    u = call("POST", "/Users/New", {"Name": name, "Password": pw}, token=admin_tok)
    pol = u["Policy"]
    pol.update({"EnableAllFolders": False,
                "EnabledFolders": [lib_id["ThuVienA" if name == "userA" else "ThuVienB"]],
                "IsAdministrator": False})
    call("POST", f"/Users/{u['Id']}/Policy", pol, token=admin_tok)
    uid, tok = login(name, pw, dev=f"lab-{name}")
    state[name] = {"id": uid, "token": tok}

a = state["userA"]
items_a = call("GET", f"/Items?userId={a['id']}&recursive=true&includeItemTypes=Photo",
               token=a["token"], dev="lab-userA")["Items"]
item_a = items_a[0]["Id"]
pl = call("POST", "/Playlists", {"Name": "playlist_rieng_A", "Ids": [item_a], "UserId": a["id"],
                                 "MediaType": "Photo", "IsPublic": False}, token=a["token"], dev="lab-userA")
call("POST", f"/UserFavoriteItems/{item_a}?userId={a['id']}", token=a["token"], dev="lab-userA")
call("POST", f"/UserPlayedItems/{items_a[1]['Id']}?userId={a['id']}", token=a["token"], dev="lab-userA")
state["userA"].update({"items": [i["Id"] for i in items_a], "item": item_a, "playlist": pl["Id"]})
b = state["userB"]
state["userB"]["items"] = [i["Id"] for i in call(
    "GET", f"/Items?userId={b['id']}&recursive=true&includeItemTypes=Photo", token=b["token"], dev="lab-userB")["Items"]]

with open(OUT, "w") as f:
    json.dump(state, f, indent=1)
print(json.dumps({k: (v if k != "admin" else "...") for k, v in state.items()}, indent=1)[:1500])
