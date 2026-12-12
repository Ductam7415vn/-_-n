"""E1: chấm bản đồ endpoint với openapi.json theo chuẩn so khớp ghi trong TIEU_CHI.md.

python3 e1_khop.py openapi.json TÊN=tệp ...   (tệp là report.json của apiscan hoặc danh sách mỗi dòng một đường dẫn)
"""
import json
import re
import sys
import urllib.parse


def norm(path: str) -> str:
    path = urllib.parse.urlsplit(path).path if "://" in path else path.split("?")[0]
    return re.sub(r"\{[^}]*\}", "{}", path.strip().strip('"')).rstrip("/").lower() or "/"


def load_map(path: str) -> list[str]:
    if path.endswith(".json"):
        return json.load(open(path)).get("endpoints", [])
    return [ln.strip().strip('"') for ln in open(path) if ln.strip()]


def main() -> None:
    spec = json.load(open(sys.argv[1]))["paths"]
    truth = {norm(p): p for p in spec}
    out = {}
    for arg in sys.argv[2:]:
        name, f = arg.split("=", 1)
        eps = sorted(set(load_map(f)))
        hit = {e: truth.get(norm(e)) for e in eps}
        matched = sorted({v for v in hit.values() if v})
        out[name] = {"tong": len(eps), "khop": sum(1 for v in hit.values() if v),
                     "duong_dan_openapi_phu": len(matched), "openapi_tong": len(truth),
                     "khong_khop": [e for e, v in hit.items() if not v], "phu": matched}
        print(f"{name}: khớp {out[name]['khop']}/{len(eps)} · phủ {len(matched)}/{len(truth)} đường dẫn OpenAPI"
              + (f" · không khớp: {out[name]['khong_khop']}" if out[name]["khong_khop"] else ""))
    json.dump(out, open("e1/ket_qua_e1.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
