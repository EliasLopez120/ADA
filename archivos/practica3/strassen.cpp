#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <new>
#include <random>
#include <vector>

using namespace std;
using Clock = chrono::steady_clock;

// ---- Asignador que contabiliza bytes vivos y el pico ----
static size_t g_cur = 0, g_peak = 0;
template <class T> struct TA {
    using value_type = T;
    TA() = default;
    template <class U> TA(const TA<U>&) {}
    T* allocate(size_t n) {
        g_cur += n * sizeof(T);
        g_peak = max(g_peak, g_cur);
        return static_cast<T*>(::operator new(n * sizeof(T)));
    }
    void deallocate(T* p, size_t n) {
        g_cur -= n * sizeof(T);
        ::operator delete(p);
    }
    template <class U> bool operator==(const TA<U>&) const { return true; }
    template <class U> bool operator!=(const TA<U>&) const { return false; }
};

// ---- Dos representaciones con la misma interfaz ----
using Row = vector<int, TA<int>>;
struct Rep2D {                                  // arreglo bidimensional (filas separadas en el heap)
    using M = vector<Row, TA<Row>>;
    static M make(int n) { return M(n, Row(n, 0)); }
    static int& at(M& m, int n, int i, int j) { return m[i][j]; }
    static const int& at(const M& m, int n, int i, int j) { return m[i][j]; }
};
struct Rep1D {                                  // un solo bloque contiguo, indice i*n+j
    using M = vector<int, TA<int>>;
    static M make(int n) { return M(static_cast<size_t>(n) * n, 0); }
    static int& at(M& m, int n, int i, int j) { return m[static_cast<size_t>(i) * n + j]; }
    static const int& at(const M& m, int n, int i, int j) { return m[static_cast<size_t>(i) * n + j]; }
};

template <class R> struct Alg {
    using M = typename R::M;
    static M ijk(const M& A, const M& B, int n) {        // clasico i-j-k
        M C = R::make(n);
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
            int s = 0;
            for (int k = 0; k < n; k++) s += R::at(A, n, i, k) * R::at(B, n, k, j);
            R::at(C, n, i, j) = s;
        }
        return C;
    }
    static M ikj(const M& A, const M& B, int n) {        // clasico i-k-j (amigable con cache)
        M C = R::make(n);
        for (int i = 0; i < n; i++) for (int k = 0; k < n; k++) {
            int a = R::at(A, n, i, k);
            for (int j = 0; j < n; j++) R::at(C, n, i, j) += a * R::at(B, n, k, j);
        }
        return C;
    }
    static M add(const M& A, const M& B, int n, int sg) {
        M C = R::make(n);
        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
            R::at(C, n, i, j) = R::at(A, n, i, j) + sg * R::at(B, n, i, j);
        return C;
    }
    static M quad(const M& A, int n, int r, int c) {
        int h = n / 2;
        M Q = R::make(h);
        for (int i = 0; i < h; i++) for (int j = 0; j < h; j++)
            R::at(Q, h, i, j) = R::at(A, n, r + i, c + j);
        return Q;
    }
    static void put(M& C, int n, const M& Q, int r, int c) {
        int h = n / 2;
        for (int i = 0; i < h; i++) for (int j = 0; j < h; j++)
            R::at(C, n, r + i, c + j) = R::at(Q, h, i, j);
    }
    static M strassen(const M& A, const M& B, int n, int cut) {
        if (n <= cut) return ikj(A, B, n);                // caso base: n potencia de 2
        int h = n / 2;
        M a11 = quad(A, n, 0, 0), a12 = quad(A, n, 0, h), a21 = quad(A, n, h, 0), a22 = quad(A, n, h, h);
        M b11 = quad(B, n, 0, 0), b12 = quad(B, n, 0, h), b21 = quad(B, n, h, 0), b22 = quad(B, n, h, h);
        M m1 = strassen(add(a11, a22, h, 1), add(b11, b22, h, 1), h, cut);
        M m2 = strassen(add(a21, a22, h, 1), b11, h, cut);
        M m3 = strassen(a11, add(b12, b22, h, -1), h, cut);
        M m4 = strassen(a22, add(b21, b11, h, -1), h, cut);
        M m5 = strassen(add(a11, a12, h, 1), b22, h, cut);
        M m6 = strassen(add(a21, a11, h, -1), add(b11, b12, h, 1), h, cut);
        M m7 = strassen(add(a12, a22, h, -1), add(b21, b22, h, 1), h, cut);
        M C = R::make(n);
        put(C, n, add(add(m1, m4, h, 1), add(m5, m7, h, -1), h, -1), 0, 0);   // m1+m4-m5+m7
        put(C, n, add(m3, m5, h, 1), 0, h);
        put(C, n, add(m2, m4, h, 1), h, 0);
        put(C, n, add(add(m1, m2, h, -1), add(m3, m6, h, 1), h, 1), h, h);    // m1-m2+m3+m6
        return C;
    }
};

template <class R> vector<int> flat(const typename R::M& m, int n) {
    vector<int> v(static_cast<size_t>(n) * n);
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++)
        v[static_cast<size_t>(i) * n + j] = R::at(m, n, i, j);
    return v;
}

// Mide mediana de tiempo y memoria extra (pico - base) de una multiplicacion
template <class R, class F>
void bench(const char* rep, const char* name, int n, int reps, F f, const vector<int>& ref) {
    vector<double> t;
    size_t extra = 0;
    bool ok = true;
    for (int r = 0; r < reps; r++) {
        size_t base = g_cur;
        g_peak = g_cur;
        auto t0 = Clock::now();
        auto C = f();
        t.push_back(chrono::duration<double, milli>(Clock::now() - t0).count());
        if (r == 0) {
            extra = g_peak - base;
            ok = (flat<R>(C, n) == ref);
        }
    }
    sort(t.begin(), t.end());
    printf("%5d %-3s %-14s %10.3f ms %10.1f KB %4s\n",
           n, rep, name, t[t.size() / 2], extra / 1024.0, ok ? "ok" : "ERR");
}

template <class R>
void run(const char* rep, int n, const vector<int>& fa, const vector<int>& fb, const vector<int>& ref, int reps) {
    typename R::M A = R::make(n), B = R::make(n);
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
        R::at(A, n, i, j) = fa[static_cast<size_t>(i) * n + j];
        R::at(B, n, i, j) = fb[static_cast<size_t>(i) * n + j];
    }
    bench<R>(rep, "tradicional-ijk", n, reps, [&] { return Alg<R>::ijk(A, B, n); }, ref);
    bench<R>(rep, "tradicional-ikj", n, reps, [&] { return Alg<R>::ikj(A, B, n); }, ref);
    bench<R>(rep, "strassen-cut16", n, reps, [&] { return Alg<R>::strassen(A, B, n, 16); }, ref);
    bench<R>(rep, "strassen-cut64", n, reps, [&] { return Alg<R>::strassen(A, B, n, 64); }, ref);
}

int main() {
    mt19937 rng(2024);
    printf("%5s %-3s %-14s %13s %13s %4s\n", "n", "rep", "algoritmo", "tiempo(med)", "mem extra", "chk");
    for (int n : {16, 32, 64, 128, 256, 512}) {
        vector<int> fa(static_cast<size_t>(n) * n), fb(static_cast<size_t>(n) * n);
        for (auto& x : fa) x = static_cast<int>(rng() % 10);
        for (auto& x : fb) x = static_cast<int>(rng() % 10);
        vector<int> ref(static_cast<size_t>(n) * n, 0);                 // referencia independiente
        for (int i = 0; i < n; i++) for (int k = 0; k < n; k++) for (int j = 0; j < n; j++)
            ref[static_cast<size_t>(i) * n + j] +=
                fa[static_cast<size_t>(i) * n + k] * fb[static_cast<size_t>(k) * n + j];
        int reps = n <= 128 ? 9 : 5;
        run<Rep2D>("2D", n, fa, fb, ref, reps);
        run<Rep1D>("1D", n, fa, fb, ref, reps);
    }
    return 0;
}