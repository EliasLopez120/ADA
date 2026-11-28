import sys
import time
import random
import tracemalloc

CUT = 64


# ===================== 2D (lista de listas) =====================
def ijk2(A, B, n):
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        Ai, Ci = A[i], C[i]
        for j in range(n):
            s = 0
            for k in range(n):
                s += Ai[k] * B[k][j]
            Ci[j] = s
    return C

def ikj2(A, B, n):
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        Ci, Ai = C[i], A[i]
        for k in range(n):
            a, Bk = Ai[k], B[k]
            for j in range(n):
                Ci[j] += a * Bk[j]
    return C

def add2(A, B): return [[x + y for x, y in zip(a, b)] for a, b in zip(A, B)]
def sub2(A, B): return [[x - y for x, y in zip(a, b)] for a, b in zip(A, B)]
def quad2(A, r, c, h): return [row[c:c + h] for row in A[r:r + h]]

def strassen2(A, B, n):
    if n <= CUT: return ikj2(A, B, n)
    h = n // 2
    a11, a12, a21, a22 = quad2(A, 0, 0, h), quad2(A, 0, h, h), quad2(A, h, 0, h), quad2(A, h, h, h)
    b11, b12, b21, b22 = quad2(B, 0, 0, h), quad2(B, 0, h, h), quad2(B, h, 0, h), quad2(B, h, h, h)
    m1 = strassen2(add2(a11, a22), add2(b11, b22), h)
    m2 = strassen2(add2(a21, a22), b11, h)
    m3 = strassen2(a11, sub2(b12, b22), h)
    m4 = strassen2(a22, sub2(b21, b11), h)
    m5 = strassen2(add2(a11, a12), b22, h)
    m6 = strassen2(sub2(a21, a11), add2(b11, b12), h)
    m7 = strassen2(sub2(a12, a22), add2(b21, b22), h)
    c11 = add2(sub2(add2(m1, m4), m5), m7)
    c12 = add2(m3, m5)
    c21 = add2(m2, m4)
    c22 = add2(add2(sub2(m1, m2), m3), m6)
    return [a + b for a, b in zip(c11, c12)] + [a + b for a, b in zip(c21, c22)]


# ===================== 1D (lista plana, indice i*n+j) =====================
def ijk1(A, B, n):
    C = [0] * (n * n)
    for i in range(n):
        io = i * n
        for j in range(n):
            s = 0
            for k in range(n):
                s += A[io + k] * B[k * n + j]
            C[io + j] = s
    return C

def ikj1(A, B, n):
    C = [0] * (n * n)
    for i in range(n):
        io = i * n
        for k in range(n):
            a, ko = A[io + k], k * n
            for j in range(n):
                C[io + j] += a * B[ko + j]
    return C

def add1(A, B): return [x + y for x, y in zip(A, B)]
def sub1(A, B): return [x - y for x, y in zip(A, B)]
def quad1(A, n, r, c, h):
    out = []
    for i in range(r, r + h):
        out += A[i * n + c: i * n + c + h]
    return out

def strassen1(A, B, n):
    if n <= CUT: return ikj1(A, B, n)
    h = n // 2
    a11, a12, a21, a22 = quad1(A, n, 0, 0, h), quad1(A, n, 0, h, h), quad1(A, n, h, 0, h), quad1(A, n, h, h, h)
    b11, b12, b21, b22 = quad1(B, n, 0, 0, h), quad1(B, n, 0, h, h), quad1(B, n, h, 0, h), quad1(B, n, h, h, h)
    m1 = strassen1(add1(a11, a22), add1(b11, b22), h)
    m2 = strassen1(add1(a21, a22), b11, h)
    m3 = strassen1(a11, sub1(b12, b22), h)
    m4 = strassen1(a22, sub1(b21, b11), h)
    m5 = strassen1(add1(a11, a12), b22, h)
    m6 = strassen1(sub1(a21, a11), add1(b11, b12), h)
    m7 = strassen1(sub1(a12, a22), add1(b21, b22), h)
    c11 = add1(sub1(add1(m1, m4), m5), m7)
    c12 = add1(m3, m5)
    c21 = add1(m2, m4)
    c22 = add1(add1(sub1(m1, m2), m3), m6)
    out = []
    for i in range(h): out += c11[i * h:(i + 1) * h] + c12[i * h:(i + 1) * h]
    for i in range(h): out += c21[i * h:(i + 1) * h] + c22[i * h:(i + 1) * h]
    return out


def to2(flat, n): return [flat[i * n:(i + 1) * n] for i in range(n)]
def to1(m): return [x for row in m for x in row]


def main():
    max_n = int(sys.argv[1]) if len(sys.argv) > 1 else 512
    rnd = random.Random(2024)
    print(f"{'n':>5} {'rep':<3} {'algoritmo':<16} {'tiempo(s)':>10} {'mem extra(KB)':>14} {'chk':>4}")
    for n in [16, 32, 64, 128, 256, 512]:
        if n > max_n: break
        fa = [rnd.randrange(10) for _ in range(n * n)]
        fb = [rnd.randrange(10) for _ in range(n * n)]
        reps = 5 if n <= 64 else (3 if n <= 128 else 1)
        ref = ikj1(fa, fb, n)
        A2, B2 = to2(fa, n), to2(fb, n)
        cases = [
            ("2D", "tradicional-ijk", lambda: to1(ijk2(A2, B2, n))),
            ("2D", "tradicional-ikj", lambda: to1(ikj2(A2, B2, n))),
            ("2D", "strassen-cut64", lambda: to1(strassen2(A2, B2, n))),
            ("1D", "tradicional-ijk", lambda: ijk1(fa, fb, n)),
            ("1D", "tradicional-ikj", lambda: ikj1(fa, fb, n)),
            ("1D", "strassen-cut64", lambda: strassen1(fa, fb, n)),
        ]
        for rep, name, f in cases:
            ts = []
            for _ in range(reps):
                t0 = time.perf_counter(); C = f(); ts.append(time.perf_counter() - t0)
            ok = (C == ref)
            mem = "n/d"
            if n <= 256:                                 # pasada de memoria (separada del cronometro)
                tracemalloc.start(); tracemalloc.reset_peak()
                base = tracemalloc.get_traced_memory()[0]
                f()
                mem = f"{(tracemalloc.get_traced_memory()[1] - base) / 1024:.1f}"
                tracemalloc.stop()
            print(f"{n:>5} {rep:<3} {name:<16} {sorted(ts)[len(ts)//2]:>10.4f} {mem:>14} {'ok' if ok else 'ERR':>4}", flush=True)


if __name__ == "__main__":
    main()