"""
PARTE 2 - Implementación de algoritmos de búsqueda
Curso: Análisis de Algoritmos y Estrategias de Programación (UPN)

Algoritmos implementados (cada uno devuelve: índice encontrado o -1, y el
número de comparaciones con la clave):

  1. Búsqueda lineal                 -> lista cualquiera (ordenada o no)
  2. Búsqueda lineal acotada         -> lista ORDENADA; se detiene apenas el
                                        elemento actual supera a la clave
                                        (la búsqueda queda acotada por el valor)
                                        y además admite un rango [ini, fin].
  3. Búsqueda binaria iterativa      -> lista ORDENADA
  4. Búsqueda binaria recursiva      -> lista ORDENADA

Complejidades:
                         Mejor   Promedio   Peor        Espacio
  Lineal                 Θ(1)    Θ(n)       Θ(n)        O(1)
  Lineal acotada         Θ(1)    Θ(n)       Θ(n)        O(1)   (falla antes si no existe)
  Binaria iterativa      Θ(1)    Θ(log n)   Θ(log n)    O(1)
  Binaria recursiva      Θ(1)    Θ(log n)   Θ(log n)    O(log n) (pila de llamadas)
"""

import random


def busqueda_lineal(lista, clave):
    """Recorre la lista de izquierda a derecha hasta encontrar la clave."""
    comparaciones = 0
    for i in range(len(lista)):
        comparaciones += 1
        if lista[i] == clave:          # comparación con la clave
            return i, comparaciones
    return -1, comparaciones           # recorrió los n elementos sin éxito


def busqueda_lineal_acotada(lista, clave, ini=0, fin=None):
    """
    Búsqueda lineal sobre una lista ORDENADA ascendentemente, limitada al
    rango [ini, fin]. Como los datos están ordenados, si lista[i] > clave
    ya no puede aparecer más adelante y se corta la búsqueda (cota por valor).
    """
    if fin is None:
        fin = len(lista) - 1
    comparaciones = 0
    i = ini
    while i <= fin:
        comparaciones += 1
        if lista[i] == clave:
            return i, comparaciones
        comparaciones += 1
        if lista[i] > clave:           # se pasó: la clave no existe
            return -1, comparaciones
        i += 1
    return -1, comparaciones


def busqueda_binaria_iterativa(lista, clave):
    """Divide a la mitad el intervalo [izq, der] en cada iteración."""
    izq, der = 0, len(lista) - 1
    comparaciones = 0
    while izq <= der:
        medio = (izq + der) // 2
        comparaciones += 1
        if lista[medio] == clave:
            return medio, comparaciones
        comparaciones += 1
        if clave < lista[medio]:
            der = medio - 1            # descartar la mitad derecha
        else:
            izq = medio + 1            # descartar la mitad izquierda
    return -1, comparaciones


def busqueda_binaria_recursiva(lista, clave, izq=0, der=None, comparaciones=0):
    """
    Versión recursiva: T(n) = T(n/2) + c  ->  Θ(log n) por el Teorema Maestro
    (a=1, b=2, f(n)=c, caso 2).
    """
    if der is None:
        der = len(lista) - 1
    if izq > der:                      # caso base: intervalo vacío
        return -1, comparaciones
    medio = (izq + der) // 2
    comparaciones += 1
    if lista[medio] == clave:          # caso base: encontrado
        return medio, comparaciones
    comparaciones += 1
    if clave < lista[medio]:
        return busqueda_binaria_recursiva(lista, clave, izq, medio - 1, comparaciones)
    return busqueda_binaria_recursiva(lista, clave, medio + 1, der, comparaciones)


ALGORITMOS = [
    ("Búsqueda lineal", busqueda_lineal, False),
    ("Búsqueda lineal acotada", busqueda_lineal_acotada, True),
    ("Búsqueda binaria iterativa", busqueda_binaria_iterativa, True),
    ("Búsqueda binaria recursiva", busqueda_binaria_recursiva, True),
]


def pruebas():
    random.seed(7)
    # Datos: 20 números pares distintos -> los impares NUNCA existen
    ordenada = sorted(random.sample(range(0, 200, 2), 20))
    desordenada = ordenada[:]
    random.shuffle(desordenada)

    print("=" * 74)
    print(" PARTE 2 - PRUEBAS DE BÚSQUEDA")
    print("=" * 74)
    print("Lista desordenada (para lineal):", desordenada)
    print("Lista ordenada   (para el resto):", ordenada)

    claves = [
        (desordenada[0], "existe - 1.er elemento de la desordenada (mejor caso lineal)"),
        (ordenada[0], "existe - 1.er elemento de la ordenada (mejor caso lineal acotada)"),
        (ordenada[len(ordenada) // 2 - 1], "existe - posición central (mejor caso binaria)"),
        (ordenada[-1], "existe - último elemento de la ordenada"),
        (ordenada[5] + 1, "NO existe - valor intermedio (impar)"),
        (-5, "NO existe - menor que todos"),
        (999, "NO existe - mayor que todos (peor caso)"),
    ]

    for clave, desc in claves:
        print(f"\nClave = {clave}  ({desc})")
        for nombre, f, requiere_orden in ALGORITMOS:
            datos = ordenada if requiere_orden else desordenada
            idx, comps = f(datos, clave)
            # Validación independiente del resultado
            ok = (idx == -1 and clave not in datos) or (idx != -1 and datos[idx] == clave)
            estado = f"índice {idx:>2}" if idx != -1 else "no encontrado"
            print(f"   {nombre:<28} -> {estado:<14} comparaciones={comps:>3}  "
                  f"{'✔ correcto' if ok else '✘ ERROR'}")

    # Búsqueda acotada a un rango
    idx, comps = busqueda_lineal_acotada(ordenada, ordenada[12], ini=10, fin=15)
    print(f"\nLineal acotada en el rango [10, 15] buscando {ordenada[12]}: "
          f"índice {idx}, comparaciones={comps}")

    # Por qué la binaria exige orden
    clave = desordenada[3]
    idx, _ = busqueda_binaria_iterativa(desordenada, clave)
    print(f"\nAdvertencia: binaria sobre la lista DESORDENADA buscando {clave} "
          f"(que sí existe) -> índice {idx}. "
          f"{'Lo encontró por casualidad.' if idx != -1 else 'Falla: la binaria requiere datos ordenados.'}")


if __name__ == "__main__":
    pruebas()
