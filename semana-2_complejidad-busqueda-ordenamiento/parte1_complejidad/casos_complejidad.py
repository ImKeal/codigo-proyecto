"""
PARTE 1 - Análisis matemático de la complejidad algorítmica
Curso: Análisis de Algoritmos y Estrategias de Programación (UPN)

Se desarrollan 10 casos con distintos órdenes de crecimiento:

  Caso  Estructura                         Orden
  ----  ---------------------------------  ------------------
   1    Secuencial                         Θ(1)
   2    Condicional (if / elif)            Θ(1)  (mejor 1, peor 4 comparaciones)
   3    Bucle simple                       Θ(n)
   4    Bucle con paso multiplicativo      Θ(log n)
   5    Función con bucle hasta √n         O(√n), Ω(1)
   6    Bucle dependiente de la variable   Θ(n log n)
   7    Bucles anidados (2 niveles)        Θ(n²)
   8    Bucles anidados (3 niveles)        Θ(n³)
   9    Recursivo (Fibonacci ingenuo)      Θ(φⁿ) ⊂ O(2ⁿ)
  10    Recursivo (permutaciones)          Θ(n·n!)

Cada función devuelve su resultado y el número de veces que se ejecutó la
OPERACIÓN BÁSICA DOMINANTE. Para cada caso el programa imprime:

  1. Enunciado del problema y pseudocódigo.
  2. Operación básica dominante y función de costo T(n).
  3. Reglas de simplificación aplicadas paso a paso.
  4. Mejor, promedio y peor caso, medidos con entradas concretas.
  5. Cotas O, Ω y Θ con sus constantes c₁, c₂, n₀, verificadas con los conteos.
  6. Cómo cambia el costo al duplicar n (razón T(2n)/T(n) medida vs. teórica).

Al final, analisis_resultados() resume los 10 casos y redacta las
observaciones a partir de los números medidos.

Ejecución en Google Colab:
  - Opción A: subir este archivo y ejecutar en una celda:  !python casos_complejidad.py
  - Opción B: abrir parte1_complejidad.ipynb y ejecutar celda por celda
    (una celda por caso, cómodo para tomar las capturas de evidencia).
"""

import math
import random
import textwrap

ANCHO = 78


# ===========================================================================
#                              ALGORITMOS
# ===========================================================================

# ---------------------------------------------------------------------------
# CASO 1 - Estructura secuencial: promedio y área de un triángulo (Herón)
# Operación básica: operación aritmética. T(n) = 10 (constante) -> Θ(1)
# ---------------------------------------------------------------------------
def caso1_secuencial(a, b, c):
    ops = 0
    s = (a + b + c) / 2          # 3 operaciones (+, +, /)
    ops += 3
    area = math.sqrt(s * (s - a) * (s - b) * (s - c))   # 3 restas + 3 productos + 1 raíz
    ops += 7
    return area, ops             # T = 10, no depende de ningún n


# ---------------------------------------------------------------------------
# CASO 2 - Estructura condicional: clasificar una nota (escala vigesimal)
# Operación básica: comparación. Mejor caso 1, peor caso 4 -> Θ(1)
# ---------------------------------------------------------------------------
def caso2_condicional(nota):
    comps = 1
    if nota >= 18:
        return "Excelente", comps
    comps += 1
    if nota >= 14:
        return "Bueno", comps
    comps += 1
    if nota >= 11:
        return "Aprobado", comps
    comps += 1
    if nota >= 0:
        return "Desaprobado", comps
    return "Inválida", comps


# ---------------------------------------------------------------------------
# CASO 3 - Bucle simple: suma de los elementos de una lista
# Operación básica: suma dentro del bucle. T(n) = n -> Θ(n)
# ---------------------------------------------------------------------------
def caso3_bucle_simple(lista):
    ops = 0
    total = 0
    for x in lista:      # se repite n veces
        total += x       # operación básica
        ops += 1
    return total, ops


# ---------------------------------------------------------------------------
# CASO 4 - Bucle con paso multiplicativo: número de bits de n
# El contador se divide entre 2 en cada vuelta.
# Operación básica: división entera. T(n) = ⌊log2 n⌋ + 1 -> Θ(log n)
# ---------------------------------------------------------------------------
def caso4_logaritmico(n):
    ops = 0
    bits = 0
    while n > 0:
        n //= 2          # operación básica
        bits += 1
        ops += 1
    return bits, ops


# ---------------------------------------------------------------------------
# CASO 5 - Función: primalidad por división de prueba hasta √n
# Operación básica: operación módulo (%).
# Mejor caso (n par): 1 módulo -> Ω(1).  Peor caso (n primo): ≈ √n/2 -> O(√n)
# ---------------------------------------------------------------------------
def caso5_es_primo(n):
    ops = 0
    if n < 2:
        return False, ops
    if n < 4:
        return True, ops
    ops += 1
    if n % 2 == 0:
        return False, ops
    d = 3
    while d * d <= n:     # el bucle llega a lo sumo a √n
        ops += 1
        if n % d == 0:    # operación básica
            return False, ops
        d += 2
    return True, ops


# ---------------------------------------------------------------------------
# CASO 6 - Bucle dependiente de la variable externa
# for i = 1..n: j = 1; while j <= i: j *= 2
# El bucle interno depende de i y se ejecuta ⌊log2 i⌋+1 veces.
# T(n) = Σ_{i=1..n} (⌊log2 i⌋ + 1) = log2(n!) + n ≈ n·log2 n -> Θ(n log n)
# ---------------------------------------------------------------------------
def caso6_dependiente(n):
    ops = 0
    for i in range(1, n + 1):
        j = 1
        while j <= i:
            j *= 2         # operación básica
            ops += 1
    return ops, ops


# ---------------------------------------------------------------------------
# CASO 7 - Bucles anidados: contar pares (i<j) cuya suma es k (fuerza bruta)
# Operación básica: comparación de la suma.
# T(n) = Σ_{i=0}^{n-1} (n-1-i) = n(n-1)/2 -> Θ(n²)
# ---------------------------------------------------------------------------
def caso7_pares(lista, k):
    ops = 0
    pares = 0
    n = len(lista)
    for i in range(n):
        for j in range(i + 1, n):
            ops += 1
            if lista[i] + lista[j] == k:   # operación básica
                pares += 1
    return pares, ops


# ---------------------------------------------------------------------------
# CASO 8 - Tres bucles anidados: multiplicación de matrices n x n
# Operación básica: multiplicación escalar. T(n) = n³ -> Θ(n³)
# ---------------------------------------------------------------------------
def caso8_matrices(A, B):
    n = len(A)
    ops = 0
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s = 0
            for k in range(n):
                s += A[i][k] * B[k][j]     # operación básica
                ops += 1
            C[i][j] = s
    return C, ops


# ---------------------------------------------------------------------------
# CASO 9 - Recursivo: Fibonacci ingenuo
# Recurrencia: T(0)=T(1)=1 ; T(n) = T(n-1) + T(n-2) + 1
# Solución: T(n) = 2·F(n+1) - 1 -> Θ(φⁿ), φ = 1.618..., por lo tanto O(2ⁿ)
# Operación básica: llamada a la función.
# ---------------------------------------------------------------------------
def caso9_fibonacci(n, contador):
    contador[0] += 1                 # operación básica: una llamada
    if n <= 1:
        return n
    return caso9_fibonacci(n - 1, contador) + caso9_fibonacci(n - 2, contador)


# ---------------------------------------------------------------------------
# CASO 10 - Recursivo: generar todas las permutaciones de n elementos
# Recurrencia: T(n) = n·T(n-1) + n  -> genera n! permutaciones de largo n
# Costo total de copias de elementos ≈ n·n! -> Θ(n·n!)
# Operación básica: copiar un elemento a la permutación de salida.
# ---------------------------------------------------------------------------
def caso10_permutaciones(elementos):
    resultado = []
    contador = [0]

    def permutar(actual, restantes):
        if not restantes:
            resultado.append(list(actual))     # copiar n elementos
            contador[0] += len(actual)
            return
        for i in range(len(restantes)):
            actual.append(restantes[i])
            permutar(actual, restantes[:i] + restantes[i + 1:])
            actual.pop()

    permutar([], list(elementos))
    return resultado, contador[0]


# ===========================================================================
#            CONTADORES T(n) MEDIDOS Y FUNCIONES DE COSTO TEÓRICAS
# ===========================================================================
def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


PHI = (1 + math.sqrt(5)) / 2


def t3(n):
    return caso3_bucle_simple(list(range(n)))[1]


def t4(n):
    return caso4_logaritmico(n)[1]


def t5(n):
    return caso5_es_primo(n)[1]


def t6(n):
    return caso6_dependiente(n)[1]


def t7(n, datos=None):
    if datos is None:
        datos = [random.randint(1, 100) for _ in range(n)]
    return caso7_pares(datos, 100)[1]


def t8(n):
    A = [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]
    B = [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]
    return caso8_matrices(A, B)[1]


def t9(n):
    cont = [0]
    caso9_fibonacci(n, cont)
    return cont[0]


def t10(n):
    return caso10_permutaciones(range(n))[1]


def t5_peor_teorico(p):
    """Módulos que hace es_primo(p) cuando p es primo (p ≥ 5)."""
    return 1 + (math.isqrt(p) - 1) // 2


def t6_teorico(n):
    # ⌊log2 i⌋ + 1 es exactamente la cantidad de bits de i
    return sum(i.bit_length() for i in range(1, n + 1))


def siguiente_primo(n):
    while not caso5_es_primo(n)[0]:
        n += 1
    return n


# ===========================================================================
#                       HERRAMIENTAS DE IMPRESIÓN
# ===========================================================================
def fmt(x, dec=2):
    """Números con espacio como separador de miles y coma decimal."""
    if isinstance(x, bool):
        return "sí" if x else "no"
    if isinstance(x, int):
        return f"{x:,}".replace(",", " ")
    if isinstance(x, float):
        return f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    return str(x)


def log10_grande(x):
    """log10 de un entero que puede ser enorme (no cabe en un float)."""
    d = str(int(x))
    return len(d) - 1 + math.log10(int(d[:15]) / 10 ** (min(len(d), 15) - 1))


def fmt_grande(x):
    if x < 10 ** 9:
        return fmt(int(round(x)))
    lg = log10_grande(x)
    e = int(lg)
    return f"{fmt(10 ** (lg - e))}·10^{e}"


def fmt_tiempo(ops, ritmo=1e8):
    """Tiempo aproximado a 'ritmo' operaciones por segundo."""
    lg = log10_grande(max(int(ops), 1)) - math.log10(ritmo)   # log10 de segundos
    if lg < 6:
        s = 10 ** lg
        if s < 1e-3:
            return "< 1 ms"
        if s < 1:
            return f"{fmt(s * 1000, 1)} ms"
        if s < 60:
            return f"{fmt(s, 1)} s"
        if s < 3600:
            return f"{fmt(s / 60, 1)} min"
        if s < 86400:
            return f"{fmt(s / 3600, 1)} h"
        return f"{fmt(s / 86400, 1)} días"
    lg_anios = lg - math.log10(3.156e7)
    if lg_anios < 6:
        return f"{fmt(10 ** lg_anios, 0)} años"
    return f"≈10^{int(lg_anios)} años"


def titulo_caso(num, titulo):
    print("\n" + "=" * ANCHO)
    print(f" CASO {num} - {titulo}")
    print("=" * ANCHO)


def seccion(nombre):
    print(f"\n▶ {nombre}")


def parrafo(texto, sangria=3):
    print(textwrap.fill(texto, ANCHO, initial_indent=" " * sangria,
                        subsequent_indent=" " * sangria))


def pasos(lista):
    for i, p in enumerate(lista, 1):
        print(textwrap.fill(p, ANCHO, initial_indent=f"   Paso {i}: ",
                            subsequent_indent=" " * 11))


def bloque(texto):
    for linea in textwrap.dedent(texto).strip("\n").splitlines():
        print("   │ " + linea)


def tabla(encabezado, filas):
    filas = [[fmt(c) for c in f] for f in filas]
    anchos = [max(len(str(h)), *(len(f[i]) for f in filas)) for i, h in enumerate(encabezado)]
    print("   " + " | ".join(f"{h:>{a}}" for h, a in zip(encabezado, anchos)))
    print("   " + "-+-".join("-" * a for a in anchos))
    for f in filas:
        print("   " + " | ".join(f"{c:>{a}}" for c, a in zip(f, anchos)))


def verificar_cotas(T, g, nombre_g, c1, c2, n0, ns, valores=None):
    """Comprueba c1·g(n) ≤ T(n) ≤ c2·g(n) con los conteos medidos."""
    filas = []
    todo_ok = True
    for n in ns:
        t = T(n) if valores is None else valores[n]
        inf, sup = c1 * g(n), c2 * g(n)
        ok = inf <= t + 1e-9 and t <= sup + 1e-9
        todo_ok = todo_ok and ok
        filas.append((n, float(inf), t, float(sup), ok))
    tabla(("n", f"c₁·{nombre_g}", "T(n) medido", f"c₂·{nombre_g}", "¿cumple?"), filas)
    estado = "se cumple en todas las filas" if todo_ok else "NO se cumple en alguna fila"
    parrafo(f"Verificación (c₁ = {fmt(c1)}, c₂ = {fmt(c2)}, n₀ = {n0}): "
            f"c₁·{nombre_g} ≤ T(n) ≤ c₂·{nombre_g} {estado}.")
    return todo_ok


def tabla_duplicacion(T, ns, esperado, texto_esperado):
    filas = []
    for n in ns:
        a, b = T(n), T(2 * n)
        filas.append((n, a, b, round(b / a, 3), esperado(n)))
    tabla(("n", "T(n)", "T(2n)", "T(2n)/T(n) medido", texto_esperado), filas)


# ===========================================================================
#                         ANÁLISIS DE CADA CASO
# ===========================================================================
def analizar_caso1():
    titulo_caso(1, "Estructura secuencial: área de un triángulo (Herón)")

    seccion("Enunciado del problema")
    parrafo("Dados los tres lados a, b y c de un triángulo, calcular su área con la "
            "fórmula de Herón: primero el semiperímetro s = (a + b + c) / 2 y luego "
            "área = √(s·(s − a)·(s − b)·(s − c)). El programa no tiene decisiones ni "
            "bucles: es una secuencia fija de instrucciones.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN area_triangulo(a, b, c)
            s    ← (a + b + c) / 2
            area ← RAIZ(s · (s − a) · (s − b) · (s − c))
            RETORNAR area
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la operación aritmética (+, −, ×, /, √). Ninguna se "
            "repite, todas se ejecutan una sola vez.")
    parrafo("T = 3 (dos sumas y una división para s) + 7 (tres restas, tres productos "
            "y una raíz) = 10 operaciones. No existe un tamaño n que cambie el número de "
            "instrucciones: T(n) = 10.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Regla de la suma (instrucciones en secuencia): T = T(línea de s) + T(línea del área) = 3 + 7.",
        "La suma de constantes es una constante: T = 10 = 10·1.",
        "Descartar la constante multiplicativa 10: T ∈ Θ(1).",
    ])

    seccion("Mejor, promedio y peor caso (medido)")
    filas = []
    for lados in [(3, 4, 5), (5, 5, 5), (7.5, 10.2, 12.9), (300, 400, 500)]:
        area, ops = caso1_secuencial(*lados)
        filas.append((str(lados), float(area), ops))
    tabla(("Lados (a, b, c)", "Área", "Operaciones"), filas)
    parrafo("Mejor = Promedio = Peor = 10 operaciones para cualquier triángulo, por "
            "eso los tres casos son Θ(1).")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Se buscan c₁, c₂ > 0 y n₀ tales que c₁·1 ≤ T(n) ≤ c₂·1 para todo n ≥ n₀. "
            "Con c₁ = c₂ = 10 y n₀ = 1 se cumple con igualdad porque T(n) = 10 siempre.")
    parrafo("• O(1): T(n) ≤ 10·1 (cota superior).")
    parrafo("• Ω(1): T(n) ≥ 10·1 (cota inferior).")
    parrafo("• Θ(1): se cumplen ambas a la vez.")

    seccion("¿Cómo cambia el costo al crecer la entrada?")
    filas = []
    for k in (1, 2, 4, 8):
        _, ops = caso1_secuencial(3 * k, 4 * k, 5 * k)
        filas.append((f"({3 * k}, {4 * k}, {5 * k})", ops))
    tabla(("Lados (duplicando)", "Operaciones"), filas)
    parrafo("Aunque los lados se dupliquen una y otra vez, el costo sigue en 10: "
            "T(2n)/T(n) = 1. El costo no crece.")


def analizar_caso2():
    titulo_caso(2, "Estructura condicional: clasificar una nota vigesimal")

    seccion("Enunciado del problema")
    parrafo("Leer una nota entera de 0 a 20 y clasificarla como Excelente (≥ 18), "
            "Bueno (≥ 14), Aprobado (≥ 11) o Desaprobado (< 11) usando una cadena "
            "de condicionales if / elif. Una nota negativa se reporta como inválida.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN clasificar(nota)
            SI nota ≥ 18 ENTONCES RETORNAR "Excelente"
            SINO SI nota ≥ 14 ENTONCES RETORNAR "Bueno"
            SINO SI nota ≥ 11 ENTONCES RETORNAR "Aprobado"
            SINO SI nota ≥ 0  ENTONCES RETORNAR "Desaprobado"
            SINO RETORNAR "Inválida"
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la comparación de la nota con un umbral. El número de "
            "comparaciones depende de en qué rama termina la nota: T ∈ {1, 2, 3, 4}.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Regla del condicional: T(si-sino) = T(condición) + máx(T(rama SÍ), T(rama NO)).",
        "Cada rama SÍ solo retorna (costo constante); la rama NO contiene el siguiente "
        "condicional, así que el peor caso suma 4 comparaciones + 1 retorno = 5 pasos.",
        "Todos los términos son constantes y la suma de constantes es constante: T ≤ 5.",
        "Descartar la constante: T ∈ Θ(1) en los tres casos.",
    ])

    seccion("Mejor, promedio y peor caso (medido con las 21 notas de 0 a 20)")
    grupos = [("18 a 20", range(18, 21)), ("14 a 17", range(14, 18)),
              ("11 a 13", range(11, 14)), ("0 a 10", range(0, 11))]
    filas = []
    total = 0
    for nombre, rango in grupos:
        cat, c = caso2_condicional(rango[0])
        filas.append((nombre, cat, len(rango), c, len(rango) * c))
        total += len(rango) * c
    tabla(("Notas", "Categoría", "Cantidad", "Comparaciones", "Aporte"), filas)
    promedio = total / 21
    parrafo(f"Mejor caso: 1 comparación (nota ≥ 18). Peor caso: 4 comparaciones "
            f"(nota < 11). Caso promedio con notas uniformes: {total}/21 = "
            f"{fmt(promedio)} comparaciones.")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Para cualquier nota: 1 ≤ T ≤ 4. Con c₁ = 1, c₂ = 4 y n₀ = 1 se cumple "
            "c₁·1 ≤ T ≤ c₂·1, por lo tanto T ∈ O(1), T ∈ Ω(1) y T ∈ Θ(1). El número de "
            "comparaciones cambia según la nota, pero siempre queda acotado por constantes.")
    medidos = [caso2_condicional(nota)[1] for nota in range(-5, 21)]
    parrafo(f"Comprobación con las notas −5 a 20: mínimo = {min(medidos)}, "
            f"máximo = {max(medidos)} comparaciones.")

    seccion("¿Cómo cambia el costo al crecer la entrada?")
    parrafo("Una sola nota no tiene tamaño n: su costo no crece. Si se clasifica un "
            "grupo de m notas, el costo es m veces el de una nota:")
    random.seed(2)
    filas = []
    for m in (100, 200, 400, 800):
        comps = sum(caso2_condicional(random.randint(0, 20))[1] for _ in range(m))
        filas.append((m, comps, float(comps / m)))
    tabla(("m notas", "Comparaciones", "Por nota"), filas)
    parrafo("Al duplicar m se duplica el total (crecimiento lineal en m), pero el costo "
            "por nota se queda en ≈ 3, que es lo que dice Θ(1).")


def analizar_caso3():
    titulo_caso(3, "Bucle simple: suma de los elementos de una lista")

    seccion("Enunciado del problema")
    parrafo("Dada una lista de n números, obtener la suma de todos sus elementos "
            "recorriéndola una sola vez.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN suma(lista[1..n])
            total ← 0
            PARA cada x EN lista HACER
                total ← total + x
            RETORNAR total
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la suma total ← total + x, dentro del bucle.")
    parrafo("Modelo completo: T(n) = 1 (total ← 0) + n·(1 asignación de x + 1 suma) "
            "+ 1 (retorno) = 2n + 2. Contando solo la operación básica: T(n) = n.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Regla del producto (bucle): n iteraciones × costo del cuerpo 2 = 2n.",
        "Regla de la suma: T(n) = 1 + 2n + 1 = 2n + 2.",
        "Descartar el término de menor orden (+2): T(n) ≈ 2n.",
        "Descartar la constante multiplicativa 2: T(n) ∈ Θ(n).",
    ])

    seccion("Mejor, promedio y peor caso (medido con n = 1 000)")
    n = 1000
    random.seed(3)
    listas = [("Ascendente", list(range(n))), ("Descendente", list(range(n, 0, -1))),
              ("Aleatoria", [random.randint(-50, 50) for _ in range(n)]),
              ("Todos ceros", [0] * n)]
    filas = [(nombre, *caso3_bucle_simple(lst)) for nombre, lst in listas]
    tabla(("Lista", "Suma", "Operaciones"), filas)
    parrafo("Mejor = Promedio = Peor = n: el bucle siempre recorre la lista completa, "
            "el contenido no cambia el número de vueltas.")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Modelo completo: 2n ≤ 2n + 2 ≤ 4n para n ≥ 1, es decir, O(n) con c₂ = 4 y "
            "Ω(n) con c₁ = 2. Con la operación básica se cumple exactamente T(n) = n:")
    verificar_cotas(t3, lambda n: n, "n", 1, 1, 1, (1, 10, 100, 1000, 10000))
    parrafo("Conclusión: T(n) ∈ O(n), T(n) ∈ Ω(n) y por lo tanto T(n) ∈ Θ(n).")

    seccion("¿Cómo cambia el costo al duplicar n?")
    tabla_duplicacion(t3, (1000, 2000, 4000, 8000), lambda n: 2, "Teórico")
    parrafo("Crecimiento lineal: al duplicar n el costo se duplica exactamente.")


def analizar_caso4():
    titulo_caso(4, "Bucle con paso multiplicativo: número de bits de n")

    seccion("Enunciado del problema")
    parrafo("Calcular cuántos dígitos binarios (bits) tiene un entero positivo n, "
            "dividiéndolo sucesivamente entre 2 hasta que valga 0.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN contar_bits(n)
            bits ← 0
            MIENTRAS n > 0 HACER
                n    ← n DIV 2
                bits ← bits + 1
            RETORNAR bits
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la división entera n ← n DIV 2.")
    parrafo("Después de k vueltas el valor es ⌊n / 2ᵏ⌋. El bucle termina cuando "
            "n / 2ᵏ < 1, es decir, cuando k > log₂ n. Por lo tanto T(n) = ⌊log₂ n⌋ + 1.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Número de iteraciones: el menor k con 2ᵏ > n → k = ⌊log₂ n⌋ + 1.",
        "Regla del producto: (⌊log₂ n⌋ + 1) iteraciones × 1 división = ⌊log₂ n⌋ + 1.",
        "Descartar el piso ⌊ ⌋ (difiere en menos de 1) y el término menor +1: T(n) ≈ log₂ n.",
        "La base no importa: log₂ n = log₁₀ n / log₁₀ 2 (constante) → T(n) ∈ Θ(log n).",
    ])

    seccion("Mejor, promedio y peor caso (medido)")
    random.seed(4)
    filas = [("mínimo de 11 bits", 1024, t4(1024)),
             ("aleatorio de 11 bits", (r := random.randint(1025, 2046)), t4(r)),
             ("máximo de 11 bits", 2047, t4(2047))]
    tabla(("Entrada", "n", "Divisiones"), filas)
    parrafo("El número de vueltas depende solo de cuántos bits tiene n, no de su "
            "patrón de unos y ceros: Mejor = Promedio = Peor = ⌊log₂ n⌋ + 1.")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Para n ≥ 2: log₂ n ≤ ⌊log₂ n⌋ + 1 ≤ 2·log₂ n, entonces c₁ = 1, c₂ = 2, n₀ = 2.")
    verificar_cotas(t4, math.log2, "log₂n", 1, 2, 2, (2, 10, 1000, 10 ** 6, 10 ** 9, 10 ** 12))
    parrafo("Conclusión: T(n) ∈ O(log n), Ω(log n) y Θ(log n).")

    seccion("¿Cómo cambia el costo al duplicar n?")
    filas = []
    for n in (1000, 10 ** 6, 10 ** 9, 10 ** 12):
        a, b = t4(n), t4(2 * n)
        filas.append((n, a, b, b - a, round(b / a, 3)))
    tabla(("n", "T(n)", "T(2n)", "Diferencia", "T(2n)/T(n)"), filas)
    parrafo("Duplicar n solo agrega UNA vuelta: T(2n) = T(n) + 1, y la razón tiende a 1. "
            f"Al pasar de n = 10⁶ a n = 10⁹ (1000 veces más) se pasa de {t4(10 ** 6)} a "
            f"{t4(10 ** 9)} divisiones.")


def analizar_caso5():
    titulo_caso(5, "Función: verificar si un número es primo (división de prueba)")

    seccion("Enunciado del problema")
    parrafo("Implementar una función es_primo(n) que descarte los pares y luego pruebe "
            "divisores impares d = 3, 5, 7, … mientras d² ≤ n. Si alguno divide a n, el "
            "número es compuesto; si ninguno lo divide, es primo.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN es_primo(n)
            SI n < 2 ENTONCES RETORNAR FALSO
            SI n < 4 ENTONCES RETORNAR VERDADERO
            SI n MOD 2 = 0 ENTONCES RETORNAR FALSO
            d ← 3
            MIENTRAS d · d ≤ n HACER
                SI n MOD d = 0 ENTONCES RETORNAR FALSO
                d ← d + 2
            RETORNAR VERDADERO
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la operación módulo n MOD d.")
    parrafo("Mejor caso (n par): T = 1. Peor caso (n primo): se prueban todos los impares "
            "de 3 a ⌊√n⌋, T_peor(n) = 1 + ⌊(⌊√n⌋ − 1) / 2⌋ ≈ ½·√n.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Regla de la llamada a función: el costo de llamar a es_primo es el costo de su cuerpo.",
        "Regla de la suma: T = (comparaciones iniciales, constantes) + (módulo de 2) + (bucle).",
        "Regla del producto en el bucle (peor caso): (√n − 1)/2 vueltas × 1 módulo.",
        "T_peor(n) = 1 + (√n − 1)/2 = ½·√n + ½ → descartar el término menor ½.",
        "Descartar la constante ½: T_peor(n) ∈ Θ(√n). Mejor caso: T = 1 ∈ Θ(1).",
    ])

    seccion("Mejor, promedio y peor caso (medido para n ≈ 10⁶)")
    base, cantidad = 1_000_000, 10_000
    mods = [t5(m) for m in range(base, base + cantidad)]
    primos = [m for m in range(base, base + cantidad) if caso5_es_primo(m)[0]]
    mods_primos = sum(t5(p) for p in primos)
    promedio = sum(mods) / cantidad
    peor_n = 999_983
    tabla(("Caso", "n", "Módulos", "√n/2"), [
        ("Mejor (n par)", base, t5(base), math.isqrt(base) // 2),
        ("Promedio", f"{fmt(base)} … {fmt(base + cantidad - 1)}", float(promedio),
         math.isqrt(base) // 2),
        ("Peor (n primo)", peor_n, t5(peor_n), math.isqrt(peor_n) // 2),
    ])
    parrafo(f"Promedio medido sobre {fmt(cantidad)} números consecutivos: "
            f"{fmt(promedio)} módulos. Solo {len(primos)} de ellos son primos "
            f"({fmt(100 * len(primos) / cantidad, 1)} %), pero aportan "
            f"{fmt(100 * mods_primos / sum(mods), 1)} % de todos los módulos: los "
            "compuestos casi siempre tienen un divisor pequeño y terminan pronto.")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Peor caso (n primo): ¼·√n ≤ T_peor(n) ≤ 1·√n para n ≥ 9, entonces c₁ = ¼, "
            "c₂ = 1, n₀ = 9:")
    verificar_cotas(t5, math.sqrt, "√n", 0.25, 1, 9,
                    (11, 101, 1009, 10007, 999983, 1000000007))
    parrafo("• O(√n): ninguna entrada supera T_peor, así que todo el algoritmo es O(√n).")
    parrafo("• Ω(1): el mejor caso (n par) hace 1 módulo, así que en general solo se "
            "garantiza Ω(1).")
    parrafo("• Θ: no existe una Θ única para todas las entradas (mejor y peor tienen "
            "distinto orden). Por caso: mejor Θ(1), peor Θ(√n).")

    seccion("¿Cómo cambia el costo al duplicar n? (peor caso: n primo)")
    filas = []
    previo = None
    for N in (10 ** 6, 2 * 10 ** 6, 4 * 10 ** 6, 8 * 10 ** 6, 16 * 10 ** 6):
        p = siguiente_primo(N)
        m = t5(p)
        filas.append((p, m, "—" if previo is None else round(m / previo, 3), round(math.sqrt(2), 3)))
        previo = m
    tabla(("Primo cercano a n", "Módulos", "Razón vs. anterior", "Teórico √2"), filas)
    parrafo("Al duplicar n el peor caso se multiplica por ≈ √2 ≈ 1,41, y si n se "
            "multiplica por 100 el costo solo se multiplica por 10. Ojo: si el tamaño se "
            "mide en dígitos, √n = 10^(dígitos/2), es exponencial en la cantidad de dígitos.")


def analizar_caso6():
    titulo_caso(6, "Bucle dependiente de la variable: j se duplica hasta i")

    seccion("Enunciado del problema")
    parrafo("Para cada i desde 1 hasta n, partir de j = 1 y duplicar j mientras j ≤ i. "
            "El número de vueltas del bucle interno depende del valor de i del bucle "
            "externo, así que no se puede multiplicar directamente.")

    seccion("Pseudocódigo")
    bloque("""
        PROCEDIMIENTO dependiente(n)
            PARA i ← 1 HASTA n HACER
                j ← 1
                MIENTRAS j ≤ i HACER
                    j ← j · 2
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la duplicación j ← j · 2 del bucle interno.")
    parrafo("Para un i fijo el bucle interno da ⌊log₂ i⌋ + 1 vueltas, entonces "
            "T(n) = Σ_{i=1..n} (⌊log₂ i⌋ + 1) ≈ log₂(n!) + n.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "El bucle interno depende de i: se usa una sumatoria, no la regla del producto.",
        "Cota superior: cada término ≤ log₂ n + 1 → T(n) ≤ n·log₂ n + n.",
        "Descartar el término menor n (n crece más lento que n·log n): T(n) ∈ O(n log n).",
        "Cota inferior: la mitad de los términos (i ≥ n/2) vale al menos log₂(n/2) → "
        "T(n) ≥ (n/2)·(log₂ n − 1) = ½·n·log₂ n − ½·n.",
        "Descartar el término menor −½n y la constante ½: T(n) ∈ Ω(n log n).",
        "Como coinciden las dos cotas: T(n) ∈ Θ(n log n).",
    ])

    seccion("Mejor, promedio y peor caso")
    parrafo("La única entrada es n: no hay datos cuyo contenido cambie el recorrido. "
            "Mejor = Promedio = Peor = Σ(⌊log₂ i⌋ + 1).")
    filas = [(n, t6(n), t6_teorico(n), float(n * math.log2(n))) for n in (10, 100, 1000, 10000)]
    tabla(("n", "T(n) medido", "Σ(⌊log₂i⌋+1)", "n·log₂n"), filas)

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Para n ≥ 2: ½·n·log₂ n ≤ T(n) ≤ 2·n·log₂ n, entonces c₁ = ½, c₂ = 2, n₀ = 2.")
    verificar_cotas(t6, lambda n: n * math.log2(n), "n·log₂n", 0.5, 2, 2,
                    (2, 10, 100, 1000, 10000))
    parrafo("Conclusión: T(n) ∈ O(n log n), Ω(n log n) y Θ(n log n).")

    seccion("¿Cómo cambia el costo al duplicar n?")
    tabla_duplicacion(t6, (1000, 2000, 4000, 8000),
                      lambda n: round(2 * math.log2(2 * n) / math.log2(n), 3),
                      "Teórico 2·log(2n)/log n")
    parrafo("Crecimiento cuasi-lineal: al duplicar n el costo crece un poco más del "
            "doble (≈ 2,2), y ese exceso se reduce a medida que n crece.")


def analizar_caso7():
    titulo_caso(7, "Bucles anidados: contar pares cuya suma es k (fuerza bruta)")

    seccion("Enunciado del problema")
    parrafo("Dada una lista de n enteros y un valor k, contar cuántos pares (i, j) con "
            "i < j cumplen lista[i] + lista[j] = k, probando todas las combinaciones.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN contar_pares(lista[0..n−1], k)
            pares ← 0
            PARA i ← 0 HASTA n − 1 HACER
                PARA j ← i + 1 HASTA n − 1 HACER
                    SI lista[i] + lista[j] = k ENTONCES
                        pares ← pares + 1
            RETORNAR pares
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la comparación lista[i] + lista[j] = k.")
    parrafo("Para cada i el bucle interno se ejecuta n − 1 − i veces: "
            "T(n) = (n−1) + (n−2) + … + 1 + 0 = n(n − 1)/2.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Bucles anidados dependientes: T(n) = Σ_{i=0..n−1} (n − 1 − i).",
        "Suma de Gauss: Σ_{m=0..n−1} m = n(n − 1)/2 = ½n² − ½n.",
        "Descartar el término de menor orden (−½n): T(n) ≈ ½n².",
        "Descartar la constante ½: T(n) ∈ Θ(n²).",
    ])

    seccion("Mejor, promedio y peor caso (medido con n = 300, k = 100)")
    n = 300
    random.seed(7)
    entradas = [("Ningún par suma k (todos 1)", [1] * n),
                ("Aleatoria 1..100", [random.randint(1, 100) for _ in range(n)]),
                ("Todos los pares suman k (todos 50)", [50] * n)]
    filas = [(nombre, *caso7_pares(lst, 100)) for nombre, lst in entradas]
    tabla(("Datos", "Pares encontrados", "Comparaciones"), filas)
    parrafo(f"Las comparaciones son siempre n(n−1)/2 = {fmt(n * (n - 1) // 2)}: "
            "Mejor = Promedio = Peor = Θ(n²). Lo único que cambia con los datos es la "
            "operación secundaria pares ← pares + 1 (de 0 a n(n−1)/2), que no domina.")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Para n ≥ 2: ¼·n² ≤ n(n − 1)/2 ≤ ½·n², entonces c₁ = ¼, c₂ = ½, n₀ = 2.")
    random.seed(70)
    verificar_cotas(t7, lambda n: n * n, "n²", 0.25, 0.5, 2, (2, 10, 100, 1000))
    parrafo("Conclusión: T(n) ∈ O(n²), Ω(n²) y Θ(n²).")

    seccion("¿Cómo cambia el costo al duplicar n?")
    tabla_duplicacion(t7, (100, 200, 400),
                      lambda n: round(2 * (2 * n - 1) / (n - 1), 3), "Teórico 2(2n−1)/(n−1)")
    parrafo("Crecimiento cuadrático: al duplicar n el costo se multiplica por ≈ 4.")


def analizar_caso8():
    titulo_caso(8, "Tres bucles anidados: multiplicación de matrices n × n")

    seccion("Enunciado del problema")
    parrafo("Multiplicar dos matrices cuadradas A y B de tamaño n × n con el algoritmo "
            "clásico: C[i][j] = Σ_k A[i][k]·B[k][j].")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN multiplicar(A[n][n], B[n][n])
            PARA i ← 1 HASTA n HACER
                PARA j ← 1 HASTA n HACER
                    s ← 0
                    PARA k ← 1 HASTA n HACER
                        s ← s + A[i][k] · B[k][j]
                    C[i][j] ← s
            RETORNAR C
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: la multiplicación A[i][k] · B[k][j].")
    parrafo("T(n) = Σ_{i=1..n} Σ_{j=1..n} Σ_{k=1..n} 1 = n · n · n = n³.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Bucle interno (k): n multiplicaciones.",
        "Regla del producto con el bucle j: n · n = n² multiplicaciones por fila.",
        "Regla del producto con el bucle i: n · n² = n³.",
        "Las asignaciones s ← 0 y C[i][j] ← s cuestan 2n² (término de menor orden): "
        "T(n) = n³ + 2n² → se descarta 2n² → T(n) ∈ Θ(n³).",
    ])

    seccion("Mejor, promedio y peor caso (medido con n = 20)")
    n = 20
    random.seed(8)
    ceros = [[0] * n for _ in range(n)]
    ident = [[int(i == j) for j in range(n)] for i in range(n)]
    aleat = [[random.randint(0, 9) for _ in range(n)] for _ in range(n)]
    filas = [(nombre, caso8_matrices(M, aleat)[1])
             for nombre, M in (("Matriz de ceros", ceros), ("Identidad", ident), ("Aleatoria", aleat))]
    tabla(("Matriz A", "Multiplicaciones"), filas)
    parrafo(f"Siempre n³ = {fmt(n ** 3)}: los tres bucles se recorren completos sin "
            "importar los valores. Mejor = Promedio = Peor = Θ(n³).")

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("T(n) = n³ exactamente, entonces c₁ = c₂ = 1 y n₀ = 1:")
    random.seed(80)
    verificar_cotas(t8, lambda n: n ** 3, "n³", 1, 1, 1, (1, 5, 10, 50, 100))
    parrafo("Conclusión: T(n) ∈ O(n³), Ω(n³) y Θ(n³).")

    seccion("¿Cómo cambia el costo al duplicar n?")
    tabla_duplicacion(t8, (10, 20, 40), lambda n: 8, "Teórico 2³")
    parrafo("Crecimiento cúbico: al duplicar n el costo se multiplica por 8.")


def analizar_caso9():
    titulo_caso(9, "Algoritmo recursivo: Fibonacci ingenuo")

    seccion("Enunciado del problema")
    parrafo("Calcular el n-ésimo número de Fibonacci con su definición recursiva: "
            "F(0) = 0, F(1) = 1 y F(n) = F(n − 1) + F(n − 2), sin guardar resultados "
            "intermedios.")

    seccion("Pseudocódigo")
    bloque("""
        FUNCIÓN fib(n)
            SI n ≤ 1 ENTONCES RETORNAR n
            RETORNAR fib(n − 1) + fib(n − 2)
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: cada llamada a la función.")
    parrafo("Recurrencia: T(0) = T(1) = 1 y T(n) = T(n − 1) + T(n − 2) + 1.")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Cambio de variable U(n) = T(n) + 1: U(n) = U(n − 1) + U(n − 2), con U(0) = U(1) = 2.",
        "Es la recurrencia de Fibonacci multiplicada por 2: U(n) = 2·F(n + 1).",
        "Solución exacta: T(n) = 2·F(n + 1) − 1.",
        "Fórmula de Binet: F(n) ≈ φⁿ / √5 con φ = (1 + √5)/2 ≈ 1,618 → "
        "T(n) ≈ (2φ/√5)·φⁿ − 1 ≈ 1,447·φⁿ − 1.",
        "Descartar el término menor −1 y la constante 1,447: T(n) ∈ Θ(φⁿ).",
    ])

    seccion("Mejor, promedio y peor caso")
    parrafo("El árbol de llamadas depende solo de n, no hay datos que lo poden: "
            "Mejor = Promedio = Peor = 2·F(n + 1) − 1.")
    filas = [(n, t9(n), 2 * fib(n + 1) - 1) for n in (5, 10, 15, 20)]
    tabla(("n", "Llamadas medidas", "2·F(n+1) − 1"), filas)

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Para n ≥ 1: ½·φⁿ ≤ T(n) ≤ 2·φⁿ, entonces c₁ = ½, c₂ = 2, n₀ = 1:")
    ns = (1, 2, 5, 10, 15, 20, 25)
    valores = {n: t9(n) for n in ns}
    verificar_cotas(None, lambda n: PHI ** n, "φⁿ", 0.5, 2, 1, ns, valores)
    parrafo("Cotas más gruesas que también son válidas: T(n) ≤ 2T(n − 1) + 1 → O(2ⁿ); "
            "T(n) ≥ 2T(n − 2) → Ω(√2ⁿ) = Ω(1,414ⁿ). Para n ≥ 2: √2ⁿ ≤ T(n) ≤ 2ⁿ:")
    tabla(("n", "√2ⁿ", "T(n)", "2ⁿ", "¿cumple?"),
          [(n, float(math.sqrt(2) ** n), valores[n], 2 ** n,
            math.sqrt(2) ** n <= valores[n] <= 2 ** n) for n in ns if n >= 2])
    parrafo("Conclusión: T(n) ∈ Θ(φⁿ), que está dentro de O(2ⁿ) y de Ω(√2ⁿ).")

    seccion("¿Cómo cambia el costo al crecer n?")
    filas = []
    for n in range(10, 21, 2):
        a, b = t9(n), t9(n + 1)
        filas.append((n, a, b, round(b / a, 4)))
    tabla(("n", "T(n)", "T(n+1)", "T(n+1)/T(n)"), filas)
    parrafo(f"Sumar solo 1 a n multiplica el costo por ≈ φ = {fmt(PHI, 4)}.")
    tabla_duplicacion(t9, (5, 10, 12), lambda n: round(PHI ** n, 1), "Teórico ≈ φⁿ")
    parrafo(f"Duplicar n eleva el costo al cuadrado (×φⁿ). Para n = 50 serían "
            f"{fmt_grande(2 * fib(51) - 1)} llamadas. Con programación dinámica se "
            "resolvería en Θ(n).")


def analizar_caso10():
    titulo_caso(10, "Algoritmo recursivo: generar todas las permutaciones")

    seccion("Enunciado del problema")
    parrafo("Generar todas las permutaciones de n elementos distintos: en cada nivel se "
            "elige uno de los elementos restantes y se permuta recursivamente el resto; "
            "cuando no quedan elementos se copia la permutación al resultado.")

    seccion("Pseudocódigo")
    bloque("""
        PROCEDIMIENTO permutar(actual, restantes)
            SI restantes está vacío ENTONCES
                agregar copia de actual al resultado   // copia n elementos
                RETORNAR
            PARA cada x EN restantes HACER
                actual.agregar(x)
                permutar(actual, restantes sin x)
                actual.quitar_último()
    """)

    seccion("Operación básica dominante y función de costo")
    parrafo("Operación básica: copiar un elemento a la permutación de salida.")
    parrafo("Recurrencia del número de nodos: T(n) = n·T(n − 1) + c. El árbol tiene n! "
            "hojas y cada hoja copia n elementos: T(n) = n·n! copias (más ≈ e·n! nodos "
            "internos).")

    seccion("Reglas de simplificación (paso a paso)")
    pasos([
        "Desarrollo de la recurrencia: n·(n−1)·(n−2)·…·1 = n! hojas.",
        "Regla del producto: n! hojas × n copias por hoja = n·n!.",
        "Regla de la suma con los nodos internos: n·n! + e·n! = n!·(n + e).",
        "Descartar el término menor e·n!: T(n) ∈ Θ(n·n!).",
    ])

    seccion("Mejor, promedio y peor caso")
    parrafo("Siempre se generan las n! permutaciones, sin importar el orden inicial: "
            "Mejor = Promedio = Peor = n·n!.")
    random.seed(10)
    filas = []
    for nombre, datos in (("Ascendente", [1, 2, 3, 4, 5, 6]), ("Descendente", [6, 5, 4, 3, 2, 1]),
                          ("Aleatorio", random.sample(range(1, 50), 6))):
        perms, copias = caso10_permutaciones(datos)
        filas.append((nombre, str(datos), len(perms), copias))
    tabla(("Orden", "Datos (n = 6)", "Permutaciones", "Copias"), filas)

    seccion("Cotas asintóticas O, Ω y Θ")
    parrafo("Contando copias: n·n! ≤ T(n) ≤ 2·n·n! para n ≥ 1, entonces c₁ = 1, c₂ = 2:")
    verificar_cotas(t10, lambda n: n * math.factorial(n), "n·n!", 1, 2, 1, range(1, 9))
    parrafo("Conclusión: T(n) ∈ O(n·n!), Ω(n·n!) y Θ(n·n!). Crece más rápido que "
            "cualquier exponencial cⁿ.")

    seccion("¿Cómo cambia el costo al crecer n?")
    filas = []
    for n in range(3, 8):
        a, b = t10(n), t10(n + 1)
        filas.append((n, a, b, round(b / a, 3), round((n + 1) ** 2 / n, 3)))
    tabla(("n", "T(n)", "T(n+1)", "T(n+1)/T(n)", "Teórico (n+1)²/n"), filas)
    parrafo(f"Sumar 1 a n multiplica el costo por ≈ n + 1, y duplicar n de 4 a 8 lo "
            f"multiplica por {fmt(t10(8) // t10(4))}. Con n = 12 serían "
            f"{fmt_grande(12 * math.factorial(12))} copias.")


# ===========================================================================
#                         ANÁLISIS DE RESULTADOS
# ===========================================================================
def analisis_resultados():
    print("\n" + "=" * ANCHO)
    print(" ANÁLISIS DE RESULTADOS")
    print("=" * ANCHO)
    random.seed(2026)

    # --- 1. ¿El conteo medido coincide con T(n)? ------------------------------
    pruebas = []
    pruebas += [caso1_secuencial(*l)[1] == 10 for l in [(3, 4, 5), (6, 8, 10), (7, 7, 7)]]
    pruebas += [1 <= caso2_condicional(nota)[1] <= 4 for nota in range(0, 21)]
    pruebas += [t3(n) == n for n in (10, 100, 1000)]
    pruebas += [t4(n) == n.bit_length() for n in (10, 1000, 10 ** 6, 10 ** 9)]
    pruebas += [t5(p) == t5_peor_teorico(p) for p in (101, 1009, 10007, 999983)]
    pruebas += [t6(n) == t6_teorico(n) for n in (10, 100, 1000)]
    pruebas += [t7(n) == n * (n - 1) // 2 for n in (10, 100, 500)]
    pruebas += [t8(n) == n ** 3 for n in (5, 10, 30)]
    pruebas += [t9(n) == 2 * fib(n + 1) - 1 for n in (5, 10, 20)]
    pruebas += [t10(n) == n * math.factorial(n) for n in (3, 5, 7)]

    # --- 2. Factor medido al duplicar n --------------------------------------
    p1, p2 = siguiente_primo(10 ** 6), siguiente_primo(2 * 10 ** 6)
    # (caso, estructura, mejor, promedio, peor, cota general, factor medido, factor teórico, de qué n a qué n)
    factores = [
        ("1", "Secuencial", "Θ(1)", "Θ(1)", "Θ(1)", "Θ(1)", 1.0, "1", "lados ×2"),
        ("2", "Condicional", "Θ(1)", "Θ(1)", "Θ(1)", "Θ(1)", 1.0, "1", "por nota"),
        ("3", "Bucle simple", "Θ(n)", "Θ(n)", "Θ(n)", "Θ(n)", t3(2000) / t3(1000), "2", "1000→2000"),
        ("4", "Bucle ÷2 (bits)", "Θ(log n)", "Θ(log n)", "Θ(log n)", "Θ(log n)",
         t4(2 * 10 ** 6) / t4(10 ** 6), "→ 1 (+1)", "10⁶→2·10⁶"),
        ("5", "Función hasta √n", "Θ(1)", "O(√n)", "Θ(√n)", "O(√n), Ω(1)",
         t5(p2) / t5(p1), "√2", "10⁶→2·10⁶"),
        ("6", "Bucle dependiente", "Θ(n log n)", "Θ(n log n)", "Θ(n log n)", "Θ(n log n)",
         t6(2000) / t6(1000), "≈ 2,2", "1000→2000"),
        ("7", "Anidado 2 niveles", "Θ(n²)", "Θ(n²)", "Θ(n²)", "Θ(n²)", t7(400) / t7(200), "4", "200→400"),
        ("8", "Anidado 3 niveles", "Θ(n³)", "Θ(n³)", "Θ(n³)", "Θ(n³)", t8(40) / t8(20), "8", "20→40"),
        ("9", "Rec. Fibonacci", "Θ(φⁿ)", "Θ(φⁿ)", "Θ(φⁿ)", "Θ(φⁿ)", t9(20) / t9(10), "φ¹⁰ ≈ 123", "10→20"),
        ("10", "Rec. permutaciones", "Θ(n·n!)", "Θ(n·n!)", "Θ(n·n!)", "Θ(n·n!)",
         t10(8) / t10(4), "3 360", "4→8"),
    ]

    seccion("Tabla resumen: mejor, promedio y peor caso")
    tabla(("Caso", "Estructura", "Mejor", "Promedio", "Peor", "Cota"),
          [f[:6] for f in factores])

    seccion("Tabla resumen: factor de crecimiento al duplicar n")
    tabla(("Caso", "Orden", "n", "T(2n)/T(n) medido", "Teórico"),
          [(f[0], f[5], f[8], round(f[6], 2), f[7]) for f in factores])

    seccion("Costo para n = 10, 100 y 1 000 (a 10⁸ operaciones por segundo)")
    ordenes = [
        ("Θ(1)", "1", lambda n: 10),
        ("Θ(log n)", "4", lambda n: n.bit_length()),
        ("Θ(√n)", "5", lambda n: 1 + (math.isqrt(n) - 1) // 2),
        ("Θ(n)", "3", lambda n: n),
        ("Θ(n log n)", "6", t6_teorico),
        ("Θ(n²)", "7", lambda n: n * (n - 1) // 2),
        ("Θ(n³)", "8", lambda n: n ** 3),
        ("Θ(φⁿ)", "9", lambda n: 2 * fib(n + 1) - 1),
        ("Θ(n·n!)", "10", lambda n: n * math.factorial(n)),
    ]
    parrafo("(Para el caso 5 se usa el peor caso: n primo.)")
    tabla(("Orden", "Caso", "n = 10", "n = 100", "n = 1 000", "t (n = 1 000)"),
          [(o, c, fmt_grande(T(10)), fmt_grande(T(100)), fmt_grande(T(1000)),
            fmt_tiempo(T(1000))) for o, c, T in ordenes])

    # --- 3. Datos para las observaciones -------------------------------------
    base = 1_000_000
    mods = [t5(m) for m in range(base, base + 10_000)]
    prom5 = sum(mods) / len(mods)
    peor5 = t5(999_983)
    fib50 = 2 * fib(51) - 1
    f = {fila[0]: fila[6] for fila in factores}

    seccion("Observaciones")
    obs = [
        f"El modelo matemático predice el conteo real: {sum(pruebas)} de {len(pruebas)} "
        "verificaciones dieron exactamente el valor de T(n) deducido (o quedaron dentro "
        "del rango previsto, en el caso 2). Las cotas O, Ω y Θ con sus constantes "
        "c₁, c₂ y n₀ se cumplieron en todas las filas medidas.",

        f"Al duplicar n, cada orden se comporta como dice la teoría: lineal ×{fmt(f['3'])}, "
        f"n·log n ×{fmt(f['6'])}, cuadrático ×{fmt(f['7'])}, cúbico ×{fmt(f['8'])}, "
        f"√n ×{fmt(f['5'])} y logarítmico ×{fmt(f['4'])} (solo una vuelta más). En los "
        f"recursivos el salto es mucho mayor: Fibonacci ×{fmt(f['9'], 1)} (de n = 10 a 20) "
        f"y permutaciones ×{fmt(f['10'], 0)} (de n = 4 a 8).",

        f"Solo los casos 2 y 5 tienen mejor, promedio y peor caso distintos, porque son "
        f"los únicos con decisiones que cortan el trabajo antes. En el caso 5, cerca de "
        f"n = 10⁶ el mejor caso hace 1 módulo, el peor {fmt(peor5)} y el promedio medido "
        f"{fmt(prom5)}: el promedio queda mucho más cerca del mejor que del peor, porque "
        "casi todos los compuestos tienen un divisor pequeño. Por eso el caso 5 no tiene "
        "una Θ única: se describe con O(√n) y Ω(1).",

        "En el caso 7 la cantidad de pares encontrados va de 0 a n(n−1)/2 según los datos, "
        "pero las comparaciones son siempre las mismas. Elegir bien la operación básica "
        "importa: la que domina es la comparación, no el incremento del contador.",

        "En los polinomiales lo que decide es el exponente, no las constantes: con "
        f"n = 1 000 el caso cúbico ya necesita {fmt_tiempo(1000 ** 3)} a 10⁸ op/s, "
        f"mientras el lineal tarda {fmt_tiempo(1000)}. El logarítmico pasa de "
        f"{t4(10 ** 6)} a {t4(10 ** 9)} vueltas cuando n se multiplica por 1 000.",

        f"Los recursivos exponenciales y factoriales solo son prácticos para n muy "
        f"pequeños: Fibonacci con n = 50 haría {fmt_grande(fib50)} llamadas "
        f"(≈ {fmt_tiempo(fib50)} a 10⁸ op/s) y las permutaciones de 1 000 elementos no "
        "terminarían nunca. Para estos problemas hay que cambiar de estrategia "
        "(programación dinámica para Fibonacci, o no generar todas las permutaciones).",
    ]
    for i, o in enumerate(obs, 1):
        print(textwrap.fill(o, ANCHO, initial_indent=f"   {i}. ", subsequent_indent="      "))
        print()


CASOS = {1: analizar_caso1, 2: analizar_caso2, 3: analizar_caso3, 4: analizar_caso4,
         5: analizar_caso5, 6: analizar_caso6, 7: analizar_caso7, 8: analizar_caso8,
         9: analizar_caso9, 10: analizar_caso10}


def ejecutar_caso(numero):
    random.seed(2026)
    CASOS[numero]()


def main():
    print("=" * ANCHO)
    print(" PARTE 1 - ANÁLISIS MATEMÁTICO DE LA COMPLEJIDAD ALGORÍTMICA")
    print(" 10 casos: enunciado, T(n), simplificación, casos, cotas y crecimiento")
    print("=" * ANCHO)
    for numero in CASOS:
        ejecutar_caso(numero)
    analisis_resultados()


if __name__ == "__main__":
    main()
