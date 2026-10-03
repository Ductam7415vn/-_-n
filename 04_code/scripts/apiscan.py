#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apiscan — phát hiện dấu hiệu lỗ hổng bảo mật trong tệp APK Android bằng phân tích tĩnh (chỉ đọc).

Một lệnh từ APK tới báo cáo:
    python3 apiscan.py scan app.apk                      # báo cáo vào ./apiscan-report/<package>/
    python3 apiscan.py scan app.apk -o out/ --min-confidence medium
    python3 apiscan.py scan app.apk --app-pkg com.example.app --app-pkg com.example.lib

Các bước: tính SHA-256 → giải nén bằng apktool + dịch ngược bằng JADX vào thư mục làm việc (dùng lại nếu
đã có cho cùng SHA-256) → tự suy phạm vi mã của app từ Manifest → chạy bộ luật của static_scan → ghi
report.json + report.html.

Công cụ chỉ đọc tệp: không cài, không chạy ứng dụng, không gửi yêu cầu tới máy chủ của ứng dụng.
Cần có `apktool` và `jadx` trong PATH.
"""
import argparse
import hashlib
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import static_scan  # noqa: E402

DONE_MARKER = ".apiscan-done"


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def require_tool(name: str) -> str:
    exe = shutil.which(name)
    if not exe:
        sys.exit(f"Lỗi: không tìm thấy '{name}' trong PATH (macOS: brew install {name}).")
    return exe


def decompile(apk: str, work: str, force: bool) -> tuple[str, str]:
    """Giải nén APK vào work/apktool và work/jadx; bỏ qua nếu đã làm xong cho cùng APK."""
    apktool_dir, jadx_dir = os.path.join(work, "apktool"), os.path.join(work, "jadx")
    marker = os.path.join(work, DONE_MARKER)
    if os.path.exists(marker) and not force:
        print(f"Dùng lại kết quả giải nén: {work}")
        return apktool_dir, jadx_dir
    os.makedirs(work, exist_ok=True)
    print("Đang giải nén bằng apktool…")
    subprocess.run([require_tool("apktool"), "d", "-f", "-o", apktool_dir, apk],
                   check=True, stdout=subprocess.DEVNULL)
    print("Đang dịch ngược bằng JADX (có thể mất vài phút)…")
    # JADX trả mã lỗi khác 0 khi một số phương thức không dịch được — vẫn dùng được nếu đã có mã nguồn.
    proc = subprocess.run([require_tool("jadx"), "--no-res", "-d", jadx_dir, apk],
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    if not os.path.isdir(os.path.join(jadx_dir, "sources")):
        sys.exit(f"Lỗi: JADX không tạo được mã nguồn.\n{proc.stderr[-2000:]}")
    if proc.returncode:
        print("  (JADX báo một số phương thức không dịch được — bình thường với app lớn)")
    open(marker, "w").close()
    return apktool_dir, jadx_dir


def cmd_scan(a) -> int:
    apk = os.path.abspath(a.apk)
    if not os.path.isfile(apk):
        sys.exit(f"Lỗi: không thấy tệp {apk}")
    digest = sha256_of(apk)
    print(f"APK: {apk}\nSHA-256: {digest}")
    work = os.path.join(os.path.abspath(a.work_dir), digest[:16])
    apktool_dir, jadx_dir = decompile(apk, work, a.force_decompile)

    pkgs = [x.strip() for v in a.app_pkg for x in v.split(",") if x.strip()]
    result = static_scan.analyze(apktool_dir, jadx_dir, pkgs, a.min_confidence)
    result["meta"].update({"apk": os.path.basename(apk), "apk_sha256": digest})

    out = a.output or os.path.join("apiscan-report", result["meta"]["app"])
    os.makedirs(out, exist_ok=True)
    out_json, out_html = os.path.join(out, "report.json"), os.path.join(out, "report.html")
    static_scan.write_reports(result, out_json, out_html)
    print()
    static_scan.print_summary(result)
    print(f"\nBáo cáo: {out_html}\nJSON:    {out_json}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="apiscan", description=__doc__.split("\n\n")[0].strip(),
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scan", help="Quét một tệp APK và xuất báo cáo HTML + JSON")
    s.add_argument("apk", help="Đường dẫn tệp .apk")
    s.add_argument("-o", "--output", help="Thư mục báo cáo (mặc định ./apiscan-report/<package>)")
    s.add_argument("--work-dir", default=os.path.join(os.path.expanduser("~"), ".cache", "apiscan"),
                   help="Nơi lưu kết quả giải nén, theo SHA-256 của APK (mặc định ~/.cache/apiscan)")
    s.add_argument("--app-pkg", action="append", default=[],
                   help="Package mã của app (lặp lại được); để trống sẽ tự suy từ Manifest")
    s.add_argument("--min-confidence", choices=("low", "medium", "high"), default="low",
                   help="Chỉ xuất cảnh báo từ mức tin cậy này trở lên (khuyến nghị: medium)")
    s.add_argument("--force-decompile", action="store_true", help="Giải nén lại kể cả khi đã có")
    s.set_defaults(func=cmd_scan)
    a = p.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
