# Rute Wisata Terbaik dari Stasiun Solo Balapan (TSP)

Final project mata kuliah Desain dan Analisis Algoritma.
Seorang wisatawan turun di Stasiun Solo Balapan, mengunjungi sejumlah destinasi di Kota Surakarta
masing-masing satu kali, lalu kembali ke stasiun. Urutan kunjungan mana yang menghasilkan jarak tempuh
terpendek? Masalah ini adalah *Traveling Salesman Problem* (TSP). Proyek ini membandingkan empat algoritma:

| Algoritma | Jenis | Catatan |
|---|---|---|
| Brute force | Eksak | Mencoba semua permutasi, O(n!). Hanya dijalankan sampai n = 10 |
| Greedy (nearest neighbor) | Heuristik | Cepat, tidak menjamin optimal |
| Backtracking dengan pruning | Eksak | Membuang cabang yang biayanya sudah >= rute terbaik |
| Branch and Bound | Eksak | Membuang cabang lebih dini memakai batas bawah biaya |

## Struktur folder

```
muter-solo/
  data/         titik.csv, jarak_km.csv, jarak_manual.csv
  src/          algorithms.py, algos_baseline.py, baca_data.py, visual.py,
                ambil_matriks_terpendek.py (opsional)
  experiments/  benchmark.py
  results/      peta_rute_optimal.png, grafik_simpul_n.png, hasil_*.csv
  requirements.txt
```

| File | Isi |
|---|---|
| `src/algorithms.py` | Backtracking, Branch and Bound, dan uji kebenaran (`periksa`) |
| `src/algos_baseline.py` | Algoritma pembanding: Brute force dan Greedy (nearest neighbor) |
| `src/baca_data.py` | Membaca `titik.csv` dan `jarak_km.csv`, serta mengambil submatriks |
| `src/visual.py` | Menggambar peta rute optimal dan grafik jumlah simpul terhadap n |
| `src/ambil_matriks_terpendek.py` | Membuat ulang `data/jarak_km.csv` dari OpenStreetMap (opsional) |
| `experiments/benchmark.py` | Menjalankan semua percobaan dan menyimpan hasilnya ke `results/` |

## Cara menjalankan

```
pip install -r requirements.txt
python experiments/benchmark.py --cepat    # n = 5 sampai 11 (lebih singkat)
python experiments/benchmark.py            # lengkap, n = 5 sampai 13 (bisa beberapa menit)
```

`benchmark.py` menjalankan dua percobaan berurutan dan menyimpan hasilnya ke folder `results/`:

1. **Studi kasus 5 destinasi** (Sheikh Zayed, Solo Safari, Balekambang, Keraton, Mangkunegaran):
   rute optimal, jarak, dan selisih Greedy dari optimal.
2. **Uji skalabilitas** n = 5 sampai 13 destinasi (subset acak dari 13 destinasi asli, seed 42, 3 subset per n;
   n = 13 hanya satu kombinasi). Mencatat rata-rata simpul diperiksa, waktu, dan selisih Greedy.

Di setiap percobaan juga dijalankan **uji kebenaran otomatis** (`periksa` di `src/algorithms.py`):
Backtracking dan Branch and Bound harus menghasilkan jarak optimal yang sama (dan sama dengan Brute force bila
ikut dijalankan). Jika berbeda, program berhenti. Di akhir program tercetak jumlah percobaan yang lolos
("... percobaan, semua lolos").

Hasil lengkap (angka dan grafik) ada di folder `results/`.

## Data

- `data/titik.csv`: 14 titik (id 0 = Stasiun Solo Balapan, id 1-13 = destinasi) beserta koordinat.
- `data/jarak_km.csv`: matriks jarak 14 x 14 dalam km (baris = dari, kolom = ke).
- `data/jarak_manual.csv`: jarak dari Solo Balapan ke 13 destinasi yang diukur manual di Google Maps (rute tercepat),
  dipakai hanya sebagai pembanding untuk memeriksa kewajaran matriks. Tidak dipakai oleh algoritma.

Cara pembuatan `jarak_km.csv`: jarak **terpendek** (bukan tercepat) pada jaringan jalan kendaraan bermotor
OpenStreetMap (`network_type="drive"`), dihitung dengan algoritma Dijkstra berbobot panjang jalan.
Jalan searah diperhitungkan sehingga matriks bersifat asimetris. Koordinat tiap titik ditempelkan ke simpul jalan
terdekat, sehingga ada selisih kecil (puluhan meter) di ujung rute. Jalan layanan dan gang kecil tidak ikut.

Membuat ulang matriks (butuh `pip install osmnx networkx` dan internet; pertama kali mengunduh peta jalan
sehingga bisa memakan beberapa menit):

```
python src/ambil_matriks_terpendek.py
```

Script membaca `data/titik.csv`, membandingkan hasilnya dengan `data/jarak_manual.csv` (bila ada), menyimpan matriks ke
`data/jarak_km.csv`, dan menyimpan peta unduhan sementara ke
`data/peta_solo.graphml` (file ini besar dan tidak ikut di-commit).

Data peta (c) OpenStreetMap contributors.

## Definisi simpul yang diperiksa

- Backtracking dan Branch and Bound: jumlah simpul pohon pencarian yang dikunjungi.
- Brute force: jumlah rute lengkap yang dievaluasi (n!). Karena itu angkanya tidak persis setara dengan dua algoritma lain.
- Greedy: tidak melakukan pencarian, sehingga tidak dihitung.

## Keterbatasan

- Jarak berdasarkan jaringan jalan mobil, tidak memperhitungkan kemacetan, jam buka, maupun gang khusus motor.
- Waktu eksekusi bergantung pada perangkat; catat spesifikasi laptop saat menjalankan benchmark.
