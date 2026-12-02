# logika algoritma

def total(route, d):
    t = d[0][route[0]] # jarak awal dari SB ke destinasi pertama
    for a, b in zip(route, route[1:]): # jarak antar destinasi yang berurutan
        t += d[a][b]
    return t + d[route[-1]][0] # jarak pulang dari destinasi terakhir ke SB

def backtracking(d):
    n = len(d)
    best = [float("inf"), None]
    nodes = [0]

    def rec(cur, visited, route, cost):
        nodes[0] += 1

        # pengecekan jika jarak sementara sudah tidak lebih baik dari rute terbai dan penambahana titik hanya menambah jarak, maka cabangnya akan diberhentikan
        if cost >= best[0]:
            return 

        # pengecekan kalau semua destinasi sudah masuk rute maka tambahkan jarak pulang ke SB, lalu simpan kalau lebih pendek dari rute terbaik sebelumnya
        if len(route) == n - 1:
            tc = cost + d[cur][0]
            if tc < best[0]:
                best[0], best[1] = tc, tuple(route)
            return

        # mencoba mengunjungi setiap destinasi yang belum dikunjungi sebagai langkah berikutnay
        for j in range(1, n):
            if j not in visited:
                visited.add(j)
                route.append(j)
                rec(j, visited, route, cost + d[cur][j])
                route.pop()                 # backtrack dengan membatalkan pilihan
                visited.remove(j)

    rec(0, set(), [], 0) # mulainya dari SB dan belum ada yang dikunjungi sehingga jarak 0
    return best[0], best[1], nodes[0]


def branch_and_bound(d):
    n = len(d)
    min_out = [min(d[i][j] for j in range(n) if j != i) for i in range(n)]
    best = [float("inf"), None]
    nodes = [0]

    def rec(cur, visited, route, cost):
        nodes[0] += 1

        # pengecekan kalau semua destinasi sudah masuk rute maka tambahkan jarak pulang ke SB, lalu simpan kalau lebih pendek dari rute terbaik sebelumnya
        if len(route) == n - 1:
            tc = cost + d[cur][0]
            if tc < best[0]:
                best[0], best[1] = tc, tuple(route)
            return

        # destinasi yang belum dikunjungi
        sisa = [j for j in range(1, n) if j not in visited]

        # menghitung batas bawah
        bound = cost + min_out[cur] + sum(min_out[j] for j in sisa) # perkiraan jarak minimum total jika rute ini dilanjutkan sampai selesai
        
        # pengecekan kalau batas bawah aja sudah tidak mengalahkan rute terbaik, cabang langsugn dibuang
        if bound >= best[0]:
            return

        # mencoba untuk mencari destinasi yang lebih dekat dulu supaya rute bagus ditemukan lebih awal
        for j in sorted(sisa, key=lambda j: d[cur][j]):
            visited.add(j)
            route.append(j)
            rec(j, visited, route, cost + d[cur][j])
            route.pop()
            visited.remove(j)

    rec(0, set(), [], 0) # mulainya dari SB dan belum ada yang dikunjungi sehingga jarak 0
    return best[0], best[1], nodes[0]

# uji kebenaran: memastikan semua hasil algoritma konsisten

lolos = [0]     # penghitung berapa kali uji kebenaran lolos


def jumlah_lolos():
    return lolos[0]


def periksa(d, hasil, n):
    # algoritma eksak (Backtracking dan Branch and Bound) harus menghasilkan jarak optimal yang sama
    bt, bb = hasil["Backtracking"][0], hasil["Branch and Bound"][0]
    assert abs(bt - bb) < 1e-9, f"n={n}: Backtracking ({bt}) berbeda dari Branch and Bound ({bb})"

    # kalau brute force ikut dijalankan, jaraknya juga harus sama
    if "Brute force" in hasil:
        bf = hasil["Brute force"][0]
        assert abs(bf - bt) < 1e-9, f"n={n}: Brute force ({bf}) berbeda dari Backtracking ({bt})"

    # setiap rute harus memuat semua destinasi, dan biayanya cocok dengan jarak rute itu
    for nama, (biaya, rute, _, _) in hasil.items():
        assert sorted(rute) == list(range(1, n + 1)), f"{nama}: rute bukan permutasi semua destinasi"
        assert abs(total(rute, d) - biaya) < 1e-9, f"{nama}: biaya tidak cocok dengan rutenya"

    # greedy tidak mungkin lebih baik dari rute optimal
    assert hasil["Greedy"][0] >= bt - 1e-9, "Greedy tidak mungkin lebih baik dari optimal"
    lolos[0] += 1
