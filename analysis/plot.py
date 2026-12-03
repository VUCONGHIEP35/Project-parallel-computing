#!/usr/bin/env python3
"""Ve 9 hinh cho bao cao va slide tu CSV tho (KE_HOACH_BAO_CAO muc 8).

    python3 analysis/plot.py                  # ve het vao results/figures/
    python3 analysis/plot.py --only 5.3 6.1   # ve mot vai hinh

Can matplotlib (sudo apt install python3-matplotlib, hoac pip trong .venv) va hai font:
Times New Roman (lay tu C:\\Windows\\Fonts) va Lato (Google Fonts, cai vao Windows hoac
~/.local/share/fonts). Thieu font thi dung lai, khong tu thay font khac.

Moi hinh co hai ban: hinh_5_1_report.png (16 cm, Times 11) va hinh_5_1_slide.png (Lato 18).
Moi con so da ve duoc ghi vao results/figures/so_lieu_hinh.csv de do lai voi bao cao va slide.

Diem, cot = trung vi cac lan do; thanh sai so = khoang tu phan vi (Q1-Q3).
Tang toc S = trung vi thoi gian ban tuan tu / thoi gian phuong an, cung (n, bins, dist).
"""
import argparse
import csv
import json
import statistics
import sys
import warnings
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Patch
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"

# Lo so lieu da chot (KE_HOACH_BAO_CAO muc 9.1). Ghi ro ten file, khong dung E2_*.csv: thu muc co
# the con lo cu. Do lai thi sua o day.
FILES = {
    "E1": "E1_20261201-225153",
    "E2": "E2_20261203-192816",
    "E3": "E3_20261203-192900",
    "E4": "E4_20261203-193236",
    "E5": "E5_20261203-193247",
    "E6": "E6_20261201-234429",
    "E7": "E7_20261203-193510",
}
RUNS = 7
P = 16  # so luong cua E2, E3, E4 va cua moi so sanh "o 16 luong"
BIG = 10**8
IMG = 16384 * 16384

# Mau di theo phuong an, giong nhau o moi hinh. Da kiem tra do tach mau (ca mu mau do-luc).
INK, MUTED, GRID = "#222222", "#5F5F5F", "#DDDDDD"
STYLE = {  # ten ham: (nhan, mau, ky hieu diem)
    "hist_seq": ("V0 tuần tự", INK, "D"),
    "hist_atomic": ("V1 atomic", "#E39A14", "^"),
    "hist_critical": ("V2 critical", "#7A7A7A", "X"),
    "hist_local_serial": ("V3a gộp tuần tự", "#7FB0DD", "o"),
    "hist_local_parmerge": ("V3b gộp song song", "#1F5FA8", "o"),
    "hist_omp_reduce": ("V4 reduction", "#BF2033", "s"),
    "hist_local_nopad": ("Không đệm", "#C2559B", "v"),
    "dot_reduce": ("D1 reduction", "#BF2033", "s"),
    "dot_partial": ("D2 tổng riêng", "#1F5FA8", "o"),
    "dot_simd": ("D5 reduction + simd", "#3FA34D", "^"),
    "dot_partial_fs": ("D3 các ô sát nhau", "#C2559B", "v"),
    "dot_partial_pad": ("D3b mỗi ô đệm 64 byte", "#1F5FA8", "o"),
}
PHASE = {"t_init": ("Khởi tạo", "#C9CED6"), "t_compute": ("Đếm", "#1F5FA8"), "t_merge": ("Gộp", "#E39A14")}
IMG_PHASE = {"t_io": ("Đọc file", "#C9CED6"), "t_conv": ("Đổi kiểu", "#697586"), "kernel": ("Đếm", "#1F5FA8")}
DISTS = [("uniform", "Đều"), ("normal", "Chuẩn"), ("zipf1.1", "Zipf 1,1"), ("zipf1.5", "Zipf 1,5"),
         ("onebin", "Một bin"), ("sorted", "Đã sắp xếp")]
POW = {10**6: "N = 10⁶", 10**7: "N = 10⁷", 10**8: "N = 10⁸"}


# ---------------------------------------------------------------- du lieu

def load(exp):
    """Doc CSV da chot cua mot thi nghiem, kiem tra, tra ve {(variant, n, bins, dist, T): [dong]}."""
    path = RAW / (FILES[exp] + ".csv")
    if not path.exists():
        sys.exit(f"plot: khong thay {path}")
    env = json.loads(path.with_suffix(".env.json").read_text())
    if not str(env["windows"]["on_ac"]).startswith("True"):
        sys.exit(f"plot: {path.name} do khi may chay pin, khong dung cho bao cao")
    groups = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["ok"] != "1":
                sys.exit(f"plot: {path.name} co dong ok = 0")
            row = {k: float(v) * 1e3 for k, v in r.items() if k.startswith("t_")}  # ms
            row["kernel"] = row["t_init"] + row["t_compute"] + row["t_merge"]
            groups[r["variant"], int(r["n"]), int(r["bins"]), r["dist"], int(r["threads"])].append(row)
    bad = [k for k, v in groups.items() if len(v) != RUNS]
    if bad:
        sys.exit(f"plot: {path.name} khong du {RUNS} lan do o {bad[0]}")
    return groups


def quart(rows, metric="t_total"):
    """(Q1, trung vi, Q3) cua mot cot."""
    q1, q2, q3 = statistics.quantiles([r[metric] for r in rows], n=4, method="inclusive")
    return q1, q2, q3


class Log:
    """Ghi lai moi con so da ve."""

    def __init__(self):
        self.rows = []

    def add(self, fig, exp, variant, n, bins, dist, threads, what, q):
        self.rows.append([fig, FILES[exp], variant, n, bins, dist, threads, what] + [f"{x:.4f}" for x in q])

    def write(self, path):
        with open(path, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["hinh", "file", "variant", "n", "bins", "dist", "threads", "dai_luong", "q1", "trung_vi", "q3"])
            w.writerows(self.rows)


# ---------------------------------------------------------------- dinh dang

def vn(x, nd=0):
    """So kieu Viet: 1.048.576 va 8,9."""
    return f"{x:,.{nd}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def vn_tick(x, _=None):
    if x == round(x):
        return vn(x)
    return f"{x:g}".replace(".", ",")  # giu du chu so: 2,5 khong bi lam tron thanh 2


class Mode:
    """Ban bao cao hoac ban slide."""

    def __init__(self, name):
        self.name, self.slide = name, name == "slide"
        self.size = 18 if self.slide else 11
        self.small = 15 if self.slide else 9.5
        self.lw = 2.8 if self.slide else 1.6
        self.ms = 10 if self.slide else 5.5
        self.font = "Lato" if self.slide else "Times New Roman"

    def rc(self):
        return {
            "font.family": self.font, "font.size": self.size, "axes.titlesize": self.size,
            "axes.labelsize": self.size, "xtick.labelsize": self.small, "ytick.labelsize": self.small,
            "legend.fontsize": self.small, "axes.unicode_minus": False,
            "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#9A9A9A",
            "axes.linewidth": 0.8, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.7,
            "text.color": INK, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
            "xtick.labelcolor": INK, "ytick.labelcolor": INK, "legend.frameon": False,
        }

    def fig(self, w_report, h_report, w_slide, h_slide, *a, **kw):
        w, h = (w_slide, h_slide) if self.slide else (w_report, h_report)
        fig, ax = plt.subplots(*a, figsize=(w / 2.54, h / 2.54), layout="constrained", **kw)
        fig.get_layout_engine().set(w_pad=0.08, h_pad=0.06)
        return fig, ax


def line(ax, m, v, xs, qs, dashed=False):
    label, color, mk = STYLE[v]
    med = [q[1] for q in qs]
    err = [[q[1] - q[0] for q in qs], [q[2] - q[1] for q in qs]]
    ax.errorbar(xs, med, yerr=err, color=color, marker=mk, ms=m.ms, lw=m.lw, mec="white", mew=m.ms * 0.12,
                elinewidth=m.lw * 0.6, capsize=m.ms * 0.35, ls="--" if dashed else "-", label=label,
                solid_capstyle="round", solid_joinstyle="round")


def legend(fig, ax, m, ncol, handles=None):
    h = handles or ax.get_legend_handles_labels()[0]
    lab = [x.get_label() for x in h]
    fig.legend(h, lab, loc="outside upper center", ncol=ncol, columnspacing=1.2, handletextpad=0.5)


def log_axis(axis, ticks):
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_minor_locator(NullLocator())
    axis.set_major_formatter(FuncFormatter(vn_tick))


def speedup(groups, v, n, bins, dist, t):
    """(Q1, trung vi, Q3) cua tang toc. Thoi gian lon nhat ung voi tang toc nho nhat nen dao hai dau."""
    base = quart(groups[v.split("_")[0] + "_seq", n, bins, dist, 1])[1]
    lo, mid, hi = quart(groups[v, n, bins, dist, t])
    return base / hi, base / mid, base / lo


def threads_of(groups, v, n):
    return sorted({k[4] for k in groups if k[0] == v and k[1] == n})


def thread_axis(ax):
    ax.set_xticks([1, 4, 8, 12, 16, 22])
    ax.set_xlabel("Số luồng T")


# ---------------------------------------------------------------- hinh

def fig_5_1(m, log):
    """Tang toc theo T, E1, du lieu deu, B = 256. Slide chi lay N = 10^8."""
    g = load("E1")
    ns = [BIG] if m.slide else [10**6, 10**7, 10**8]
    fig, axes = m.fig(16, 8, 21, 13, 1, len(ns), sharey=True, squeeze=False)
    for ax, n in zip(axes[0], ns):
        ax.axhline(1, color=INK, lw=m.lw * 0.6, ls="--")
        for v in ("hist_omp_reduce", "hist_local_serial", "hist_local_parmerge", "hist_atomic", "hist_critical"):
            ts = threads_of(g, v, n)
            qs = [speedup(g, v, n, 256, "uniform", t) for t in ts]
            line(ax, m, v, ts, qs)
            for t, q in zip(ts, qs):
                log.add("5.1", "E1", v, n, 256, "uniform", t, "tang_toc", q)
        ax.set_yscale("log")
        ax.set_ylim(0.003, 20)
        log_axis(ax.yaxis, [0.01, 0.1, 1, 10])
        ax.grid(axis="y")
        ax.set_title(POW[n])
        thread_axis(ax)
    axes[0][0].set_ylabel("Tăng tốc so với V0 (lần)")
    axes[0][0].annotate("V0 = 1", (12, 1), xytext=(0, -3), textcoords="offset points", ha="center",
                        va="top", fontsize=m.small, color=MUTED)
    legend(fig, axes[0][0], m, 3)
    return fig


def fig_5_2(m, log):
    """Hieu suat theo T, E1, N = 10^8."""
    g = load("E1")
    fig, ax = m.fig(12, 7.5, 21, 13)
    for v in ("hist_omp_reduce", "hist_local_serial", "hist_local_parmerge"):
        ts = threads_of(g, v, BIG)
        qs = [tuple(100 * s / t for s in speedup(g, v, BIG, 256, "uniform", t)) for t in ts]
        line(ax, m, v, ts, qs)
        for t, q in zip(ts, qs):
            log.add("5.2", "E1", v, BIG, 256, "uniform", t, "hieu_suat_%", q)
    ax.axhline(100, color=INK, lw=m.lw * 0.6, ls="--")
    ax.set_ylim(0, 125)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.grid(axis="y")
    ax.set_ylabel("Hiệu suất S/T (%)")
    thread_axis(ax)
    legend(fig, ax, m, 3)
    return fig


def fig_5_3(m, log):
    """Thoi gian theo B, E2, N = 10^8, T = 16."""
    g = load("E2")
    bins = [16, 256, 4096, 65536, 1048576]
    fig, ax = m.fig(15, 9, 21, 13)
    last = {}
    for v in ("hist_atomic", "hist_seq", "hist_local_serial", "hist_local_parmerge", "hist_omp_reduce"):
        t = 1 if v == "hist_seq" else P
        qs = [quart(g[v, BIG, b, "uniform", t]) for b in bins]
        line(ax, m, v, bins, qs, dashed=v == "hist_seq")
        last[v] = qs[-1][1]
        for b, q in zip(bins, qs):
            log.add("5.3", "E2", v, BIG, b, "uniform", t, "t_total_ms", q)
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    log_axis(ax.xaxis, bins)
    log_axis(ax.yaxis, [10, 30, 100, 300, 1000, 3000])
    ax.set_xlim(11, 1048576 * (20 if m.slide else 10))
    ax.set_ylim(9, 3000)
    ax.grid(axis="y")
    ax.set_xlabel("Số bin B")
    ax.set_ylabel("Thời gian (ms)")
    others = [x for v, x in last.items() if v != "hist_atomic"]
    for y, s, va in ((last["hist_atomic"], f"V1: {vn(last['hist_atomic'])}", "top"),
                     (min(others), f"Còn lại:\n{vn(min(others))}–{vn(max(others))}", "bottom")):
        ax.annotate(s, (1048576, y), xytext=(m.ms * 1.3, 0), textcoords="offset points", va=va, fontsize=m.small)
    legend(fig, ax, m, 3)
    return fig


def fig_5_4(m, log):
    """Tranh chap theo phan phoi, E3, N = 10^8, T = 16. Truc log nen ve diem, khong ve cot."""
    g = load("E3")
    panels = [256] if m.slide else [16, 256, 65536]
    fig, axes = m.fig(16, 8.5, 21, 13, 1, len(panels), sharey=True, sharex=True, squeeze=False)
    variants = ("hist_seq", "hist_atomic", "hist_local_parmerge", "hist_omp_reduce")
    off = dict(zip(variants, (0, 0, -0.13, 0.13)))  # V3b va V4 gan trung nhau: tach nhe theo chieu doc
    for ax, b in zip(axes[0], panels):
        for v in variants:
            t = 1 if v == "hist_seq" else P
            label, color, mk = STYLE[v]
            qs = [quart(g[v, BIG, b, d, t]) for d, _ in DISTS]
            ys = [i + off[v] for i in range(len(DISTS))]
            ax.errorbar([q[1] for q in qs], ys, xerr=[[q[1] - q[0] for q in qs], [q[2] - q[1] for q in qs]],
                        ls="none", marker=mk, color=color, ms=m.ms * (0.85 if v == "hist_seq" else 1.15),
                        mec="white", mew=m.ms * 0.12, elinewidth=m.lw * 0.6, label=label)
            for (d, _), q in zip(DISTS, qs):
                log.add("5.4", "E3", v, BIG, b, d, t, "t_total_ms", q)
            if v == "hist_atomic" and b == 256:
                for y, q in zip(ys, qs):
                    ax.annotate(vn(q[1]), (q[1], y), xytext=(0, m.ms * 0.8), textcoords="offset points",
                                ha="center", va="bottom", fontsize=m.small)
        ax.set_xscale("log")
        log_axis(ax.xaxis, [10, 100, 1000])
        ax.set_xlim(9, 4500)
        ax.set_yticks(range(len(DISTS)), [name for _, name in DISTS])
        ax.set_ylim(len(DISTS) - 0.5, -0.6)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="both")
        ax.set_title(f"B = {vn(b)}")
        ax.set_xlabel("Thời gian (ms)")
    legend(fig, axes[0][0], m, 4)
    return fig


def stack(ax, pos, parts, phase, thick, horizontal, m):
    """Mot cot chong. parts: {pha: gia tri}. Vien trang tach cac phan."""
    base = 0
    for p, val in parts.items():
        kw = dict(color=phase[p][1], edgecolor="white", linewidth=0.8)
        if horizontal:
            ax.barh(pos, val, left=base, height=thick, **kw)
        else:
            ax.bar(pos, val, bottom=base, width=thick, **kw)
        base += val
    return base


def patches(phase):
    return [Patch(color=c, label=s) for s, c in phase.values()]


E4_VARIANTS = (("hist_local_serial", "V3a"), ("hist_local_parmerge", "V3b"), ("hist_omp_reduce", "V4"))


def fig_5_5(m, log):
    """Thoi gian tung pha, E4. Bao cao: (a) moi B, (b) rieng pha gop. Slide: chi B = 1.048.576."""
    g = load("E4")
    top = 1048576
    if m.slide:
        fig, ax = m.fig(0, 0, 16, 12.9)
        for i, (v, name) in enumerate(E4_VARIANTS):
            parts = {p: quart(g[v, BIG, top, "uniform", P], p)[1] for p in PHASE}
            end = stack(ax, i, parts, PHASE, 0.5, True, m)
            note = f"gộp {vn(parts['t_merge'], 1)} ms" if v != "hist_omp_reduce" else "gộp nằm trong pha đếm"
            ax.text(0, i - 0.31, f"{name}: {note}", va="bottom", fontsize=m.small)
            ax.text(end + 4, i, vn(quart(g[v, BIG, top, "uniform", P])[1]), va="center", fontsize=m.small)
        ax.set_yticks([])
        ax.set_ylim(2.5, -0.65)
        ax.set_xlim(0, 265)
        ax.spines["left"].set_visible(False)
        ax.set_xlabel("Thời gian (ms), B = 1.048.576")
        legend(fig, ax, m, 3, patches(PHASE))
        return fig

    bins = [16, 256, 4096, 65536, top]
    fig, (a, b) = m.fig(16, 8.5, 0, 0, 1, 2, width_ratios=[2.6, 1])
    ticks, names = [], []
    for i, nb in enumerate(bins):
        for j, (v, name) in enumerate(E4_VARIANTS):
            x = i * 4 + j
            rows = g[v, BIG, nb, "uniform", P]
            parts = {p: quart(rows, p)[1] for p in PHASE}
            stack(a, x, parts, PHASE, 0.78, False, m)
            q1, mid, q3 = quart(rows)
            a.errorbar(x, mid, yerr=[[mid - q1], [q3 - mid]], color=INK, elinewidth=0.8, capsize=1.5, ls="none")
            ticks.append(x)
            names.append(name)
            for p in PHASE:
                log.add("5.5", "E4", v, BIG, nb, "uniform", P, p + "_ms", quart(rows, p))
            log.add("5.5", "E4", v, BIG, nb, "uniform", P, "t_total_ms", (q1, mid, q3))
        a.text(i * 4 + 1, -0.15, f"B = {vn(nb)}", transform=a.get_xaxis_transform(), ha="center", va="top",
               fontsize=8.5)
    a.set_xticks(ticks, names, fontsize=8, rotation=90)
    a.set_ylim(0, None)
    a.tick_params(axis="x", length=0)
    a.grid(axis="y")
    a.set_ylabel("Thời gian (ms)")
    a.set_title("(a) Cả ba pha")
    a.set_xlabel(" ")  # chua cho dong "B = ..."
    for i, nb in enumerate((65536, top)):
        for j, (v, name) in enumerate(E4_VARIANTS[:2]):
            q1, mid, q3 = quart(g[v, BIG, nb, "uniform", P], "t_merge")
            x = i * 2.6 + j
            b.bar(x, mid, width=0.78, color=PHASE["t_merge"][1])
            b.errorbar(x, mid, yerr=[[mid - q1], [q3 - mid]], color=INK, elinewidth=0.8, capsize=1.5, ls="none")
            b.annotate(vn(mid, 1), (x, q3), xytext=(0, 2), textcoords="offset points", ha="center", va="bottom",
                       fontsize=m.small)
        b.text(i * 2.6 + 0.5, -0.15, f"B = {vn(nb)}", transform=b.get_xaxis_transform(), ha="center", va="top",
               fontsize=8.5)
    b.set_xticks([0, 1, 2.6, 3.6], ["V3a", "V3b"] * 2, fontsize=8, rotation=90)
    b.tick_params(axis="x", length=0)
    b.grid(axis="y")
    b.set_ylim(0, 17)
    b.set_yticks([0, 5, 10, 15])
    b.set_title("(b) Riêng pha gộp")
    b.set_xlabel(" ")
    legend(fig, a, m, 3, patches(PHASE))
    return fig


def fig_5_6(m, log):
    """Histogram anh 16384 x 16384, E5: V0 so voi V3b o 16 luong."""
    g = load("E5")
    fig, ax = m.fig(15, 6, 21, 11)
    rows = (("hist_seq", 1, "V0\n1 luồng"), ("hist_local_parmerge", P, f"V3b\n{P} luồng"))
    for i, (v, t, _) in enumerate(rows):
        r = g[v, IMG, 256, "image", t]
        parts = {p: quart(r, p)[1] for p in IMG_PHASE}
        end = stack(ax, i, parts, IMG_PHASE, 0.5, True, m)
        left = 0
        for p, val in parts.items():
            if val > 80:  # du cho de ghi so ben trong
                ax.text(left + val / 2, i, vn(val), ha="center", va="center", fontsize=m.small,
                        color=INK if p == "t_io" else "white", fontweight="bold")
            left += val
        tail = "" if parts["kernel"] > 80 else f" (đếm {vn(parts['kernel'])})"
        ax.text(end + 12, i, f"{vn(quart(r)[1])} ms{tail}", va="center", fontsize=m.small)
        for p in IMG_PHASE:
            log.add("5.6", "E5", v, IMG, 256, "image", t, p + "_ms", quart(r, p))
        log.add("5.6", "E5", v, IMG, 256, "image", t, "t_total_ms", quart(r))
    ax.set_yticks([0, 1], [s for *_, s in rows])
    ax.tick_params(axis="y", length=0)
    ax.set_ylim(1.5, -0.5)
    ax.set_xlim(0, 1450)
    ax.xaxis.set_major_formatter(FuncFormatter(vn_tick))
    ax.set_xlabel("Thời gian (ms)")
    legend(fig, ax, m, 3, patches(IMG_PHASE))
    return fig


def fig_5_7(m, log):
    """Tac dung cua khoang dem, E7, N = 10^8, T = 16."""
    g = load("E7")
    bins = [1, 4, 16, 256]
    fig, ax = m.fig(13, 7.5, 15, 12.9)
    for j, (v, label) in enumerate((("hist_local_nopad", "Không đệm"), ("hist_local_parmerge", "Có đệm (V3b)"))):
        color = STYLE[v][1]
        for i, b in enumerate(bins):
            q1, mid, q3 = quart(g[v, BIG, b, "uniform", P])
            x = i + (j - 0.5) * 0.38
            ax.bar(x, mid, width=0.35, color=color, label=label if i == 0 else None)
            ax.errorbar(x, mid, yerr=[[mid - q1], [q3 - mid]], color=INK, elinewidth=m.lw * 0.5,
                        capsize=m.ms * 0.3, ls="none")
            ax.annotate(vn(mid, 0 if m.slide else 1), (x, q3), xytext=(0, 2), textcoords="offset points",
                        ha="center", va="bottom", fontsize=m.small)
            log.add("5.7", "E7", v, BIG, b, "uniform", P, "t_total_ms", (q1, mid, q3))
    ax.set_xticks(range(len(bins)), [vn(b) for b in bins])
    ax.tick_params(axis="x", length=0)
    ax.margins(y=0.1)
    ax.grid(axis="y")
    ax.set_xlabel("Số bin B")
    ax.set_ylabel("Thời gian (ms)")
    legend(fig, ax, m, 2)
    return fig


def dot_lines(m, log, fid, ns, variants, size, yticks):
    g = load("E6")
    fig, axes = m.fig(*size, 1, len(ns), sharey=True, squeeze=False)
    for ax, n in zip(axes[0], ns):
        ax.axhline(1, color=INK, lw=m.lw * 0.6, ls="--")
        for v in variants:
            ts = threads_of(g, v, n)
            qs = [speedup(g, v, n, 0, "uniform", t) for t in ts]
            line(ax, m, v, ts, qs)
            for t, q in zip(ts, qs):
                log.add(fid, "E6", v, n, 0, "uniform", t, "tang_toc", q)
        ax.set_ylim(0, yticks[-1] * 1.07)
        ax.set_yticks(yticks)
        ax.yaxis.set_major_formatter(FuncFormatter(vn_tick))
        ax.grid(axis="y")
        if len(ns) > 1:
            ax.set_title(POW[n])
        thread_axis(ax)
    axes[0][0].set_ylabel("Tăng tốc so với D0 (lần)")
    return fig, axes[0]


def fig_6_1(m, log):
    """Tich vo huong: D1, D2, D5 theo T, E6."""
    fig, ax = dot_lines(m, log, "6.1", [10**6, BIG], ("dot_simd", "dot_reduce", "dot_partial"),
                        (16, 8, 21, 13), [0, 3, 6, 9, 12, 15])
    legend(fig, ax[0], m, 3)
    return fig


def fig_6_2(m, log):
    """Chia se gia: D3 so voi D3b, E6, N = 10^8."""
    fig, ax = dot_lines(m, log, "6.2", [BIG], ("dot_partial_pad", "dot_partial_fs"), (12, 7.5, 21, 13), [0, 1, 2, 3])
    legend(fig, ax[0], m, 2)
    return fig


FIGS = {"5.1": fig_5_1, "5.2": fig_5_2, "5.3": fig_5_3, "5.4": fig_5_4, "5.5": fig_5_5, "5.6": fig_5_6,
        "5.7": fig_5_7, "6.1": fig_6_1, "6.2": fig_6_2}


# ---------------------------------------------------------------- chuong trinh

def setup_fonts():
    dirs = [Path("/mnt/c/Windows/Fonts"), Path("C:/Windows/Fonts"), Path.home() / ".local/share/fonts",
            *Path("/mnt/c/Users").glob("*/AppData/Local/Microsoft/Windows/Fonts"),
            Path.home() / "AppData/Local/Microsoft/Windows/Fonts"]
    want = {"Times New Roman": ("times.ttf", "timesbd.ttf"), "Lato": ("Lato-Regular.ttf", "Lato-Bold.ttf")}
    for family, names in want.items():
        for name in names:
            hit = None
            for d in dirs:
                try:
                    hit = next((p for p in (d / name, d / family.lower() / name) if p.exists()), None)
                except OSError:  # thu muc cua nguoi dung khac
                    continue
                if hit:
                    break
            if not hit:
                sys.exit(f"plot: khong thay font {family} ({name}). Cai font roi chay lai.")
            font_manager.fontManager.addfont(str(hit))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", choices=FIGS, metavar="HINH", help="chi ve cac hinh nay, vi du 5.3 6.1")
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "figures")
    args = ap.parse_args()
    setup_fonts()
    warnings.filterwarnings("error", message="Glyph .* missing")  # thieu chu thi dung, khong ve o vuong
    args.out.mkdir(parents=True, exist_ok=True)

    log = Log()
    for fid in args.only or FIGS:
        for name in ("report", "slide"):
            m = Mode(name)
            with plt.rc_context(m.rc()):
                # so lieu cua ban slide la tap con cua ban bao cao: chi ghi mot lan
                fig = FIGS[fid](m, log if name == "report" else Log())
                path = args.out / f"hinh_{fid.replace('.', '_')}_{name}.png"
                fig.savefig(path, dpi=300)
                plt.close(fig)
                print(path.relative_to(ROOT) if path.is_relative_to(ROOT) else path)
    if not args.only:
        log.write(args.out / "so_lieu_hinh.csv")


if __name__ == "__main__":
    main()
