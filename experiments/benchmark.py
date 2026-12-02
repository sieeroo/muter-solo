"""Benchmark perbandingan algoritma TSP untuk rute wisata Solo.

Ada dua percobaan:
1. Studi kasus 5 destinasi: rute, jarak, simpul, dan waktu tiap algoritma.
2. Uji skalabilitas: jumlah destinasi dinaikkan dari 5 sampai 13.

Hasilnya disimpan di folder results/ (file csv dan gambar).
Kalau dijalankan dengan --cepat, percobaan hanya sampai n = 11 supaya lebih singkat.
"""
import argparse
import csv
import os
import random
import sys
import time

# folder utama project, satu tingkat di atas folder experiments
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# folder src dimasukkan ke path supaya modul di dalamnya bisa di-import
sys.path.insert(0, os.path.join(ROOT, "src"))
from baca_data import muat, submatriks
from algos_baseline import brute_force, nearest_neighbor
from algorithms import backtracking, branch_and_bound
from uji_kebenaran import periksa, jumlah_lolos
from visual import gambar_peta, gambar_simpul

DATA = os.path.join(ROOT, "data")
HASIL = os.path.join(ROOT, "results")

# indeks di titik.csv: Sheikh Zayed, Solo Safari, Balekambang, Keraton, Mangkunegaran
KASUS = [4, 6, 2, 10, 1]
BATAS_BF = 10                # brute force hanya dijalankan sampai n = 10, di atasnya terlalu lama
SEED = 42                    # seed tetap supaya subset acaknya selalu sama
# daftar algoritma yang dibandingkan
ALGO = [("Brute force", brute_force), ("Greedy", nearest_neighbor),
        ("Backtracking", backtracking), ("Branch and Bound", branch_and_bound)]


# --- utilitas ---
def ulang_untuk(n):
    """Jumlah pengulangan untuk mengukur waktu. n kecil diulang lebih banyak karena waktunya sangat singkat."""
    return 20 if n <= 8 else (3 if n <= 10 else 1)


def jalankan(d, n):
    """Jalankan semua algoritma pada matriks d (n destinasi), hasilnya {nama: (biaya, rute, simpul, detik)}."""
    hasil = {}
    ulang = ulang_untuk(n)
    for nama, fn in ALGO:
        # brute force dilewati kalau n terlalu besar
        if nama == "Brute force" and n > BATAS_BF:
            continue
        t0 = time.perf_counter()
        for _ in range(ulang):
            biaya, rute, simpul = fn(d)
        detik = (time.perf_counter() - t0) / ulang      # waktu rata-rata per satu kali jalan
        hasil[nama] = (biaya, rute, simpul, detik)
    # cek hasil semua algoritma (uji kebenaran)
    periksa(d, hasil, n)
    return hasil


def tulis_csv(path, kolom, baris):
    """Menulis hasil percobaan ke file csv."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(kolom)
        w.writerows(baris)


# --- studi kasus ---
def studi_kasus(titik, d):
    print("=" * 70)
    print("STUDI KASUS: 5 destinasi dari Solo Balapan")
    # nama titik: stasiun dulu, lalu 5 destinasi studi kasus
    nama = [titik[0][1]] + [titik[i][1] for i in KASUS]
    # matriks jarak khusus untuk 5 destinasi tersebut
    dk = submatriks(d, KASUS)
    hasil = jalankan(dk, len(KASUS))
    # jarak optimal dipakai sebagai pembanding untuk menghitung selisih
    optimal = hasil["Backtracking"][0]
    baris = []
    for algo, (biaya, rute, simpul, detik) in hasil.items():
        urutan = " -> ".join([nama[0]] + [nama[i] for i in rute] + [nama[0]])
        gap = (biaya - optimal) / optimal * 100
        print(f"\n{algo}\n  rute  : {urutan}\n  jarak : {biaya:.3f} km (selisih dari optimal {gap:.1f}%)"
              f"\n  simpul: {simpul if simpul is not None else '-'}   waktu: {detik * 1000:.3f} ms")
        baris.append([algo, urutan, round(biaya, 3), round(gap, 2),
                      simpul if simpul is not None else "", round(detik * 1000, 4)])
    tulis_csv(os.path.join(HASIL, "hasil_studi_kasus.csv"),
              ["algoritma", "rute", "jarak_km", "selisih_dari_optimal_persen", "simpul_diperiksa", "waktu_ms"], baris)
    # peta digambar dari rute optimal hasil Branch and Bound
    rute_opt = hasil["Branch and Bound"][1]
    gambar_peta(titik, KASUS, rute_opt, dk, optimal, os.path.join(HASIL, "peta_rute_optimal.png"))


# --- skalabilitas ---
def skalabilitas(titik, d, n_maks, jumlah_subset):
    print("=" * 70)
    print(f"UJI SKALABILITAS: n = 5 sampai {n_maks} destinasi (subset acak dari 13 destinasi asli, seed {SEED})")
    semua = list(range(1, len(titik)))      # 13 destinasi
    agg = {}                                # hasil rata-rata per (n, algoritma)
    for n in range(5, n_maks + 1):
        # n = 13 cuma ada satu kombinasi, selain itu diambil beberapa subset acak
        k = 1 if n == len(semua) else jumlah_subset
        kumpul = {}
        rng = random.Random(SEED + n)
        # n besar butuh waktu lama, jadi dikasih keterangan supaya tidak dikira berhenti
        if n >= 12:
            print(f"  n = {n} ({k} subset) ... bisa memakan waktu, harap tunggu", flush=True)
        for s in range(k):
            idx = semua if n == len(semua) else rng.sample(semua, n)
            hasil = jalankan(submatriks(d, idx), n)
            opt = hasil["Backtracking"][0]
            for algo, (biaya, rute, simpul, detik) in hasil.items():
                kumpul.setdefault(algo, []).append((simpul, detik, biaya, (biaya - opt) / opt * 100))
        for algo, daftar in kumpul.items():
            # rata-rata dari semua subset untuk n ini
            rata = lambda j: sum(x[j] for x in daftar) / len(daftar)
            agg[(n, algo)] = {"subset": len(daftar), "biaya": rata(2), "waktu_ms": rata(1) * 1000,
                              "simpul": rata(0) if daftar[0][0] is not None else None, "gap": rata(3)}
        bt, bb = agg[(n, "Backtracking")], agg[(n, "Branch and Bound")]
        print(f"  n={n:2d}  simpul BT {bt['simpul']:>14,.0f} | BB {bb['simpul']:>12,.0f}   "
              f"waktu BT {bt['waktu_ms']:>10.1f} ms | BB {bb['waktu_ms']:>9.1f} ms   "
              f"gap Greedy {agg[(n, 'Greedy')]['gap']:.1f}%", flush=True)
    # susun baris untuk file csv
    baris = []
    for (n, algo), v in sorted(agg.items()):
        baris.append([n, algo, v["subset"], round(v["biaya"], 3), round(v["waktu_ms"], 4),
                      round(v["simpul"], 1) if v["simpul"] is not None else "", round(v["gap"], 2)])
    tulis_csv(os.path.join(HASIL, "hasil_skalabilitas.csv"),
              ["n_destinasi", "algoritma", "jumlah_subset", "rata2_jarak_km", "rata2_waktu_ms",
               "rata2_simpul_diperiksa", "rata2_selisih_dari_optimal_persen"], baris)
    gambar_simpul(agg, n_maks, BATAS_BF, os.path.join(HASIL, "grafik_simpul_n.png"))


# --- main ---
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cepat", action="store_true", help="n = 5 sampai 11 saja (lebih singkat)")
    args = ap.parse_args()
    os.makedirs(HASIL, exist_ok=True)
    titik, d = muat(DATA)
    print(f"Data dimuat: {len(titik)} titik ({titik[0][1]} + {len(titik) - 1} destinasi)")
    studi_kasus(titik, d)
    skalabilitas(titik, d, n_maks=11 if args.cepat else len(titik) - 1, jumlah_subset=3)
    print("=" * 70)
    print(f"UJI KEBENARAN: {jumlah_lolos()} percobaan, semua lolos (Backtracking = Branch and Bound"
          f" = Brute force bila dijalankan)")


if __name__ == "__main__":
    main()