"""
PARTE 3 - Implementación de algoritmos de ordenamiento
Curso: Análisis de Algoritmos y Estrategias de Programación (UPN)

Siete algoritmos implementados MANUALMENTE (no se usa sorted(), list.sort(),
heapq ni ninguna biblioteca que ordene). Cada función recibe una lista, la
ordena sobre una COPIA y devuelve:

    (lista_ordenada, comparaciones, intercambios_o_movimientos)

  Algoritmo      Mejor        Promedio     Peor         Espacio    Estable
  Intercambio    Θ(n²)        Θ(n²)        Θ(n²)        O(1)       No
  Burbuja        Θ(n)         Θ(n²)        Θ(n²)        O(1)       Sí
  Inserción      Θ(n)         Θ(n²)        Θ(n²)        O(1)       Sí
  Selección      Θ(n²)        Θ(n²)        Θ(n²)        O(1)       No
  Quicksort      Θ(n log n)   Θ(n log n)   O(n²)        O(log n)   No
  Mergesort      Θ(n log n)   Θ(n log n)   Θ(n log n)   O(n)       Sí
  Heapsort       Θ(n log n)   Θ(n log n)   Θ(n log n)   O(1)       No
"""

import random
import time
from collections import Counter


# ===========================================================================
# 1. ORDENAMIENTO POR INTERCAMBIO
#    Compara cada posición i con todas las posiciones j > i y las intercambia
#    si están en desorden. Siempre hace n(n-1)/2 comparaciones.
# ===========================================================================
def ordenamiento_intercambio(datos):
    a = list(datos)
    comps = movs = 0
    n = len(a)
    for i in range(n - 1):
        for j in range(i + 1, n):
            comps += 1
            if a[i] > a[j]:
                a[i], a[j] = a[j], a[i]
                movs += 1
    return a, comps, movs


# ===========================================================================
# 2. BURBUJA (con bandera de corte)
#    En cada pasada el mayor "sube" al final. Si en una pasada no hubo
#    intercambios, la lista ya está ordenada (mejor caso Θ(n)).
# ===========================================================================
def burbuja(datos):
    a = list(datos)
    comps = movs = 0
    n = len(a)
    for pasada in range(n - 1):
        hubo_cambio = False
        for j in range(n - 1 - pasada):
            comps += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                movs += 1
                hubo_cambio = True
        if not hubo_cambio:
            break
    return a, comps, movs


# ===========================================================================
# 3. INSERCIÓN
#    Toma el elemento i y lo inserta en su lugar dentro del prefijo ordenado
#    desplazando a la derecha los mayores. Movimientos = desplazamientos.
# ===========================================================================
def insercion(datos):
    a = list(datos)
    comps = movs = 0
    for i in range(1, len(a)):
        clave = a[i]
        j = i - 1
        while j >= 0:
            comps += 1
            if a[j] > clave:
                a[j + 1] = a[j]        # desplazamiento
                movs += 1
                j -= 1
            else:
                break
        a[j + 1] = clave
    return a, comps, movs


# ===========================================================================
# 4. SELECCIÓN
#    Busca el mínimo del sub-arreglo no ordenado y lo coloca al inicio.
#    Siempre n(n-1)/2 comparaciones, pero como máximo n-1 intercambios.
# ===========================================================================
def seleccion(datos):
    a = list(datos)
    comps = movs = 0
    n = len(a)
    for i in range(n - 1):
        minimo = i
        for j in range(i + 1, n):
            comps += 1
            if a[j] < a[minimo]:
                minimo = j
        if minimo != i:
            a[i], a[minimo] = a[minimo], a[i]
            movs += 1
    return a, comps, movs


# ===========================================================================
# 5. QUICKSORT (partición de Hoare + pivote mediana de tres)
#    - La mediana de tres evita el peor caso con datos ya ordenados.
#    - Hoare reparte bien los elementos repetidos.
#    - Se recurre sobre la parte más pequeña e itera sobre la mayor, así la
#      pila de recursión es O(log n).
# ===========================================================================
def quicksort(datos):
    a = list(datos)
    cont = {"comps": 0, "movs": 0}

    def intercambiar(i, j):
        a[i], a[j] = a[j], a[i]
        cont["movs"] += 1

    def mediana_de_tres(izq, der):
        medio = (izq + der) // 2
        cont["comps"] += 3
        if a[medio] < a[izq]:
            intercambiar(medio, izq)
        if a[der] < a[izq]:
            intercambiar(der, izq)
        if a[der] < a[medio]:
            intercambiar(der, medio)
        return a[medio]

    def particion(izq, der):
        pivote = mediana_de_tres(izq, der)
        i, j = izq - 1, der + 1
        while True:
            i += 1
            cont["comps"] += 1
            while a[i] < pivote:
                i += 1
                cont["comps"] += 1
            j -= 1
            cont["comps"] += 1
            while a[j] > pivote:
                j -= 1
                cont["comps"] += 1
            if i >= j:
                return j
            intercambiar(i, j)

    def ordenar(izq, der):
        while izq < der:
            p = particion(izq, der)
            if p - izq < der - p:
                ordenar(izq, p)        # parte pequeña: recursión
                izq = p + 1            # parte grande: iteración
            else:
                ordenar(p + 1, der)
                der = p

    ordenar(0, len(a) - 1)
    return a, cont["comps"], cont["movs"]


# ===========================================================================
# 6. MERGESORT (divide y vencerás)
#    T(n) = 2T(n/2) + n  ->  Θ(n log n). Movimientos = escrituras al mezclar.
# ===========================================================================
def mergesort(datos):
    cont = {"comps": 0, "movs": 0}

    def ordenar(v):
        if len(v) <= 1:
            return v
        medio = len(v) // 2
        izq = ordenar(v[:medio])
        der = ordenar(v[medio:])
        return mezclar(izq, der)

    def mezclar(izq, der):
        res = []
        i = j = 0
        while i < len(izq) and j < len(der):
            cont["comps"] += 1
            if izq[i] <= der[j]:       # <= mantiene la estabilidad
                res.append(izq[i]); i += 1
            else:
                res.append(der[j]); j += 1
            cont["movs"] += 1
        while i < len(izq):
            res.append(izq[i]); i += 1; cont["movs"] += 1
        while j < len(der):
            res.append(der[j]); j += 1; cont["movs"] += 1
        return res

    return ordenar(list(datos)), cont["comps"], cont["movs"]


# ===========================================================================
# 7. HEAPSORT
#    Construye un montículo de máximos (Θ(n)) y extrae n veces la raíz
#    reacomodando con "hundir" (Θ(log n) cada una)  ->  Θ(n log n).
# ===========================================================================
def heapsort(datos):
    a = list(datos)
    cont = {"comps": 0, "movs": 0}
    n = len(a)

    def hundir(i, tam):
        while True:
            mayor = i
            hi, hd = 2 * i + 1, 2 * i + 2
            if hi < tam:
                cont["comps"] += 1
                if a[hi] > a[mayor]:
                    mayor = hi
            if hd < tam:
                cont["comps"] += 1
                if a[hd] > a[mayor]:
                    mayor = hd
            if mayor == i:
                return
            a[i], a[mayor] = a[mayor], a[i]
            cont["movs"] += 1
            i = mayor

    for i in range(n // 2 - 1, -1, -1):       # construir el montículo
        hundir(i, n)
    for fin in range(n - 1, 0, -1):           # extraer el máximo
        a[0], a[fin] = a[fin], a[0]
        cont["movs"] += 1
        hundir(0, fin)
    return a, cont["comps"], cont["movs"]


ALGORITMOS = {
    "1": ("Intercambio", ordenamiento_intercambio),
    "2": ("Burbuja", burbuja),
    "3": ("Inserción", insercion),
    "4": ("Selección", seleccion),
    "5": ("Quicksort", quicksort),
    "6": ("Mergesort", mergesort),
    "7": ("Heapsort", heapsort),
}


# ===========================================================================
# GENERACIÓN DE CONJUNTOS DE DATOS
# ===========================================================================
def generar_datos(tipo, n, semilla=2026):
    rnd = random.Random(semilla)
    if tipo == "aleatorio":
        return [rnd.randint(0, 10 * n) for _ in range(n)]
    if tipo == "ascendente":
        return list(range(n))
    if tipo == "descendente":
        return list(range(n, 0, -1))
    if tipo == "repetidos":                     # pocos valores distintos
        return [rnd.randint(0, 9) for _ in range(n)]
    raise ValueError(f"Tipo de datos desconocido: {tipo}")


TIPOS = {"1": "aleatorio", "2": "ascendente", "3": "descendente", "4": "repetidos"}


# ===========================================================================
# VERIFICACIÓN (sin usar sorted): orden no decreciente + mismos elementos
# ===========================================================================
def esta_ordenada(a):
    return all(a[i] <= a[i + 1] for i in range(len(a) - 1))


def es_correcto(original, resultado):
    return esta_ordenada(resultado) and Counter(original) == Counter(resultado)


def ejecutar(nombre, funcion, datos, mostrar=True):
    inicio = time.perf_counter()
    res, comps, movs = funcion(datos)
    t = (time.perf_counter() - inicio) * 1000
    ok = es_correcto(datos, res)
    if mostrar:
        print(f"  {nombre:<12} | {t:>10.3f} ms | comps={comps:>10} | "
              f"interc/movs={movs:>10} | {'✔ correcto' if ok else '✘ INCORRECTO'}")
    return res, t, comps, movs, ok


def vista(lista, k=15):
    return str(lista) if len(lista) <= k else f"{lista[:k]} ... ({len(lista)} elementos)"


# ===========================================================================
# DEMOSTRACIÓN SIN MENÚ: los 7 algoritmos con los 4 tipos de datos
# ===========================================================================
def demostracion(n=15):
    for tipo in TIPOS.values():
        datos = generar_datos(tipo, n)
        print("\n" + "=" * 64)
        print(f" Datos {tipo}, n={n} (mismo conjunto para los 7 algoritmos)")
        print("=" * 64)
        print(f" Entrada : {vista(datos)}")
        resultados = [ejecutar(nombre, f, datos)[0] for nombre, f in ALGORITMOS.values()]
        print(f" Salida  : {vista(resultados[0])}")
        iguales = all(r == resultados[0] for r in resultados)
        print(f" Los 7 algoritmos devolvieron la misma lista: {'sí' if iguales else 'NO'}")


# ===========================================================================
# MENÚ INTERACTIVO
# ===========================================================================
def menu():
    datos = generar_datos("aleatorio", 20)
    tipo_actual = "aleatorio"
    while True:
        print("\n" + "=" * 64)
        print(" MENÚ - ALGORITMOS DE ORDENAMIENTO")
        print("=" * 64)
        print(f" Datos actuales: {tipo_actual}, n={len(datos)}")
        print(f" {vista(datos)}")
        print("-" * 64)
        for k, (nombre, _) in ALGORITMOS.items():
            print(f"  {k}. {nombre}")
        print("  8. Ejecutar TODOS con los mismos datos")
        print("  9. Generar nuevo conjunto de datos")
        print("  0. Salir")
        op = input(" Opción: ").strip()

        if op == "0":
            print(" Fin del programa.")
            break
        elif op in ALGORITMOS:
            nombre, f = ALGORITMOS[op]
            print(f"\n Entrada : {vista(datos)}")
            res, *_ = ejecutar(nombre, f, datos)
            print(f" Salida  : {vista(res)}")
        elif op == "8":
            print(f"\n Mismo conjunto de entrada ({tipo_actual}, n={len(datos)}) para todos:")
            for nombre, f in ALGORITMOS.values():
                ejecutar(nombre, f, datos)
        elif op == "9":
            print("  Tipo: 1) aleatorio  2) ascendente  3) descendente  4) con repetidos")
            t = input("  Tipo: ").strip()
            if t not in TIPOS:
                print("  Tipo inválido.")
                continue
            try:
                n = int(input("  Tamaño n: ").strip())
                if n < 1:
                    raise ValueError
            except ValueError:
                print("  Tamaño inválido.")
                continue
            tipo_actual = TIPOS[t]
            datos = generar_datos(tipo_actual, n)
        else:
            print(" Opción inválida.")


if __name__ == "__main__":
    menu()
