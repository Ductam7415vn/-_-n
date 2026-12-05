#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm thử các tính chất của hàm analyze đặc tả ở mục 2.3.7 luận văn: (P1) phân hoạch, (P2) đơn điệu theo ngưỡng
tin cậy, (P4) tất định. (P3) được kiểm bằng ca recall InsecureBankv2 trong test_static_scan.py.

Chạy:  python3 -m unittest discover -s 04_code/tests -v
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "scripts")))

import static_scan as ss  # noqa: E402
from test_config_batch import JAVA, MANIFEST  # noqa: E402
from test_static_scan import _make_app  # noqa: E402

EXTRA_JAVA = {"com/demo/bank/Export.java": '''package com.demo.bank;
public class Export {
    void f(WebView w) {
        File out = new File(Environment.getExternalStorageDirectory(), "statement");
        w.getSettings().setJavaScriptEnabled(true);
    }
}'''}
LEVELS = ("low", "medium", "high")


def key(issue):
    return issue.rule_id, issue.location, issue.evidence


def comparable(result):
    issues = [(i.rule_id, i.owasp, i.severity, i.location, i.evidence, i.confidence, i.fingerprint)
              for i in result["issues"]]
    suppressed = [(s["issue"].fingerprint, s["reason"]) for s in result["suppressed"]]
    return (issues, result["hidden"], suppressed, result["disabled"], result["unmatched_suppressions"],
            result["attack_surface"], result["endpoints"], result["requests"], result["meta"]["scope"])


class TestSpecProperties(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.apk, cls.jadx = _make_app(cls.tmp.name, MANIFEST, {**JAVA, **EXTRA_JAVA})
        cls.all_issues = ss.analyze(cls.apk, cls.jadx)["issues"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_fixture_covers_every_confidence_level(self):
        self.assertEqual({i.confidence for i in self.all_issues}, set(LEVELS))

    def test_p1_partition(self):
        log = next(i for i in self.all_issues if i.rule_id == "LOG-SENS")
        suppress = [{"id": log.fingerprint, "reason": "log chỉ ở bản debug"},
                    {"rule": "CFG-EXPORT", "reason": "đã kiểm tra"}]
        for theta in LEVELS:
            with self.subTest(theta=theta):
                r = ss.analyze(self.apk, self.jadx, min_confidence=theta, disable={"NET-HTTP"}, suppress=suppress)
                shown = [key(i) for i in r["issues"]]
                supp = [key(s["issue"]) for s in r["suppressed"]]
                self.assertEqual(len(shown) + r["hidden"] + len(supp) + r["disabled"], len(self.all_issues))
                self.assertFalse(set(shown) & set(supp))
                self.assertTrue(set(shown) | set(supp) <= {key(i) for i in self.all_issues})
                self.assertTrue(all(i.rule_id != "NET-HTTP" for i in r["issues"]))
                self.assertGreater(len(supp), 0)
                self.assertGreater(r["disabled"], 0)

    def test_p2_monotonic_in_threshold(self):
        shown = {t: {key(i) for i in ss.analyze(self.apk, self.jadx, min_confidence=t)["issues"]} for t in LEVELS}
        self.assertTrue(shown["high"] <= shown["medium"] <= shown["low"])
        self.assertLess(len(shown["high"]), len(shown["low"]))
        for t in LEVELS:
            with self.subTest(theta=t):
                expected = {key(i) for i in self.all_issues if ss.CONF_RANK[i.confidence] >= ss.CONF_RANK[t]}
                self.assertEqual(shown[t], expected)

    def test_p4_deterministic(self):
        suppress = [{"rule": "CFG-EXPORT", "reason": "đã kiểm tra"}]
        first = ss.analyze(self.apk, self.jadx, min_confidence="medium", suppress=suppress)
        second = ss.analyze(self.apk, self.jadx, min_confidence="medium", suppress=suppress)
        self.assertEqual(comparable(first), comparable(second))


if __name__ == "__main__":
    unittest.main()
