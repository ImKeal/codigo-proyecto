# Práctica de campo – Semana 5: Programación Dinámica con Tkinter

Curso: Análisis de Algoritmos y Estrategias de Programación (UPN).
Sistema **SmartOptimizer S.A.C.**: una aplicación Tkinter con tres módulos de optimización.

| Módulo | Casuística | Respuesta con los datos del enunciado |
|---|---|---|
| Rutas | 01 · Costo mínimo de desplazamiento (0 → 10, pasos 1/2/3 a S/ 10/18/25) | S/ 85 · ruta 0 → 3 → 6 → 9 → 10 |
| Certificación | 02 · Formas de llegar al nivel 8 con saltos de 1, 2 o 3 | 81 formas · f(n) = f(n-1) + f(n-2) + f(n-3) |
| Proyectos | 03 · Selección sin proyectos consecutivos (P1..P8) | S/ 22,000 · P1, P3, P5, P7 |

## Ejecución

Requiere Python 3.10+ con Tkinter (incluido en el instalador de python.org).

```bash
python smartoptimizer/app.py              # aplicación gráfica
python smartoptimizer/algoritmos_dp.py    # las tres casuísticas en consola
python verificar.py                       # compara la DP con fuerza bruta (800 casos)
```

Opcional (solo macOS, para regenerar las capturas): `pip install -r requirements.txt` y
`python smartoptimizer/app.py --evidencia evidencias`.
`python informe/generar_informe.py` vuelve a armar el Word y el PDF del informe.
