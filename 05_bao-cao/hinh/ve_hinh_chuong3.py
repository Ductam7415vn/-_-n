#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Vẽ các hình cho Chương 3. Số liệu lấy từ các lần chạy thật đã commit:
  - holdout từng đợt: test_output*.txt trong 03_benchmark/ket-qua-test/m1_* và m2_holdout*/; đợt 10, 11: m3_holdout10/KET_QUA.md, m3_holdout11/KET_QUA.md
  - tập phát triển tại thời điểm đóng băng mỗi đợt: docs/PROGRESS.md
  - phân tầng tin cậy 19 app: 03_benchmark/ket-qua-test/final/summary.txt

Chạy: python3 05_bao-cao/hinh/ve_hinh_chuong3.py   (cần matplotlib)
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import matplotlib.transforms
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = os.environ.get("HINH_OUT", os.path.dirname(os.path.abspath(__file__)))
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.dpi": 200, "savefig.bbox": "tight"})
INK, GREY, BLUE, ORANGE, GREEN, RED = "#1f2933", "#9aa5b1", "#2563eb", "#ea580c", "#16a34a", "#dc2626"


def hinh_kien_truc():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.set_xlim(0, 100), ax.set_ylim(0, 46), ax.axis("off")

    def box(x, y, w, h, text, fc="#eef2f7"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2",
                                    fc=fc, ec=INK, lw=1))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10.5, color=INK, linespacing=1.3)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=INK, lw=1))

    box(1, 19, 11, 8, "Tệp APK\n(+ SHA-256)", "#fff7ed")
    box(17, 30, 15, 8, "apktool\nManifest, res/")
    box(17, 8, 15, 8, "JADX\nmã Java")
    box(37, 19, 15, 8, "Suy phạm vi mã\ncủa ứng dụng")
    box(57, 34, 18, 7, "Phân tích Manifest\n(exported, backup…)")
    box(57, 23.5, 18, 7, "Network security\nconfig (theo phạm vi)")
    box(57, 13, 18, 7, "Bộ luật mã nguồn\n+ lọc theo ngữ cảnh")
    box(57, 2.5, 18, 7, "Bản đồ endpoint\n+ bề mặt intent")
    box(80, 19, 18, 8, "Điểm tin cậy\ntừng cảnh báo\n→ HTML + JSON", "#ecfdf5")
    arrow(12, 24, 17, 33), arrow(12, 22, 17, 12)
    arrow(32, 34, 37, 25), arrow(32, 12, 37, 21)
    for y in (37.5, 27, 16.5, 6):
        arrow(52, 23, 57, y)
        arrow(75, y, 80, 23)
    fig.savefig(os.path.join(OUT, "hinh3_1_kien_truc.png"))
    plt.close(fig)


SERIES_1, SERIES_2, TEXT, TEXT_2, GRID, FP_FILL = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6", "#d5d9de"


def vn(x, nd=1):
    """Số kiểu Việt Nam: dấu phẩy thập phân, dấu chấm phân cách hàng nghìn."""
    s = f"{x:,.{nd}f}" if nd else f"{x:,.0f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def _truc(ax):
    ax.grid(axis="y", color=GRID, lw=0.8), ax.set_axisbelow(True)
    ax.spines["left"].set_color(TEXT_2), ax.spines["bottom"].set_color(TEXT_2)
    ax.tick_params(colors=TEXT_2, labelcolor=TEXT)


def hinh_holdout():
    rounds = list(range(1, 12))
    dev_all = [14.3, 35.7, 34.9, 35.0, 41.8, 39.8, 28.1, 16.7, 17.3, 17.2, 17.2]
    hold_all = [18.2, 5.3, 15.3, 40.0, 31.8, 3.7, 2.8, 25.0, 14.3, 11.8, 14.3]
    hold_n = [22, 169, 85, 25, 22, 54, 107, 16, 7, 17, 84]
    conf_rounds = [6, 7, 8, 9, 10, 11]
    dev_med = [53.1, 62.9, 39.5, 39.6, 39.1, 39.1]
    hold_med = [3.8, 7.1, 30.8, 25.0, 15.4, 24.0]
    hold_med_n = [26, 42, 13, 4, 13, 50]

    fig, (a, b) = plt.subplots(1, 2, figsize=(10.825, 4.025), gridspec_kw={"width_ratios": [1.6, 1]},
                               layout="constrained")
    size = lambda ns: [18 + 2.2 * n for n in ns]
    for ax, x, dev, hold, ns in ((a, rounds, dev_all, hold_all, hold_n), (b, conf_rounds, dev_med, hold_med, hold_med_n)):
        _truc(ax)
        ax.fill_between(x, dev, hold, color=SERIES_1, alpha=0.08, lw=0)
        ax.plot(x, dev, color=SERIES_1, lw=2, marker="o", ms=6, mec="white", mew=1.2, zorder=3)
        ax.plot(x, hold, color=SERIES_2, lw=2, zorder=3)
        ax.scatter(x, hold, s=size(ns), color=SERIES_2, edgecolors="white", linewidths=1.2, zorder=4)
        ax.axhline(50, ls=(0, (4, 3)), color=TEXT_2, lw=1)
        ax.set_ylim(0, 70), ax.set_xlim(x[0] - 0.5, x[-1] + 0.5)
        ax.set_ylabel("Precision (%)", color=TEXT)
    a.text(10.9, 51.5, "mục tiêu 50%", fontsize=9, color=TEXT_2, ha="right")
    a.text(5.15, 45.5, "Tập phát triển (tại thời điểm đóng băng)", fontsize=10, color=TEXT)
    a.text(8.3, 4.2, "Holdout (ứng dụng mới)", fontsize=10, color=TEXT)
    a.text(1.2, 64, "Cỡ điểm cam tỉ lệ với số cảnh báo của đợt", fontsize=9, color=TEXT_2)
    a.set_xticks(rounds, [f"{r}\n(n={n})" for r, n in zip(rounds, hold_n)], fontsize=9.5)
    a.set_xlabel("Đợt holdout (n = số cảnh báo holdout)", color=TEXT)
    a.set_title("(a) Mọi cảnh báo", fontsize=12, color=TEXT)
    b.text(11.35, 41.5, "Tập phát triển", fontsize=10, color=TEXT, ha="right")
    b.text(11.35, 31, "Holdout", fontsize=10, color=TEXT, ha="right")
    b.set_xticks(conf_rounds), b.set_xlabel("Đợt holdout", color=TEXT)
    b.set_title("(b) Chỉ cảnh báo có độ tin cậy ≥ medium", fontsize=12, color=TEXT)
    fig.savefig(os.path.join(OUT, "hinh3_3_holdout.png"), bbox_inches=matplotlib.transforms.Bbox.from_bounds(0, 0, *fig.get_size_inches()), dpi=200)
    plt.close(fig)


def hinh_tang_tin_cay():
    tiers = ["high", "medium", "low"]
    dev_tp, dev_fp = [25, 29, 3], [6, 78, 190]
    hold_tp, hold_fp = [3, 5, 0], [6, 45, 71]
    fig, axes = plt.subplots(1, 2, figsize=(9.82, 3.815), layout="constrained")
    for ax, tp, fp, title in ((axes[0], dev_tp, dev_fp, "(a) 19 ứng dụng thật — công cụ cuối"),
                              (axes[1], hold_tp, hold_fp, "(b) Gộp holdout đợt 7–9")):
        _truc(ax)
        ax.bar(tiers, tp, width=0.62, color=SERIES_1, label="TP")
        ax.bar(tiers, fp, width=0.62, bottom=[t + 0.0 for t in tp], color=FP_FILL, label="FP",
               edgecolor="white", linewidth=2)
        top = max(t + f for t, f in zip(tp, fp))
        for x, t, f in zip(tiers, tp, fp):
            ax.text(x, t + f + top * 0.03, f"{vn(100 * t / (t + f))}% TP", ha="center", fontsize=10.5,
                    color=TEXT, fontweight="bold")
            ax.text(x, t + f + top * 0.03 + top * 0.085, f"{t}/{t + f}", ha="center", fontsize=9, color=TEXT_2)
        ax.set_title(title, fontsize=12, color=TEXT), ax.set_ylabel("Số cảnh báo", color=TEXT)
        ax.set_xlabel("Tầng tin cậy", color=TEXT)
        ax.set_ylim(0, top * 1.3)
    axes[0].legend(frameon=False, loc="upper left")
    fig.savefig(os.path.join(OUT, "hinh3_4_tang_tin_cay.png"), bbox_inches=matplotlib.transforms.Bbox.from_bounds(0, 0, *fig.get_size_inches()), dpi=200)
    plt.close(fig)


def hinh_ablation():
    """Bảng 3.10 / 03_benchmark/ablation/KET_QUA.md (nsc-scope đã đếm lại: 3)."""
    rows = [("Phân biệt tên khoá và bí mật (CRY-KEYLIT)", 1034, 0), ("STO-EXT chỉ khi tạo đường dẫn tệp", 218, 1),
            ("Tách bề mặt tiếp nhận (CFG-EXPORT)", 216, 1), ("NET-HTTP theo ngữ cảnh", 170, 0),
            ("Luồng dữ liệu của khoá (CRY-KEYHARD)", 64, 0), ("LOG-SENS chỉ khi ghi giá trị", 42, 1),
            ("NSC theo phạm vi cấu hình", 3, 0)]
    rows = rows[::-1]
    fig, ax = plt.subplots(figsize=(9.6, 4.2), layout="constrained")
    ax.grid(axis="x", color=GRID, lw=0.8), ax.set_axisbelow(True)
    ax.spines["left"].set_visible(False), ax.spines["bottom"].set_color(TEXT_2)
    ax.tick_params(axis="y", length=0, labelcolor=TEXT), ax.tick_params(axis="x", colors=TEXT_2, labelcolor=TEXT)
    y = range(len(rows))
    colors = [SERIES_2 if lost else SERIES_1 for _, _, lost in rows]
    ax.barh(y, [v for _, v, _ in rows], height=0.62, color=colors)
    for i, (_, v, lost) in enumerate(rows):
        ax.text(v + 12, i, vn(v, 0) + ("   — làm mất 1 lỗ hổng đã biết" if lost else ""), va="center", fontsize=10,
                color=TEXT)
    ax.set_yticks(list(y), [n for n, _, _ in rows], fontsize=10.5)
    ax.set_xlim(0, 1250), ax.set_xlabel("Cảnh báo thêm trên 28 ứng dụng thật khi tắt kỹ thuật", color=TEXT)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: vn(v, 0)))
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=SERIES_1, label="Chặn báo nhầm, không làm mất lỗ hổng đã biết"),
                       Patch(color=SERIES_2, label="Đánh đổi: chặn báo nhầm nhưng làm mất 1 lỗ hổng")],
              frameon=False, loc="lower right", fontsize=10)
    fig.savefig(os.path.join(OUT, "hinh3_5_ablation.png"), bbox_inches=matplotlib.transforms.Bbox.from_bounds(0, 0, *fig.get_size_inches()), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    hinh_kien_truc()
    hinh_holdout()
    hinh_tang_tin_cay()
    hinh_ablation()
    print("Đã vẽ:", sorted(f for f in os.listdir(OUT) if f.endswith(".png")))
