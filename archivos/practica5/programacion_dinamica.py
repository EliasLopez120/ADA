"""
Programación dinámica: Mochila 0/1, Cambio de monedas, LCSq y LCS (subcadena).
Cada problema se resuelve con:
  1) Recursividad ingenua
  2) Memoización (top-down)
  3) Tabulación (bottom-up)

Al final hay un banco de pruebas que compara:
  - Optimalidad  : las 3 versiones deben dar el mismo resultado (y el esperado).
  - Eficiencia   : tiempo de ejecución y número de llamadas recursivas.

Ejecutar:  python programacion_dinamica.py
"""

import random
import sys
import time

sys.setrecursionlimit(100_000)

INF = float("inf")
CALLS = 0  # contador global de llamadas recursivas


def reset_calls():
    global CALLS
    CALLS = 0


# =====================================================================
# 1. PROBLEMA DE LA MOCHILA 0/1
#    Maximizar valor sin pasar la capacidad; cada objeto se usa 0 o 1 vez.
# =====================================================================

def knapsack_naive(cap, wt, val):
    """O(2^n) tiempo, O(n) espacio de pila."""
    n = len(wt)

    def rec(i, c):
        global CALLS
        CALLS += 1
        if i == n or c == 0:
            return 0
        if wt[i] > c:
            return rec(i + 1, c)
        return max(rec(i + 1, c),                       # no tomar
                   val[i] + rec(i + 1, c - wt[i]))      # tomar

    return rec(0, cap)


def knapsack_memo(cap, wt, val):
    """O(n*W) tiempo y espacio."""
    n = len(wt)
    memo = {}

    def rec(i, c):
        global CALLS
        CALLS += 1
        if i == n or c == 0:
            return 0
        if (i, c) in memo:
            return memo[(i, c)]
        if wt[i] > c:
            res = rec(i + 1, c)
        else:
            res = max(rec(i + 1, c), val[i] + rec(i + 1, c - wt[i]))
        memo[(i, c)] = res
        return res

    return rec(0, cap)


def knapsack_tab(cap, wt, val):
    """O(n*W) tiempo, O(n*W) espacio (se puede reducir a O(W))."""
    n = len(wt)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]
            if wt[i - 1] <= c:
                dp[i][c] = max(dp[i][c], val[i - 1] + dp[i - 1][c - wt[i - 1]])
    return dp[n][cap]


def knapsack_greedy(cap, wt, val):
    """Heurística voraz por valor/peso: NO siempre es óptima (para comparar)."""
    items = sorted(zip(wt, val), key=lambda x: x[1] / x[0], reverse=True)
    total = 0
    for w, v in items:
        if w <= cap:
            cap -= w
            total += v
    return total


# =====================================================================
# 2. CAMBIO DE MONEDAS
#    Número mínimo de monedas para formar 'amount' (-1 si es imposible).
# =====================================================================

def coin_naive(coins, amount):
    """O(k^amount) en el peor caso."""

    def rec(rem):
        global CALLS
        CALLS += 1
        if rem == 0:
            return 0
        if rem < 0:
            return INF
        return 1 + min((rec(rem - c) for c in coins), default=INF)

    r = rec(amount)
    return -1 if r == INF else r


def coin_memo(coins, amount):
    """O(amount * k) tiempo, O(amount) espacio."""
    memo = {}

    def rec(rem):
        global CALLS
        CALLS += 1
        if rem == 0:
            return 0
        if rem < 0:
            return INF
        if rem in memo:
            return memo[rem]
        memo[rem] = 1 + min((rec(rem - c) for c in coins), default=INF)
        return memo[rem]

    r = rec(amount)
    return -1 if r == INF else r


def coin_tab(coins, amount):
    """O(amount * k) tiempo, O(amount) espacio."""
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and dp[a - c] + 1 < dp[a]:
                dp[a] = dp[a - c] + 1
    return -1 if dp[amount] == INF else dp[amount]


def coin_greedy(coins, amount):
    """Voraz: toma siempre la moneda más grande. NO siempre es óptimo."""
    count = 0
    for c in sorted(coins, reverse=True):
        count += amount // c
        amount %= c
    return count if amount == 0 else -1


# =====================================================================
# 3a. SUBSECUENCIA COMÚN MÁS LARGA (LCSq)
#     Los caracteres NO tienen que ser contiguos, solo mantener el orden.
# =====================================================================

def lcsq_naive(a, b):
    """O(2^(n+m))."""

    def rec(i, j):
        global CALLS
        CALLS += 1
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return 1 + rec(i - 1, j - 1)
        return max(rec(i - 1, j), rec(i, j - 1))

    return rec(len(a), len(b))


def lcsq_memo(a, b):
    """O(n*m)."""
    memo = {}

    def rec(i, j):
        global CALLS
        CALLS += 1
        if i == 0 or j == 0:
            return 0
        if (i, j) in memo:
            return memo[(i, j)]
        if a[i - 1] == b[j - 1]:
            res = 1 + rec(i - 1, j - 1)
        else:
            res = max(rec(i - 1, j), rec(i, j - 1))
        memo[(i, j)] = res
        return res

    return rec(len(a), len(b))


def lcsq_tab(a, b, return_string=False):
    """O(n*m). Con return_string=True reconstruye una subsecuencia."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    if not return_string:
        return dp[n][m]
    # Reconstrucción
    i, j, out = n, m, []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i, j = i - 1, j - 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(out))


# =====================================================================
# 3b. SUBCADENA COMÚN MÁS LARGA (LCS)  -> caracteres CONTIGUOS
# =====================================================================

def lcs_naive(a, b):
    """Exponencial. rec(i, j, c): mejor longitud considerando a[:i], b[:j]
    con 'c' caracteres contiguos ya acumulados que terminan en (i, j)."""

    def rec(i, j, c):
        global CALLS
        CALLS += 1
        if i == 0 or j == 0:
            return c
        best = c
        if a[i - 1] == b[j - 1]:
            best = rec(i - 1, j - 1, c + 1)
        # romper la contigüidad: reiniciar el contador
        return max(best, rec(i - 1, j, 0), rec(i, j - 1, 0))

    return rec(len(a), len(b), 0)


def lcs_memo(a, b):
    """O(n*m*min(n,m)) estados (i, j, c)."""
    memo = {}

    def rec(i, j, c):
        global CALLS
        CALLS += 1
        if i == 0 or j == 0:
            return c
        key = (i, j, c)
        if key in memo:
            return memo[key]
        best = c
        if a[i - 1] == b[j - 1]:
            best = rec(i - 1, j - 1, c + 1)
        res = max(best, rec(i - 1, j, 0), rec(i, j - 1, 0))
        memo[key] = res
        return res

    return rec(len(a), len(b), 0)


def lcs_tab(a, b, return_string=False):
    """O(n*m). dp[i][j] = longitud de la subcadena común que TERMINA en a[i-1], b[j-1]."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    best, end = 0, 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                if dp[i][j] > best:
                    best, end = dp[i][j], i
    return a[end - best:end] if return_string else best


# =====================================================================
# BANCO DE PRUEBAS
# =====================================================================

def run(fn, args):
    """Ejecuta fn(*args) y devuelve (resultado, segundos, llamadas)."""
    reset_calls()
    t0 = time.perf_counter()
    res = fn(*args)
    return res, time.perf_counter() - t0, CALLS


def fmt_row(label, res, t, calls, ok):
    mark = "OK " if ok else "ERR"
    calls_s = f"{calls:>10,}" if calls else f"{'-':>10}"
    return f"    {label:<8} [{mark}] resultado={str(res):<8} t={t * 1000:>10.3f} ms  llamadas={calls_s}"


def run_suite(title, versions, cases, extra=None):
    """
    versions: dict nombre -> función
    cases   : lista de (descripción, args, esperado, correr_ingenua)
    extra   : dict nombre -> función (p. ej. voraz) solo para comparar optimalidad
    """
    print("\n" + "=" * 92)
    print(title)
    print("=" * 92)
    for desc, args, expected, run_naive in cases:
        print(f"\n  Caso: {desc}")
        results = {}
        for name, fn in versions.items():
            if name == "Ingenua" and not run_naive:
                print(f"    {name:<8} [---] omitida (tamaño demasiado grande: crecimiento exponencial)")
                continue
            res, t, calls = run(fn, args)
            results[name] = res
            ok = (expected is None) or (res == expected)
            print(fmt_row(name, res, t, calls, ok))
        # Consistencia entre versiones
        vals = set(results.values())
        if len(vals) > 1:
            print("    >>> ¡Las versiones NO coinciden!")
        if extra:
            for name, fn in extra.items():
                res = fn(*args)
                ref = next(iter(results.values()))
                verdict = "óptimo" if res == ref else f"NO óptimo (óptimo = {ref})"
                print(f"    {name:<8} (referencia) resultado={res}  -> {verdict}")


def build_cases():
    random.seed(42)

    # ---------- Mochila ----------
    def rnd_knap(n, cap, maxw=30, maxv=100):
        wt = [random.randint(1, maxw) for _ in range(n)]
        val = [random.randint(1, maxv) for _ in range(n)]
        return (cap, wt, val)

    knap_cases = [
        ("clásico (cap=50)", (50, [10, 20, 30], [60, 100, 120]), 220, True),
        ("capacidad 0", (0, [1, 2, 3], [10, 20, 30]), 0, True),
        ("ningún objeto cabe", (5, [10, 20], [100, 200]), 0, True),
        ("todos caben", (100, [10, 20, 30], [60, 100, 120]), 280, True),
        ("trampa para voraz (ratio)", (10, [6, 5, 5], [10, 6, 6]), 12, True),
        ("lista vacía", (10, [], []), 0, True),
        ("aleatorio n=18, W=100", rnd_knap(18, 100), None, True),
        ("aleatorio n=22, W=100", rnd_knap(22, 100), None, True),
        ("aleatorio n=100, W=1000", rnd_knap(100, 1000), None, False),
        ("aleatorio n=200, W=2000", rnd_knap(200, 2000), None, False),
    ]

    # ---------- Cambio ----------
    coin_cases = [
        ("[1,2,5], 11", ([1, 2, 5], 11), 3, True),
        ("imposible [2], 3", ([2], 3), -1, True),
        ("monto 0", ([1], 0), 0, True),
        ("trampa voraz [1,3,4], 6", ([1, 3, 4], 6), 2, True),
        ("trampa voraz [1,5,6,9], 11", ([1, 5, 6, 9], 11), 2, True),
        ("[1,2,5], 25", ([1, 2, 5], 25), 5, True),
        ("[1,2,5], 28 (ingenua ya sufre)", ([1, 2, 5], 28), 7, True),
        ("monedas grandes [186,419,83,408], 6249", ([186, 419, 83, 408], 6249), 20, False),
        ("[1,5,10,25,50], 2000", ([1, 5, 10, 25, 50], 2000), 40, False),
        ("[1,3,4], 3000", ([1, 3, 4], 3000), 750, False),
    ]

    # ---------- LCSq / LCS ----------
    def rnd_str(n, alphabet="ACGT"):
        return "".join(random.choice(alphabet) for _ in range(n))

    lcsq_cases = [
        ("ABCBDAB vs BDCABA", ("ABCBDAB", "BDCABA"), 4, True),
        ("AGGTAB vs GXTXAYB", ("AGGTAB", "GXTXAYB"), 4, True),
        ("una cadena vacía", ("", "ABC"), 0, True),
        ("iguales", ("PROGRAMACION", "PROGRAMACION"), 12, True),
        ("sin caracteres comunes", ("AAAA", "BBBB"), 0, True),
        ("aleatorias 12 vs 12", (rnd_str(12), rnd_str(12)), None, True),
        ("aleatorias 16 vs 16", (rnd_str(16), rnd_str(16)), None, True),
        ("aleatorias 300 vs 300", (rnd_str(300), rnd_str(300)), None, False),
        ("aleatorias 800 vs 800", (rnd_str(800), rnd_str(800)), None, False),
    ]

    lcs_cases = [
        ("abcdxyz vs xyzabcd", ("abcdxyz", "xyzabcd"), 4, True),
        ("zxabcdezy vs yzabcdezx", ("zxabcdezy", "yzabcdezx"), 6, True),
        ("sin comunes", ("abc", "xyz"), 0, True),
        ("una vacía", ("", "abc"), 0, True),
        ("iguales", ("algoritmo", "algoritmo"), 9, True),
        ("aleatorias 10 vs 10", (rnd_str(10), rnd_str(10)), None, True),
        ("aleatorias 12 vs 12", (rnd_str(12), rnd_str(12)), None, True),
        ("aleatorias 60 vs 60 (memo)", (rnd_str(60), rnd_str(60)), None, False),
        ("aleatorias 400 vs 400", (rnd_str(400), rnd_str(400)), None, False),
    ]
    return knap_cases, coin_cases, lcsq_cases, lcs_cases


def main():
    knap, coin, lcsq, lcs = build_cases()

    run_suite("PROBLEMA DE LA MOCHILA 0/1",
              {"Ingenua": knapsack_naive, "Memo": knapsack_memo, "Tab": knapsack_tab},
              knap, extra={"Voraz": knapsack_greedy})

    run_suite("CAMBIO DE MONEDAS (mínimo de monedas)",
              {"Ingenua": coin_naive, "Memo": coin_memo, "Tab": coin_tab},
              coin, extra={"Voraz": coin_greedy})

    run_suite("SUBSECUENCIA COMÚN MÁS LARGA (LCSq)",
              {"Ingenua": lcsq_naive, "Memo": lcsq_memo, "Tab": lcsq_tab},
              lcsq)

    run_suite("SUBCADENA COMÚN MÁS LARGA (LCS)",
              {"Ingenua": lcs_naive, "Memo": lcs_memo, "Tab": lcs_tab},
              lcs)

    # Reconstrucción de las soluciones
    print("\n" + "=" * 92)
    print("RECONSTRUCCIÓN DE SOLUCIONES (tabulación)")
    print("=" * 92)
    print("  LCSq('ABCBDAB','BDCABA') =", lcsq_tab("ABCBDAB", "BDCABA", True))
    print("  LCS ('zxabcdezy','yzabcdezx') =", lcs_tab("zxabcdezy", "yzabcdezx", True))


if __name__ == "__main__":
    main()
