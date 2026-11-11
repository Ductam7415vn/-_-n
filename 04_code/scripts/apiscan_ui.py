#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apiscan_ui — giao diện web cục bộ cho apiscan: quét một APK, quét hàng loạt, sinh baseline, quét động, xem lịch sử.

    python3 apiscan_ui.py                 # mở http://127.0.0.1:8765
    apiscan ui --port 9000 --data-dir ~/apiscan-ui

Mỗi thao tác chạy đúng lệnh `apiscan.py <lệnh> …` dưới dạng tiến trình con, nên kết quả giống hệt dòng lệnh. Nhật ký,
tham số và kết quả của từng lần chạy nằm ở <data-dir>/jobs/<id>/. Máy chủ chỉ lắng nghe trên 127.0.0.1 và từ chối yêu
cầu có Host khác 127.0.0.1/localhost (chặn DNS rebinding). Cổng an toàn của quét động giữ nguyên vì do apiscan.py kiểm tra.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
APISCAN = os.path.join(HERE, "apiscan.py")
DEFAULT_DATA_DIR = os.path.join(os.path.expanduser("~"), "apiscan-ui")
MAX_UPLOAD = 4 * 1024 ** 3
SAFE_NAME = re.compile(r"[^A-Za-z0-9._-]+")
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8",
                 ".csv": "text/csv; charset=utf-8", ".yml": "text/plain; charset=utf-8",
                 ".txt": "text/plain; charset=utf-8", ".png": "image/png", ".css": "text/css; charset=utf-8"}


class JobError(ValueError):
    pass


def _now() -> str:
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _req(p: dict, key: str) -> str:
    v = str(p.get(key) or "").strip()
    if not v:
        raise JobError(f"thiếu '{key}'")
    return v


def _existing(path: str, what: str) -> str:
    path = os.path.abspath(os.path.expanduser(path))
    if not os.path.exists(path):
        raise JobError(f"không thấy {what}: {path}")
    return path


def _opt_file(p: dict, key: str, flag: str, argv: list[str]) -> None:
    if str(p.get(key) or "").strip():
        argv += [flag, _existing(p[key], key)]


def _scan_options(p: dict, argv: list[str], work_dir: str) -> None:
    if p.get("min_confidence") in ("low", "medium", "high"):
        argv += ["--min-confidence", p["min_confidence"]]
    if p.get("export_rules") in ("v1", "v2", "v3"):
        argv += ["--export-rules", p["export_rules"]]
    if p.get("force_decompile"):
        argv.append("--force-decompile")
    _opt_file(p, "config", "--config", argv)
    argv += ["--work-dir", os.path.abspath(os.path.expanduser(p.get("work_dir") or work_dir))]


def build_argv(command: str, p: dict, out: str, work_dir: str, job_dir: str) -> list[str]:
    """Dịch tham số từ form thành dòng lệnh apiscan.py; mọi đường dẫn được kiểm tra tồn tại trước khi chạy."""
    if command == "scan":
        argv = ["scan", _existing(_req(p, "apk"), "tệp APK"), "-o", out]
        for pkg in re.split(r"[\s,]+", str(p.get("app_pkg") or "").strip()):
            if pkg:
                argv += ["--app-pkg", pkg]
        _scan_options(p, argv, work_dir)
        return argv
    if command == "batch":
        paths = [x for x in re.split(r"[\r\n]+", str(p.get("apks") or "")) if x.strip()]
        if not paths:
            raise JobError("thiếu danh sách APK hoặc thư mục")
        argv = ["batch", *[_existing(x.strip(), "APK/thư mục") for x in paths], "-o", out]
        _scan_options(p, argv, work_dir)
        return argv
    if command == "baseline":
        return ["baseline", _existing(_req(p, "report"), "report.json"), "-o", os.path.join(out, "apiscan.yml")]
    if command == "dynamic":
        argv = ["dynamic", _existing(_req(p, "report"), "report.json"), "--target", _req(p, "target"), "-o", out]
        if str(p.get("zap") or "").strip():
            argv += ["--zap", p["zap"].strip()]
        if str(p.get("zap_key") or "").strip():
            key_file = os.path.join(job_dir, "zap_key.txt")
            with open(key_file, "w", encoding="utf-8") as f:
                f.write(p["zap_key"].strip())
            os.chmod(key_file, 0o600)
        for key, flag in (("authorization", "--authorization"), ("zap_json", "--zap-json"),
                          ("seed_requests", "--seed-requests"), ("mobsf_json", "--mobsf-json")):
            _opt_file(p, key, flag, argv)
        if p.get("no_auto_requests"):
            argv.append("--no-auto-requests")
        if str(p.get("max_minutes") or "").strip():
            argv += ["--max-minutes", str(float(p["max_minutes"]))]
        return argv
    raise JobError(f"lệnh không hỗ trợ: {command}")


class JobManager:
    def __init__(self, data_dir: str):
        self.data_dir = os.path.abspath(data_dir)
        self.jobs_dir = os.path.join(self.data_dir, "jobs")
        self.uploads_dir = os.path.join(self.data_dir, "uploads")
        self.work_dir = os.path.join(self.data_dir, "work")
        for d in (self.jobs_dir, self.uploads_dir, self.work_dir):
            os.makedirs(d, exist_ok=True)
        self.lock = threading.Lock()
        self.procs: dict[str, subprocess.Popen] = {}
        self.jobs: dict[str, dict] = {}
        for jid in os.listdir(self.jobs_dir):
            meta = os.path.join(self.jobs_dir, jid, "job.json")
            if os.path.isfile(meta):
                with open(meta, encoding="utf-8") as f:
                    job = json.load(f)
                if job.get("status") == "running":
                    job["status"] = "interrupted"
                self.jobs[jid] = job

    def _save(self, job: dict) -> None:
        with open(os.path.join(self.jobs_dir, job["id"], "job.json"), "w", encoding="utf-8") as f:
            json.dump(job, f, ensure_ascii=False, indent=1)

    def out_dir(self, jid: str) -> str:
        return os.path.join(self.jobs_dir, jid, "out")

    def create(self, command: str, params: dict) -> dict:
        jid = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-") + secrets.token_hex(3)
        job_dir = os.path.join(self.jobs_dir, jid)
        os.makedirs(self.out_dir(jid))
        try:
            argv = build_argv(command, params, self.out_dir(jid), self.work_dir, job_dir)
        except (JobError, ValueError) as exc:
            shutil.rmtree(job_dir, ignore_errors=True)
            raise JobError(str(exc)) from exc
        shown = {k: v for k, v in params.items() if k != "zap_key"}
        job = {"id": jid, "command": command, "params": shown, "argv": argv, "status": "running",
               "created": _now(), "finished": None, "returncode": None}
        self._save(job)
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        key_file = os.path.join(job_dir, "zap_key.txt")
        if os.path.isfile(key_file):
            with open(key_file, encoding="utf-8") as f:
                env["ZAP_API_KEY"] = f.read()
            os.remove(key_file)
        log = open(os.path.join(job_dir, "log.txt"), "w", encoding="utf-8")
        log.write("$ apiscan " + " ".join(argv) + "\n\n")
        log.flush()
        proc = subprocess.Popen([sys.executable, APISCAN, *argv], cwd=job_dir, stdout=log,
                                stderr=subprocess.STDOUT, env=env)
        with self.lock:
            self.jobs[jid] = job
            self.procs[jid] = proc
        threading.Thread(target=self._wait, args=(job, proc, log), daemon=True).start()
        return job

    def _wait(self, job: dict, proc: subprocess.Popen, log) -> None:
        rc = proc.wait()
        log.close()
        with self.lock:
            self.procs.pop(job["id"], None)
            if job["status"] == "running":
                job["status"] = "done" if rc == 0 else "failed"
            job["returncode"] = rc
            job["finished"] = _now()
            self._save(job)

    def cancel(self, jid: str) -> bool:
        with self.lock:
            proc = self.procs.get(jid)
            if not proc:
                return False
            self.jobs[jid]["status"] = "cancelled"
        proc.terminate()
        return True

    def delete(self, jid: str) -> bool:
        with self.lock:
            if jid in self.procs or jid not in self.jobs:
                return False
            self.jobs.pop(jid)
        shutil.rmtree(os.path.join(self.jobs_dir, jid), ignore_errors=True)
        return True

    def listing(self) -> list[dict]:
        with self.lock:
            return sorted((dict(j) for j in self.jobs.values()), key=lambda j: j["id"], reverse=True)

    def detail(self, jid: str) -> dict | None:
        with self.lock:
            job = dict(self.jobs[jid]) if jid in self.jobs else None
        if not job:
            return None
        try:
            with open(os.path.join(self.jobs_dir, jid, "log.txt"), encoding="utf-8", errors="replace") as f:
                job["log"] = f.read()[-200_000:]
        except OSError:
            job["log"] = ""
        out = self.out_dir(jid)
        files = []
        for root, _, names in os.walk(out):
            for n in names:
                rel = os.path.relpath(os.path.join(root, n), out)
                if rel.count(os.sep) <= 2:
                    files.append(rel.replace(os.sep, "/"))
        job["files"] = sorted(files)
        job["out_dir"] = out
        return job

    def reports(self) -> list[dict]:
        """Mọi report.json do các lần quét đã xong sinh ra — dùng cho ô chọn của baseline / quét động."""
        found = []
        for job in self.listing():
            if job["command"] not in ("scan", "batch") or job["status"] != "done":
                continue
            out = self.out_dir(job["id"])
            for root, _, names in os.walk(out):
                if "report.json" in names:
                    path = os.path.join(root, "report.json")
                    found.append({"job": job["id"], "path": path,
                                  "label": f"{job['id']} · {os.path.relpath(root, out)}"})
        return found

    def report_file(self, jid: str, rel: str) -> str:
        base = os.path.realpath(self.out_dir(jid))
        path = os.path.realpath(os.path.join(base, rel or "report.json"))
        if jid not in self.jobs or not path.startswith(base + os.sep) or os.path.basename(path) != "report.json" \
                or not os.path.isfile(path):
            raise JobError("không có report.json này")
        return path

    def source(self, jid: str, rel: str, location: str, context: int = 12) -> dict:
        """Đoạn mã dịch ngược (JADX) hoặc tệp đã giải nén (apktool) quanh vị trí `tệp:dòng` của một cảnh báo."""
        with open(self.report_file(jid, rel), encoding="utf-8") as f:
            sha = json.load(f)["meta"].get("apk_sha256", "")[:16]
        argv = self.jobs[jid]["argv"]
        work = argv[argv.index("--work-dir") + 1] if "--work-dir" in argv else self.work_dir
        root = os.path.realpath(os.path.join(work, sha))
        name, _, line = location.rpartition(":")
        if not line.isdigit():
            name, line = location, "0"
        for sub in ("jadx/sources", "apktool"):
            path = os.path.realpath(os.path.join(root, sub, name))
            if path.startswith(root + os.sep) and os.path.isfile(path):
                break
        else:
            raise JobError(f"không tìm thấy tệp nguồn {name} (đã xoá cache giải nén?)")
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
        target = int(line)
        lo = max(1, target - context) if target else 1
        hi = min(len(lines), target + context) if target else min(len(lines), 60)
        return {"file": os.path.relpath(path, root), "line": target, "start": lo,
                "lines": [x[:400] for x in lines[lo - 1:hi]], "total": len(lines)}

    def _triage_path(self, jid: str) -> str:
        return os.path.join(self.jobs_dir, jid, "triage.json")

    def triage(self, jid: str) -> dict:
        if jid not in self.jobs:
            raise JobError("không có lần chạy này")
        try:
            with open(self._triage_path(jid), encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            return {}

    def set_triage(self, jid: str, body: dict) -> dict:
        rel = str(body.get("report") or "report.json")
        self.report_file(jid, rel)
        key, status = str(body.get("key") or ""), str(body.get("status") or "")
        if not key or status not in TRIAGE_STATUS:
            raise JobError("thiếu khoá cảnh báo hoặc trạng thái không hợp lệ")
        issue = body.get("issue") or {}
        with self.lock:
            data = self.triage(jid)
            entries = data.setdefault(rel, {})
            if status == "":
                entries.pop(key, None)
            else:
                entries[key] = {"status": status, "note": str(body.get("note") or "")[:2000], "updated": _now(),
                                **{k: str(issue.get(k) or "") for k in ("rule_id", "location", "evidence",
                                                                        "fingerprint", "confidence")}}
            with open(self._triage_path(jid), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
        return entries

    def export(self, jid: str, rel: str, kind: str) -> tuple[str, str]:
        """Xuất kết quả rà soát: 'yml' = apiscan.yml bỏ qua các mục Báo nhầm; 'labels' = tệp nhãn kiểu ground-truth."""
        with open(self.report_file(jid, rel), encoding="utf-8") as f:
            meta = json.load(f)["meta"]
        entries = self.triage(jid).get(rel or "report.json", {})
        if kind == "yml":
            lines = [f"# Bỏ qua các cảnh báo đã rà soát là báo nhầm — {meta.get('app', '?')}",
                     f"# SHA-256: {meta.get('apk_sha256', '?')}  xuất lúc {_now()}", "suppress:"]
            seen = set()
            for e in entries.values():
                if e["status"] != "fp" or e["fingerprint"] in seen:
                    continue
                seen.add(e["fingerprint"])
                reason = e["note"] or "báo nhầm (rà soát trên apiscan ui)"
                lines.append(f"  - id: {e['fingerprint']}  # {e['rule_id']} {e['location']}")
                lines.append(f"    reason: {json.dumps(reason, ensure_ascii=False)}")
            if not seen:
                lines[-1] = "suppress: []"
            return "apiscan.yml", "\n".join(lines) + "\n"
        if kind == "labels":
            labels = []
            for e in entries.values():
                if e["status"] not in ("tp", "fp"):
                    continue
                name, _, line = e["location"].rpartition(":")
                labels.append({"rule_id": e["rule_id"], "file": name if line.isdigit() else e["location"],
                               "evidence": e["evidence"], "label": "TP" if e["status"] == "tp" else "FP",
                               "reason": e["note"]})
            doc = {"app": meta.get("app"), "apk_sha256": meta.get("apk_sha256"),
                   "labeled_on": datetime.date.today().isoformat(), "labeled_from": "apiscan ui",
                   "definition": "TP = cảnh báo chỉ đúng một điểm yếu bảo mật có thật; FP = không phải lỗ hổng.",
                   "labels": labels}
            return f"{meta.get('app', 'app')}_labels.json", json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
        raise JobError("kiểu xuất không hỗ trợ")


TRIAGE_STATUS = ("", "tp", "fp", "unsure")


def browse(path: str) -> dict:
    path = os.path.abspath(os.path.expanduser(path or "~"))
    if os.path.isfile(path):
        path = os.path.dirname(path)
    entries = []
    try:
        for name in sorted(os.listdir(path), key=str.lower):
            if name.startswith("."):
                continue
            full = os.path.join(path, name)
            is_dir = os.path.isdir(full)
            if is_dir or name.lower().endswith((".apk", ".json", ".yml", ".yaml", ".txt")):
                entries.append({"name": name, "path": full, "dir": is_dir})
    except OSError as exc:
        return {"path": path, "parent": os.path.dirname(path), "entries": [], "error": str(exc)}
    return {"path": path, "parent": os.path.dirname(path), "entries": entries}


class Handler(BaseHTTPRequestHandler):
    server_version = "apiscan-ui"
    manager: JobManager
    port: int

    def log_message(self, fmt, *args):
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").lower()
        return host in (f"127.0.0.1:{self.port}", f"localhost:{self.port}")

    def _send(self, status: int, body: bytes, ctype: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, status: int = 200) -> None:
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _error(self, status: int, msg: str) -> None:
        self._json({"error": msg}, status)

    def _body_json(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        if n > 1_000_000:
            raise JobError("yêu cầu quá lớn")
        try:
            return json.loads(self.rfile.read(n) or b"{}")
        except json.JSONDecodeError as exc:
            raise JobError("JSON không hợp lệ") from exc

    def _route(self, method: str) -> None:
        if not self._host_ok():
            return self._error(HTTPStatus.FORBIDDEN, "chỉ truy cập qua 127.0.0.1 hoặc localhost")
        url = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(url.query))
        parts = [urllib.parse.unquote(x) for x in url.path.split("/") if x]
        m = self.manager
        try:
            if method == "GET" and not parts:
                return self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
            if parts[:1] != ["api"] and parts[:1] != ["files"]:
                return self._error(404, "không có trang này")
            if parts[0] == "files" and method == "GET" and len(parts) >= 3:
                return self._file(parts[1], parts[2:])
            api = parts[1:]
            if method == "GET" and api == ["jobs"]:
                return self._json(m.listing())
            if method == "GET" and api == ["reports"]:
                return self._json(m.reports())
            if method == "GET" and api == ["browse"]:
                return self._json(browse(q.get("path", "")))
            if method == "GET" and len(api) == 2 and api[0] == "jobs":
                job = m.detail(api[1])
                return self._json(job) if job else self._error(404, "không có lần chạy này")
            if method == "POST" and api == ["jobs"]:
                body = self._body_json()
                return self._json(m.create(str(body.get("command")), body.get("params") or {}), 201)
            if method == "POST" and len(api) == 3 and api[0] == "jobs" and api[2] == "cancel":
                return self._json({"ok": m.cancel(api[1])})
            if method == "DELETE" and len(api) == 2 and api[0] == "jobs":
                return self._json({"ok": m.delete(api[1])})
            if method == "PUT" and api == ["upload"]:
                return self._upload(q.get("name", "upload.bin"))
            if len(api) == 3 and api[0] == "jobs" and api[2] == "source" and method == "GET":
                return self._json(m.source(api[1], q.get("report", "report.json"), q.get("loc", "")))
            if len(api) == 3 and api[0] == "jobs" and api[2] == "triage":
                if method == "GET":
                    return self._json(m.triage(api[1]))
                if method == "PUT":
                    return self._json(m.set_triage(api[1], self._body_json()))
            if len(api) == 3 and api[0] == "jobs" and api[2] == "export" and method == "GET":
                name, text = m.export(api[1], q.get("report", "report.json"), q.get("kind", ""))
                body = text.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.send_header("Content-Disposition", f"attachment; filename=\"{SAFE_NAME.sub('_', name)}\"")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return None
            return self._error(404, "không có API này")
        except JobError as exc:
            return self._error(HTTPStatus.BAD_REQUEST, str(exc))

    def _file(self, jid: str, rel: list[str]) -> None:
        if jid not in self.manager.jobs:
            return self._error(404, "không có lần chạy này")
        base = os.path.realpath(self.manager.out_dir(jid))
        path = os.path.realpath(os.path.join(base, *rel))
        if not path.startswith(base + os.sep) or not os.path.isfile(path):
            return self._error(404, "không có tệp này")
        ctype = CONTENT_TYPES.get(os.path.splitext(path)[1].lower(), "application/octet-stream")
        with open(path, "rb") as f:
            self._send(200, f.read(), ctype)

    def _upload(self, name: str) -> None:
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0 or n > MAX_UPLOAD:
            raise JobError("tệp rỗng hoặc quá lớn")
        name = SAFE_NAME.sub("_", os.path.basename(name)).strip("._") or "upload.bin"
        dest_dir = os.path.join(self.manager.uploads_dir, datetime.datetime.now().strftime("%Y%m%d-%H%M%S-")
                                + secrets.token_hex(2))
        os.makedirs(dest_dir)
        dest = os.path.join(dest_dir, name)
        left = n
        with open(dest, "wb") as f:
            while left:
                chunk = self.rfile.read(min(left, 1 << 20))
                if not chunk:
                    break
                f.write(chunk)
                left -= len(chunk)
        if left:
            shutil.rmtree(dest_dir, ignore_errors=True)
            raise JobError("tải lên bị ngắt giữa chừng")
        self._json({"path": dest, "size": n}, 201)

    def do_GET(self):
        self._route("GET")

    def do_POST(self):
        self._route("POST")

    def do_PUT(self):
        self._route("PUT")

    def do_DELETE(self):
        self._route("DELETE")


def make_server(data_dir: str, port: int) -> ThreadingHTTPServer:
    handler = type("BoundHandler", (Handler,), {"manager": JobManager(data_dir), "port": port})
    srv = ThreadingHTTPServer(("127.0.0.1", port), handler)
    handler.port = srv.server_address[1]
    return srv


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="apiscan ui", description="Giao diện web cục bộ cho apiscan")
    p.add_argument("--port", type=int, default=8765, help="Cổng (mặc định 8765)")
    p.add_argument("--data-dir", default=DEFAULT_DATA_DIR, help=f"Nơi lưu lần chạy và tệp tải lên (mặc định {DEFAULT_DATA_DIR})")
    p.add_argument("--no-browser", action="store_true", help="Không tự mở trình duyệt")
    a = p.parse_args(argv)
    srv = make_server(a.data_dir, a.port)
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print(f"apiscan UI: {url}  (dữ liệu: {os.path.abspath(a.data_dir)}) — Ctrl+C để dừng")
    if not a.no_browser:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


PAGE = r"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>apiscan</title>
<style>
body{font-family:system-ui,-apple-system,Segoe UI,Arial,sans-serif;margin:0;background:#f6f6f4;color:#1b1b1b;font-size:14px}
header{background:#1d2b44;color:#fff;padding:10px 16px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
header b{font-size:16px}
nav button{background:none;border:1px solid #5a6b8a;color:#fff;padding:6px 12px;border-radius:4px;cursor:pointer;margin-right:4px}
nav button.on{background:#fff;color:#1d2b44}
main{display:grid;grid-template-columns:minmax(320px,420px) 1fr;gap:16px;padding:16px}
@media(max-width:900px){main{grid-template-columns:1fr}}
section{background:#fff;border:1px solid #ddd;border-radius:6px;padding:12px;min-width:0}
h2{font-size:15px;margin:0 0 10px}h3{font-size:14px;margin:16px 0 6px}
label{display:block;margin:8px 0 2px;font-weight:600}
input[type=text],input[type=number],textarea,select{width:100%;box-sizing:border-box;padding:6px;border:1px solid #bbb;border-radius:4px;font:inherit}
textarea{min-height:70px;font-family:ui-monospace,Menlo,monospace;font-size:12px}
.row{display:flex;gap:6px;align-items:center}.row>*{flex:1}.row>button{flex:none}
button{padding:6px 12px;border:1px solid #888;background:#eee;border-radius:4px;cursor:pointer;font:inherit;white-space:nowrap}
button.primary{background:#1d4ed8;color:#fff;border-color:#1d4ed8}
.hint{color:#666;font-size:12px;margin:2px 0;overflow-wrap:anywhere}
.chk{font-weight:normal;display:flex;gap:6px;align-items:center}
table{border-collapse:collapse;width:100%;font-size:12px}
th,td{border:1px solid #ddd;padding:4px 6px;text-align:left;vertical-align:top;overflow-wrap:break-word}
th{background:#f0f0ec;position:sticky;top:0}
pre{background:#111;color:#ddd;padding:8px;max-height:300px;overflow:auto;font-size:12px;white-space:pre-wrap;word-break:break-all}
code{font-family:ui-monospace,Menlo,monospace;font-size:12px;overflow-wrap:anywhere}
.st-running{color:#b45309}.st-done{color:#15803d}.st-failed,.st-interrupted,.st-cancelled{color:#b91c1c}
.c-high{background:#fde2e2}.c-medium{background:#fff4d6}.c-low{background:#eef}
.chips span{display:inline-block;border:1px solid #ccc;border-radius:10px;padding:1px 8px;margin:2px;font-size:12px}
.scroll{max-height:520px;overflow:auto}
#browser{border:1px solid #bbb;max-height:220px;overflow:auto;margin-top:4px;display:none;background:#fafafa}
#browser div{padding:2px 6px;cursor:pointer}#browser div:hover{background:#e6eefc}
.err{color:#b91c1c;margin-top:6px}
a{color:#1d4ed8}
.t-tp{background:#fecaca}.t-fp{background:#d1fae5}.t-unsure{background:#e9d5ff}
.srcrow td{background:#fafafa;padding:0}.src{margin:0;max-height:360px;background:#0f172a;color:#e2e8f0}
.src .hl{background:#854d0e;color:#fff;display:block}
.tri select{width:auto;padding:2px}.tri input{margin-top:4px;padding:3px;font-size:12px}
.bar{display:flex;gap:12px;flex-wrap:wrap;align-items:center;background:#f0f4ff;border:1px solid #c7d2fe;padding:8px;border-radius:4px;margin:6px 0}
</style></head><body>
<header><b>apiscan</b><nav id="tabs"></nav><span class="hint" style="color:#cbd5e1">chỉ chạy trên máy này · phân tích tĩnh chỉ đọc APK</span></header>
<main>
<section id="form"></section>
<section id="detail"><h2>Kết quả</h2><p class="hint">Chọn một lần chạy ở tab "Lịch sử" hoặc bắt đầu quét.</p></section>
</main>
<script>
const $=s=>document.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const api=async(path,opt={})=>{const r=await fetch(path,opt);const j=await r.json().catch(()=>({}));if(!r.ok)throw new Error(j.error||r.statusText);return j;};
const TABS={scan:'Quét 1 APK',batch:'Quét hàng loạt',baseline:'Baseline',dynamic:'Quét động',history:'Lịch sử'};
let tab='scan',current=null,timer=null,browseTarget=null;

function renderTabs(){$('#tabs').innerHTML=Object.entries(TABS).map(([k,v])=>`<button data-t="${k}" class="${k===tab?'on':''}">${v}</button>`).join('');
 document.querySelectorAll('#tabs button').forEach(b=>b.onclick=()=>{tab=b.dataset.t;renderTabs();renderForm();});}

const field=(id,label,hint='',browseKind='')=>`<label for="${id}">${label}</label><div class="row"><input type="text" id="${id}">${browseKind?`<button type="button" onclick="openBrowse('${id}')">Chọn…</button>`:''}</div>${hint?`<p class="hint">${hint}</p>`:''}`;
const uploadField=(id,accept)=>`<div class="row"><input type="file" id="${id}_up" accept="${accept}"><button type="button" onclick="upload('${id}')">Tải lên</button></div>`;
const scanOpts=()=>`
<label for="min_confidence">Ngưỡng tin cậy</label><select id="min_confidence"><option value="">low — mọi cảnh báo</option><option value="medium" selected>medium (khuyến nghị)</option><option value="high">high</option></select>
<label for="export_rules">Bộ luật CFG-EXPORT</label><select id="export_rules"><option value="v1">v1 — mặc định (Chương 3)</option><option value="v2">v2 — thử nghiệm holdout 10</option><option value="v3">v3 — thử nghiệm holdout 11</option></select>
${field('config','Tệp cấu hình YAML (tuỳ chọn)','Tắt luật, bỏ qua cảnh báo đã xác nhận. Tạo nhanh bằng tab Baseline.','file')}
${field('work_dir','Thư mục làm việc (tuỳ chọn)','Nơi lưu kết quả giải nén theo SHA-256; để trống = thư mục dữ liệu của giao diện.','dir')}
<label class="chk"><input type="checkbox" id="force_decompile"> Giải nén lại dù đã có cache</label>`;

async function reportSelect(id){const rs=await api('/api/reports').catch(()=>[]);
 return `<label for="${id}_pick">Báo cáo từ lần quét trước</label><select id="${id}_pick" onchange="if(this.value)$('#${id}').value=this.value"><option value="">— chọn —</option>${rs.map(r=>`<option value="${esc(r.path)}">${esc(r.label)}</option>`).join('')}</select>`;}

async function renderForm(){const f=$('#form');let h='';
 if(tab==='scan')h=`<h2>Quét một APK</h2>${field('apk','Tệp APK','Đường dẫn trên máy, chọn trong cây thư mục, hoặc tải lên.','file')}${uploadField('apk','.apk')}
  ${field('app_pkg','Phạm vi mã (tuỳ chọn)','Package mã của app, cách nhau bằng dấu phẩy. Để trống = tự suy từ Manifest.')}${scanOpts()}`;
 if(tab==='batch')h=`<h2>Quét hàng loạt</h2><label for="apks">Tệp APK hoặc thư mục (mỗi dòng một mục)</label><textarea id="apks"></textarea>
  <div class="row"><button type="button" onclick="openBrowse('apks',true)">Thêm từ cây thư mục…</button></div>${uploadField('apks','.apk')}${scanOpts()}`;
 if(tab==='baseline')h=`<h2>Sinh baseline</h2><p class="hint">Tạo apiscan.yml bỏ qua mọi cảnh báo hiện có của một báo cáo — dùng làm "Tệp cấu hình YAML" cho lần quét sau để chỉ thấy cảnh báo mới.</p>
  ${await reportSelect('report')}${field('report','report.json','','file')}`;
 if(tab==='dynamic')h=`<h2>Quét động (OWASP ZAP)</h2><p class="hint"><b>Chỉ</b> chạy với máy chủ bạn được phép kiểm thử. Mục tiêu ngoài loopback/mạng riêng bắt buộc có tệp văn bản cho phép (SHA-256 được ghi vào báo cáo).</p>
  ${await reportSelect('report')}${field('report','report.json (bản đồ endpoint từ phân tích tĩnh)','','file')}
  ${field('target','URL máy chủ API','vd http://127.0.0.1:8888')}
  ${field('authorization','Tệp văn bản cho phép','Bắt buộc nếu mục tiêu không phải mạng riêng.','file')}${uploadField('authorization','')}
  ${field('zap','Địa chỉ API của ZAP','Mặc định http://127.0.0.1:8090')}
  <label for="zap_key">Khoá API của ZAP</label><input type="text" id="zap_key" autocomplete="off"><p class="hint">Truyền qua biến môi trường, không ghi vào lịch sử.</p>
  ${field('zap_json','Cảnh báo ZAP đã xuất (tuỳ chọn)','Dùng thay vì gọi ZAP.','file')}
  ${field('seed_requests','Tệp yêu cầu mẫu (tuỳ chọn)',"Mỗi dòng 'METHOD /path [body form]'; thay yêu cầu tự trích cùng phương thức + đường dẫn.",'file')}
  ${field('mobsf_json','Báo cáo JSON của MobSF (tuỳ chọn)','','file')}
  <label for="max_minutes">Giới hạn active scan (phút)</label><input type="number" id="max_minutes" value="60" min="1">
  <label class="chk"><input type="checkbox" id="no_auto_requests"> Không tự sinh yêu cầu mẫu từ mã</label>`;
 if(tab==='history'){h=`<h2>Lịch sử</h2><div id="jobs" class="scroll"></div>`;f.innerHTML=h;return loadJobs();}
 f.innerHTML=h+`<div id="browser"></div><p style="margin-top:12px"><button class="primary" onclick="run()">Chạy</button></p><div class="err" id="ferr"></div>`;}

async function openBrowse(target,multi=false,path=''){browseTarget={target,multi};const b=$('#browser');b.style.display='block';
 const cur=path||($('#'+target).value.split('\n').pop()||'');const d=await api('/api/browse?path='+encodeURIComponent(cur));
 b.innerHTML=`<div><b>${esc(d.path)}</b> <a onclick="event.stopPropagation();$('#browser').style.display='none'">[đóng]</a></div>
  <div data-p="${esc(d.parent)}" data-dir="1">⬆ ..</div>${d.path?`<div data-p="${esc(d.path)}" data-pick="1">✔ Chọn thư mục này</div>`:''}
  ${d.entries.map(e=>`<div data-p="${esc(e.path)}" data-dir="${e.dir?1:''}">${e.dir?'📁':'📄'} ${esc(e.name)}</div>`).join('')}${d.error?`<div class="err">${esc(d.error)}</div>`:''}`;
 b.querySelectorAll('div[data-p]').forEach(el=>el.onclick=()=>{const p=el.dataset.p;
  if(el.dataset.dir&&!el.dataset.pick)return openBrowse(target,multi,p);pick(p);});}
function pick(p){const {target,multi}=browseTarget;const el=$('#'+target);
 if(multi)el.value=(el.value.trim()?el.value.trim()+'\n':'')+p;else el.value=p;$('#browser').style.display='none';}

async function upload(id){const inp=$('#'+id+'_up');if(!inp.files.length)return;const file=inp.files[0];$('#ferr').textContent='Đang tải lên '+file.name+'…';
 try{const r=await api('/api/upload?name='+encodeURIComponent(file.name),{method:'PUT',body:file});
  const el=$('#'+id);if(el.tagName==='TEXTAREA')el.value=(el.value.trim()?el.value.trim()+'\n':'')+r.path;else el.value=r.path;$('#ferr').textContent='';}
 catch(e){$('#ferr').textContent='Lỗi: '+e.message;}}

async function run(){const params={};document.querySelectorAll('#form input,#form select,#form textarea').forEach(el=>{
  if(!el.id||el.type==='file'||el.id.endsWith('_pick'))return;params[el.id]=el.type==='checkbox'?el.checked:el.value;});
 try{const job=await api('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({command:tab,params})});
  $('#ferr').textContent='';showJob(job.id);}catch(e){$('#ferr').textContent='Lỗi: '+e.message;}}

async function loadJobs(){const js=await api('/api/jobs');$('#jobs').innerHTML=js.length?`<table><tr><th>Lần chạy</th><th>Lệnh</th><th>Trạng thái</th><th></th></tr>${js.map(j=>`
 <tr><td><a href="#" onclick="showJob('${j.id}');return false">${esc(j.id)}</a><br><span class="hint">${esc(j.created)}</span></td><td>${esc(TABS[j.command]||j.command)}<br><span class="hint">${esc(shortArg(j))}</span></td>
 <td class="st-${j.status}">${esc(j.status)}</td><td><button onclick="delJob('${j.id}')">Xoá</button></td></tr>`).join('')}</table>`:'<p class="hint">Chưa có lần chạy nào.</p>';}
const shortArg=j=>{const p=j.params||{};return (p.apk||p.report||p.apks||'').toString().split(/[\\/\n]/).filter(Boolean).slice(-1)[0]||'';};
async function delJob(id){if(!confirm('Xoá lần chạy '+id+' và toàn bộ kết quả của nó?'))return;await api('/api/jobs/'+id,{method:'DELETE'});loadJobs();}

async function showJob(id){clearTimeout(timer);current=id;if(location.hash!=='#job='+id)history.replaceState(null,'','#job='+id);const j=await api('/api/jobs/'+id);if(current!==id)return;
 const f=p=>`/files/${id}/${p.split('/').map(encodeURIComponent).join('/')}`;
 const links=j.files.filter(p=>/\.(html|json|csv|yml)$/.test(p)&&p.split('/').length<=2);
 let h=`<h2>${esc(TABS[j.command]||j.command)} · ${esc(j.id)} · <span class="st-${j.status}">${esc(j.status)}</span>${j.returncode!==null?` (mã thoát ${j.returncode})`:''}</h2>
 <p class="hint">Bắt đầu ${esc(j.created)}${j.finished?' · xong '+esc(j.finished):''} · kết quả ở <code>${esc(j.out_dir)}</code></p>
 ${j.status==='running'?`<button onclick="api('/api/jobs/${id}/cancel',{method:'POST'}).then(()=>showJob('${id}'))">Dừng</button>`:''}
 <h3>Nhật ký</h3><pre id="log">${esc(j.log)}</pre>`;
 if(links.length)h+=`<h3>Tệp kết quả</h3><div class="chips">${links.map(p=>`<span><a href="${f(p)}" target="_blank" rel="noopener">${esc(p)}</a></span>`).join('')}</div>`;
 h+='<div id="view"></div>';$('#detail').innerHTML=h;const lg=$('#log');lg.scrollTop=lg.scrollHeight;
 if(j.status==='running'){timer=setTimeout(()=>showJob(id),1500);return;}
 if(j.status!=='done')return;
 if(j.command==='scan'&&j.files.includes('report.json'))renderReport(await api(f('report.json')),f('report.html'),'#view',{job:id,rel:'report.json'});
 if(j.command==='batch'&&j.files.includes('summary.json'))renderBatch(await api(f('summary.json')),id,f);
 if(j.command==='baseline'&&j.files.includes('apiscan.yml')){const t=await (await fetch(f('apiscan.yml'))).text();
  $('#view').innerHTML=`<h3>apiscan.yml</h3><p class="hint">Dùng đường dẫn sau làm "Tệp cấu hình YAML" khi quét lại: <code>${esc(j.out_dir+'/apiscan.yml')}</code></p><pre>${esc(t)}</pre>`;}
 if(j.command==='dynamic'&&j.files.includes('merged.json'))renderDynamic(await api(f('merged.json')),f('merged.html'));}

const count=(xs,k)=>xs.reduce((m,x)=>(m[x[k]]=(m[x[k]]||0)+1,m),{});
const chips=o=>`<div class="chips">${Object.entries(o).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<span>${esc(k==='null'||k==='undefined'||k===''?'—':k)}: <b>${v}</b></span>`).join('')}</div>`;

async function renderReport(r,htmlUrl,into='#view',ctx=null){const m=r.meta||{},is=r.issues||[];
 let h=`<h3>Báo cáo: ${esc(m.app)}</h3><p class="hint">APK <code>${esc(m.apk)}</code> · SHA-256 <code>${esc((m.apk_sha256||'').slice(0,16))}…</code> · phạm vi mã <code>${esc((m.scope||[]).join(', '))}</code> · ${esc(m.time)}${m.min_confidence?' · ngưỡng ≥ '+esc(m.min_confidence):''}${m.export_rules?' · CFG-EXPORT '+esc(m.export_rules):''}</p>
 ${htmlUrl?`<p><a href="${htmlUrl}" target="_blank" rel="noopener">Mở báo cáo HTML đầy đủ ↗</a></p>`:''}
 <p><b>${is.length}</b> cảnh báo · ${(r.endpoints||[]).length} endpoint · ${(r.requests||[]).length} yêu cầu HTTP · ${(r.attack_surface||[]).length} thành phần bề mặt tiếp nhận · ${(r.suppressed||[]).length} đã bỏ qua</p>
 <b>Theo độ tin cậy</b>${chips(count(is,'confidence'))}<b>Theo mức nghiêm trọng</b>${chips(count(is,'severity'))}<b>Theo OWASP Mobile 2024</b>${chips(count(is,'owasp'))}<b>Theo luật</b>${chips(count(is,'rule_id'))}
 <h3>Cảnh báo</h3>${ctx?'<div class="bar" id="tribar"></div>':''}<div class="row"><select id="fconf"><option value="">mọi tầng tin cậy</option><option>high</option><option>medium</option><option>low</option></select>
 <select id="frule"><option value="">mọi luật</option>${Object.keys(count(is,'rule_id')).sort().map(x=>`<option>${esc(x)}</option>`).join('')}</select><input type="text" id="fq" placeholder="tìm trong vị trí / bằng chứng / ghi chú">${ctx?'<select id="ftri"><option value="">mọi kết quả rà soát</option><option value="none">chưa rà</option><option value="tp">lỗ hổng thật</option><option value="fp">báo nhầm</option><option value="unsure">chưa chắc</option></select>':''}</div>
 <div class="scroll"><table id="itab"></table></div>
 <h3>Endpoint (${(r.endpoints||[]).length})</h3><div class="scroll" style="max-height:220px"><table>${(r.endpoints||[]).map(e=>`<tr><td><code>${esc(e)}</code></td></tr>`).join('')}</table></div>
 <h3>Yêu cầu HTTP trích từ mã (${(r.requests||[]).length})</h3><div class="scroll" style="max-height:260px"><table><tr><th>Phương thức</th><th>Đường dẫn</th><th>Tham số</th><th>Nguồn</th><th>Vị trí</th></tr>${(r.requests||[]).map(q=>`<tr><td>${esc(q.method)}</td><td><code>${esc(q.path)}</code></td><td>${esc((q.params||[]).map(p=>p.name+':'+p.in).join(', '))}${q.body?' · body '+esc(q.body):''}</td><td>${esc(q.source)}</td><td><code>${esc((q.locations||[]).join(' '))}</code></td></tr>`).join('')}</table></div>
 <h3>Bề mặt tiếp nhận intent (${(r.attack_surface||[]).length})</h3><div class="scroll" style="max-height:260px"><table><tr><th>Thành phần</th><th>Loại</th><th>Exported</th><th>Action</th><th>Lý do</th></tr>${(r.attack_surface||[]).map(s=>`<tr><td><code>${esc(s.component)}</code></td><td>${esc(s.type)}</td><td>${esc(s.exported)}</td><td><code>${esc([...new Set(s.actions||[])].join(', '))}</code></td><td>${esc(s.reason)}</td></tr>`).join('')}</table></div>
 ${(r.suppressed||[]).length?`<h3>Đã bỏ qua theo cấu hình (${r.suppressed.length})</h3><div class="scroll" style="max-height:220px"><table><tr><th>Luật</th><th>Vị trí</th><th>Bằng chứng</th><th>Lý do bỏ qua</th></tr>${r.suppressed.map(s=>`<tr><td>${esc(s.rule_id)}</td><td><code>${esc(s.location)}</code></td><td><code>${esc(s.evidence)}</code></td><td>${esc(s.suppress_reason)}</td></tr>`).join('')}</table></div>`:''}`;
 $(into).innerHTML=h;
 const T=ctx?((await api(`/api/jobs/${ctx.job}/triage`).catch(()=>({})))[ctx.rel]||{}):{};
 const key=i=>i.fingerprint+'|'+i.location;
 const TL={tp:'Lỗ hổng thật',fp:'Báo nhầm',unsure:'Chưa chắc'};
 const bar=()=>{if(!ctx)return;const v=is.map(i=>(T[key(i)]||{}).status).filter(Boolean);const tp=v.filter(x=>x==='tp').length,fp=v.filter(x=>x==='fp').length,un=v.filter(x=>x==='unsure').length;
  const q=`report=${encodeURIComponent(ctx.rel)}`;
  $('#tribar').innerHTML=`<b>Rà soát: ${v.length}/${is.length}</b><span>Lỗ hổng thật <b>${tp}</b></span><span>Báo nhầm <b>${fp}</b></span><span>Chưa chắc <b>${un}</b></span>
   <span>Precision tạm tính: <b>${tp+fp?(100*tp/(tp+fp)).toFixed(1)+'% ('+tp+'/'+(tp+fp)+')':'—'}</b></span>
   <a href="/api/jobs/${ctx.job}/export?${q}&kind=yml">Tải apiscan.yml (bỏ qua các mục báo nhầm)</a><a href="/api/jobs/${ctx.job}/export?${q}&kind=labels">Tải tệp nhãn JSON</a>`;};
 const save=async(i,status,note)=>{const k=key(i);
  const res=await api(`/api/jobs/${ctx.job}/triage`,{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({report:ctx.rel,key:k,status,note,issue:i})});
  for(const x in T)delete T[x];Object.assign(T,res);bar();};
 const draw=()=>{const c=$('#fconf').value,ru=$('#frule').value,q=$('#fq').value.toLowerCase(),tr=ctx?$('#ftri').value:'';
  const rows=is.filter(i=>(!c||i.confidence===c)&&(!ru||i.rule_id===ru)&&(!q||(i.location+' '+i.evidence+' '+i.note+' '+i.title).toLowerCase().includes(q))
   &&(!tr||(tr==='none'?!T[key(i)]:(T[key(i)]||{}).status===tr)));
  const cols=ctx?9:7;
  $('#itab').innerHTML=`<tr>${ctx?'<th>Rà soát</th>':''}<th>Tin cậy</th><th>Mức</th><th>Luật</th><th>OWASP</th><th>Vị trí</th><th>Bằng chứng</th><th>Ghi chú</th>${ctx?'<th>Mã</th>':''}</tr>`+rows.map((i,n)=>{const t=T[key(i)]||{};
   return `<tr class="${t.status?'t-'+t.status:'c-'+esc(i.confidence)}" data-n="${is.indexOf(i)}">${ctx?`<td class="tri"><select data-a="st"><option value="">— chưa rà —</option>${Object.entries(TL).map(([k,v])=>`<option value="${k}"${t.status===k?' selected':''}>${v}</option>`).join('')}</select><input type="text" data-a="note" placeholder="lý do / ghi chú" value="${esc(t.note||'')}"></td>`:''}
   <td>${esc(i.confidence)}</td><td>${esc(i.severity)}</td><td title="${esc(i.title)}">${esc(i.rule_id)}</td><td>${esc(i.owasp)}</td><td><code>${esc(i.location)}</code></td><td><code>${esc(i.evidence)}</code></td><td>${esc(i.note)}</td>${ctx?'<td><button data-a="src">Xem mã</button></td>':''}</tr>`;}).join('')+(rows.length?'':`<tr><td colspan="${cols}">Không có cảnh báo khớp bộ lọc.</td></tr>`);
  if(!ctx)return;
  document.querySelectorAll('#itab tr[data-n]').forEach(tr=>{const i=is[tr.dataset.n];const st=tr.querySelector('[data-a=st]'),nt=tr.querySelector('[data-a=note]');
   const upd=()=>save(i,st.value,nt.value).then(()=>{tr.className=st.value?'t-'+st.value:'c-'+i.confidence;}).catch(e=>alert('Lỗi lưu: '+e.message));
   st.onchange=upd;nt.onchange=()=>{if(st.value)upd();};
   tr.querySelector('[data-a=src]').onclick=async()=>{const nx=tr.nextElementSibling;if(nx&&nx.classList.contains('srcrow')){nx.remove();return;}
    const row=document.createElement('tr');row.className='srcrow';row.innerHTML=`<td colspan="${cols}"><pre class="src">Đang tải…</pre></td>`;tr.after(row);
    try{const d=await api(`/api/jobs/${ctx.job}/source?report=${encodeURIComponent(ctx.rel)}&loc=${encodeURIComponent(i.location)}`);
     row.querySelector('pre').innerHTML=`<b>${esc(d.file)}</b> (${d.total} dòng)\n`+d.lines.map((l,k)=>{const no=d.start+k;const t=String(no).padStart(5)+'  '+esc(l);return no===d.line?`<span class="hl">${t}</span>`:t;}).join('\n');}
    catch(e){row.querySelector('pre').textContent='Không đọc được mã: '+e.message;}};});};
 ['#fconf','#frule','#fq'].concat(ctx?['#ftri']:[]).forEach(s=>$(s).oninput=draw);bar();draw();}

function renderBatch(s,id,f){const apps=s.apps||[];
 $('#view').innerHTML=`<h3>Tổng hợp ${apps.length} APK</h3><p class="hint">${esc(s.meta&&s.meta.time)} · ngưỡng ${esc(s.meta&&s.meta.min_confidence)}</p>
 <p><a href="${f('index.html')}" target="_blank" rel="noopener">index.html ↗</a> · <a href="${f('summary.csv')}" target="_blank" rel="noopener">summary.csv ↗</a></p>
 <div class="scroll"><table><tr><th>App</th><th>Trạng thái</th><th>Cảnh báo</th><th>high/med/low</th><th>Mức high</th><th>Endpoint</th><th>Bề mặt</th><th>Bỏ qua</th><th>Giây</th><th></th></tr>
 ${apps.map((a,k)=>`<tr><td><b>${esc(a.app)}</b><br><span class="hint">${esc(a.apk)}</span></td><td>${esc(a.status)}${a.error?'<br>'+esc(a.error):''}</td><td>${esc(a.issues)}</td><td>${esc(a.conf_high)}/${esc(a.conf_medium)}/${esc(a.conf_low)}</td><td>${esc(a.sev_high)}</td><td>${esc(a.endpoints)}</td><td>${esc(a.attack_surface)}</td><td>${esc(a.suppressed)}</td><td>${esc(a.seconds)}</td>
 <td>${a.report?`<a href="#" data-k="${k}">xem</a> · <a href="${f(a.report)}" target="_blank" rel="noopener">HTML ↗</a>`:''}</td></tr>`).join('')}</table></div><div id="sub"></div>`;
 document.querySelectorAll('#view a[data-k]').forEach(el=>el.onclick=async e=>{e.preventDefault();const a=apps[el.dataset.k];
  const rj=a.report.replace(/report\.html$/,'report.json');renderReport(await api(f(rj)),f(a.report),'#sub',{job:id,rel:rj});$('#sub').scrollIntoView();});}

function renderDynamic(m,htmlUrl){const meta=m.meta||{},d=m.dynamic||[];
 $('#view').innerHTML=`<h3>Quét động: ${esc(meta.target)}</h3><p class="hint">${esc(meta.time)} · cho phép: ${esc(JSON.stringify(meta.authorization||{}))} · ${esc(meta.seeds)} URL dẫn đường · ${esc(meta.seed_requests)} yêu cầu mẫu</p>
 <p><a href="${htmlUrl}" target="_blank" rel="noopener">Mở báo cáo hợp nhất ↗</a></p>
 <p><b>${d.length}</b> cảnh báo động · ${(m.static||[]).length} cảnh báo tĩnh · ${(m.mobsf||[]).length} mục MobSF</p><b>Theo mức</b>${chips(count(d,'severity'))}<b>Theo OWASP API 2023</b>${chips(count(d,'owasp_api'))}
 <div class="scroll"><table><tr><th>Mức</th><th>Cảnh báo</th><th>OWASP API</th><th>CWE</th><th>Phương thức</th><th>Đường dẫn</th><th>Tham số</th><th>Bằng chứng</th><th>Từ bản đồ tĩnh</th></tr>
 ${d.map(x=>`<tr class="c-${x.severity==='high'?'high':x.severity==='medium'?'medium':'low'}"><td>${esc(x.severity)}</td><td>${esc(x.title)}</td><td>${esc(x.owasp_api)}</td><td>${esc(x.cwe)}</td><td>${esc(x.method)}</td><td><code>${esc(x.path)}</code></td><td>${esc(x.param)}</td><td><code>${esc(x.evidence)}</code></td><td>${x.seeded_from_static?'có':''}</td></tr>`).join('')}</table></div>`;}

const h0=location.hash.match(/^#job=([\w-]+)$/);if(h0){tab='history';}renderTabs();renderForm();if(h0)showJob(h0[1]);
</script></body></html>
"""

if __name__ == "__main__":
    sys.exit(main())
