"""Fungsi untuk membuat gambar hasil benchmark: peta rute optimal dan grafik jumlah simpul vs jumlah destinasi."""
import math
import os

import matplotlib
matplotlib.use("Agg")                      # gambar langsung disimpan ke file, tanpa membuka jendela
import matplotlib.pyplot as plt

# folder utama project, dipakai untuk menampilkan path file hasil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def gambar_peta(titik, kasus, rute, dk, biaya, path):
    """Gambar rute optimal sebagai graph. Titik diletakkan sesuai koordinat, panah menunjukkan urutan kunjungan."""
    idx = [0] + list(kasus)
    xs = {k: titik[i][3] for k, i in enumerate(idx)}      # bujur
    ys = {k: titik[i][2] for k, i in enumerate(idx)}      # lintang
    nama = {k: titik[i][1] for k, i in enumerate(idx)}
    urutan = [0] + list(rute) + [0]      # rute tertutup: mulai dan berakhir di stasiun
    biru, hijau = "#1F3A5F", "#2A7F8E"
    fig, ax = plt.subplots(figsize=(10, 6.6))

    # panah antar titik beserta jarak tiap ruas
    for a, b in zip(urutan, urutan[1:]):
        ax.annotate("", xy=(xs[b], ys[b]), xytext=(xs[a], ys[a]), zorder=2,
                    arrowprops=dict(arrowstyle="-|>", color=biru, lw=1.8, shrinkA=11, shrinkB=11,
                                    connectionstyle="arc3,rad=0.12"))
        ax.text((xs[a] + xs[b]) / 2, (ys[a] + ys[b]) / 2, f"{dk[a][b]:.2f} km", fontsize=8.5, color=biru,
                ha="center", va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#C5CFDA", lw=0.6))

    rata_x = sum(xs.values()) / len(xs)      # dipakai untuk menentukan label di kiri atau kanan titik
    # titik: stasiun berupa kotak hijau, destinasi berupa lingkaran biru dengan nomor urutan
    for k in xs:
        if k == 0:
            ax.scatter(xs[k], ys[k], s=330, marker="s", color=hijau, zorder=4, edgecolor="white", linewidth=1.5)
            ax.text(xs[k], ys[k], "S", ha="center", va="center", color="white", fontweight="bold", zorder=6)
        else:
            ax.scatter(xs[k], ys[k], s=330, color=biru, zorder=4, edgecolor="white", linewidth=1.5)
            ax.text(xs[k], ys[k], str(urutan.index(k)), ha="center", va="center", color="white",
                    fontweight="bold", zorder=6)
        if k == 0:                      # label stasiun ditaruh di kanan bawah supaya tidak tertutup panah
            ax.annotate(nama[k] + "\n(awal dan akhir)", (xs[k], ys[k]), zorder=6, xytext=(16, -30),
                        textcoords="offset points", ha="left", fontsize=9.5, fontweight="bold")
        else:
            kiri = xs[k] < rata_x
            ax.annotate(nama[k], (xs[k], ys[k]), zorder=6, xytext=(-14 if kiri else 14, 12),
                        textcoords="offset points", ha="right" if kiri else "left", fontsize=9.5)

    # skala sumbu disesuaikan dengan lintang supaya bentuk peta tidak gepeng
    ax.set_aspect(1 / math.cos(math.radians(sum(ys.values()) / len(ys))))
    ax.margins(0.22)
    ax.set_xlabel("Bujur"); ax.set_ylabel("Lintang")
    ax.tick_params(labelsize=7)
    ax.grid(True, color="#E3E8EE", lw=0.6)
    ax.set_title(f"Rute optimal dari Stasiun Solo Balapan (total {biaya:.2f} km)", fontsize=12, color=biru)
    fig.text(0.5, 0.01, "Angka pada simpul = urutan kunjungan; label panah = jarak ruas dari matriks jalan (km). "
             "Posisi simpul sesuai koordinat, garis bukan jalur jalan sebenarnya.",
             ha="center", fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)
    # print(f"\nTersimpan: {os.path.relpath(path, ROOT)}")


def gambar_simpul(agg, n_maks, batas_bf, path):
    """Grafik jumlah simpul yang diperiksa tiap algoritma terhadap jumlah destinasi (skala log)."""
    fig, ax = plt.subplots(figsize=(8, 5))
    # warna dan marker tiap algoritma
    gaya = [("Brute force", "#B0413E", "o"), ("Backtracking", "#E0A800", "s"), ("Branch and Bound", "#2A7F8E", "^")]
    for algo, warna, marker in gaya:
        xs = sorted(n for (n, a) in agg if a == algo)
        ax.plot(xs, [agg[(n, algo)]["simpul"] for n in xs], marker=marker, color=warna, lw=2, label=algo)
    ax.set_yscale("log")      # skala log karena jumlah simpulnya naik sangat cepat
    ax.set_xticks(range(5, n_maks + 1))
    ax.set_xlabel("Jumlah destinasi (n)")
    ax.set_ylabel("Rata-rata simpul diperiksa (skala log)")
    ax.set_title("Simpul pencarian terhadap jumlah destinasi", fontsize=12, color="#1F3A5F")
    ax.grid(True, which="both", color="#E3E8EE", lw=0.6)
    ax.legend()
    fig.text(0.5, 0.005, "Brute force: jumlah rute lengkap yang dicek (hanya sampai n = %d). "
             "Backtracking dan Branch and Bound: jumlah simpul pohon pencarian." % batas_bf,
             ha="center", fontsize=7.5, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=160)
    plt.close(fig)
    # print(f"\nTersimpan: {os.path.relpath(path, ROOT)}")