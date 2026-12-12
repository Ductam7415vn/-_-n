#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm thử bản đồ endpoint v2 (URI template ngoài phạm vi mã) và phần lệnh dynamic dùng cho thực nghiệm Jellyfin
(thay {tham_số} bằng giá trị giả, header xác thực qua replacer của ZAP).

Chạy:  python3 -m unittest discover -s 04_code/tests -v
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "scripts")))

import dynamic_scan as dyn  # noqa: E402
import static_scan as ss  # noqa: E402

SDK_R8 = '''package defpackage;
public final class ub4 {
    Object a(Object obj) {
        objB = this.a.b(rh1.q, "/Items/{itemId}", v32VarB, v32VarB2, null, tb4Var2);
        objC = this.a.b(rh1.q, "/Videos/{itemId}/stream.{container}", v, w, null, x);
        objD = this.a.b(rh1.q, "/Users/Me", ay0Var, ay0Var, null, ob4Var2);
        String s = "/proc/self/fd/";
        String t = "/{notaparam";
    }
}
'''


class EndpointTemplateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = os.path.join(self.tmp.name, "sources", "defpackage")
        os.makedirs(d)
        with open(os.path.join(d, "ub4.java"), "w") as f:
            f.write(SDK_R8)

    def tearDown(self):
        self.tmp.cleanup()

    def test_templates_outside_scope(self):
        self.assertEqual(ss.scan_endpoint_templates(self.tmp.name),
                         {"/Items/{itemId}", "/Videos/{itemId}/stream.{container}"})

    def test_v1_scope_ignores_sdk(self):
        _, endpoints = ss.scan_code(self.tmp.name, "org.example.app")
        self.assertEqual(endpoints, [])


class DynamicJellyfinHelpersTest(unittest.TestCase):
    def test_seed_template_filled(self):
        seeds, skipped = dyn.seed_urls(["/Items/{itemId}", "/Users/Me"], "http://127.0.0.1:8096")
        self.assertEqual(seeds, ["http://127.0.0.1:8096/Items/1", "http://127.0.0.1:8096/Users/Me"])
        self.assertEqual(skipped, [])

    def test_parse_headers_inline_and_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write('Authorization: MediaBrowser Token="abc"\n\n')
        try:
            got = dyn.parse_headers(["X-Test: 1", "@" + f.name])
        finally:
            os.unlink(f.name)
        self.assertEqual(got, [("X-Test", "1"), ("Authorization", 'MediaBrowser Token="abc"')])
        with self.assertRaises(dyn.DynamicError):
            dyn.parse_headers(["khong-co-dau-hai-cham"])

    def test_run_zap_adds_replacer_rule(self):
        calls = []

        class FakeZap:
            def call(self, kind, component, name, **p):
                calls.append((component, name, p))
                if name in ("scan",):
                    return {"scan": "0"}
                if name == "alerts":
                    return {"alerts": []}
                return {}

            def wait(self, *a):
                pass

        dyn.run_zap(FakeZap(), "http://127.0.0.1:8096", [], [], headers=[("Authorization", "tok")])
        self.assertEqual(calls[0][:2], ("replacer", "addRule"))
        self.assertEqual(calls[0][2]["matchString"], "Authorization")
        self.assertEqual(calls[0][2]["matchType"], "REQ_HEADER")


if __name__ == "__main__":
    unittest.main()
