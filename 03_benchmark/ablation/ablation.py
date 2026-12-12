#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ablation 7 kỹ thuật giảm báo nhầm + điểm tin cậy trên lỗ hổng đã biết (TIEU_CHI.md, thực nghiệm 1 và 2).

Chạy trên các bản giải nén đã có (thư mục làm việc của apiscan, đặt theo 16 ký tự đầu SHA-256 của APK):
    python3 03_benchmark/ablation/ablation.py <work_ib> <work_vuln> <work_ghera> <work_real>
Kết quả: ket_qua.json (số liệu thô) và in bảng tóm tắt.
"""
import collections
import dataclasses
import glob
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "04_code", "scripts"))
import static_scan as ss  # noqa: E402
from test_groundtruth import IB_GROUND_TRUTH, match_label  # noqa: E402

RV = os.path.join(ROOT, "03_benchmark", "recall_vuln")
GT = os.path.join(ROOT, "03_benchmark", "ground-truth")
RANK = {"high": 3, "medium": 2, "low": 1}
CONFIGS = [frozenset()] + [frozenset({a}) for a in ss.ABLATIONS]

# Lỗ hổng đã biết trong phạm vi luật: (tập, mã, luật cơ chế, chuỗi phải có trong vị trí hoặc bằng chứng của cảnh báo).
# Vị trí lấy từ bước chấm tay ở recall_vuln/KET_QUA.md và recall_vuln/v2/KET_QUA.md.
KNOWN = [
    ("AndroGoat", "AG03", {"STO-PREF-WORLD"}, "InsecureStorageSharedPrefs"),
    ("AndroGoat", "AG04", {"STO-PREF-WORLD"}, "InsecureStorageSharedPrefs1Activity"),
    ("AndroGoat", "AG07", {"STO-EXT"}, "InsecureStorageSDCardActivity"),
    ("AndroGoat", "AG09", {"LOG-SENS"}, "InsecureLoggingActivity"),
    ("AndroGoat", "AG14", {"CFG-EXPORT"}, "AccessControl1ViewActivity"),
    ("AndroGoat", "AG15", {"CFG-EXPORT"}, "DownloadInvoiceService"),
    ("AndroGoat", "AG16", {"CFG-EXPORT"}, "ShowDataReceiver"),
    ("AndroGoat", "AG17", {"CFG-EXPORT"}, "ContentProviderActivity"),
    ("AndroGoat", "AG19", {"CRY-KEYLIT"}, "HardCodeActivity"),
    ("AndroGoat", "AG20", {"CRY-KEYLIT", "KEY-SERVICE"}, "AIChatActivity"),
    ("AndroGoat", "AG21", {"CRY-KEYLIT", "KEY-SERVICE"}, "CloudServicesActivity"),
    ("AndroGoat", "AG22", {"NET-HTTP"}, "TrafficActivity"),
    ("AndroGoat", "AG26", {"NET-NSC", "NET-TRUST"}, "network_security_config"),
    ("AndroGoat", "AG27", {"CFG-DEBUG"}, "AndroidManifest.xml"),
    ("AndroGoat", "AG28", {"CFG-BACKUP"}, "AndroidManifest.xml"),
    ("AndroGoat", "AG30", {"CRY-WEAK", "CRY-IV0", "CRY-HASH", "CRY-KEYHARD"}, "AccessControlIssue1Activity"),
    ("OVAA", "OV13", {"LOG-SENS"}, "LoginActivity"),
    ("OVAA", "OV14", {"CRY-KEYHARD", "CRY-KEYLIT"}, "WeakCrypto"),
    ("OVAA", "OV17", {"API-HIDDEN", "CRY-KEYLIT"}, "strings.xml"),
    ("InsecureShop", "IS01", {"CRY-KEYLIT"}, "util/Util"),
    ("InsecureShop", "IS15", {"CFG-EXPORT"}, "InsecureShopProvider"),
    ("InsecureShop", "IS19", {"LOG-SENS"}, "LoginActivity"),
    ("DVBA", "DV01", {"CRY-KEYLIT", "KEY-SERVICE"}, "c/b/a/e"),
    ("DVBA", "DV02", {"LOG-SENS"}, "BankLogin"),
    ("DVBA", "DV03", {"CFG-EXPORT"}, "damnvulnerablebank.SendMoney"),
]
VULN_APKS = {"AndroGoat": "3e6f6b538b82874d", "OVAA": "f43e2a8181d55711", "InsecureShop": "a83298ae4a37fcab",
             "DVBA": "76c308fac6a655a3"}
REAL_LABEL = {"app.organicmaps": "organicmaps", "at.bitfire.davdroid": "davx5", "com.beemdevelopment.aegis": "aegis",
              "com.fsck.k9": "k9mail", "com.keylesspalace.tusky": "tusky", "com.kunzisoft.keepass.libre": "keepassdx",
              "com.money.manager.ex": "mmex", "com.nextcloud.client": "nextcloud",
              "com.nononsenseapps.feeder": "feeder", "com.termux": "termux", "de.danoeh.antennapod": "antennapod",
              "de.dennisguse.opentracks": "opentracks", "de.markusfisch.android.binaryeye": "binaryeye",
              "dev.patrickgold.florisboard": "florisboard", "eu.siacs.conversations": "conversations",
              "me.hackerchick.catima": "catima", "nodomain.freeyourgadget.gadgetbridge": "gadgetbridge",
              "org.breezyweather": "breezyweather", "org.briarproject.briar.android": "briar",
              "org.jellyfin.mobile": "jellyfin", "org.kde.kdeconnect_tp": "kdeconnect",
              "org.quantumbadger.redreader": "redreader", "org.schabi.newpipe": "newpipe",
              "org.sufficientlysecure.keychain": "openkeychain", "org.tasks": "tasks", "org.videolan.vlc": "vlc",
              "org.wikipedia": "wikipedia", "ws.xsoh.etar": "etar"}


def run(work: str, ablate) -> list[dict]:
    res = ss.analyze(os.path.join(work, "apktool"), os.path.join(work, "jadx"), None, ablate=ablate)
    return [dataclasses.asdict(i) for i in res["issues"]]


def key(i):
    return (i["rule_id"], i["location"], i["evidence"][:60])


def detected(issues, rules, where):
    hits = [i for i in issues if i["rule_id"] in rules and (where in i["location"] or where in i["evidence"])]
    return max((RANK.get(i["confidence"], 0) for i in hits), default=0)


def main(w_ib, w_vuln, w_ghera, w_real):
    out = {"known": {}, "ib": {}, "secure": {}, "real": {}, "conf_tp": [], "conf_secure_fp": []}
    name = lambda a: "v1" if not a else next(iter(a))
    # Lỗ hổng đã biết + InsecureBankv2
    vuln_issues = {app: {name(a): run(os.path.join(w_vuln, sha), a) for a in CONFIGS} for app, sha in VULN_APKS.items()}
    ib = {name(a): run(os.path.join(w_ib, "b18af2a0e44d7634"), a) for a in CONFIGS}
    for a in CONFIGS:
        n = name(a)
        out["ib"][n] = sum(bool(pred(ib[n])) for pred in IB_GROUND_TRUTH.values())
        out["known"][n] = {k[1]: detected(vuln_issues[k[0]][n], k[2], k[3]) for k in KNOWN}
    for k in KNOWN:
        c = out["known"]["v1"][k[1]]
        if c:
            out["conf_tp"].append([k[1], c])
    # Ghera: lỗ hổng trong phạm vi (bản lỗi) + cảnh báo trên bản đã sửa
    gkey = json.load(open(os.path.join(RV, "dap_an.json"), encoding="utf-8"))["ghera_trong_pham_vi"]
    for rep in sorted(glob.glob(os.path.join(RV, "ghera", "*", "*", "report.json"))):
        bench, kind = rep.split(os.sep)[-3:-1]
        bname = bench.replace("_", "/", 1)
        sha = json.load(open(rep))["meta"]["apk_sha256"][:16]
        per = {name(a): run(os.path.join(w_ghera, sha), a) for a in CONFIGS}
        if kind == "Benign" and bname in gkey:
            for n, iss in per.items():
                out["known"][n][bname] = max((RANK.get(i["confidence"], 0) for i in iss
                                              if i["rule_id"] in gkey[bname]["co_che"]), default=0)
            if out["known"]["v1"][bname]:
                out["conf_tp"].append([bname, out["known"]["v1"][bname]])
        if kind == "Secure":
            base = {key(i) for i in per["v1"]}
            for n, iss in per.items():
                out["secure"].setdefault(n, 0)
                out["secure"][n] += sum(1 for i in iss if key(i) not in base)
            if bname in gkey:
                for i in per["v1"]:
                    if i["rule_id"] in gkey[bname]["co_che"]:
                        out["conf_secure_fp"].append([bname, RANK.get(i["confidence"], 0)])
    # 28 ứng dụng thật
    for rep in sorted(glob.glob(os.path.join(w_real, "..", "out", "*", "report.json"))):
        meta = json.load(open(rep))["meta"]
        pkg = os.path.basename(os.path.dirname(rep)).rsplit("_", 1)[0]
        labels = json.load(open(os.path.join(GT, f"{REAL_LABEL[pkg]}_labels.json"), encoding="utf-8"))["labels"]
        per = {name(a): run(os.path.join(w_real, meta["apk_sha256"][:16]), a) for a in CONFIGS}
        base = {key(i) for i in per["v1"]}
        for n, iss in per.items():
            agg = out["real"].setdefault(n, {"them": 0, "TP": 0, "FP": 0, "chua_nhan": 0})
            for i in iss:
                if key(i) in base:
                    continue
                agg["them"] += 1
                lb = match_label(i, labels, set())
                agg["chua_nhan" if lb is None else ("TP" if lb["label"] == "TP" else "FP")] += 1
    json.dump(out, open(os.path.join(os.path.dirname(__file__), "ket_qua.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    v1k = out["known"]["v1"]
    print(f"{'Kỹ thuật tắt':<16} {'IB':>4} {'đã biết':>8} {'+lỗ hổng':>9} {'+Secure':>8} "
          f"{'+28 app':>8} {'TP':>4} {'FP':>4} {'chưa nhãn':>10}")
    for a in CONFIGS:
        n = name(a)
        kn = out["known"][n]
        gain = sorted(k for k in kn if kn[k] and not v1k.get(k))
        r = out["real"][n]
        print(f"{n:<16} {out['ib'][n]:>4} {sum(bool(v) for v in kn.values()):>8} {len(gain):>9} "
              f"{out['secure'][n]:>8} {r['them']:>8} {r['TP']:>4} {r['FP']:>4} {r['chua_nhan']:>10}  {' '.join(gain)}")
    tp = collections.Counter(c for _, c in out["conf_tp"])
    fp = collections.Counter(c for _, c in out["conf_secure_fp"])
    print("\nĐiểm tin cậy (v1): tầng của phát hiện đúng trên lỗ hổng đã biết / của cảnh báo luật cơ chế trên Ghera Secure")
    for lv, r in (("high", 3), ("medium", 2), ("low", 1)):
        print(f"  {lv:<7} {tp[r]:>3} / {fp[r]:>3}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
