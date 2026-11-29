"""
Práctica 4 - Algoritmo de Floyd (Floyd-Warshall) con programación dinámica.

  Estado:       D_k[i][j] = distancia mínima de i a j usando solo los nodos 1..k como intermedios
  Caso base:    D_0[i][j] = peso de la arista i -> j (0 si i = j, ∞ si no hay arista)
  Recurrencia:  D_k[i][j] = min(D_{k-1}[i][j], D_{k-1}[i][k] + D_{k-1}[k][j])
  Respuesta:    D_n. La matriz "siguiente" guarda el primer salto para reconstruir los caminos.
  Si al final algún D[i][i] < 0, el grafo tiene un ciclo negativo.

    python floyd.py      -> resuelve los casos de prueba y muestra las matrices D_0 ... D_n
"""
import math

INF = math.inf


def floyd(nodos, aristas):
    """aristas: lista de (origen, destino, peso). Devuelve cada D_k y la matriz 'siguiente'."""
    n = len(nodos)
    idx = {v: i for i, v in enumerate(nodos)}
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    siguiente = [[j if i == j else None for j in range(n)] for i in range(n)]
    for u, v, w in aristas:
        D[idx[u]][idx[v]] = w
        siguiente[idx[u]][idx[v]] = idx[v]
    pasos = [[fila[:] for fila in D]]                          # D_0
    for k in range(n):                                         # k = nodo intermedio permitido
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:         # pasar por k mejora el camino i -> j
                    D[i][j] = D[i][k] + D[k][j]
                    siguiente[i][j] = siguiente[i][k]
        pasos.append([fila[:] for fila in D])                  # D_k reutiliza D_{k-1}
    ciclo_negativo = any(D[i][i] < 0 for i in range(n))
    return {"D": D, "pasos": pasos, "siguiente": siguiente, "ciclo_negativo": ciclo_negativo}


def camino(nodos, siguiente, origen, destino):
    i, j = nodos.index(origen), nodos.index(destino)
    if siguiente[i][j] is None:
        return []
    ruta = [i]
    while i != j:
        i = siguiente[i][j]
        ruta.append(i)
    return [nodos[k] for k in ruta]


def fmt(x):
    return "∞" if x == INF else (str(int(x)) if float(x).is_integer() else f"{x:.1f}")


def imprimir_matriz(nombre, nodos, M, ancho=8):
    print(f"\n{nombre}")
    print(" " * 11 + "".join(f"{v[:ancho - 1]:>{ancho}}" for v in nodos))
    for v, fila in zip(nodos, M):
        print(f"{v[:10]:<11}" + "".join(f"{fmt(x):>{ancho}}" for x in fila))


CASOS = [
    ("Caso 1 - Red vial entre cinco ciudades del norte (km aproximados)",
     ["Trujillo", "Chiclayo", "Cajamarca", "Chimbote", "Huaraz"],
     [("Trujillo", "Chiclayo", 210), ("Chiclayo", "Trujillo", 210), ("Trujillo", "Cajamarca", 300),
      ("Cajamarca", "Trujillo", 300), ("Chiclayo", "Cajamarca", 260), ("Cajamarca", "Chiclayo", 260),
      ("Trujillo", "Chimbote", 130), ("Chimbote", "Trujillo", 130), ("Chimbote", "Huaraz", 185),
      ("Huaraz", "Chimbote", 185)],
     [("Chiclayo", "Huaraz"), ("Cajamarca", "Huaraz"), ("Huaraz", "Chiclayo")]),
    ("Caso 2 - Grafo dirigido con pesos negativos (sin ciclos negativos)",
     ["1", "2", "3", "4", "5"],
     [("1", "2", 3), ("1", "3", 8), ("1", "5", -4), ("2", "4", 1), ("2", "5", 7),
      ("3", "2", 4), ("4", "1", 2), ("4", "3", -5), ("5", "4", 6)],
     [("1", "2"), ("3", "5"), ("5", "2")]),
]


def main():
    for titulo, nodos, aristas, consultas in CASOS:
        r = floyd(nodos, aristas)
        print("=" * 64)
        print(titulo)
        print("=" * 64)
        for k, M in enumerate(r["pasos"]):
            etiqueta = "D_0 (matriz de adyacencia)" if k == 0 else f"D_{k} (intermedio permitido: {nodos[k - 1]})"
            imprimir_matriz(etiqueta, nodos, M)
        print(f"\n¿Ciclo negativo?: {'sí' if r['ciclo_negativo'] else 'no'}")
        for a, b in consultas:
            ruta = camino(nodos, r["siguiente"], a, b)
            print(f"Camino mínimo {a} -> {b}: {' -> '.join(ruta)}  (distancia {fmt(r['D'][nodos.index(a)][nodos.index(b)])})")
        print()


if __name__ == "__main__":
    main()
