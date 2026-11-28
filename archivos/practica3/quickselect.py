import ctypes
import random
import sys
import time
from array import array


def peak_rss_kb() -> float:
    """Devuelve el pico de memoria del proceso en KB."""
    if sys.platform == "win32":
        class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
                ("PrivateUsage", ctypes.c_size_t),
            ]

        pmc = PROCESS_MEMORY_COUNTERS_EX()
        pmc.cb = ctypes.sizeof(pmc)
        handle = ctypes.windll.kernel32.GetCurrentProcess()
        ok = ctypes.windll.psapi.GetProcessMemoryInfo(
            handle, ctypes.byref(pmc), pmc.cb
        )
        if not ok:
            ok = ctypes.windll.kernel32.K32GetProcessMemoryInfo(
                handle, ctypes.byref(pmc), pmc.cb
            )
        return (pmc.PeakWorkingSetSize / 1024.0) if ok else 0.0

    import resource
    return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def quickselect(a, k, rnd):
    """k es 0-indexado. Particion de Hoare con pivote aleatorio, en sitio."""
    lo, hi = 0, len(a) - 1
    while lo < hi:
        pivot = a[rnd.randint(lo, hi)]
        i, j = lo, hi
        while i <= j:
            while a[i] < pivot:
                i += 1
            while a[j] > pivot:
                j -= 1
            if i <= j:
                a[i], a[j] = a[j], a[i]
                i += 1
                j -= 1
        if k <= j:
            hi = j
        elif k >= i:
            lo = i
        else:
            return a[k]
    return a[k]


def main():
    bits = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    typecode = 'q' if bits == 64 else 'i'
    M = 10_000_000
    rnd = random.Random(12345)
    pool = array(typecode, range(1, M + 1))       # permutacion pseudoaleatoria de 1..10^7
    rnd.shuffle(pool)

    sizes = [1000, 5000, 10000, 50000, 100000, 500000, 1000000, 5000000, 10000000]
    print(f"tipo={bits} bits (array '{typecode}', itemsize={pool.itemsize} B)")
    print(f"{'n':>10} {'quickselect(s)':>15} {'sorted(s)':>10} {'datos(MB)':>10} {'ok':>4}")
    for n in sizes:
        reps = 3 if n <= 1_000_000 else 1
        tq = 0.0
        ok = True
        for _ in range(reps):
            k = rnd.randint(1, n)
            work = pool[:n]                        # copia de trabajo
            t0 = time.perf_counter()
            res = quickselect(work, k - 1, rnd)
            tq += time.perf_counter() - t0
            # Verificacion (valores distintos): res es el k-esimo sii hay k-1 menores
            ok &= (sum(1 for x in pool[:n] if x < res) == k - 1)
        # referencia: ordenar completo (solo una vez)
        work = pool[:n]
        t0 = time.perf_counter()
        sorted(work)
        ts = time.perf_counter() - t0
        print(f"{n:>10} {tq/reps:>15.4f} {ts:>10.4f} {n*pool.itemsize/1048576:>10.2f} {'si' if ok else 'NO':>4}", flush=True)
    print(f"RSS pico del proceso: {peak_rss_kb()/1024:.1f} MB")


if __name__ == "__main__":
    main()