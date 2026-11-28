#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <random>
#include <vector>

#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <psapi.h>

using namespace std;
using Clock = chrono::steady_clock;

// k es 0-indexado aqui (k_usuario - 1). Particion de Hoare con pivote aleatorio.
template <class T>
T quickselect(T* a, size_t n, size_t k, mt19937_64& rng) {
    long long lo = 0, hi = static_cast<long long>(n) - 1;
    while (lo < hi) {
        T pivot = a[lo + static_cast<long long>(rng() % static_cast<uint64_t>(hi - lo + 1))];
        long long i = lo, j = hi;
        while (i <= j) {
            while (a[i] < pivot) i++;
            while (a[j] > pivot) j--;
            if (i <= j) { swap(a[i], a[j]); i++; j--; }
        }
        if (static_cast<long long>(k) <= j) hi = j;
        else if (static_cast<long long>(k) >= i) lo = i;
        else return a[k];
    }
    return a[k];
}

// Devuelve el pico de Working Set en KB (equivalente practico a ru_maxrss en KB)
static size_t rss_kb() {
    PROCESS_MEMORY_COUNTERS_EX pmc;
    pmc.cb = sizeof(pmc);
    if (GetProcessMemoryInfo(GetCurrentProcess(), reinterpret_cast<PROCESS_MEMORY_COUNTERS*>(&pmc), sizeof(pmc))) {
        return static_cast<size_t>(pmc.PeakWorkingSetSize / 1024);
    }
    return 0;
}

static double ms(Clock::time_point a, Clock::time_point b) {
    return chrono::duration<double, milli>(b - a).count();
}

template <class T>
void run() {
    const size_t M = 10000000;
    mt19937_64 rng(12345);
    vector<T> pool(M);                       // permutacion pseudoaleatoria de 1..10^7
    iota(pool.begin(), pool.end(), static_cast<T>(1));
    shuffle(pool.begin(), pool.end(), rng);

    const size_t sizes[] = {1000, 5000, 10000, 50000, 100000, 500000, 1000000, 5000000, 10000000};
    printf("tipo=%zu bits\n", sizeof(T) * 8);
    printf("%10s %12s %12s %12s %10s %6s\n", "n", "quickselect", "nth_element", "sort(ref)", "datos(MB)", "ok");
    for (size_t n : sizes) {
        const int REPS = 5;
        double tq = 0, tn = 0;
        bool ok = true;
        vector<T> work(n);
        for (int r = 0; r < REPS; r++) {
            size_t k = 1 + static_cast<size_t>(rng() % n); // k en [1, n]
            copy(pool.begin(), pool.begin() + n, work.begin());
            auto t0 = Clock::now();
            T res = quickselect(work.data(), n, k - 1, rng);
            tq += ms(t0, Clock::now());

            copy(pool.begin(), pool.begin() + n, work.begin());
            t0 = Clock::now();
            nth_element(work.begin(), work.begin() + (k - 1), work.end());
            tn += ms(t0, Clock::now());
            ok &= (res == work[k - 1]);      // verificacion contra nth_element
        }
        copy(pool.begin(), pool.begin() + n, work.begin());
        auto t0 = Clock::now();
        sort(work.begin(), work.end());
        double ts = ms(t0, Clock::now());
        printf("%10zu %10.3f ms %10.3f ms %10.3f ms %10.2f %6s\n", n, tq / REPS, tn / REPS, ts,
               n * sizeof(T) / 1048576.0, ok ? "si" : "NO");
    }
    printf("RSS pico del proceso: %.1f MB (pool 10^7 + copia de trabajo)\n", rss_kb() / 1024.0);
}

int main(int argc, char** argv) {
    int bits = argc > 1 ? atoi(argv[1]) : 32;
    if (bits == 64) run<int64_t>(); else run<int32_t>();
    return 0;
}