#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm thử phần dùng trong CI: mã thoát của --fail-on (scan, batch) và báo cáo SARIF 2.1.0.

Chạy:  python3 -m unittest discover -s 04_code/tests -v
"""
import io
import json
import os
import re
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "scripts")))

import apiscan  # noqa: E402
import static_scan as ss  # noqa: E402
from test_config_batch import JAVA, MANIFEST  # noqa: E402
from test_static_scan import _make_app  # noqa: E402


def _prepared_apk(tmp: str, name: str = "demo.apk") -> tuple[str, str]:
    """Tệp APK giả cùng thư mục làm việc đã giải nén sẵn, để không cần apktool/JADX."""
    apk_dir = os.path.join(tmp, "apks")
    os.makedirs(apk_dir, exist_ok=True)
    apk = os.path.join(apk_dir, name)
    with open(apk, "wb") as f:
        f.write(name.encode())
    work = os.path.join(tmp, "work")
    digest = apiscan.sha256_of(apk)[:16]
    _make_app(os.path.join(work, digest), MANIFEST, JAVA)
    open(os.path.join(work, digest, apiscan.DONE_MARKER), "w").close()
    return apk, work


def _args(work: str, out: str, **kw) -> SimpleNamespace:
    base = dict(output=out, config=None, work_dir=work, export_rules="v1", app_pkg=[], min_confidence=None,
                force_decompile=False, fail_on=None)
    base.update(kw)
    return SimpleNamespace(**base)


def _quiet(fn, *args):
    with redirect_stdout(io.StringIO()):
        return fn(*args)


class TestFailOn(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.apk, self.work = _prepared_apk(self.tmp.name)
        self.out = os.path.join(self.tmp.name, "out")

    def tearDown(self):
        self.tmp.cleanup()

    def test_gated_follows_confidence_order(self):
        issues = [ss.Issue("A", "M1", "t", "high", "x:1", confidence=c) for c in ("low", "medium", "high")]
        self.assertEqual(apiscan.gated(issues, None), [])
        self.assertEqual([i.confidence for i in apiscan.gated(issues, "medium")], ["medium", "high"])
        self.assertEqual([i.confidence for i in apiscan.gated(issues, "high")], ["high"])
        self.assertEqual(len(apiscan.gated(issues, "low")), 3)

    def test_scan_without_fail_on_exits_zero(self):
        self.assertEqual(_quiet(apiscan.cmd_scan, _args(self.work, self.out, apk=self.apk)), 0)

    def test_scan_fails_when_high_confidence_alert_remains(self):
        code = _quiet(apiscan.cmd_scan, _args(self.work, self.out, apk=self.apk, fail_on="high"))
        self.assertEqual(code, apiscan.EXIT_FINDINGS)

    def test_scan_passes_once_high_alerts_are_suppressed(self):
        import yaml
        base = ss.analyze(*[os.path.join(self.work, apiscan.sha256_of(self.apk)[:16], d) for d in ("apktool", "jadx")])
        high = sorted({i.rule_id for i in base["issues"] if i.confidence == "high"})
        self.assertTrue(high)
        cfg = os.path.join(self.tmp.name, "apiscan.yml")
        with open(cfg, "w", encoding="utf-8") as f:
            yaml.safe_dump({"suppress": [{"rule": r, "reason": "đã xác nhận"} for r in high]}, f, allow_unicode=True)
        code = _quiet(apiscan.cmd_scan, _args(self.work, self.out, apk=self.apk, fail_on="high", config=cfg))
        self.assertEqual(code, 0)

    def test_batch_returns_findings_code_and_error_takes_precedence(self):
        code = _quiet(apiscan.cmd_batch, _args(self.work, self.out, apks=[self.apk], fail_on="high"))
        self.assertEqual(code, apiscan.EXIT_FINDINGS)
        broken = os.path.join(os.path.dirname(self.apk), "broken.apk")
        with open(broken, "wb") as f:
            f.write(b"broken")
        original = apiscan.require_tool
        apiscan.require_tool = lambda name: (_ for _ in ()).throw(apiscan.ScanError(f"thiếu {name}"))
        try:
            code = _quiet(apiscan.cmd_batch, _args(self.work, self.out, apks=[os.path.dirname(self.apk)], fail_on="high"))
        finally:
            apiscan.require_tool = original
        self.assertEqual(code, 1)


class TestSarif(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        apk, work = _prepared_apk(cls.tmp.name)
        out = os.path.join(cls.tmp.name, "out")
        cfg = os.path.join(cls.tmp.name, "apiscan.yml")
        with open(cfg, "w", encoding="utf-8") as f:
            f.write("suppress:\n  - rule: CFG-DEBUG\n    reason: bản thử nội bộ\n")
        _quiet(apiscan.cmd_scan, _args(work, out, apk=apk, config=cfg))
        with open(os.path.join(out, "report.json"), encoding="utf-8") as f:
            cls.report = json.load(f)
        with open(os.path.join(out, "report.sarif"), encoding="utf-8") as f:
            cls.sarif = json.load(f)
        cls.sarif_run = cls.sarif["runs"][0]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_envelope(self):
        self.assertEqual(self.sarif["version"], "2.1.0")
        self.assertIn("sarif-2.1.0", self.sarif["$schema"])
        self.assertEqual(self.sarif_run["tool"]["driver"]["name"], "apiscan")
        self.assertEqual(self.sarif_run["tool"]["driver"]["version"], apiscan.__version__)

    def test_one_result_per_issue_and_suppressed_alert(self):
        results = self.sarif_run["results"]
        self.assertEqual(len(results), len(self.report["issues"]) + len(self.report["suppressed"]))
        self.assertEqual(sorted(r["partialFingerprints"]["apiscanFingerprint/v1"] for r in results),
                         sorted(i["fingerprint"] for i in self.report["issues"] + self.report["suppressed"]))
        supp = [r for r in results if r.get("suppressions")]
        self.assertEqual([r["ruleId"] for r in supp], ["CFG-DEBUG"])
        self.assertEqual(supp[0]["suppressions"][0]["justification"], "bản thử nội bộ")

    def test_rules_levels_and_locations(self):
        rules = self.sarif_run["tool"]["driver"]["rules"]
        self.assertEqual(len({r["id"] for r in rules}), len(rules))
        by_fp = {i["fingerprint"]: i for i in self.report["issues"] + self.report["suppressed"]}
        for r in self.sarif_run["results"]:
            with self.subTest(rule=r["ruleId"]):
                self.assertEqual(rules[r["ruleIndex"]]["id"], r["ruleId"])
                self.assertIn(r["level"], ("error", "warning", "note"))
                issue = by_fp[r["partialFingerprints"]["apiscanFingerprint/v1"]]
                self.assertEqual(r["properties"]["confidence"], issue["confidence"])
                phys = r["locations"][0]["physicalLocation"]
                m = re.match(r"^(.*?):(\d+)$", issue["location"])
                self.assertEqual(phys["artifactLocation"]["uri"], m.group(1) if m else issue["location"])
                if m and int(m.group(2)) > 0:
                    self.assertEqual(phys["region"]["startLine"], int(m.group(2)))
                else:
                    self.assertNotIn("region", phys)
        for rule in rules:
            self.assertRegex(rule["properties"]["security-severity"], r"^\d+\.\d$")


if __name__ == "__main__":
    unittest.main()
