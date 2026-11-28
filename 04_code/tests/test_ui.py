#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm thử giao diện web cục bộ (apiscan_ui.py): chặn Host lạ, chặn đọc tệp ngoài thư mục kết quả, tải lên, kiểm tra
đầu vào và chạy trọn một lần baseline qua tiến trình con.
Chạy:  python3 -m unittest discover -s 04_code/tests -v
"""
import http.client
import json
import os
import sys
import tempfile
import threading
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "scripts")))

import apiscan_ui as ui  # noqa: E402

REPORT = {"meta": {"app": "x.demo", "scope": ["x.demo"], "apk": "demo.apk", "apk_sha256": "0" * 64},
          "issues": [{"rule_id": "CFG-DEBUG", "owasp": "M8", "title": "t", "severity": "high",
                      "location": "AndroidManifest.xml:3", "evidence": "android:debuggable=\"true\"", "note": "",
                      "confidence": "high", "fingerprint": "abcdef123456"}],
          "suppressed": [], "attack_surface": [], "endpoints": [], "requests": []}


class TestUi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.srv = ui.make_server(os.path.join(cls.tmp.name, "data"), 0)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def req(self, method, path, body=None, host=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        h = {"Host": host or f"127.0.0.1:{self.port}", **(headers or {})}
        if isinstance(body, dict):
            body = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        conn.request(method, path, body=body, headers=h)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r.status, data

    def test_page_and_foreign_host(self):
        status, data = self.req("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"apiscan", data)
        status, _ = self.req("GET", "/api/jobs", host="evil.example:80")
        self.assertEqual(status, 403)

    def test_missing_input_is_rejected_before_running(self):
        status, data = self.req("POST", "/api/jobs", {"command": "scan", "params": {"apk": "/khong/co/tep.apk"}})
        self.assertEqual(status, 400)
        self.assertIn("không thấy", json.loads(data)["error"])
        status, _ = self.req("POST", "/api/jobs", {"command": "rm", "params": {}})
        self.assertEqual(status, 400)

    def test_upload_sanitizes_name(self):
        status, data = self.req("PUT", "/api/upload?name=../../a%20b.apk", body=b"PK\x03\x04demo")
        self.assertEqual(status, 201)
        path = json.loads(data)["path"]
        self.assertTrue(path.startswith(self.srv.RequestHandlerClass.manager.uploads_dir))
        self.assertEqual(os.path.basename(path), "a_b.apk")

    def test_baseline_job_end_to_end_and_file_guard(self):
        rp = os.path.join(self.tmp.name, "report.json")
        with open(rp, "w", encoding="utf-8") as f:
            json.dump(REPORT, f)
        status, data = self.req("POST", "/api/jobs", {"command": "baseline", "params": {"report": rp}})
        self.assertEqual(status, 201)
        jid = json.loads(data)["id"]
        for _ in range(100):
            job = json.loads(self.req("GET", f"/api/jobs/{jid}")[1])
            if job["status"] != "running":
                break
            time.sleep(0.1)
        self.assertEqual(job["status"], "done", job.get("log"))
        self.assertIn("apiscan.yml", job["files"])
        status, yml = self.req("GET", f"/files/{jid}/apiscan.yml")
        self.assertEqual(status, 200)
        self.assertIn(b"abcdef123456", yml)
        status, _ = self.req("GET", f"/files/{jid}/..%2Fjob.json")
        self.assertEqual(status, 404)
        status, _ = self.req("GET", f"/files/{jid}/../job.json")
        self.assertEqual(status, 404)
        self.assertTrue(json.loads(self.req("DELETE", f"/api/jobs/{jid}")[1])["ok"])

    def test_source_triage_and_export(self):
        m = self.srv.RequestHandlerClass.manager
        jid = "20990101-000000-abcdef"
        out = m.out_dir(jid)
        os.makedirs(out)
        with open(os.path.join(out, "report.json"), "w", encoding="utf-8") as f:
            json.dump(REPORT, f)
        sources = os.path.join(m.work_dir, "0" * 16)
        os.makedirs(os.path.join(sources, "apktool"))
        with open(os.path.join(sources, "apktool", "AndroidManifest.xml"), "w", encoding="utf-8") as f:
            f.write("\n".join(f"line {n}" for n in range(1, 41)))
        m.jobs[jid] = {"id": jid, "command": "scan", "params": {}, "argv": ["scan", "x.apk", "-o", out],
                       "status": "done", "created": "", "finished": "", "returncode": 0}
        status, data = self.req("GET", f"/api/jobs/{jid}/source?loc=AndroidManifest.xml:3")
        self.assertEqual(status, 200)
        src = json.loads(data)
        self.assertEqual((src["line"], src["start"], src["lines"][2]), (3, 1, "line 3"))
        status, _ = self.req("GET", f"/api/jobs/{jid}/source?loc=../../../etc/passwd:1")
        self.assertEqual(status, 400)
        status, _ = self.req("GET", f"/api/jobs/{jid}/source?report=../job.json&loc=AndroidManifest.xml:3")
        self.assertEqual(status, 400)
        issue = REPORT["issues"][0]
        key = issue["fingerprint"] + "|" + issue["location"]
        status, data = self.req("PUT", f"/api/jobs/{jid}/triage",
                                {"key": key, "status": "fp", "note": "bản debug", "issue": issue})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data)[key]["status"], "fp")
        status, _ = self.req("PUT", f"/api/jobs/{jid}/triage", {"key": key, "status": "maybe", "issue": issue})
        self.assertEqual(status, 400)
        status, yml = self.req("GET", f"/api/jobs/{jid}/export?kind=yml")
        self.assertIn(b"id: abcdef123456", yml)
        self.assertIn("bản debug".encode(), yml)
        status, labels = self.req("GET", f"/api/jobs/{jid}/export?kind=labels")
        lab = json.loads(labels)["labels"]
        self.assertEqual((lab[0]["label"], lab[0]["file"]), ("FP", "AndroidManifest.xml"))
        gt = os.path.join(self.tmp.name, "gt")
        os.makedirs(gt)
        with open(os.path.join(gt, "demo_labels.json"), "w", encoding="utf-8") as f:
            json.dump({"app": "demo", "apk_sha256": "0" * 64, "labels": [
                {"rule_id": "CFG-DEBUG", "file": "AndroidManifest.xml", "evidence": "android:debuggable=\"true\"",
                 "label": "TP", "borderline": True, "reason": "bật debug"}]}, f)
        status, data = self.req("POST", f"/api/jobs/{jid}/import-labels", {"path": gt})
        self.assertEqual(json.loads(data)["report.json"], {"labels": "demo_labels.json", "matched": 1, "issues": 1})
        entry = json.loads(self.req("GET", f"/api/jobs/{jid}/triage")[1])["report.json"][key]
        self.assertEqual((entry["status"], entry["borderline"], entry["note"]), ("tp", True, "[borderline] bật debug"))
        self.req("PUT", f"/api/jobs/{jid}/triage", {"key": key, "status": "", "issue": issue})
        self.assertEqual(json.loads(self.req("GET", f"/api/jobs/{jid}/triage")[1])["report.json"], {})


if __name__ == "__main__":
    unittest.main()
