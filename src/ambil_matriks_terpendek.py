"""ambil_matriks_terpendek.py - matriks JARAK TERPENDEK di jaringan jalan nyata (bukan rute tercepat).

Beda dengan Google Maps dan OSRM (yang memilih rute tercepat lalu melaporkan jaraknya), script ini
mencari jalur dengan JARAK TOTAL TERKECIL memakai algoritma Dijkstra pada graf jalan OpenStreetMap.
Jalan searah (one-way) diperhitungkan, jadi matriksnya bisa asimetris.

Persiapan (sekali saja):  pip install osmnx networkx
Cara pakai (semua file ada di folder data/):
  1. Isi lat dan lon tiap titik di data/titik.csv (kolom terpisah, pakai titik sebagai desimal).
  2. (Opsional) isi data/jarak_manual.csv (jarak Google Maps dari Solo Balapan) sebagai pembanding.
  3. Jalankan:  python src/ambil_matriks_terpendek.py   (butuh internet, pertama kali bisa 1-3 menit)
Hasil: data/jarak_km.csv (matriks, baris = dari, kolom = ke).

Data peta: (c) OpenStreetMap contributors. Jaringan yang dipakai: jalan untuk kendaraan bermotor
(network_type="drive"). Gang kecil yang hanya bisa dilewati motor atau pejalan kaki tidak ikut.
"""
import csv
import os
import time
from math import radians, sin, cos, asin, sqrt

import networkx as nx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")      # folder data/ di root repo, tidak tergantung dari mana script dijalankan

MARGIN_M = 1500     # jarak tambahan (meter) di sekeliling titik terluar saat mengunduh peta
CACHE_PETA = os.path.join(DATA, "peta_solo.graphml")   # peta disimpan di sini; jalankan berikutnya tidak perlu internet
# Server Overpass publik sering penuh (error 502/504). Script mencoba beberapa server bergantian.
ENDPOINT = ["https://overpass-api.de/api",
            "https://overpass.kumi.systems/api",
            "https://overpass.private.coffee/api"]
PERCOBAAN_PER_SERVER = 2
JEDA_DASAR = 20     # detik; menunggu 20 dtk setelah gagal pertama, 40 dtk setelah kedua, dst.
SIMETRIS = False    # False: pertahankan efek jalan searah. True: rata-rata dua arah.


# ------------------------------------------------------------------ baca data
def _angka(teks):
    return float(teks.strip().replace(",", "."))


def baca_titik(path=os.path.join(DATA, "titik.csv")):
    titik = []
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not r["lat"].strip() or not r["lon"].strip():
                raise SystemExit(f"Koordinat '{r['nama']}' belum diisi di {path}")
            titik.append((int(r["id"]), r["nama"], _angka(r["lat"]), _angka(r["lon"])))
    return titik


def baca_manual(path=os.path.join(DATA, "jarak_manual.csv")):
    hasil = {}
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["km"].strip():
                    hasil[int(r["id"])] = _angka(r["km"])
    except FileNotFoundError:
        pass
    return hasil


# ------------------------------------------------------------------ geometri
def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000.0
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * R * asin(sqrt(a))


# ------------------------------------------------------------------ graf jalan
def _set_endpoint(ox, url):
    for nama in ("overpass_url", "overpass_endpoint"):      # nama pengaturan beda antar versi osmnx
        if hasattr(ox.settings, nama):
            setattr(ox.settings, nama, url)
            return
    raise SystemExit("Versi osmnx tidak dikenali (tidak ada pengaturan overpass_url). "
                     "Coba: pip install -U osmnx")


def bangun_graf(titik):
    """Muat peta jalan dari file simpanan, atau unduh dari OpenStreetMap lalu simpan."""
    import osmnx as ox          # diimpor di sini agar fungsi lain bisa diuji tanpa osmnx

    if os.path.exists(CACHE_PETA):
        print(f"Memakai peta tersimpan: {CACHE_PETA} (hapus file ini jika koordinat berubah jauh)")
        return komponen_terbesar(ox.load_graphml(CACHE_PETA))

    pusat_lat = sum(t[2] for t in titik) / len(titik)
    pusat_lon = sum(t[3] for t in titik) / len(titik)
    radius = max(haversine_m(pusat_lat, pusat_lon, t[2], t[3]) for t in titik) + MARGIN_M
    G = None
    for url in ENDPOINT:
        _set_endpoint(ox, url)
        for k in range(1, PERCOBAAN_PER_SERVER + 1):
            try:
                print(f"Mengunduh peta jalan (radius {radius / 1000:.1f} km) dari {url}, percobaan {k}...")
                G = ox.graph_from_point((pusat_lat, pusat_lon), dist=radius, network_type="drive")
                break
            except Exception as e:
                print("  gagal:", str(e).strip().splitlines()[0][:110] if str(e).strip() else type(e).__name__)
                time.sleep(JEDA_DASAR * k)
        if G is not None:
            break
    if G is None:
        raise SystemExit("\nSemua server Overpass sedang sibuk atau tidak bisa dijangkau. "
                         "Ini bukan kesalahan kodemu. Coba lagi 10-30 menit kemudian "
                         "(biasanya lebih lancar di luar jam sibuk).")
    ox.save_graphml(G, CACHE_PETA)
    print(f"Peta tersimpan ke {CACHE_PETA}")
    return komponen_terbesar(G)


def komponen_terbesar(G):
    """Buang jalan buntu terpisah: pertahankan bagian yang saling terhubung dua arah (strongly connected)."""
    terbesar = max(nx.strongly_connected_components(G), key=len)
    return G.subgraph(terbesar).copy()


def simpul_terdekat(G, lat, lon):
    """Simpul graf terdekat dari sebuah koordinat. Mengembalikan (id_simpul, jarak_tempel_m)."""
    terbaik, jarak_min = None, float("inf")
    for n, data in G.nodes(data=True):
        d = haversine_m(lat, lon, data["y"], data["x"])
        if d < jarak_min:
            terbaik, jarak_min = n, d
    return terbaik, jarak_min


# ------------------------------------------------------------------ matriks jarak terpendek
def matriks_terpendek(G, titik):
    """Jalankan Dijkstra (bobot = panjang jalan) dari tiap titik. Hasil dalam km."""
    simpul, tempel = [], []
    for _, nama, lat, lon in titik:
        n, d = simpul_terdekat(G, lat, lon)
        simpul.append(n)
        tempel.append(d)
        if d > 150:
            print(f"PERINGATAN: '{nama}' berjarak {d:.0f} m dari jalan terdekat di peta. Cek koordinatnya.")
    km = []
    for i, asal in enumerate(simpul):
        jarak = nx.single_source_dijkstra_path_length(G, asal, weight="length")
        baris = []
        for j, tujuan in enumerate(simpul):
            if tujuan not in jarak:
                raise SystemExit(f"Tidak ada jalur {titik[i][1]} -> {titik[j][1]} di graf jalan.")
            baris.append(jarak[tujuan] / 1000)
        km.append(baris)
    return km, tempel


# ------------------------------------------------------------------ olah dan simpan
def simetriskan(m):
    n = len(m)
    return [[(m[i][j] + m[j][i]) / 2 for j in range(n)] for i in range(n)]


def bandingkan_manual(titik, km, manual):
    """Bandingkan dengan jarak manual (Google Maps = rute tercepat). Jarak terpendek biasanya <= manual."""
    if not manual:
        return
    print(f"\n{'Destinasi':32s}{'Manual':>8s}{'Terpendek':>11s}{'Selisih':>9s}")
    for i, nama in [(t[0], t[1]) for t in titik if t[0] in manual]:
        o, m = km[0][i], manual[i]
        print(f"{nama:32s}{m:8.2f}{o:11.2f}{(o - m) / m * 100:8.1f}%")
    print("\nCatatan: jarak manual berasal dari rute tercepat, jadi jarak terpendek umumnya sama atau lebih kecil.\n"
          "Selisih positif besar berarti cek koordinat; selisih negatif kecil itu wajar.")


def simpan_matriks(path, m):
    n = len(m)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([""] + list(range(n)))
        for i in range(n):
            w.writerow([i] + [round(x, 3) for x in m[i]])


def muat_matriks(path):
    with open(path, newline="", encoding="utf-8") as f:
        baris = list(csv.reader(f))[1:]
    return [[float(x) for x in b[1:]] for b in baris]


def main():
    titik = baca_titik()
    G = bangun_graf(titik)
    print(f"Graf jalan: {G.number_of_nodes()} simpul, {G.number_of_edges()} ruas")
    km, _ = matriks_terpendek(G, titik)
    print("Metode: Dijkstra, bobot = panjang jalan (jarak terpendek), jalan searah diperhitungkan")
    bandingkan_manual(titik, km, baca_manual())
    if SIMETRIS:
        km = simetriskan(km)
    keluaran = os.path.join(DATA, "jarak_km.csv")
    simpan_matriks(keluaran, km)
    print(f"Tersimpan: {keluaran}  ({len(titik)} x {len(titik)})")


if __name__ == "__main__":
    main()