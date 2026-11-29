import math
import random
import sys
import tkinter as tk
from tkinter import messagebox, ttk

LADO = 420           # tamaño del cuadrado en píxeles
MAX_DIBUJO = 20000   # puntos que se dibujan como máximo (el cálculo usa todos)


def estimar_pi(n):
    dentro = 0
    puntos = []
    for _ in range(n):
        x, y = random.uniform(-1, 1), random.uniform(-1, 1)
        en_circulo = x * x + y * y <= 1
        dentro += en_circulo
        if len(puntos) < MAX_DIBUJO:
            puntos.append((x, y, en_circulo))
    # área círculo / área cuadrado = π/4  ->  π ≈ 4 · dentro / n
    return 4 * dentro / n, dentro, puntos


class MonteCarloPi(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Monte Carlo - Estimación de π")
        self.geometry("800x520")
        self.historial = []

        self.lienzo = tk.Canvas(self, width=LADO, height=LADO, bg="white", highlightthickness=1)
        self.lienzo.pack(side="left", padx=12, pady=12)
        panel = ttk.Frame(self, padding=8)
        panel.pack(side="left", fill="both", expand=True)

        ttk.Label(panel, text="Número de simulaciones:").pack(anchor="w")
        self.v_n = tk.StringVar(value="1000")
        ttk.Entry(panel, textvariable=self.v_n, width=16).pack(anchor="w", pady=2)
        ttk.Button(panel, text="Ejecutar Simulación", command=self.ejecutar).pack(fill="x", pady=6)

        self.v_pi = tk.StringVar(value="π estimado: -")
        ttk.Label(panel, textvariable=self.v_pi, font=("Helvetica", 18, "bold")).pack(anchor="w", pady=(10, 2))
        self.v_info = tk.StringVar(value=f"π real: {math.pi:.6f}")
        ttk.Label(panel, textvariable=self.v_info, justify="left", font=("Helvetica", 12)).pack(anchor="w")

        ttk.Label(panel, text="Simulaciones realizadas:").pack(anchor="w", pady=(14, 2))
        self.tabla = ttk.Treeview(panel, columns=("n", "pi", "err"), show="headings", height=7)
        for c, t, w in (("n", "N", 90), ("pi", "π estimado", 100), ("err", "Error %", 80)):
            self.tabla.heading(c, text=t)
            self.tabla.column(c, width=w, anchor="center")
        self.tabla.pack(fill="x")
        self.dibujar_base()

    def dibujar_base(self, limpiar=True):
        c = self.lienzo
        if limpiar:
            c.delete("all")
        c.create_rectangle(2, 2, LADO, LADO, outline="#333")
        c.create_oval(2, 2, LADO, LADO, outline="#1f3a5f", width=2)

    def ejecutar(self):
        try:
            n = int(self.v_n.get())
            if n <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Dato inválido", "Ingrese un número entero mayor que 0.")
            return
        pi_est, dentro, puntos = estimar_pi(n)
        error = abs(pi_est - math.pi) / math.pi * 100

        self.dibujar_base()
        r = 1 if n > 5000 else 2
        for x, y, ok in puntos:
            px, py = (x + 1) / 2 * LADO, (1 - y) / 2 * LADO
            self.lienzo.create_rectangle(px - r, py - r, px + r, py + r, outline="",
                                         fill="#2e9d4f" if ok else "#d33a2f")
        self.dibujar_base(limpiar=False)

        self.v_pi.set(f"π estimado: {pi_est:.6f}")
        dibujados = f"\nSe dibujan {len(puntos):,} puntos" if n > MAX_DIBUJO else ""
        self.v_info.set(f"π real: {math.pi:.6f}\nError porcentual: {error:.4f} %\n"
                        f"Puntos dentro: {dentro} de {n}\nFuera: {n - dentro}{dibujados}")
        self.tabla.insert("", "end", values=(f"{n:,}", f"{pi_est:.6f}", f"{error:.4f}"))


def evidencia(app, carpeta):
    import os
    from captura import capturar_ventana
    random.seed(2026)
    valores = [100, 1000, 10000, 100000, 1000000]
    fotos = {100: "c3_01_n100", 10000: "c3_02_n10000", 1000000: "c3_03_n1000000"}

    def paso(i=0):
        if i == len(valores):
            return app.destroy()
        app.v_n.set(str(valores[i]))
        app.ejecutar()

        def seguir():
            if valores[i] in fotos:
                capturar_ventana(app, os.path.join(carpeta, fotos[valores[i]] + ".png"))
            paso(i + 1)
        app.after(600, seguir)
    app.after(1000, paso)


if __name__ == "__main__":
    app = MonteCarloPi()
    if len(sys.argv) > 2 and sys.argv[1] == "--evidencia":
        evidencia(app, sys.argv[2])
    app.mainloop()
