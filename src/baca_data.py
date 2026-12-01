# untuk membuat data yang ada dalam bentuk csv agar bisa dibaca oleh python

import csv
import os

def _angka(teks):
    return float(teks.strip().replace(",", "."))


def baca_titik(path):
    titik = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            titik.append((int(r["id"]), r["nama"].strip(), _angka(r["lat"]), _angka(r["lon"])))
    return titik

def baca_matriks(path):
    with open(path, newline="", encoding="utf-8") as f:
        baris = list(csv.reader(f))[1:]
    return [[_angka(x) for x in b[1:]] for b in baris]

def muat(folder_data):
    titik = baca_titik(os.path.join(folder_data, "titik.csv"))
    d = baca_matriks(os.path.join(folder_data, "jarak_km.csv"))
    n = len(titik)
    if len(d) != n or any(len(b) != n for b in d):
        raise SystemExit(f"Ukuran tidak cocok: titik.csv {n} baris, jarak_km.csv {len(d)} baris")
    if any(d[i][i] != 0 for i in range(n)):
        raise SystemExit("Diagonal matriks jarak harus 0")
    return titik, d

def submatriks(d, indeks):
    pilih = [0] + list(indeks)
    return [[d[i][j] for j in pilih] for i in pilih]
