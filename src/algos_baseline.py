# algoritma baseline sebagai pembanding: Brute force dan Greedy (nearest neighbor)
# format hasil sama dengan algorithms.py: (biaya, rute, simpul)

import itertools

from algorithms import total


def brute_force(d):
    """Coba semua permutasi, ambil yang terpendek. Selalu optimal, tapi O(n!)."""
    n = len(d)
    best, best_r, cnt = float("inf"), None, 0
    for p in itertools.permutations(range(1, n)):
        cnt += 1
        c = total(p, d)
        if c < best:
            best, best_r = c, p
    return best, best_r, cnt     # cnt = jumlah rute lengkap yang dicek


def nearest_neighbor(d):
    """Greedy: dari posisi sekarang selalu pindah ke titik terdekat yang belum dikunjungi. O(n^2)."""
    n = len(d)
    cur, left, route, cost = 0, set(range(1, n)), [], 0
    while left:
        nxt = min(left, key=lambda j: d[cur][j])
        cost += d[cur][nxt]
        route.append(nxt)
        left.remove(nxt)
        cur = nxt
    return cost + d[cur][0], tuple(route), None      # None: greedy tidak melakukan pencarian
