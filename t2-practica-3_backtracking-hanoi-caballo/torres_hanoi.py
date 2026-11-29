"""
Práctica 3 - Torres de Hanói con backtracking e interfaz gráfica (Tkinter).

Se resuelve el problema de dos formas y se comprueba que dan la misma secuencia:
  * hanoi_backtracking: búsqueda en profundidad que prueba los movimientos legales,
    deshace (retrocede) los que no llevan a la solución dentro del límite de 2^n - 1
    movimientos y poda los estados que ya se alcanzaron con menos movimientos.
  * hanoi_recursivo: la solución recursiva clásica, usada como referencia.
La interfaz anima la secuencia que encuentra el backtracking.

    python torres_hanoi.py                         interfaz gráfica
    python torres_hanoi.py --consola               tabla de resultados para n = 1..8
    python torres_hanoi.py --evidencia evidencias  capturas automáticas para el informe
"""
import csv
import os
import sys
import time
import tkinter as tk
from tkinter import ttk

TORRES = "ABC"
COLORES = ["#e4572e", "#f3a712", "#76b041", "#17bebb", "#2e86ab", "#7b2cbf", "#c1666b", "#8d6e63"]


# ───────────────────────────── algoritmos ─────────────────────────────
def hanoi_recursivo(n, origen="A", destino="C", auxiliar="B", movimientos=None):
    """Solución recursiva: mueve n-1 discos al auxiliar, el mayor al destino y los n-1 encima."""
    if movimientos is None:
        movimientos = []
    if n > 0:
        hanoi_recursivo(n - 1, origen, auxiliar, destino, movimientos)
        movimientos.append((n, origen, destino))
        hanoi_recursivo(n - 1, auxiliar, destino, origen, movimientos)
    return movimientos


def hanoi_backtracking(n):
    """Busca con backtracking una secuencia de a lo más 2^n - 1 movimientos.

    Estado: las tres torres como pilas de discos. En cada paso se prueba cada movimiento
    legal (un disco sobre otro mayor o sobre una torre vacía). Se poda si el estado ya se
    alcanzó con igual o menos movimientos; si se llega al límite sin resolver, se deshace
    el último movimiento (retroceso) y se prueba el siguiente.
    Devuelve (movimientos, estadísticas).
    """
    limite = 2 ** n - 1
    torres = [list(range(n, 0, -1)), [], []]
    meta = ((), (), tuple(range(n, 0, -1)))
    mejor = {tuple(tuple(t) for t in torres): 0}   # estado -> menor nº de movimientos
    camino = []
    stats = {"nodos": 1, "retrocesos": 0}

    def buscar(prof):
        if tuple(tuple(t) for t in torres) == meta:
            return True
        if prof == limite:
            return False
        for i in range(3):
            if not torres[i]:
                continue
            disco = torres[i][-1]
            if camino and camino[-1][0] == disco:
                continue                # mover dos veces seguidas el mismo disco nunca ayuda
            for j in range(3):
                if j == i or (torres[j] and torres[j][-1] < disco):
                    continue                    # movimiento ilegal
                torres[j].append(torres[i].pop())                   # probar el movimiento
                estado = tuple(tuple(t) for t in torres)
                if mejor.get(estado, limite + 1) > prof + 1:        # poda de estados repetidos
                    mejor[estado] = prof + 1
                    camino.append((disco, TORRES[i], TORRES[j]))
                    stats["nodos"] += 1
                    if buscar(prof + 1):
                        return True
                    camino.pop()
                    stats["retrocesos"] += 1
                torres[i].append(torres[j].pop())                   # deshacer (vuelta atrás)
        return False

    buscar(0)
    return camino, stats


def tabla_resultados(hasta=8):
    filas = []
    for n in range(1, hasta + 1):
        t0 = time.perf_counter()
        movs, st = hanoi_backtracking(n)
        ms = (time.perf_counter() - t0) * 1000
        filas.append({"n": n, "movimientos": len(movs), "minimo_2n_1": 2 ** n - 1, "nodos": st["nodos"],
                      "retrocesos": st["retrocesos"], "tiempo_ms": round(ms, 2),
                      "igual_a_recursivo": movs == hanoi_recursivo(n)})
    return filas


# ───────────────────────────── interfaz ─────────────────────────────
class HanoiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Torres de Hanói – Backtracking")
        self.configure(bg="#f4f6f8")
        self.n = tk.IntVar(value=3)
        self.velocidad = tk.IntVar(value=400)
        self.animando = False

        barra = ttk.Frame(self, padding=8)
        barra.pack(fill="x")
        ttk.Label(barra, text="Discos:").pack(side="left")
        ttk.Spinbox(barra, from_=1, to=8, width=4, textvariable=self.n, command=self.reiniciar).pack(side="left", padx=4)
        ttk.Button(barra, text="Resolver", command=self.resolver).pack(side="left", padx=4)
        ttk.Button(barra, text="Paso a paso", command=self.paso).pack(side="left", padx=4)
        ttk.Button(barra, text="Reiniciar", command=self.reiniciar).pack(side="left", padx=4)
        ttk.Label(barra, text="  Velocidad (ms):").pack(side="left")
        ttk.Scale(barra, from_=50, to=1000, variable=self.velocidad, length=140).pack(side="left")

        cuerpo = ttk.Frame(self, padding=(8, 0, 8, 8))
        cuerpo.pack(fill="both", expand=True)
        self.lienzo = tk.Canvas(cuerpo, width=620, height=300, bg="white", highlightthickness=1,
                                highlightbackground="#c9d1d9")
        self.lienzo.pack(side="left")
        panel = ttk.LabelFrame(cuerpo, text="Resultado", padding=8)
        panel.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.info = ttk.Label(panel, justify="left", width=30)
        self.info.pack(anchor="w")
        ttk.Label(panel, text="Movimientos:").pack(anchor="w", pady=(8, 0))
        self.lista = tk.Listbox(panel, height=11, width=30, font=("Menlo", 11), fg="#1b1f24", bg="white")
        self.lista.pack(fill="both", expand=True)
        self.estado = ttk.Label(self, padding=(8, 0, 8, 8), foreground="#1b1f24")
        self.estado.pack(fill="x")
        self.reiniciar()

    def reiniciar(self):
        self.animando = False
        n = self.n.get()
        self.torres = [list(range(n, 0, -1)), [], []]
        self.movimientos, self.stats, self.ms, self.hechos = None, None, 0, 0
        self.lista.delete(0, "end")
        self.estado.config(text=f"{n} discos en la torre A. Pulse «Resolver» o «Paso a paso».")
        self.dibujar()

    def calcular(self):
        if self.movimientos is None:
            t0 = time.perf_counter()
            self.movimientos, self.stats = hanoi_backtracking(self.n.get())
            self.ms = (time.perf_counter() - t0) * 1000

    def paso(self):
        self.calcular()
        if self.hechos >= len(self.movimientos):
            return False
        disco, desde, hacia = self.movimientos[self.hechos]
        self.torres[TORRES.index(hacia)].append(self.torres[TORRES.index(desde)].pop())
        self.hechos += 1
        self.lista.insert("end", f"{self.hechos:>3}. Disco {disco}: {desde} → {hacia}")
        self.lista.see("end")
        if self.hechos == len(self.movimientos):
            self.estado.config(text=f"Resuelto en {self.hechos} movimientos (mínimo 2^n − 1 = {2 ** self.n.get() - 1}).")
        else:
            self.estado.config(text=f"Movimiento {self.hechos}: disco {disco} de {desde} a {hacia}.")
        self.dibujar()
        return True

    def resolver(self):
        self.calcular()
        self.animando = True
        self.animar()

    def animar(self):
        if self.animando and self.paso():
            self.after(self.velocidad.get(), self.animar)
        else:
            self.animando = False

    def dibujar(self):
        c, n = self.lienzo, self.n.get()
        c.delete("all")
        base_y, ancho_max, alto = 260, 170, min(26, 180 // max(n, 1))
        c.create_rectangle(20, base_y, 600, base_y + 12, fill="#5d4037", outline="")
        for t in range(3):
            x = 110 + t * 200
            c.create_rectangle(x - 5, 50, x + 5, base_y, fill="#8d6e63", outline="")
            c.create_text(x, base_y + 28, text=TORRES[t], font=("Helvetica", 14, "bold"), fill="#1b1f24")
            for k, disco in enumerate(self.torres[t]):
                w = 30 + (ancho_max - 30) * disco / n
                y = base_y - (k + 1) * alto
                c.create_rectangle(x - w / 2, y, x + w / 2, y + alto - 2, fill=COLORES[(disco - 1) % 8], outline="#1b1f24")
                c.create_text(x, y + alto / 2 - 1, text=str(disco), font=("Helvetica", 11, "bold"), fill="white")
        total = 2 ** n - 1
        texto = [f"Discos: {n}", f"Movimientos: {self.hechos} / {total}", f"Mínimo teórico 2^n − 1: {total}"]
        if self.stats:
            texto += [f"Nodos explorados: {self.stats['nodos']}", f"Retrocesos: {self.stats['retrocesos']}",
                      f"Tiempo de búsqueda: {self.ms:.2f} ms"]
        self.info.config(text="\n".join(texto))


# ───────────────────────────── evidencias ─────────────────────────────
def evidencia(app, carpeta):
    from captura import capturar_ventana
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, "p3_hanoi_resultados.csv"), "w", newline="", encoding="utf-8") as f:
        filas = tabla_resultados()
        escritor = csv.DictWriter(f, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)

    def foto(nombre):
        app.update()
        capturar_ventana(app, os.path.join(carpeta, nombre + ".png"))

    def todos():
        while app.paso():
            pass

    def con_n(n):
        app.n.set(n)
        app.reiniciar()

    pasos = [(lambda: con_n(3), "p3_hanoi_01_inicial_n3"),
             (lambda: [app.paso() for _ in range(3)], "p3_hanoi_02_paso3_n3"),
             (todos, "p3_hanoi_03_resuelto_n3"),
             (lambda: (con_n(5), todos()), "p3_hanoi_04_resuelto_n5")]

    def siguiente(i=0):
        if i == len(pasos):
            return app.destroy()
        pasos[i][0]()
        app.after(500, lambda: (foto(pasos[i][1]), siguiente(i + 1)))
    app.after(800, siguiente)


if __name__ == "__main__":
    if "--consola" in sys.argv:
        print(f"{'n':>2} {'movs':>5} {'2^n-1':>6} {'nodos':>7} {'retroc.':>8} {'ms':>8}  igual al recursivo")
        for fila in tabla_resultados():
            print(f"{fila['n']:>2} {fila['movimientos']:>5} {fila['minimo_2n_1']:>6} {fila['nodos']:>7} "
                  f"{fila['retrocesos']:>8} {fila['tiempo_ms']:>8.2f}  {fila['igual_a_recursivo']}")
    else:
        aplicacion = HanoiApp()
        if len(sys.argv) > 2 and sys.argv[1] == "--evidencia":
            evidencia(aplicacion, sys.argv[2])
        aplicacion.mainloop()
