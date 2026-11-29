# Práctica de campo – Semana 6: algoritmos probabilistas

Curso: Análisis de Algoritmos y Estrategias de Programación (UPN).

| Archivo | Caso práctico | Algoritmo |
|---|---|---|
| `codigo/sorteo_becas.py` | 1 · Simulador de sorteo inteligente de becas | Selección aleatoria uniforme sin reemplazo |
| `codigo/detector_fraudes.py` | 2 · Detector probabilista de fraudes bancarios | Naive Bayes con probabilidades condicionales (riesgo bajo, medio o alto) |
| `codigo/montecarlo_pi.py` | 3 · Simulador de Monte Carlo para estimar π | Puntos aleatorios en el cuadrado [-1, 1] × [-1, 1] |

## Ejecución

Las tres aplicaciones usan Tkinter (incluido con Python).

```bash
python codigo/sorteo_becas.py
python codigo/detector_fraudes.py
python codigo/montecarlo_pi.py
```

El detector guarda su historial en `historial_fraudes.json` y el sorteo escribe su reporte en
`reporte_ganadores.txt`. `codigo/captura.py` solo se usa en el modo `--evidencia`, que toma las
capturas de pantalla del informe.
