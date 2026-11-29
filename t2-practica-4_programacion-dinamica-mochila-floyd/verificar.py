"""
Verificación automática de la Práctica 4.

  * Mochila: compara la programación dinámica con la fuerza bruta en 300 casos aleatorios.
  * Floyd: compara cada fila de la matriz final con Bellman-Ford desde ese origen en 200 grafos.

    python verificar.py
"""
import random

from floyd import INF, floyd
from mochila import fuerza_bruta, mochila


def bellman_ford(n, aristas, origen):
    d = [INF] * n
    d[origen] = 0
    for _ in range(n - 1):
        for a, b, w in aristas:
            if d[int(a)] + w < d[int(b)]:
                d[int(b)] = d[int(a)] + w
    return d


def main():
    random.seed(7)
    for _ in range(300):
        n, capacidad = random.randint(1, 8), random.randint(0, 20)
        objetos = [(f"o{i}", random.randint(1, 10), random.randint(1, 50)) for i in range(n)]
        r = mochila(objetos, capacidad)
        assert r["valor"] == fuerza_bruta(objetos, capacidad)
        assert r["peso"] <= capacidad and sum(o[2] for o in r["elegidos"]) == r["valor"]
    for _ in range(200):
        n = random.randint(2, 7)
        nodos = [str(i) for i in range(n)]
        aristas = [(a, b, random.randint(1, 20)) for a in nodos for b in nodos if a != b and random.random() < 0.4]
        r = floyd(nodos, aristas)
        for origen in range(n):
            assert r["D"][origen] == bellman_ford(n, aristas, origen)
    print("Verificación correcta: 300 mochilas contra fuerza bruta y 200 grafos contra Bellman-Ford.")


if __name__ == "__main__":
    main()
