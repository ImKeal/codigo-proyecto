"""
Práctica 3 - Salto del Caballo (recorrido del caballo) con backtracking e interfaz gráfica.

El caballo debe visitar las N×N casillas del tablero una sola vez. El backtracking coloca
el caballo en una casilla libre alcanzable, sigue con el siguiente salto y, si llega a una
casilla sin salidas antes de completar el tablero, deshace el salto (retroceso) y prueba
el siguiente. Opcionalmente los candidatos se ordenan con la regla de Warnsdorff (primero la
casilla con menos salidas libres), que poda casi todo el árbol de búsqueda.

    python salto_caballo.py                         interfaz gráfica (clic = casilla inicial)
    python salto_caballo.py --consola               tabla de resultados
    python salto_caballo.py --evidencia evidencias  capturas automáticas para el informe
"""
import csv
import os
import sys
import time
import tkinter as tk
from tkinter import ttk

SALTOS = [(2, 1), (1, 2), (-1, 2), (-2, 1), (-2, -1), (-1, -2), (1, -2), (2, -1)]


# ───────────────────────────── algoritmo ─────────────────────────────
def recorrido_caballo(n, inicio=(0, 0), warnsdorff=True):
    """Devuelve (encontrado, tablero con el orden de visita, camino, estadísticas)."""
    tablero = [[0] * n for _ in range(n)]
    f0, c0 = inicio
    tablero[f0][c0] = 1
    camino = [inicio]
    stats = {"nodos": 1, "retrocesos": 0}

    def libres(f, c):
        return [(f + df, c + dc) for df, dc in SALTOS
                if 0 <= f + df < n and 0 <= c + dc < n and tablero[f + df][c + dc] == 0]

    def buscar(f, c, paso):
        if paso == n * n:
            return True                                    # se visitaron todas las casillas
        candidatos = libres(f, c)
        if warnsdorff:
            candidatos.sort(key=lambda p: len(libres(*p)))  # primero la de menos salidas
        for nf, nc in candidatos:
            tablero[nf][nc] = paso + 1                     # avanzar
            camino.append((nf, nc))
            stats["nodos"] += 1
            if buscar(nf, nc, paso + 1):
                return True
            tablero[nf][nc] = 0                            # retroceder
            camino.pop()
            stats["retrocesos"] += 1
        return False

    encontrado = buscar(f0, c0, 1)
    return encontrado, tablero, camino, stats


def es_recorrido_valido(n, camino):
    if len(camino) != n * n or len(set(camino)) != n * n:
        return False
    return all((abs(a[0] - b[0]), abs(a[1] - b[1])) in ((1, 2), (2, 1)) for a, b in zip(camino, camino[1:]))


CASOS = [(4, (0, 0), False), (5, (0, 0), False), (5, (0, 0), True), (6, (0, 0), False),
         (6, (0, 0), True), (8, (0, 0), True), (8, (3, 4), True)]


def tabla_resultados():
    filas = []
    for n, inicio, heur in CASOS:
        t0 = time.perf_counter()
        ok, _, camino, st = recorrido_caballo(n, inicio, heur)
        ms = (time.perf_counter() - t0) * 1000
        filas.append({"n": n, "inicio": f"({inicio[0]},{inicio[1]})", "warnsdorff": heur, "encontrado": ok,
                      "valido": es_recorrido_valido(n, camino) if ok else False, "nodos": st["nodos"],
                      "retrocesos": st["retrocesos"], "tiempo_ms": round(ms, 2)})
    return filas


# ───────────────────────────── interfaz ─────────────────────────────
class CaballoApp(tk.Tk):
    TAM = 440

    def __init__(self):
        super().__init__()
        self.title("Salto del Caballo – Backtracking")
        self.configure(bg="#f4f6f8")
        self.n = tk.IntVar(value=5)
        self.heuristica = tk.BooleanVar(value=True)
        self.velocidad = tk.IntVar(value=250)
        self.inicio = (0, 0)
        self.animando = False

        barra = ttk.Frame(self, padding=8)
        barra.pack(fill="x")
        ttk.Label(barra, text="Tablero N×N:").pack(side="left")
        ttk.Spinbox(barra, from_=3, to=8, width=4, textvariable=self.n, command=self.reiniciar).pack(side="left", padx=4)
        ttk.Checkbutton(barra, text="Heurística de Warnsdorff", variable=self.heuristica,
                        command=self.reiniciar).pack(side="left", padx=6)
        ttk.Button(barra, text="Resolver", command=self.resolver).pack(side="left", padx=4)
        ttk.Button(barra, text="Reiniciar", command=self.reiniciar).pack(side="left", padx=4)
        ttk.Label(barra, text="  Velocidad (ms):").pack(side="left")
        ttk.Scale(barra, from_=20, to=800, variable=self.velocidad, length=120).pack(side="left")

        cuerpo = ttk.Frame(self, padding=(8, 0, 8, 8))
        cuerpo.pack(fill="both", expand=True)
        self.lienzo = tk.Canvas(cuerpo, width=self.TAM, height=self.TAM, bg="white", highlightthickness=0)
        self.lienzo.pack(side="left")
        self.lienzo.bind("<Button-1>", self.elegir_inicio)
        panel = ttk.LabelFrame(cuerpo, text="Resultado", padding=10)
        panel.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.info = ttk.Label(panel, justify="left", width=30)
        self.info.pack(anchor="w")
        self.estado = ttk.Label(self, padding=(8, 0, 8, 8), foreground="#1b1f24")
        self.estado.pack(fill="x")
        self.reiniciar()

    def reiniciar(self):
        self.animando = False
        n = self.n.get()
        if not (0 <= self.inicio[0] < n and 0 <= self.inicio[1] < n):
            self.inicio = (0, 0)
        self.resultado, self.mostrados, self.ms = None, 1, 0
        self.estado.config(text="Haga clic en una casilla para elegir el inicio y pulse «Resolver».")
        self.dibujar()

    def elegir_inicio(self, evento):
        lado = self.TAM / self.n.get()
        f, c = int(evento.y // lado), int(evento.x // lado)
        if 0 <= f < self.n.get() and 0 <= c < self.n.get():
            self.inicio = (f, c)
            self.reiniciar()

    def calcular(self):
        if self.resultado is None:
            if self.n.get() >= 7 and not self.heuristica.get():
                self.estado.config(text="Sin heurística, un tablero de 7×7 u 8×8 puede tardar horas: active Warnsdorff.")
                return False
            t0 = time.perf_counter()
            self.resultado = recorrido_caballo(self.n.get(), self.inicio, self.heuristica.get())
            self.ms = (time.perf_counter() - t0) * 1000
        return True

    def resolver(self):
        if not self.calcular():
            return
        if not self.resultado[0]:
            self.estado.config(text=f"No existe recorrido desde {self.inicio}: el backtracking agotó todas las opciones.")
            self.dibujar()
            return
        self.animando = True
        self.animar()

    def animar(self):
        camino = self.resultado[2]
        if self.animando and self.mostrados < len(camino):
            self.mostrados += 1
            self.estado.config(text=f"Salto {self.mostrados - 1}: casilla {camino[self.mostrados - 1]}.")
            self.dibujar()
            self.after(self.velocidad.get(), self.animar)
        elif self.mostrados == len(camino):
            self.animando = False
            self.estado.config(text=f"Recorrido completo: {len(camino)} casillas visitadas una sola vez.")
            self.dibujar()

    def dibujar(self):
        c, n = self.lienzo, self.n.get()
        c.delete("all")
        lado = self.TAM / n
        for f in range(n):
            for k in range(n):
                color = "#f0d9b5" if (f + k) % 2 == 0 else "#b58863"
                c.create_rectangle(k * lado, f * lado, (k + 1) * lado, (f + 1) * lado, fill=color, outline="")
        centro = lambda p: (p[1] * lado + lado / 2, p[0] * lado + lado / 2)
        camino = self.resultado[2][:self.mostrados] if self.resultado and self.resultado[0] else [self.inicio]
        for a, b in zip(camino, camino[1:]):
            c.create_line(*centro(a), *centro(b), fill="#1f6feb", width=2)
        for i, p in enumerate(camino):
            x, y = centro(p)
            if i == len(camino) - 1:
                c.create_oval(x - lado * .38, y - lado * .38, x + lado * .38, y + lado * .38, fill="#1f6feb", outline="")
                c.create_text(x, y, text="♞", font=("Helvetica", int(lado * .45)), fill="white")
            else:
                c.create_oval(x - lado * .26, y - lado * .26, x + lado * .26, y + lado * .26, fill="white", outline="#1f6feb")
                c.create_text(x, y, text=str(i + 1), font=("Helvetica", int(lado * .22), "bold"), fill="#1b1f24")
        texto = [f"Tablero: {n}×{n} ({n * n} casillas)", f"Inicio: fila {self.inicio[0]}, columna {self.inicio[1]}",
                 f"Heurística de Warnsdorff: {'sí' if self.heuristica.get() else 'no'}",
                 f"Casillas visitadas: {len(camino)} / {n * n}"]
        if self.resultado:
            st = self.resultado[3]
            texto += ["", f"Nodos explorados: {st['nodos']:,}".replace(",", " "),
                      f"Retrocesos: {st['retrocesos']:,}".replace(",", " "), f"Tiempo de búsqueda: {self.ms:.1f} ms",
                      f"¿Existe recorrido?: {'sí' if self.resultado[0] else 'no'}"]
        self.info.config(text="\n".join(texto))


# ───────────────────────────── evidencias ─────────────────────────────
def evidencia(app, carpeta):
    from captura import capturar_ventana
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, "p3_caballo_resultados.csv"), "w", newline="", encoding="utf-8") as f:
        filas = tabla_resultados()
        escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)

    def foto(nombre):
        app.update()
        capturar_ventana(app, os.path.join(carpeta, nombre + ".png"))

    def preparar(n, heur, inicio=(0, 0)):
        app.n.set(n)
        app.heuristica.set(heur)
        app.inicio = inicio
        app.reiniciar()

    def mostrar(hasta=None):
        app.calcular()
        if app.resultado[0]:
            app.mostrados = hasta or len(app.resultado[2])
            app.estado.config(text=f"Recorrido completo: {app.mostrados} casillas visitadas una sola vez."
                              if app.mostrados == len(app.resultado[2]) else f"Salto {app.mostrados - 1} de {n2()}.")
        else:
            app.estado.config(text=f"No existe recorrido desde {app.inicio}: el backtracking agotó todas las opciones.")
        app.dibujar()

    n2 = lambda: app.n.get() ** 2 - 1
    pasos = [(lambda: preparar(5, False), "p3_caballo_01_inicial_5x5"),
             (lambda: mostrar(12), "p3_caballo_02_salto11_5x5"),
             (lambda: mostrar(), "p3_caballo_03_resuelto_5x5_sin_heuristica"),
             (lambda: (preparar(8, True), mostrar()), "p3_caballo_04_resuelto_8x8_warnsdorff"),
             (lambda: (preparar(4, False), mostrar()), "p3_caballo_05_sin_recorrido_4x4")]

    def siguiente(i=0):
        if i == len(pasos):
            return app.destroy()
        pasos[i][0]()
        app.after(500, lambda: (foto(pasos[i][1]), siguiente(i + 1)))
    app.after(800, siguiente)


if __name__ == "__main__":
    if "--consola" in sys.argv:
        print(f"{'N':>2} {'inicio':>7} {'Warnsd.':>8} {'existe':>7} {'nodos':>11} {'retrocesos':>11} {'ms':>9}")
        for fila in tabla_resultados():
            print(f"{fila['n']:>2} {fila['inicio']:>7} {str(fila['warnsdorff']):>8} {str(fila['encontrado']):>7} "
                  f"{fila['nodos']:>11,} {fila['retrocesos']:>11,} {fila['tiempo_ms']:>9.1f}")
    else:
        aplicacion = CaballoApp()
        if len(sys.argv) > 2 and sys.argv[1] == "--evidencia":
            evidencia(aplicacion, sys.argv[2])
        aplicacion.mainloop()
