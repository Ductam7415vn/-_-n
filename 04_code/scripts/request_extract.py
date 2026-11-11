# -*- coding: utf-8 -*-
"""
Trích yêu cầu HTTP (phương thức, đường dẫn, tên tham số) từ mã dịch ngược — CHỈ ĐỌC tệp, không gửi yêu cầu.

Hỗ trợ:
  * Apache HttpClient: `new HttpPost(... + "/path")` kèm `new BasicNameValuePair("ten", ...)` ngay sau đó.
    Các lời tạo HttpX liền nhau (không có tham số xen giữa) dùng chung một danh sách tham số, như
    `/login` và `/devlogin` của InsecureBankv2.
  * Retrofit: `@POST("path")` + tham số `@Field`, `@Query`, `@Path`, `@Header`, `@Part`, `@Body` trên chữ ký hàm.
  * OkHttp: `new Request.Builder()` có lời gọi `.url(...)` — đường dẫn lấy từ chuỗi literal hoặc `addPathSegment(s)` trong
    đối số, hay trong phép gán gần nhất của biến được truyền vào; tham số từ `addQueryParameter` của cùng biểu thức,
    `FormBody`/`MultipartBody` và `header`. URL chỉ biết lúc chạy (biến không có literal) thì bỏ qua.

Kết quả dùng để dẫn đường cho quét động (dynamic_scan.auto_requests); giá trị tham số không trích được từ mã
tĩnh nên chỉ có tên.
"""
from __future__ import annotations

import re
import urllib.parse

HTTP_CTOR = re.compile(r'new\s+Http(Get|Post|Put|Delete|Patch)\s*\(')
NAME_VALUE = re.compile(r'new\s+BasicNameValuePair\(\s*"([^"\\]+)"')
STR_LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')
RETROFIT_VERB = re.compile(r'@(?:retrofit2\.http\.)?(GET|POST|PUT|DELETE|PATCH|HEAD)\(\s*(?:value\s*=\s*)?"([^"]*)"\s*\)')
RETROFIT_PARAM = re.compile(r'@(?:retrofit2\.http\.)?(Field|Query|Path|Header|Part)\(\s*(?:value\s*=\s*)?"([^"]+)"')
RETROFIT_BODY = re.compile(r'@(?:retrofit2\.http\.)?Body\b')
PARAM_KIND = {"Field": "form", "Query": "query", "Path": "path", "Header": "header", "Part": "multipart"}
PAIR_WINDOW = 60
OKHTTP_CTOR = re.compile(r'new\s+(?:okhttp3\.)?Request\.Builder\s*\(\s*\)')
OKHTTP_URL = re.compile(r'\.url\(')
OKHTTP_VERB = re.compile(r'\.(post|put|delete|patch|head)\(')
OKHTTP_METHOD = re.compile(r'\.method\(\s*"([A-Za-z]+)"')
OKHTTP_FORM = re.compile(r'\.(?:add|addEncoded)\(\s*"([^"\\]+)"')
OKHTTP_PART = re.compile(r'\.addFormDataPart\(\s*"([^"\\]+)"')
OKHTTP_QUERY = re.compile(r'\.(?:add|addEncoded|set)QueryParameter\(\s*"([^"\\]+)"')
OKHTTP_SEGMENT = re.compile(r'\.addPathSegments?\(\s*"([^"\\]+)"')
OKHTTP_HEADER = re.compile(r'\.(?:header|addHeader)\(\s*"([^"\\]+)"')
OKHTTP_JSON = re.compile(r'application/json|toRequestBody|RequestBody\.create|RequestBody\.Companion')
IDENT = re.compile(r'^[A-Za-z_$][\w$]*$')
OKHTTP_END = re.compile(r'\.build\(\)|new\s+(?:okhttp3\.)?Request\(')
OKHTTP_WINDOW = 25


def _ctor_args(line: str, start: int) -> str:
    depth, i = 1, start
    while i < len(line) and depth:
        if line[i] == '"':
            m = STR_LIT.match(line, i)
            i = m.end() if m else i + 1
            continue
        depth += {"(": 1, ")": -1}.get(line[i], 0)
        i += 1
    return line[start:i - 1] if depth == 0 else line[start:]


def path_from_args(args: str) -> tuple[str, list[str]] | None:
    """Đường dẫn (bỏ query) và tên tham số query từ chuỗi literal cuối cùng trông như URL/đường dẫn."""
    for lit in reversed(STR_LIT.findall(args)):
        if "://" in lit:
            u = urllib.parse.urlsplit(lit)
            if not u.netloc:
                continue
            path, query = u.path or "/", u.query
        elif lit.startswith("/") and len(lit) > 1:
            path, _, query = lit.partition("?")
        else:
            continue
        names = [k for k, _ in urllib.parse.parse_qsl(query, keep_blank_values=True)]
        return path, names
    return None


def extract_httpclient(lines: list[str], loc: str) -> list[dict]:
    reqs: list[dict] = []
    group: list[dict] = []
    group_line = -1
    pairs_seen = True
    for i, ln in enumerate(lines, 1):
        for m in HTTP_CTOR.finditer(ln):
            found = path_from_args(_ctor_args(ln, m.end()))
            if not found:
                continue
            path, qnames = found
            req = {"method": m.group(1).upper(), "path": path, "params": [], "body": None,
                   "source": "HttpClient", "location": f"{loc}:{i}"}
            req["params"] += [{"name": n, "in": "query"} for n in qnames]
            if pairs_seen:
                group = []
                pairs_seen = False
            group.append(req)
            group_line = i
            reqs.append(req)
        for m in NAME_VALUE.finditer(ln):
            if not group or i - group_line > PAIR_WINDOW:
                continue
            pairs_seen = True
            for req in group:
                kind = "query" if req["method"] in ("GET", "DELETE") else "form"
                if all(p["name"] != m.group(1) for p in req["params"]):
                    req["params"].append({"name": m.group(1), "in": kind})
    return reqs


def extract_retrofit(lines: list[str], loc: str) -> list[dict]:
    reqs = []
    for i, ln in enumerate(lines):
        m = RETROFIT_VERB.search(ln)
        if not m:
            continue
        sig = []
        for nxt in lines[i + 1:i + 9]:
            sig.append(nxt)
            if ";" in nxt or "{" in nxt:
                break
        sig_text = " ".join(sig)
        raw = m.group(2)
        if "://" in raw:
            raw = urllib.parse.urlsplit(raw).path
        path, _, query = raw.partition("?")
        params = [{"name": k, "in": "query"} for k, _ in urllib.parse.parse_qsl(query, keep_blank_values=True)]
        for pm in RETROFIT_PARAM.finditer(sig_text):
            params.append({"name": pm.group(2), "in": PARAM_KIND[pm.group(1)]})
        reqs.append({"method": m.group(1), "path": "/" + path.lstrip("/"), "params": params,
                     "body": "json" if RETROFIT_BODY.search(sig_text) else None,
                     "source": "Retrofit", "location": f"{loc}:{i + 1}"})
    return reqs


def _assigned_expr(name: str, lines: list[str]) -> str:
    """Vế phải của phép gán gần nhất `name = ...` (duyệt ngược từ cuối danh sách dòng); rỗng nếu không thấy."""
    assign = re.compile(r'\b' + re.escape(name) + r'\s*=(?!=)(.*)')
    for ln in reversed(lines):
        m = assign.search(ln)
        if m:
            return m.group(1)
    return ""


def extract_okhttp(lines: list[str], loc: str) -> list[dict]:
    starts = [i for i, ln in enumerate(lines) if OKHTTP_CTOR.search(ln)]
    reqs = []
    for n, i in enumerate(starts):
        lo = max(0, i - OKHTTP_WINDOW, starts[n - 1] + 1 if n else 0)
        hi = min(len(lines), i + OKHTTP_WINDOW, starts[n + 1] if n + 1 < len(starts) else len(lines))
        for j in range(i, hi):
            tail = lines[j][OKHTTP_CTOR.search(lines[j]).end():] if j == i else lines[j]
            if OKHTTP_END.search(tail):
                hi = j + 1
                break
        first = lines[i][OKHTTP_CTOR.search(lines[i]).end():]
        after = "\n".join([first] + lines[i + 1:hi])
        both = "\n".join(lines[lo:i] + [first] + lines[i + 1:hi])
        m = OKHTTP_URL.search(after)
        if not m:
            continue
        arg = _ctor_args(after, m.end()).strip()
        if IDENT.match(arg):
            arg = _assigned_expr(arg, lines[lo:i + after[:m.start()].count("\n") + 1])
        found = path_from_args(arg)
        segs = OKHTTP_SEGMENT.findall(arg)
        if not found and segs:
            found = ("/" + "/".join(s.strip("/") for s in segs), [])
        if not found:
            continue
        path, qnames = found
        mm, vm = OKHTTP_METHOD.search(after), OKHTTP_VERB.search(after)
        method = mm.group(1).upper() if mm else vm.group(1).upper() if vm else "GET"
        params = [{"name": q, "in": "query"} for q in qnames + OKHTTP_QUERY.findall(arg)]
        if "FormBody" in both:
            kind = "query" if method in ("GET", "DELETE", "HEAD") else "form"
            params += [{"name": f, "in": kind} for f in OKHTTP_FORM.findall(both)]
        params += [{"name": f, "in": "multipart"} for f in OKHTTP_PART.findall(both)]
        params += [{"name": h, "in": "header"} for h in OKHTTP_HEADER.findall(after)]
        uniq = []
        for p in params:
            if p not in uniq:
                uniq.append(p)
        has_json = method in ("POST", "PUT", "PATCH") and "FormBody" not in both and OKHTTP_JSON.search(both)
        reqs.append({"method": method, "path": path, "params": uniq, "body": "json" if has_json else None,
                     "source": "OkHttp", "location": f"{loc}:{i + 1}"})
    return reqs


def extract_requests(text: str, loc: str) -> list[dict]:
    if "Http" not in text and "@" not in text and "Request.Builder" not in text:
        return []
    lines = text.splitlines()
    out = []
    if "BasicNameValuePair" in text or HTTP_CTOR.search(text):
        out += extract_httpclient(lines, loc)
    if RETROFIT_VERB.search(text):
        out += extract_retrofit(lines, loc)
    if "Request.Builder" in text:
        out += extract_okhttp(lines, loc)
    return out


def merge_requests(reqs: list[dict]) -> list[dict]:
    """Gộp theo (phương thức, đường dẫn): hợp tên tham số, giữ mọi vị trí trong mã."""
    merged: dict[tuple, dict] = {}
    for r in reqs:
        key = (r["method"], r["path"])
        g = merged.setdefault(key, {"method": r["method"], "path": r["path"], "params": [], "body": None,
                                    "source": r["source"], "locations": []})
        for p in r["params"]:
            if p not in g["params"]:
                g["params"].append(p)
        g["body"] = g["body"] or r["body"]
        g["locations"].append(r["location"])
    return sorted(merged.values(), key=lambda r: (r["path"], r["method"]))
