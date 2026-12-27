"""Vẽ hình minh họa cho mục 2.5 (PCAM cho tích vô hướng) — C – Huy.

Chạy:  python bao_cao/so_do/ve_hinh_2_5.py
Kết quả: hinh_2_5_a.png (chia khối, cộng tổng riêng) và hinh_2_5_b.png (chia sẻ giả),
lưu cùng thư mục với script. Màu và phông chữ theo hinh_2_1.png, hinh_2_2.png.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

THU_MUC = Path(__file__).resolve().parent
plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["mathtext.fontset"] = "stix"

# (viền, nền) cho luồng 0..3 — giống các sơ đồ chương 2
MAU = [("#2563a8", "#dce9f6"), ("#c88a12", "#fbe9c8"),
       ("#2e7d32", "#dff0dc"), ("#6a3d9a", "#e8def3")]
XAM = ("#555555", "#f2f2f2")


def o(ax, x, y, w, h, mau, chu="", co=15, dam=False, bo_goc=False, lw=1.6):
    vien, nen = mau
    if bo_goc:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.25",
                                    fc=nen, ec=vien, lw=lw))
    else:
        ax.add_patch(Rectangle((x, y), w, h, fc=nen, ec=vien, lw=lw))
    if chu:
        ax.text(x + w / 2, y + h / 2, chu, ha="center", va="center", fontsize=co,
                fontweight="bold" if dam else "normal", linespacing=1.25)


def mui_ten(ax, x0, y0, x1, y1, mau):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=mau, lw=2.2, mutation_scale=16))


def luu(fig, ten):
    fig.savefig(THU_MUC / ten, dpi=200, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def hinh_a():
    """N = 16 chỉ số chia thành T = 4 khối liên tục; mỗi luồng một tổng riêng; cộng lại thành s."""
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    rong_o, cao_o, khe = 2.0, 1.0, 1.5
    rong_khoi = 4 * rong_o
    ax.text(0, 9.0, "Chỉ số i của hai vector a, b: N = 16, cắt thành T = 4 khối liên tục",
            fontsize=16, va="center")
    tam_hop = []
    for t in range(4):
        x0 = t * (rong_khoi + khe)
        for k in range(4):
            o(ax, x0 + k * rong_o, 7.2, rong_o, cao_o, MAU[t], f"{4 * t + k}", co=14)
        xc = x0 + rong_khoi / 2
        mui_ten(ax, xc, 7.2, xc, 6.25, MAU[t][0])
        o(ax, x0 + 0.3, 3.1, rong_khoi - 0.6, 3.1, MAU[t],
          f"Luồng {t}\n$s_{t}$ = tổng a[i]·b[i]\nvới i = {4*t} … {4*t+3}",
          co=14, bo_goc=True)
        tam_hop.append(xc)
    xc_tong = (tam_hop[0] + tam_hop[-1]) / 2
    for t, xc in enumerate(tam_hop):
        mui_ten(ax, xc, 3.1, xc_tong + (xc - xc_tong) * 0.28, 1.25, MAU[t][0])
    o(ax, xc_tong - 6.0, 0.0, 12.0, 1.3, XAM,
      "Gộp: $s = s_0 + s_1 + s_2 + s_3$", co=15, bo_goc=True)
    ax.set_xlim(-0.2, 4 * rong_khoi + 3 * khe + 0.2)
    ax.set_ylim(-0.2, 9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    luu(fig, "hinh_2_5_a.png")


def hang_bo_nho(ax, y, so_dong, o_mau, rong_o=0.75, cao_o=1.0):
    """Vẽ so_dong dòng đệm, mỗi dòng 8 ô 8 byte; o_mau: {chỉ số ô: luồng}. Trả về x tâm từng ô."""
    for i in range(8 * so_dong):
        t = o_mau.get(i)
        if t is None:
            ax.add_patch(Rectangle((i * rong_o, y), rong_o, cao_o, fc="white", ec="#9a9a9a",
                                   lw=1.0, hatch="///" if o_mau.get("dem") else None))
        else:
            o(ax, i * rong_o, y, rong_o, cao_o, MAU[t], f"$s_{t}$", co=14, lw=1.4)
    for d in range(so_dong + 1):  # ranh giới dòng đệm
        ax.plot([d * 8 * rong_o] * 2, [y - 0.12, y + cao_o + 0.12], color="black", lw=2.6)
    ax.plot([0, so_dong * 8 * rong_o], [y, y], color="black", lw=1.2)
    ax.plot([0, so_dong * 8 * rong_o], [y + cao_o, y + cao_o], color="black", lw=1.2)
    for d in range(so_dong):
        x0, x1 = d * 8 * rong_o + 0.08, (d + 1) * 8 * rong_o - 0.08
        ax.annotate("", xy=(x1, y - 0.42), xytext=(x0, y - 0.42),
                    arrowprops=dict(arrowstyle="<->", color="#444444", lw=1.1))
        ax.text((x0 + x1) / 2, y - 0.85, "dòng đệm 64 byte", ha="center", va="center",
                fontsize=12.5, color="#333333")
    return lambda i: i * rong_o + rong_o / 2


def hinh_b():
    """(a) 4 tổng riêng sát nhau trong một dòng đệm; (b) mỗi tổng riêng chiếm trọn một dòng."""
    fig, ax = plt.subplots(figsize=(9.6, 5.0))
    rong_o = 0.75
    # (a) sát nhau
    ax.text(0, 9.7, "(a) Các tổng riêng nằm sát nhau: bốn luồng ghi vào cùng một dòng đệm",
            fontsize=15, va="center")
    tam = hang_bo_nho(ax, 6.2, 2, {0: 0, 1: 1, 2: 2, 3: 3}, rong_o)
    for t in range(4):
        xl = 1.0 + t * 3.1
        ax.text(xl, 8.6, f"Luồng {t}", ha="center", va="center", fontsize=14,
                color=MAU[t][0], fontweight="bold")
        mui_ten(ax, xl, 8.3, tam(t), 7.25, MAU[t][0])
    ax.text(12.6, 6.7, "dòng đệm bị chuyển qua lại\ngiữa bốn lõi ở mỗi lần ghi",
            fontsize=13.5, va="center", color="#b00020")
    # (b) có đệm
    ax.text(0, 3.9, "(b) Mỗi tổng riêng chiếm trọn một dòng đệm (phần gạch chéo là ô đệm, không dùng)",
            fontsize=15, va="center")
    tam = hang_bo_nho(ax, 1.0, 4, {0: 0, 8: 1, 16: 2, 24: 3, "dem": True}, rong_o)
    for t in range(4):
        xl = tam(8 * t)
        ax.text(xl + 0.9, 3.0, f"Luồng {t}", ha="center", va="center", fontsize=14,
                color=MAU[t][0], fontweight="bold")
        mui_ten(ax, xl + 0.9, 2.75, xl, 2.05, MAU[t][0])
    ax.set_xlim(-0.2, 32 * rong_o + 0.2)
    ax.set_ylim(-0.1, 10.1)
    ax.set_aspect("equal")
    ax.axis("off")
    luu(fig, "hinh_2_5_b.png")


if __name__ == "__main__":
    hinh_a()
    hinh_b()
    print("Đã lưu hinh_2_5_a.png, hinh_2_5_b.png vào", THU_MUC)
