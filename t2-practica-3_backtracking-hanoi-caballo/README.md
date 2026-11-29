# Evaluación T2 – Práctica 3: algoritmos de backtracking

Curso: Análisis de Algoritmos y Estrategias de Programación (UPN).

| Archivo | Problema | Interfaz |
|---|---|---|
| `torres_hanoi.py` | Torres de Hanói: backtracking con poda de estados repetidos y límite de 2^n − 1 movimientos, comparado con la solución recursiva | Tkinter: torres animadas, paso a paso y lista de movimientos |
| `salto_caballo.py` | Salto del Caballo: recorrido de las N×N casillas con backtracking, con o sin la heurística de Warnsdorff | Tkinter: tablero N×N, clic para elegir la casilla inicial y recorrido animado |

## Ejecución

Solo usa la biblioteca estándar (Tkinter).

```bash
python torres_hanoi.py              # interfaz gráfica
python torres_hanoi.py --consola    # resultados para n = 1..8
python salto_caballo.py             # interfaz gráfica
python salto_caballo.py --consola   # resultados de los casos de prueba
```

Con `--evidencia evidencias` cada programa ejecuta un escenario automático y guarda las capturas
y una tabla CSV en la carpeta `evidencias/`. En macOS la captura usa `pyobjc-framework-Cocoa`
(`captura.py`); en otros sistemas, Pillow.
