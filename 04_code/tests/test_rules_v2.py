#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm thử bộ luật v2 (scan_v2_extras): mỗi thay đổi bắt đúng mẫu nó nhắm tới, bỏ qua mẫu lân cận, và v1 không đổi.

Chạy:  python3 -m unittest discover -s 04_code/tests -v
"""
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "scripts")))

import static_scan as ss  # noqa: E402
from test_static_scan import _make_app  # noqa: E402

MANIFEST = '''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.demo">
<application android:name="com.demo.App"><activity android:name="com.demo.Main"/></application></manifest>'''

JAVA = '''package com.demo;
class Main {
    void enc(String k) throws Exception {
        Cipher c = Cipher.getInstance("AES");
        Cipher g = Cipher.getInstance("AES/GCM/NoPadding");
        SecretKeySpec s = new SecretKeySpec(getResources().getString(R.string.secret_key).getBytes(), "AES");
        IvParameterSpec iv = new IvParameterSpec(getString(R.string.IV).getBytes());
        setTitle(getString(R.string.app_name));
    }
    void login(EditText u, EditText p) {
        String msg = "Username: " + u.getText() + " and Password: " + p.getText();
        Log.i("Info:", msg);
        String other = "Welcome back";
        Log.i("Info:", other);
    }
    void tmp() throws Exception {
        File f = File.createTempFile("users", "_tmp", getExternalFilesDir(null));
        File g = File.createTempFile("users", "_tmp", getCacheDir());
    }
}
'''

STRINGS = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">Demo</string>
    <string name="test_url">https://adm1n:passw0rd@dev.example.org</string>
    <string name="server_secret">Zx9Qp2Lm7Rt4Vw8K</string>
    <string name="password_toggle_content_description">Show password</string>
    <string name="google_api_key">AIzaSyA1234567890abcdefghijklmnopqrstu</string>
    <string name="pref_key_theme">pref_key_theme</string>
    <string name="loginscreen_password">Password:</string>
</resources>
'''


def _scan(tmp: str):
    apk, jadx = _make_app(tmp, MANIFEST, {"com/demo/Main.java": JAVA})
    os.makedirs(os.path.join(apk, "res", "values"))
    with open(os.path.join(apk, "res", "values", "strings.xml"), "w", encoding="utf-8") as f:
        f.write(STRINGS)
    return apk, jadx, ss.scan_v2_extras(apk, jadx, "com.demo")


def _by_change(issues):
    out = {}
    for i in issues:
        out.setdefault(i.note.split(":")[0], []).append(i)
    return out


class TestRulesV2(unittest.TestCase):
    def test_each_change_hits_its_target_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, _, issues = _scan(tmp)
        got = _by_change(issues)
        self.assertEqual([i.location for i in got["v2/ECB"]], ["com/demo/Main.java:4"])
        self.assertEqual([i.location for i in got["v2/TMP"]], ["com/demo/Main.java:17"])
        self.assertEqual([i.location for i in got["v2/MULTI"]], ["com/demo/Main.java:12"])
        res = {(i.rule_id, i.location) for i in got["v2/RES"]}
        self.assertIn(("CRY-KEYHARD", "com/demo/Main.java:6"), res)
        self.assertIn(("CRY-IV0", "com/demo/Main.java:7"), res)
        self.assertIn(("CRY-KEYLIT", "res/values/strings.xml:4"), res)
        self.assertIn(("CRY-KEYLIT", "res/values/strings.xml:5"), res)
        self.assertIn(("KEY-SERVICE", "res/values/strings.xml:7"), res)
        self.assertNotIn("res/values/strings.xml:6", {loc for _, loc in res})
        self.assertNotIn("res/values/strings.xml:8", {loc for _, loc in res})
        self.assertNotIn("res/values/strings.xml:9", {loc for _, loc in res})
        self.assertNotIn("com/demo/Main.java:8", {loc for _, loc in res})

    def test_v1_unchanged_and_v2_only_adds(self):
        with tempfile.TemporaryDirectory() as tmp:
            apk, jadx, _ = _scan(tmp)
            v1 = ss.analyze(apk, jadx, ["com.demo"])
            v2 = ss.analyze(apk, jadx, ["com.demo"], rules="v2")
        k1 = {(i.rule_id, i.location) for i in v1["issues"]}
        k2 = {(i.rule_id, i.location) for i in v2["issues"]}
        self.assertTrue(k1 < k2)
        self.assertNotIn("rules", v1["meta"])
        self.assertEqual(v2["meta"]["rules"], "v2")


class TestAblation(unittest.TestCase):
    def test_each_ablation_only_adds_alerts(self):
        with tempfile.TemporaryDirectory() as tmp:
            apk, jadx, _ = _scan(tmp)
            base = {(i.rule_id, i.location) for i in ss.analyze(apk, jadx, ["com.demo"])["issues"]}
            for name in ss.ABLATIONS:
                got = {(i.rule_id, i.location) for i in ss.analyze(apk, jadx, ["com.demo"],
                                                                     ablate=frozenset({name}))["issues"]}
                self.assertTrue(base <= got, name)

    def test_unknown_ablation_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            apk, jadx, _ = _scan(tmp)
            with self.assertRaises(ValueError):
                ss.analyze(apk, jadx, ["com.demo"], ablate=frozenset({"khong-co"}))


if __name__ == "__main__":
    unittest.main()
