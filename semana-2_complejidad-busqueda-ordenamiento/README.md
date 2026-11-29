# Práctica de campo – Semana 2: complejidad algorítmica, búsqueda y ordenamiento

Curso: Análisis de Algoritmos y Estrategias de Programación (UPN).

| Carpeta | Parte | Contenido |
|---|---|---|
| `parte1_complejidad/` | 1 | 10 casos con distintos órdenes de crecimiento, de Θ(1) a Θ(n·n!): T(n), simplificación, mejor/promedio/peor caso y cotas O, Ω, Θ |
| `parte2_busqueda/` | 2 | Búsqueda lineal, lineal acotada, binaria iterativa y binaria recursiva |
| `parte3_ordenamiento/` | 3 | Intercambio, burbuja, inserción, selección, quicksort, mergesort y heapsort, con menú de opciones |
| `parte4_experimentos/` | 4 | Comparación de tiempos, comparaciones e intercambios con n = 100, 1 000, 5 000 y 10 000 |

Cada parte tiene el script `.py` y un notebook `.ipynb` para ejecutarla celda por celda en Google Colab.

## Ejecución

Solo usa la biblioteca estándar de Python, salvo los gráficos de la parte 4, que usan matplotlib.

```bash
python parte1_complejidad/casos_complejidad.py
python parte2_busqueda/busquedas.py
python parte3_ordenamiento/ordenamientos.py      # menú para elegir el algoritmo
python parte4_experimentos/experimentos.py       # tablas en parte4_experimentos/resultados
```

`evidencias/parte1_salida.txt` guarda la salida completa de la parte 1.
