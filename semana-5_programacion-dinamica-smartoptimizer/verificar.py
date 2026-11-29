#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificación automática de las tres casuísticas (sin interfaz gráfica).

Cada resultado de Programación Dinámica se compara contra una solución por FUERZA BRUTA
(que prueba todas las alternativas posibles). Si ambos métodos coinciden en los datos del
enunciado y en cientos de casos aleatorios, el algoritmo DP es correcto.
El reporte se guarda en evidencias/verificacion.txt.

    python verificar.py
"""
import io
import itertools
import os
import random
import sys
from contextlib import redirect_stdout

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "smartoptimizer"))

import algoritmos_dp as dp  # noqa: E402

fallos = []


def comprobar(condicion, descripcion):
    estado = "OK   " if condicion else "FALLO"
    print(f"  [{estado}] {descripcion}")
    if not condicion:
        fallos.append(descripcion)


# ── Soluciones por fuerza bruta ──────────────────────────────────────────────────────
def bruta_ruta(n, movimientos):
    """Prueba TODAS las secuencias de movimientos que suman exactamente n."""
    mejor, cuantas = dp.INF, 0
    for seq in dp.listar_secuencias(n, tuple(movimientos)):
        costo = sum(movimientos[p] for p in seq)
        if costo < mejor:
            mejor, cuantas = costo, 1
        elif costo == mejor:
            cuantas += 1
    return mejor, cuantas


def bruta_proyectos(beneficios):
    """Prueba los 2^n subconjuntos y se queda con el mejor que no tenga consecutivos."""
    n, mejor = len(beneficios), 0
    for mascara in range(1 << n):
        if mascara & (mascara >> 1):
            continue  # hay dos proyectos consecutivos: no es válido
        mejor = max(mejor, sum(beneficios[i] for i in range(n) if mascara >> i & 1))
    return mejor


def main():
    rnd = random.Random(2026)  # semilla fija: la verificación es reproducible

    print("CASUÍSTICA 01 - Costo mínimo de desplazamiento")
    r = dp.costo_minimo_ruta(**dp.DATOS_CASO1)
    comprobar(r["costo_minimo"] == 85, "Datos del enunciado (0 -> 10): costo mínimo = S/ 85")
    comprobar(sum(r["movimientos"][s] for s in r["saltos"]) == r["costo_minimo"]
              and sum(r["saltos"]) == 10, "La ruta reconstruida suma 10 posiciones y cuesta S/ 85")
    comprobar(bruta_ruta(10, dp.DATOS_CASO1["movimientos"]) == (85, r["rutas_optimas"]),
              f"Fuerza bruta confirma S/ 85 y {r['rutas_optimas']} rutas óptimas")
    casos_ok = 0
    for _ in range(300):
        n = rnd.randint(0, 14)
        pasos = rnd.sample(range(1, 6), rnd.randint(1, 3))
        movs = {p: rnd.randint(1, 40) for p in pasos}
        res = dp.costo_minimo_ruta(0, n, movs)
        mejor, cuantas = bruta_ruta(n, movs)
        if res["costo_minimo"] == mejor and res["rutas_optimas"] == cuantas:
            casos_ok += 1
    comprobar(casos_ok == 300, f"300 casos aleatorios coinciden con la fuerza bruta ({casos_ok}/300)")
    sin_ruta = dp.costo_minimo_ruta(0, 7, {2: 10, 4: 15})
    comprobar(not sin_ruta["alcanzable"], "Destino impar solo con saltos pares: se informa que no hay ruta")

    print("\nCASUÍSTICA 02 - Formas de llegar al nivel")
    r = dp.formas_certificacion(**dp.DATOS_CASO2)
    comprobar(r["formas"] == 81, "Datos del enunciado (8 niveles, saltos 1-2-3): 81 formas")
    comprobar(r["tabla"] == [1, 1, 2, 4, 7, 13, 24, 44, 81], "Resultados parciales f(0..8) correctos")
    comprobar(len(dp.listar_secuencias(8)) == 81, "La enumeración explícita también produce 81 secuencias")
    casos_ok = 0
    for _ in range(200):
        n = rnd.randint(0, 16)
        saltos = rnd.sample(range(1, 6), rnd.randint(1, 3))
        if dp.formas_certificacion(n, saltos)["formas"] == len(dp.listar_secuencias(n, saltos)):
            casos_ok += 1
    comprobar(casos_ok == 200, f"200 casos aleatorios coinciden con la enumeración ({casos_ok}/200)")

    print("\nCASUÍSTICA 03 - Selección de proyectos sin consecutivos")
    r = dp.seleccion_proyectos(dp.DATOS_CASO3)
    comprobar(r["beneficio_maximo"] == 22000, "Datos del enunciado: beneficio máximo = S/ 22,000")
    comprobar([n for n, _ in r["seleccionados"]] == ["P1", "P3", "P5", "P7"],
              "Proyectos seleccionados: P1, P3, P5, P7")
    ind = r["indices_seleccionados"]
    comprobar(all(b - a >= 2 for a, b in zip(ind, ind[1:])), "Ningún par de proyectos elegidos es consecutivo")
    comprobar(bruta_proyectos([b for _, b in dp.DATOS_CASO3]) == 22000,
              "Fuerza bruta (2^8 = 256 subconjuntos) confirma S/ 22,000")
    casos_ok = 0
    for _ in range(300):
        n = rnd.randint(1, 14)
        lista = [(f"P{i + 1}", rnd.randint(0, 10) * 500) for i in range(n)]
        res = dp.seleccion_proyectos(lista)
        idx = res["indices_seleccionados"]
        valido = all(b - a >= 2 for a, b in zip(idx, idx[1:]))
        suma = sum(b for _, b in res["seleccionados"])
        if valido and suma == res["beneficio_maximo"] == bruta_proyectos([b for _, b in lista]):
            casos_ok += 1
    comprobar(casos_ok == 300, f"300 casos aleatorios coinciden con la fuerza bruta ({casos_ok}/300)")

    print("\nEFICIENCIA - llamadas de la recursión sin memoria vs. operaciones de la tabla DP")
    for n in (10, 20, 25):
        rec = dp.llamadas_recursion_ruta(n, (1, 2, 3))
        tab = dp.costo_minimo_ruta(0, n, {1: 10, 2: 18, 3: 25})["operaciones"]
        print(f"  Caso 01  n = {n:>2}: recursión = {rec:>10,} llamadas | DP = {tab:>4} comparaciones")
    for n in (8, 20, 25):
        rec = dp.llamadas_recursion_formas(n)
        tab = dp.formas_certificacion(n)["operaciones"]
        print(f"  Caso 02  n = {n:>2}: recursión = {rec:>10,} llamadas | DP = {tab:>4} sumas")

    print("\nRESULTADO: " + ("todas las verificaciones son correctas" if not fallos
                             else f"{len(fallos)} verificación(es) fallaron"))


if __name__ == "__main__":
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        main()
    texto = buffer.getvalue()
    print(texto, end="")
    os.makedirs(os.path.join(RAIZ, "evidencias"), exist_ok=True)
    with open(os.path.join(RAIZ, "evidencias", "verificacion.txt"), "w", encoding="utf-8") as f:
        f.write(texto)
    sys.exit(1 if fallos else 0)
