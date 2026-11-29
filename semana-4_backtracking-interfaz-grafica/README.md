# Práctica de campo – Semana 4: Backtracking con interfaz gráfica

Curso: Análisis de Algoritmos y Estrategias de Programación (UPN).

| Carpeta | Problema | Librería gráfica |
|---|---|---|
| `problema1_sudoku/sudoku.py` | Sudoku 6x6 / 9x9 animado paso a paso | pygame |
| `problema2_nreinas/nreinas.py` | N-Reinas (N = 4..10) con árbol de decisiones | PySide6 |
| `problema3_laberinto/laberinto.py` | Laberinto: todos los caminos (Rat in a Maze) | pygame |
| `problema4_coloreado/coloreado.py` | Coloreado de grafos con k colores | PySide6 (QGraphicsView) |

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python problema1_sudoku/sudoku.py
python problema2_nreinas/nreinas.py
python problema3_laberinto/laberinto.py
python problema4_coloreado/coloreado.py
```

Cada programa acepta `--evidencia evidencias` para correr un escenario automático y
guardar las capturas de pantalla y una tabla CSV de resultados en la carpeta indicada.

`python verificar.py` comprueba sin interfaz que todas las soluciones cumplan las
restricciones (resultado en `evidencias/verificacion.txt`).

`python informe/generar_informe.py` vuelve a armar el informe PDF con las evidencias.
