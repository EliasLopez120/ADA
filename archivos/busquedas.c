/* Benchmark de algoritmos de busqueda en C.
 * Compilar: gcc -O2 -o busquedas_c busquedas.c
 * Uso:      ./busquedas_c > resultados_c.csv
 *
 * Peor caso: todas las busquedas son de claves AUSENTES (impares) dentro del
 * rango de los datos (los datos son siempre pares), de modo que:
 *  - secuencial recorre los n elementos,
 *  - binaria hace ~log2(n) iteraciones,
 *  - interpolacion no puede terminar por salirse de rango,
 *  - hash debe sondear hasta encontrar un hueco vacio.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static double ahora(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}

static uint64_t estado = 88172645463325252ULL;
static inline uint64_t xorshift(void) {
    estado ^= estado << 13; estado ^= estado >> 7; estado ^= estado << 17;
    return estado;
}

volatile long sumidero; /* evita que el compilador elimine las busquedas */

/* ---------- 1. Busqueda secuencial ---------- */
long busqueda_secuencial(const int32_t *a, long n, int32_t clave) {
    for (long i = 0; i < n; i++)
        if (a[i] == clave) return i;
    return -1;
}

/* ---------- 2. Busqueda binaria ---------- */
long busqueda_binaria(const int32_t *a, long n, int32_t clave) {
    long lo = 0, hi = n - 1;
    while (lo <= hi) {
        long mid = lo + (hi - lo) / 2;
        if (a[mid] == clave) return mid;
        if (a[mid] < clave) lo = mid + 1; else hi = mid - 1;
    }
    return -1;
}

/* ---------- 3. Busqueda por interpolacion ---------- */
long busqueda_interpolacion(const int32_t *a, long n, int32_t clave) {
    long lo = 0, hi = n - 1;
    while (lo <= hi && clave >= a[lo] && clave <= a[hi]) {
        if (a[hi] == a[lo]) return (a[lo] == clave) ? lo : -1;
        long pos = lo + (long)(((double)(hi - lo) * ((double)clave - a[lo])) /
                               ((double)a[hi] - a[lo]));
        if (a[pos] == clave) return pos;
        if (a[pos] < clave) lo = pos + 1; else hi = pos - 1;
    }
    return -1;
}

/* ---------- 4. Tabla hash (direccionamiento abierto, sondeo lineal) ---------- */
typedef struct { int32_t *tabla; uint64_t mascara; } TablaHash;
#define VACIO (-1)

static inline uint64_t hash32(uint32_t x) {
    return ((uint64_t)x * 0x9E3779B97F4A7C15ULL) >> 20;
}
TablaHash hash_crear(const int32_t *a, long n) {
    uint64_t cap = 1;
    while (cap < (uint64_t)n * 2) cap <<= 1; /* factor de carga <= 0.5 */
    TablaHash t;
    t.mascara = cap - 1;
    t.tabla = malloc(cap * sizeof(int32_t));
    memset(t.tabla, 0xFF, cap * sizeof(int32_t)); /* -1 = vacio */
    for (long i = 0; i < n; i++) {
        uint64_t h = hash32(a[i]) & t.mascara;
        while (t.tabla[h] != VACIO && t.tabla[h] != a[i]) h = (h + 1) & t.mascara;
        t.tabla[h] = a[i];
    }
    return t;
}
long hash_buscar(const TablaHash *t, int32_t clave) {
    uint64_t h = hash32(clave) & t->mascara;
    while (t->tabla[h] != VACIO) {
        if (t->tabla[h] == clave) return (long)h;
        h = (h + 1) & t->mascara;
    }
    return -1;
}

static int cmp_int(const void *x, const void *y) {
    int32_t a = *(const int32_t *)x, b = *(const int32_t *)y;
    return (a > b) - (a < b);
}

#define NKEYS 1024
static void reporte(long n, const char *algo, const char *metrica, double seg) {
    printf("C,%ld,%s,%s,%.12g\n", n, algo, metrica, seg);
    fflush(stdout);
}

int main(void) {
    long tamanos[] = {1000, 10000, 100000, 1000000, 10000000};
    printf("lenguaje,n,algoritmo,metrica,segundos\n");

    for (int s = 0; s < 5; s++) {
        long n = tamanos[s];
        /* Dataset: n numeros pares aleatorios en [0, 2^30) */
        double t0 = ahora();
        int32_t *datos = malloc(n * sizeof(int32_t));
        for (long i = 0; i < n; i++) datos[i] = (int32_t)((xorshift() % (1u << 29)) * 2);
        reporte(n, "dataset", "generacion", ahora() - t0);

        /* Ordenamiento (se mide por separado) */
        int32_t *orden = malloc(n * sizeof(int32_t));
        memcpy(orden, datos, n * sizeof(int32_t));
        t0 = ahora();
        qsort(orden, n, sizeof(int32_t), cmp_int);
        double t_sort = ahora() - t0;
        reporte(n, "ordenamiento", "preparacion", t_sort);

        /* Construccion de la tabla hash (se mide por separado) */
        t0 = ahora();
        TablaHash th = hash_crear(datos, n);
        reporte(n, "hash", "preparacion", ahora() - t0);

        /* Claves ausentes (impares) dentro del rango [min, max] */
        int32_t mn = orden[0], mx = orden[n - 1];
        int32_t claves[NKEYS];
        for (int i = 0; i < NKEYS; i++)
            claves[i] = (int32_t)(mn + (xorshift() % (uint64_t)(mx - mn))) | 1;

        /* Repeticiones: mas para algoritmos rapidos, menos para el lento */
        long reps_seq = 30000000L / n; if (reps_seq < 3) reps_seq = 3;
        long reps_rap = 1000000;

        long acc = 0;
        t0 = ahora();
        for (long r = 0; r < reps_seq; r++) acc += busqueda_secuencial(datos, n, claves[r % NKEYS]);
        reporte(n, "secuencial", "busqueda", (ahora() - t0) / reps_seq);

        t0 = ahora();
        for (long r = 0; r < reps_rap; r++) acc += busqueda_binaria(orden, n, claves[r % NKEYS]);
        reporte(n, "binaria", "busqueda", (ahora() - t0) / reps_rap);

        t0 = ahora();
        for (long r = 0; r < reps_rap; r++) acc += busqueda_interpolacion(orden, n, claves[r % NKEYS]);
        reporte(n, "interpolacion", "busqueda", (ahora() - t0) / reps_rap);

        t0 = ahora();
        for (long r = 0; r < reps_rap; r++) acc += hash_buscar(&th, claves[r % NKEYS]);
        reporte(n, "hash", "busqueda", (ahora() - t0) / reps_rap);
        sumidero = acc;

        free(datos); free(orden); free(th.tabla);
    }
    return 0;
}
