"""
PARTE 4 - Experimentación y comparación de resultados
Curso: Análisis de Algoritmos y Estrategias de Programación (UPN)

Ejecuta los algoritmos de búsqueda (Parte 2) y de ordenamiento (Parte 3) con
n = 100, 1 000, 5 000 y 10 000 elementos y registra:
  - tiempo de ejecución (medido con time.perf_counter)
  - número de comparaciones
  - número de intercambios / movimientos
  - costo teórico de operaciones y la razón medido / teórico

Genera tablas (CSV y Markdown) y gráficos (PNG) en la carpeta ./resultados
"""

import csv
import math
import os
import random
import sys
import time

# En Colab no existe __file__: los resultados se guardan en la carpeta actual
BASE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()

import matplotlib
import matplotlib.pyplot as plt

# [colab-omitir] En el cuaderno las Partes 2 y 3 ya están definidas en celdas anteriores
matplotlib.use("Agg")
sys.path.insert(0, os.path.join(BASE, "..", "parte2_busqueda"))
sys.path.insert(0, os.path.join(BASE, "..", "parte3_ordenamiento"))
from busquedas import (busqueda_lineal, busqueda_lineal_acotada,
                       busqueda_binaria_iterativa, busqueda_binaria_recursiva)
from ordenamientos import ALGORITMOS, generar_datos, es_correcto
# [/colab-omitir]

TAMANOS = [100, 1000, 5000, 10000]
TIPOS_DATOS = ["aleatorio", "ascendente", "descendente", "repetidos"]
SALIDA = os.path.join(BASE, "resultados")
os.makedirs(SALIDA, exist_ok=True)

CUADRATICOS = {"Intercambio", "Burbuja", "Inserción", "Selección"}


def costo_teorico_orden(nombre, n):
    """Costo teórico de comparaciones (caso promedio) para cada algoritmo."""
    if nombre in CUADRATICOS:
        return n * (n - 1) / 2            # Θ(n²)
    return n * math.log2(n)               # Θ(n log n)


# ===========================================================================
# EXPERIMENTO 1: BÚSQUEDAS
# ===========================================================================
def experimento_busquedas():
    print("\n" + "=" * 78)
    print(" EXPERIMENTO 1 - BÚSQUEDAS (200 claves existentes + 200 inexistentes)")
    print("=" * 78)
    algoritmos = [
        ("Lineal", busqueda_lineal, lambda n: n / 2, lambda n: n),
        ("Lineal acotada", busqueda_lineal_acotada, lambda n: n, lambda n: 2 * n),
        ("Binaria iterativa", busqueda_binaria_iterativa,
         lambda n: 2 * math.log2(n), lambda n: 2 * (math.floor(math.log2(n)) + 1)),
        ("Binaria recursiva", busqueda_binaria_recursiva,
         lambda n: 2 * math.log2(n), lambda n: 2 * (math.floor(math.log2(n)) + 1)),
    ]
    filas = []
    rnd = random.Random(99)
    for n in TAMANOS:
        datos = list(range(0, 2 * n, 2))                 # ordenada, solo pares
        existentes = [rnd.choice(datos) for _ in range(200)]
        inexistentes = [rnd.randrange(1, 2 * n, 2) for _ in range(200)]   # impares
        for nombre, f, teo_prom, teo_peor in algoritmos:
            for etiqueta, claves in (("existe", existentes), ("no existe", inexistentes)):
                total_c = 0
                inicio = time.perf_counter()
                for c in claves:
                    idx, comps = f(datos, c)
                    total_c += comps
                    # verificación del resultado
                    assert (idx != -1) == (etiqueta == "existe")
                t_us = (time.perf_counter() - inicio) / len(claves) * 1e6
                prom_c = total_c / len(claves)
                fila = {
                    "algoritmo": nombre, "n": n, "clave": etiqueta,
                    "tiempo_prom_us": round(t_us, 3),
                    "comparaciones_prom": round(prom_c, 2),
                    "teorico_promedio": round(teo_prom(n), 2),
                    "teorico_peor": teo_peor(n),
                }
                filas.append(fila)
                print(f"  {nombre:<18} n={n:>6} {etiqueta:<9} | t={t_us:>10.3f} µs | "
                      f"comps={prom_c:>9.2f} | teórico prom={teo_prom(n):>9.2f}")
    guardar_csv("busquedas.csv", filas)
    return filas


# ===========================================================================
# EXPERIMENTO 2: ORDENAMIENTOS
# ===========================================================================
def experimento_ordenamientos():
    print("\n" + "=" * 78)
    print(" EXPERIMENTO 2 - ORDENAMIENTOS (mismo conjunto de datos para todos)")
    print("=" * 78)
    filas = []
    for tipo in TIPOS_DATOS:
        for n in TAMANOS:
            datos = generar_datos(tipo, n)
            print(f"\n  Datos {tipo}, n={n}")
            for nombre, f in ALGORITMOS.values():
                repeticiones = 3 if n <= 1000 else 1
                tiempos = []
                for _ in range(repeticiones):
                    inicio = time.perf_counter()
                    res, comps, movs = f(datos)
                    tiempos.append(time.perf_counter() - inicio)
                ok = es_correcto(datos, res)
                t_ms = sum(tiempos) / len(tiempos) * 1000
                teo = costo_teorico_orden(nombre, n)
                filas.append({
                    "tipo": tipo, "n": n, "algoritmo": nombre,
                    "tiempo_ms": round(t_ms, 3), "comparaciones": comps,
                    "interc_movs": movs, "teorico": round(teo),
                    "razon_comp_teorico": round(comps / teo, 3),
                    "correcto": ok,
                })
                print(f"    {nombre:<12} t={t_ms:>11.3f} ms | comps={comps:>10} | "
                      f"movs={movs:>10} | teórico={teo:>12.0f} | {'✔' if ok else '✘'}")
    guardar_csv("ordenamientos.csv", filas)
    return filas


# ===========================================================================
# SALIDAS: CSV, MARKDOWN Y GRÁFICOS
# ===========================================================================
def guardar_csv(nombre, filas):
    ruta = os.path.join(SALIDA, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print(f"\n  -> tabla guardada: {ruta}")


COLORES = {
    "Intercambio": "#d62728", "Burbuja": "#ff7f0e", "Inserción": "#bcbd22",
    "Selección": "#8c564b", "Quicksort": "#1f77b4", "Mergesort": "#2ca02c",
    "Heapsort": "#9467bd",
}


def graficos_ordenamiento(filas):
    nombres = [n for n, _ in ALGORITMOS.values()]

    # 1) Tiempo medido vs n para cada tipo de datos
    fig, ejes = plt.subplots(2, 2, figsize=(12, 9))
    for ax, tipo in zip(ejes.flat, TIPOS_DATOS):
        for nom in nombres:
            pts = [r for r in filas if r["tipo"] == tipo and r["algoritmo"] == nom]
            ax.plot([p["n"] for p in pts], [p["tiempo_ms"] for p in pts],
                    marker="o", label=nom, color=COLORES[nom])
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_title(f"Tiempo medido - datos {tipo}")
        ax.set_xlabel("n (tamaño de entrada)"); ax.set_ylabel("tiempo (ms, escala log)")
        ax.grid(True, which="both", alpha=0.3)
    ejes[0][0].legend(fontsize=8)
    fig.suptitle("Ordenamiento: TIEMPO MEDIDO según tamaño y tipo de datos")
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "ord_tiempo_por_tipo.png"), dpi=130)
    plt.close(fig)

    # 2) Comparaciones medidas vs costo teórico (datos aleatorios)
    fig, ejes = plt.subplots(1, 2, figsize=(13, 5))
    ns = TAMANOS
    for ax, grupo, teo, etiq in (
        (ejes[0], [x for x in nombres if x in CUADRATICOS],
         [n * (n - 1) / 2 for n in ns], "teórico n(n-1)/2"),
        (ejes[1], [x for x in nombres if x not in CUADRATICOS],
         [n * math.log2(n) for n in ns], "teórico n·log₂n"),
    ):
        ax.plot(ns, teo, "k--", linewidth=2, label=etiq)
        for nom in grupo:
            pts = [r for r in filas if r["tipo"] == "aleatorio" and r["algoritmo"] == nom]
            ax.plot([p["n"] for p in pts], [p["comparaciones"] for p in pts],
                    marker="o", label=f"{nom} (medido)", color=COLORES[nom])
        ax.set_xlabel("n"); ax.set_ylabel("comparaciones")
        ax.grid(True, alpha=0.3); ax.legend(fontsize=8)
    ejes[0].set_title("Algoritmos Θ(n²): comparaciones vs teórico")
    ejes[1].set_title("Algoritmos Θ(n log n): comparaciones vs teórico")
    fig.suptitle("COSTO TEÓRICO de operaciones vs comparaciones contadas (datos aleatorios)")
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "ord_comparaciones_vs_teorico.png"), dpi=130)
    plt.close(fig)

    # 3) Barras: tiempo con n = 10 000 por tipo de datos
    nmax = max(TAMANOS)
    fig, ax = plt.subplots(figsize=(13, 5.5))
    ancho = 0.2
    for k, tipo in enumerate(TIPOS_DATOS):
        valores = [next(r["tiempo_ms"] for r in filas
                        if r["tipo"] == tipo and r["n"] == nmax and r["algoritmo"] == nom)
                   for nom in nombres]
        xs = [i + (k - 1.5) * ancho for i in range(len(nombres))]
        ax.bar(xs, valores, ancho, label=tipo)
    ax.set_xticks(range(len(nombres))); ax.set_xticklabels(nombres)
    ax.set_yscale("log"); ax.set_ylabel("tiempo (ms, escala log)")
    ax.set_title(f"Tiempo de ordenamiento con n = {nmax:,} según características de los datos")
    ax.legend(); ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "ord_barras_n10000.png"), dpi=130)
    plt.close(fig)

    # 4) Intercambios/movimientos con datos aleatorios
    fig, ax = plt.subplots(figsize=(8, 5))
    for nom in nombres:
        pts = [r for r in filas if r["tipo"] == "aleatorio" and r["algoritmo"] == nom]
        ax.plot([p["n"] for p in pts], [max(p["interc_movs"], 1) for p in pts],
                marker="o", label=nom, color=COLORES[nom])
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("n"); ax.set_ylabel("intercambios / movimientos (log)")
    ax.set_title("Intercambios o movimientos - datos aleatorios")
    ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "ord_movimientos.png"), dpi=130)
    plt.close(fig)


def graficos_busqueda(filas):
    fig, ejes = plt.subplots(1, 2, figsize=(13, 5))
    nombres = ["Lineal", "Lineal acotada", "Binaria iterativa", "Binaria recursiva"]
    marcas = ["o", "s", "^", "v"]
    for nom, m in zip(nombres, marcas):
        pts = [r for r in filas if r["algoritmo"] == nom and r["clave"] == "no existe"]
        ejes[0].plot([p["n"] for p in pts], [p["comparaciones_prom"] for p in pts],
                     marker=m, label=f"{nom} (medido)")
        ejes[1].plot([p["n"] for p in pts], [p["tiempo_prom_us"] for p in pts],
                     marker=m, label=nom)
    ejes[0].plot(TAMANOS, TAMANOS, "k--", label="teórico n")
    ejes[0].plot(TAMANOS, [2 * math.log2(n) for n in TAMANOS], "k:", label="teórico 2·log₂n")
    for ax in ejes:
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("n")
        ax.grid(True, which="both", alpha=0.3); ax.legend(fontsize=8)
    ejes[0].set_title("COSTO: comparaciones promedio (clave inexistente)")
    ejes[0].set_ylabel("comparaciones (log)")
    ejes[1].set_title("TIEMPO medido promedio por búsqueda (clave inexistente)")
    ejes[1].set_ylabel("tiempo (µs, log)")
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "busq_comparaciones_y_tiempo.png"), dpi=130)
    plt.close(fig)


def tablas_markdown(fb, fo):
    lineas = ["# Resultados experimentales\n", "## Búsquedas\n",
              "| Algoritmo | n | Clave | Tiempo prom. (µs) | Comparaciones prom. | Teórico prom. | Teórico peor |",
              "|---|---:|---|---:|---:|---:|---:|"]
    for r in fb:
        lineas.append(f"| {r['algoritmo']} | {r['n']} | {r['clave']} | {r['tiempo_prom_us']} | "
                      f"{r['comparaciones_prom']} | {r['teorico_promedio']} | {r['teorico_peor']} |")
    lineas += ["\n## Ordenamientos\n",
               "| Tipo | n | Algoritmo | Tiempo (ms) | Comparaciones | Interc./Movs. | Teórico | Medido/Teórico | Correcto |",
               "|---|---:|---|---:|---:|---:|---:|---:|---|"]
    for r in fo:
        lineas.append(f"| {r['tipo']} | {r['n']} | {r['algoritmo']} | {r['tiempo_ms']} | "
                      f"{r['comparaciones']} | {r['interc_movs']} | {r['teorico']} | "
                      f"{r['razon_comp_teorico']} | {'Sí' if r['correcto'] else 'No'} |")
    with open(os.path.join(SALIDA, "tablas.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")


def ranking(fo):
    print("\n" + "=" * 78)
    print(" ALGORITMO MÁS RÁPIDO POR TAMAÑO Y TIPO DE DATOS")
    print("=" * 78)
    for tipo in TIPOS_DATOS:
        for n in TAMANOS:
            grupo = [r for r in fo if r["tipo"] == tipo and r["n"] == n]
            mejor = min(grupo, key=lambda r: r["tiempo_ms"])
            peor = max(grupo, key=lambda r: r["tiempo_ms"])
            print(f"  {tipo:<12} n={n:>6} -> más rápido: {mejor['algoritmo']:<11} "
                  f"({mejor['tiempo_ms']} ms) | más lento: {peor['algoritmo']} ({peor['tiempo_ms']} ms)")


if __name__ == "__main__":
    t0 = time.perf_counter()
    fb = experimento_busquedas()
    fo = experimento_ordenamientos()
    graficos_busqueda(fb)
    graficos_ordenamiento(fo)
    tablas_markdown(fb, fo)
    ranking(fo)
    print(f"\nTiempo total del experimento: {time.perf_counter() - t0:.1f} s")
    print(f"Resultados en: {SALIDA}")
