#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SmartOptimizer S.A.C. - Algoritmos de Programación Dinámica (sin interfaz gráfica).

Este módulo contiene la lógica de las tres casuísticas de la práctica. Se mantiene
separado de la interfaz (app.py) para que:
  * la interfaz Tkinter solo se encargue de leer datos y mostrar resultados, y
  * los algoritmos se puedan probar de forma automática (verificar.py).

Las tres funciones usan PROGRAMACIÓN DINÁMICA ascendente (tabulación): resuelven primero
los subproblemas pequeños, guardan su resultado en una tabla (lista "dp") y reutilizan
esos valores para resolver los subproblemas más grandes, sin volver a calcularlos.

    python algoritmos_dp.py      -> imprime en consola la solución de las tres casuísticas
"""
import math

INF = math.inf  # representa "no se puede llegar" en la casuística 01


# ═══════════════════════════════════════════════════════════════════════════════════
# CASUÍSTICA 01 - Optimización de rutas de desplazamiento (costo mínimo acumulado)
# ═══════════════════════════════════════════════════════════════════════════════════
#   Estado:        dp[i] = costo mínimo para avanzar i posiciones desde el punto inicial
#   Caso base:     dp[0] = 0  (estar en el punto inicial no cuesta nada)
#   Recurrencia:   dp[i] = min( dp[i - p] + costo(p) )  para cada movimiento p con i - p >= 0
#   Respuesta:     dp[destino - inicio]
# ═══════════════════════════════════════════════════════════════════════════════════
def costo_minimo_ruta(inicio, destino, movimientos):
    """Calcula el costo mínimo para ir de `inicio` a `destino`.

    movimientos: diccionario {pasos: costo}, por ejemplo {1: 10, 2: 18, 3: 25}.
    Devuelve un diccionario con la tabla DP, la ruta óptima y el detalle de cada cálculo.
    """
    if destino < inicio:
        raise ValueError("El destino debe ser mayor o igual que la posición inicial.")
    if not movimientos:
        raise ValueError("Debe registrar al menos un movimiento permitido.")
    for pasos, costo in movimientos.items():
        if pasos <= 0:
            raise ValueError("La cantidad de pasos de cada movimiento debe ser positiva.")
        if costo < 0:
            raise ValueError("El costo de un movimiento no puede ser negativo.")

    n = destino - inicio                 # cantidad de posiciones que hay que avanzar
    pasos_ordenados = sorted(movimientos)  # se evalúan los movimientos de menor a mayor

    dp = [INF] * (n + 1)          # dp[i]: costo mínimo para avanzar i posiciones
    previo = [None] * (n + 1)     # previo[i]: posición desde la que se llegó a i (para reconstruir)
    mov_usado = [None] * (n + 1)  # mov_usado[i]: movimiento (pasos) usado para llegar a i
    rutas = [0] * (n + 1)         # rutas[i]: cuántas rutas distintas logran el costo mínimo dp[i]
    candidatos = [[] for _ in range(n + 1)]  # para mostrar en la interfaz qué se comparó

    dp[0] = 0      # caso base
    rutas[0] = 1   # hay exactamente una forma de "llegar" al inicio: no moverse

    operaciones = 0  # número de comparaciones realizadas (para el análisis de eficiencia)
    for i in range(1, n + 1):
        for p in pasos_ordenados:
            if i - p < 0:
                continue                      # el movimiento se pasaría del origen
            operaciones += 1
            if dp[i - p] == INF:
                continue                      # desde i - p no se puede llegar
            valor = dp[i - p] + movimientos[p]  # reutiliza el subproblema ya resuelto dp[i - p]
            candidatos[i].append((p, i - p, valor))
            if valor < dp[i]:                 # se encontró un camino más barato
                dp[i] = valor
                previo[i] = i - p
                mov_usado[i] = p
                rutas[i] = rutas[i - p]
            elif valor == dp[i]:              # empate: otra ruta con el mismo costo mínimo
                rutas[i] += rutas[i - p]

    # ── Reconstrucción de la ruta óptima: se recorre "previo" desde el destino hacia atrás
    ruta, saltos = [], []
    if dp[n] != INF:
        i = n
        while i > 0:
            ruta.append(i)
            saltos.append(mov_usado[i])
            i = previo[i]
        ruta.append(0)
        ruta.reverse()
        saltos.reverse()

    return {
        "inicio": inicio,
        "destino": destino,
        "movimientos": dict(sorted(movimientos.items())),
        "dp": dp,
        "previo": previo,
        "mov_usado": mov_usado,
        "rutas": rutas,
        "candidatos": candidatos,
        "alcanzable": dp[n] != INF,
        "costo_minimo": dp[n],
        # posiciones reales de la instalación (se suma la posición inicial)
        "ruta": [inicio + r for r in ruta],
        "saltos": saltos,
        "rutas_optimas": rutas[n] if dp[n] != INF else 0,
        "operaciones": operaciones,
    }


def llamadas_recursion_ruta(n, pasos):
    """Cuenta cuántas llamadas hace la versión recursiva SIN memoria (para comparar)."""
    contador = [0]

    def rec(i):
        contador[0] += 1
        if i == 0:
            return 0
        mejor = INF
        for p in pasos:
            if i - p >= 0:
                mejor = min(mejor, rec(i - p))  # vuelve a calcular subproblemas repetidos
        return mejor

    rec(n)
    return contador[0]


# ═══════════════════════════════════════════════════════════════════════════════════
# CASUÍSTICA 02 - Optimización del ingreso de técnicos (formas de llegar a un nivel)
# ═══════════════════════════════════════════════════════════════════════════════════
#   Estado:        f(i) = número de formas distintas de llegar al nivel i
#   Caso base:     f(0) = 1  (la única forma de estar en el nivel 0 es no avanzar)
#   Recurrencia:   f(i) = f(i - 1) + f(i - 2) + f(i - 3)   (saltos de 1, 2 o 3 niveles)
#                  en general f(i) = suma de f(i - s) para cada salto s con i - s >= 0
#   Respuesta:     f(niveles)
# ═══════════════════════════════════════════════════════════════════════════════════
def formas_certificacion(niveles, saltos=(1, 2, 3)):
    """Cuenta las formas de llegar al nivel `niveles` usando los saltos permitidos."""
    if niveles < 0:
        raise ValueError("La cantidad de niveles no puede ser negativa.")
    saltos = sorted(set(saltos))
    if not saltos:
        raise ValueError("Debe indicar al menos un salto permitido.")
    if any(s <= 0 for s in saltos):
        raise ValueError("Los saltos deben ser números enteros positivos.")

    f = [0] * (niveles + 1)
    f[0] = 1                       # caso base
    detalle = ["f(0) = 1  (caso base)"]
    sumas = 0                      # cantidad de sumas realizadas
    for i in range(1, niveles + 1):
        terminos = []
        for s in saltos:
            if i - s >= 0:
                f[i] += f[i - s]   # se reutiliza f(i - s), que ya está en la tabla
                terminos.append(i - s)
                sumas += 1
        formula = " + ".join(f"f({t})" for t in terminos)
        valores = " + ".join(str(f[t]) for t in terminos)
        detalle.append(f"f({i}) = {formula} = {valores} = {f[i]}")

    return {
        "niveles": niveles,
        "saltos": saltos,
        "tabla": f,
        "formas": f[niveles],
        "detalle": detalle,
        "recurrencia": "f(n) = " + " + ".join(f"f(n - {s})" for s in saltos),
        "operaciones": sumas,
    }


def listar_secuencias(niveles, saltos=(1, 2, 3), limite=None):
    """Genera explícitamente las secuencias de saltos (sirve para comprobar el conteo).

    Se usa una búsqueda en profundidad; `limite` corta la lista para no saturar la interfaz.
    """
    saltos = sorted(set(saltos))
    resultado, actual = [], []

    def dfs(restante):
        if limite is not None and len(resultado) >= limite:
            return
        if restante == 0:
            resultado.append(list(actual))
            return
        for s in saltos:
            if s <= restante:
                actual.append(s)
                dfs(restante - s)
                actual.pop()

    dfs(niveles)
    return resultado


def llamadas_recursion_formas(n, saltos=(1, 2, 3)):
    """Llamadas de la recursión ingenua f(n) = f(n-1) + f(n-2) + f(n-3) sin memoria."""
    contador = [0]

    def rec(i):
        contador[0] += 1
        if i == 0:
            return 1
        return sum(rec(i - s) for s in saltos if i - s >= 0)

    rec(n)
    return contador[0]


# ═══════════════════════════════════════════════════════════════════════════════════
# CASUÍSTICA 03 - Selección óptima de proyectos (sin dos proyectos consecutivos)
# ═══════════════════════════════════════════════════════════════════════════════════
#   Estado:        dp[i] = beneficio máximo usando solo los proyectos P1..Pi
#   Casos base:    dp[0] = 0 ;  dp[1] = b1
#   Recurrencia:   dp[i] = max( dp[i - 1] ,  dp[i - 2] + b_i )
#                          (omitir Pi)    (tomar Pi y saltar P(i-1))
#   Respuesta:     dp[n]; los proyectos se recuperan recorriendo la tabla de atrás hacia adelante
# ═══════════════════════════════════════════════════════════════════════════════════
def seleccion_proyectos(proyectos):
    """proyectos: lista de tuplas (nombre, beneficio). Devuelve la selección óptima."""
    if not proyectos:
        raise ValueError("Debe registrar al menos un proyecto.")
    for nombre, beneficio in proyectos:
        if beneficio < 0:
            raise ValueError(f"El beneficio de {nombre} no puede ser negativo.")

    n = len(proyectos)
    b = [0] + [beneficio for _, beneficio in proyectos]  # b[i]: beneficio de Pi (índice desde 1)
    dp = [0] * (n + 1)
    filas = []  # detalle de cada fila de la tabla DP para mostrarla en la interfaz

    dp[0] = 0                     # sin proyectos el beneficio es 0
    dp[1] = b[1]                  # con un solo proyecto conviene tomarlo
    filas.append({"i": 1, "omitir": 0, "tomar": b[1], "dp": dp[1], "decision": "Tomar"})
    for i in range(2, n + 1):
        omitir = dp[i - 1]          # no se ejecuta Pi: queda lo mejor hasta P(i-1)
        tomar = dp[i - 2] + b[i]    # se ejecuta Pi: no se puede usar P(i-1)
        dp[i] = max(omitir, tomar)
        filas.append({"i": i, "omitir": omitir, "tomar": tomar, "dp": dp[i],
                      "decision": "Tomar" if tomar > omitir else "Omitir"})

    # ── Reconstrucción (backtracking sobre la tabla): si dp[i] cambió respecto de dp[i-1],
    #    el proyecto i se tomó y se salta al i-2; si no cambió, se omitió y se pasa al i-1.
    seleccion, pasos_reconstruccion = [], []
    i = n
    while i >= 1:
        anterior = dp[i - 1] if i >= 1 else 0
        if i == 1 or dp[i] != anterior:
            seleccion.append(i)
            pasos_reconstruccion.append(
                f"dp[{i}] = {dp[i]:,} ≠ dp[{i - 1}] = {anterior:,}  ->  se TOMA {proyectos[i - 1][0]}"
                if i > 1 else f"i = 1: dp[1] = b1 = {dp[1]:,}  ->  se TOMA {proyectos[0][0]}")
            i -= 2
        else:
            pasos_reconstruccion.append(
                f"dp[{i}] = dp[{i - 1}] = {dp[i]:,}  ->  se OMITE {proyectos[i - 1][0]}")
            i -= 1
    seleccion.reverse()
    # si el único proyecto tiene beneficio 0 no aporta nada; se mantiene por consistencia
    elegidos = [proyectos[k - 1] for k in seleccion]
    descartados = [proyectos[k] for k in range(n) if (k + 1) not in seleccion]

    return {
        "proyectos": list(proyectos),
        "dp": dp,
        "filas": filas,
        "beneficio_maximo": dp[n],
        "indices_seleccionados": seleccion,
        "seleccionados": elegidos,
        "descartados": descartados,
        "reconstruccion": pasos_reconstruccion,
        "operaciones": max(0, n - 1),  # una comparación max() por proyecto desde el segundo
    }


def soles(valor):
    """Formatea un monto en soles: 22000 -> 'S/ 22,000'."""
    if valor == INF:
        return "—"
    return f"S/ {valor:,.0f}"


# ═══════════════════════════════════════════════════════════════════════════════════
# Ejecución en consola con los datos del enunciado
# ═══════════════════════════════════════════════════════════════════════════════════
DATOS_CASO1 = {"inicio": 0, "destino": 10, "movimientos": {1: 10, 2: 18, 3: 25}}
DATOS_CASO2 = {"niveles": 8, "saltos": (1, 2, 3)}
DATOS_CASO3 = [("P1", 4000), ("P2", 2500), ("P3", 5000), ("P4", 3500),
               ("P5", 6000), ("P6", 4500), ("P7", 7000), ("P8", 3000)]


def main():
    linea = "=" * 72
    print(linea)
    print("SMARTOPTIMIZER S.A.C. - Programación Dinámica (ejecución en consola)")
    print(linea)

    # ── Casuística 01
    r1 = costo_minimo_ruta(**DATOS_CASO1)
    print("\nCASUÍSTICA 01 - Costo mínimo de desplazamiento")
    print(f"Inicio: {r1['inicio']}   Destino: {r1['destino']}   Movimientos: "
          + ", ".join(f"{p} pos -> {soles(c)}" for p, c in r1["movimientos"].items()))
    print(f"{'Posición':>8} | {'dp[i]':>8} | {'Desde':>5} | Movimiento")
    for i, valor in enumerate(r1["dp"]):
        desde = "-" if r1["previo"][i] is None else r1["previo"][i]
        mov = "-" if r1["mov_usado"][i] is None else f"+{r1['mov_usado'][i]}"
        print(f"{i:>8} | {soles(valor):>8} | {str(desde):>5} | {mov}")
    print(f"Costo mínimo: {soles(r1['costo_minimo'])}")
    print("Ruta óptima:  " + " -> ".join(map(str, r1["ruta"]))
          + f"   (saltos {r1['saltos']})")
    print(f"Rutas distintas con el mismo costo mínimo: {r1['rutas_optimas']}")

    # ── Casuística 02
    r2 = formas_certificacion(**DATOS_CASO2)
    print("\nCASUÍSTICA 02 - Formas de llegar al nivel de certificación")
    print(f"Niveles: {r2['niveles']}   Saltos permitidos: {r2['saltos']}")
    print(f"Relación de recurrencia: {r2['recurrencia']}")
    for linea_detalle in r2["detalle"]:
        print("  " + linea_detalle)
    print(f"Número de formas posibles: {r2['formas']}")

    # ── Casuística 03
    r3 = seleccion_proyectos(DATOS_CASO3)
    print("\nCASUÍSTICA 03 - Selección óptima de proyectos")
    print(f"{'i':>2} | {'Proy.':<5} | {'Benef.':>9} | {'Omitir':>9} | {'Tomar':>9} | {'dp[i]':>9} | Decisión")
    for fila in r3["filas"]:
        nombre, ben = DATOS_CASO3[fila["i"] - 1]
        print(f"{fila['i']:>2} | {nombre:<5} | {soles(ben):>9} | {soles(fila['omitir']):>9} | "
              f"{soles(fila['tomar']):>9} | {soles(fila['dp']):>9} | {fila['decision']}")
    print(f"Beneficio máximo: {soles(r3['beneficio_maximo'])}")
    print("Seleccionados: " + ", ".join(f"{n} ({soles(b)})" for n, b in r3["seleccionados"]))
    print("Descartados:   " + ", ".join(f"{n} ({soles(b)})" for n, b in r3["descartados"]))


if __name__ == "__main__":
    main()
