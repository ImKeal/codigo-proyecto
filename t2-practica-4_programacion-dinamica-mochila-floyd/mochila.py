"""
Práctica 4 - Problema de la Mochila 0/1 con programación dinámica (tabulación).

  Estado:       dp[i][w] = mayor valor que se logra con los primeros i objetos y capacidad w
  Caso base:    dp[0][w] = 0 (sin objetos no hay valor) y dp[i][0] = 0 (sin capacidad)
  Recurrencia:  dp[i][w] = dp[i-1][w]                                   si peso_i > w
                dp[i][w] = max(dp[i-1][w], dp[i-1][w - peso_i] + valor_i)  en otro caso
  Respuesta:    dp[n][W]; los objetos elegidos se recuperan recorriendo la tabla hacia atrás.

    python mochila.py      -> resuelve los casos de prueba y los compara con fuerza bruta y voraz
"""
from itertools import combinations


def mochila(objetos, capacidad):
    """objetos: lista de (nombre, peso, valor). Devuelve la tabla DP y la solución óptima."""
    n = len(objetos)
    dp = [[0] * (capacidad + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        _, peso, valor = objetos[i - 1]
        for w in range(capacidad + 1):
            dp[i][w] = dp[i - 1][w]                         # no llevar el objeto i
            if peso <= w and dp[i - 1][w - peso] + valor > dp[i][w]:
                dp[i][w] = dp[i - 1][w - peso] + valor      # llevarlo: reutiliza dp[i-1][w-peso]

    elegidos, w = [], capacidad                              # reconstrucción hacia atrás
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:                        # cambió el valor: se llevó el objeto i
            elegidos.append(objetos[i - 1])
            w -= objetos[i - 1][1]
    elegidos.reverse()
    return {"tabla": dp, "valor": dp[n][capacidad], "elegidos": elegidos,
            "peso": sum(o[1] for o in elegidos), "celdas": n * (capacidad + 1)}


def fuerza_bruta(objetos, capacidad):
    """Prueba los 2^n subconjuntos (solo para verificar la DP)."""
    mejor = 0
    for k in range(len(objetos) + 1):
        for sub in combinations(objetos, k):
            if sum(o[1] for o in sub) <= capacidad:
                mejor = max(mejor, sum(o[2] for o in sub))
    return mejor


def voraz_por_razon(objetos, capacidad):
    """Toma los objetos de mayor valor/peso mientras quepan (no garantiza el óptimo)."""
    total, libre = 0, capacidad
    for _, peso, valor in sorted(objetos, key=lambda o: o[2] / o[1], reverse=True):
        if peso <= libre:
            total, libre = total + valor, libre - peso
    return total


CASOS = [
    ("Caso 1 - Equipo de un técnico de soporte (capacidad 8 kg)", 8,
     [("Laptop", 3, 40), ("Cámara", 2, 25), ("Manual técnico", 4, 30), ("Tablet", 2, 35), ("Linterna", 1, 10)]),
    ("Caso 2 - Ejemplo donde el método voraz falla (capacidad 50 kg)", 50,
     [("Equipo A", 10, 60), ("Equipo B", 20, 100), ("Equipo C", 30, 120)]),
]


def imprimir_tabla(objetos, capacidad, dp):
    print(f"i  {'objeto':<20} | " + " ".join(f"{w:>4}" for w in range(capacidad + 1)))
    print("-" * (25 + 5 * (capacidad + 1)))
    for i in range(len(objetos) + 1):
        nombre = "(ninguno)" if i == 0 else f"{objetos[i - 1][0]} ({objetos[i - 1][1]}kg)"
        print(f"{i}  {nombre:<20} | " + " ".join(f"{v:>4}" for v in dp[i]))


def main():
    for titulo, capacidad, objetos in CASOS:
        r = mochila(objetos, capacidad)
        print("=" * 70)
        print(titulo)
        print("=" * 70)
        for nombre, peso, valor in objetos:
            print(f"  {nombre:<16} peso = {peso:>2} kg   valor = S/ {valor}")
        if capacidad <= 12:
            print("\nTabla dp[i][w] (filas: objetos considerados, columnas: capacidad w)")
            imprimir_tabla(objetos, capacidad, r["tabla"])
        print(f"\nValor óptimo (DP): S/ {r['valor']}  con peso {r['peso']} de {capacidad} kg")
        print("Objetos elegidos: " + ", ".join(o[0] for o in r["elegidos"]))
        print(f"Fuerza bruta (2^{len(objetos)} = {2 ** len(objetos)} subconjuntos): S/ {fuerza_bruta(objetos, capacidad)}")
        print(f"Voraz por valor/peso: S/ {voraz_por_razon(objetos, capacidad)}")
        print(f"Celdas calculadas: n x (W+1) = {r['celdas']}\n")


if __name__ == "__main__":
    main()
