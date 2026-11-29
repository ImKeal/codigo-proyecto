#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificación automática de los cuatro algoritmos (sin interfaz gráfica).

Comprueba que cada solución que devuelve el backtracking cumple las restricciones del
problema y compara con valores conocidos (por ejemplo, el número de soluciones de las
N-Reinas). Guarda el resultado en evidencias/verificacion.txt.

    python verificar.py
"""
import io
import os
import sys
from contextlib import redirect_stdout

RAIZ = os.path.dirname(os.path.abspath(__file__))
for sub in ("problema1_sudoku", "problema2_nreinas", "problema3_laberinto", "problema4_coloreado"):
    sys.path.insert(0, os.path.join(RAIZ, sub))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import sudoku        # noqa: E402
import nreinas       # noqa: E402
import laberinto     # noqa: E402
import coloreado     # noqa: E402

fallos = []


def comprobar(condicion, descripcion):
    estado = "OK   " if condicion else "FALLO"
    print(f"  [{estado}] {descripcion}")
    if not condicion:
        fallos.append(descripcion)


def main():
    print("PROBLEMA 1 - Sudoku")
    for n, lista in sudoku.TABLEROS.items():
        for nombre, cad in lista:
            tab = sudoku.cargar(cad, n)
            ok, sol, cont, t = sudoku.resolver_sin_animacion(tab, n)
            respeta = all(sol[f][c] == tab[f][c] for f in range(n) for c in range(n) if tab[f][c])
            comprobar(ok and sudoku.es_solucion_valida(sol, n) and respeta,
                      f"{n}x{n} {nombre}: solución válida y respeta las pistas "
                      f"({cont['retrocesos']} retrocesos)")
            # el generador animado debe llegar exactamente al mismo resultado
            r = sudoku.ResolutorSudoku(tab, n)
            for _ in r.pasos():
                pass
            comprobar(r.tab == sol and r.retrocesos == cont["retrocesos"],
                      f"{n}x{n} {nombre}: versión animada = versión directa")
    # la celda (1,1) solo podría ser 1, pero ya hay un 1 en su columna -> sin solución
    imposible = sudoku.cargar("023456100000000000000000000000000000", 6)
    comprobar(not sudoku.resolver_sin_animacion(imposible, 6)[0], "6x6 contradictorio: el algoritmo informa que no hay solución")

    print("\nPROBLEMA 2 - N-Reinas")
    conocidos = {4: 2, 5: 10, 6: 4, 7: 40, 8: 92, 9: 352, 10: 724}
    for n, esperado in conocidos.items():
        r = nreinas.crear_resolutor(n)
        sols = r.resolver()
        comprobar(len(sols) == esperado and len(set(sols)) == esperado
                  and all(nreinas.es_solucion_valida(s) for s in sols),
                  f"N={n}: {len(sols)} soluciones distintas y válidas (esperado {esperado})")
        comprobar(sum(r.explorados_nivel) == r.explorados and sum(r.podados_nivel) == r.podados,
                  f"N={n}: estadísticas por nivel consistentes ({r.explorados} explorados, {r.podados} podados)")

    print("\nPROBLEMA 3 - Laberinto")
    casos = [("Ejemplo", laberinto.cargar_ejemplo())] + \
            [(f"Aleatorio {s}", laberinto.laberinto_aleatorio(s)) for s in (2, 3, 4)]
    for nombre, (g, ini, sal) in casos:
        r, t = laberinto.resolver_sin_animacion(g, ini, sal)
        caminos = [tuple(c) for c in r.caminos]
        comprobar(len(caminos) > 0 and len(set(caminos)) == len(caminos)
                  and all(laberinto.es_camino_valido(g, c, ini, sal) for c in r.caminos),
                  f"{nombre}: {len(caminos)} caminos distintos y válidos (sin repetir celdas)")
    # laberinto perfecto (sin aperturas extra): debe existir exactamente un camino
    g, ini, sal = laberinto.laberinto_aleatorio(9, aperturas=0)
    r, _ = laberinto.resolver_sin_animacion(g, ini, sal)
    comprobar(len(r.caminos) == 1, "Laberinto perfecto: exactamente 1 camino")
    g = [[laberinto.LIBRE] * laberinto.COLS for _ in range(laberinto.FILAS)]
    for f in range(laberinto.FILAS):
        g[f][8] = laberinto.MURO
    r, _ = laberinto.resolver_sin_animacion(g, (0, 0), (0, 16))
    comprobar(len(r.caminos) == 0, "Muro que corta el laberinto: 0 caminos")

    print("\nPROBLEMA 4 - Coloreado de grafos")
    cromaticos = {"Mapa de Sudamérica (13 países)": 4, "Grafo de Petersen": 3,
                  "Rueda W5 (ciclo impar + centro)": 4, "Ciclo C6 (par)": 2, "Completo K5": 5}
    for nombre, fabrica in coloreado.EJEMPLOS.items():
        ady = fabrica().adyacencia()
        chi = coloreado.numero_cromatico(ady)
        ok, r, _ = coloreado.colorear(ady, chi)
        ok_menos, _, _ = coloreado.colorear(ady, chi - 1)
        comprobar(chi == cromaticos[nombre] and ok and coloreado.es_coloreo_valido(ady, r.color, chi)
                  and not ok_menos,
                  f"{nombre}: χ = {chi} (esperado {cromaticos[nombre]}), coloreo válido y "
                  f"sin solución con {chi - 1} colores")

    print("\nRESUMEN:", "todas las pruebas pasaron" if not fallos else f"{len(fallos)} prueba(s) fallaron")
    return 0 if not fallos else 1


if __name__ == "__main__":
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        codigo = main()
    texto = buffer.getvalue()
    print(texto)
    os.makedirs(os.path.join(RAIZ, "evidencias"), exist_ok=True)
    with open(os.path.join(RAIZ, "evidencias", "verificacion.txt"), "w", encoding="utf-8") as fh:
        fh.write(texto)
    sys.exit(codigo)
