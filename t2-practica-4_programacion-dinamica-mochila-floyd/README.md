# Evaluación T2 – Práctica 4: programación dinámica

Curso: Análisis de Algoritmos y Estrategias de Programación (UPN).

| Archivo | Problema | Tabla auxiliar |
|---|---|---|
| `mochila.py` | Mochila 0/1: dp[i][w] = mayor valor con los primeros i objetos y capacidad w | Matriz (n + 1) × (W + 1) |
| `floyd.py` | Algoritmo de Floyd: caminos mínimos entre todos los pares de nodos | Matrices D_0 … D_n y matriz `siguiente` para reconstruir los caminos |

Cada programa resuelve dos casos de prueba. La mochila se compara con fuerza bruta (2^n
subconjuntos) y con el método voraz por valor/peso. Floyd incluye un grafo con pesos negativos
y detecta ciclos negativos.

## Ejecución

Solo usa la biblioteca estándar.

```bash
python mochila.py
python floyd.py
```

Las salidas completas están en `evidencias/mochila_salida.txt` y `evidencias/floyd_salida.txt`.
