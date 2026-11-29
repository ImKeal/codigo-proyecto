import random
import sys
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk


class SorteoBecas(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sorteo de Becas")
        self.geometry("820x560")
        self.participantes = []   # (codigo, nombre)
        self.ganadores = []       # (codigo, nombre, numero de sorteo)
        self.sorteos = 0

        reg = ttk.LabelFrame(self, text="Registrar estudiante", padding=8)
        reg.pack(fill="x", padx=10, pady=6)
        ttk.Label(reg, text="Código:").grid(row=0, column=0)
        self.e_codigo = ttk.Entry(reg, width=14)
        self.e_codigo.grid(row=0, column=1, padx=4)
        ttk.Label(reg, text="Nombre:").grid(row=0, column=2)
        self.e_nombre = ttk.Entry(reg, width=32)
        self.e_nombre.grid(row=0, column=3, padx=4)
        ttk.Button(reg, text="Registrar", command=self.registrar).grid(row=0, column=4, padx=4)

        centro = ttk.Frame(self)
        centro.pack(fill="both", expand=True, padx=10)
        izq = ttk.LabelFrame(centro, text="Participantes inscritos", padding=6)
        izq.pack(side="left", fill="both", expand=True)
        self.tabla = ttk.Treeview(izq, columns=("cod", "nom", "est"), show="headings", height=12)
        for col, txt, ancho in (("cod", "Código", 90), ("nom", "Nombre", 200), ("est", "Estado", 90)):
            self.tabla.heading(col, text=txt)
            self.tabla.column(col, width=ancho)
        self.tabla.pack(fill="both", expand=True)

        der = ttk.LabelFrame(centro, text="Sorteo", padding=6)
        der.pack(side="left", fill="both", padx=(8, 0))
        ttk.Label(der, text="Número de becas:").pack(anchor="w")
        self.becas = tk.IntVar(value=2)
        ttk.Spinbox(der, from_=1, to=50, textvariable=self.becas, width=6).pack(anchor="w")
        ttk.Button(der, text="Realizar Sorteo", command=self.sortear).pack(fill="x", pady=4)
        ttk.Button(der, text="Generar Reporte", command=self.reporte).pack(fill="x")
        self.stats = ttk.Label(der, justify="left")
        self.stats.pack(anchor="w", pady=8)

        res = ttk.LabelFrame(self, text="Resultados", padding=6)
        res.pack(fill="both", padx=10, pady=6)
        self.resultados = tk.Text(res, height=8, font=("Menlo", 11))
        self.resultados.pack(fill="both")
        self.actualizar()

    def registrar(self, codigo=None, nombre=None):
        codigo = (codigo or self.e_codigo.get()).strip()
        nombre = (nombre or self.e_nombre.get()).strip()
        if not codigo or not nombre:
            messagebox.showwarning("Registro", "Ingrese código y nombre.")
            return
        if any(c == codigo for c, _ in self.participantes):
            messagebox.showwarning("Registro", f"El código {codigo} ya está inscrito.")
            return
        self.participantes.append((codigo, nombre))
        self.e_codigo.delete(0, "end")
        self.e_nombre.delete(0, "end")
        self.actualizar()

    def sortear(self):
        ya_ganaron = {g[0] for g in self.ganadores}
        disponibles = [p for p in self.participantes if p[0] not in ya_ganaron]
        n = self.becas.get()
        if n < 1 or n > len(disponibles):
            messagebox.showwarning("Sorteo", f"Hay {len(disponibles)} estudiantes disponibles para {n} beca(s).")
            return
        self.sorteos += 1
        texto = f"Sorteo {self.sorteos} - {n} beca(s) entre {len(disponibles)} estudiantes\n"
        # Selección aleatoria uniforme: cada disponible tiene probabilidad 1/len(disponibles)
        for i in range(n):
            k = random.randint(0, len(disponibles) - 1)
            codigo, nombre = disponibles.pop(k)   # se retira para que no gane dos veces
            self.ganadores.append((codigo, nombre, self.sorteos))
            texto += f"  Beca {i + 1}: {codigo} - {nombre}\n"
        self.resultados.insert("end", texto)
        self.resultados.see("end")
        self.actualizar()

    def actualizar(self):
        ganaron = {g[0] for g in self.ganadores}
        self.tabla.delete(*self.tabla.get_children())
        for codigo, nombre in self.participantes:
            self.tabla.insert("", "end", values=(codigo, nombre, "GANADOR" if codigo in ganaron else "Inscrito"))
        total = len(self.participantes)
        libres = total - len(ganaron)
        prob = self.becas.get() / libres * 100 if libres else 0
        self.stats.config(text=(f"Inscritos: {total}\nGanadores: {len(ganaron)}\n"
                                f"Disponibles: {libres}\nSorteos: {self.sorteos}\n"
                                f"P(ganar) próximo sorteo:\n  {min(prob, 100):.2f} %"))

    def reporte(self):
        if not self.ganadores:
            messagebox.showinfo("Reporte", "Aún no hay ganadores.")
            return
        lineas = ["REPORTE FINAL DE GANADORES", f"Fecha: {datetime.now():%d/%m/%Y %H:%M}",
                  f"Participantes: {len(self.participantes)}  Becas: {len(self.ganadores)}", ""]
        lineas += [f"{i}. {c} - {n} (sorteo {s})" for i, (c, n, s) in enumerate(self.ganadores, 1)]
        with open("reporte_ganadores.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(lineas))
        self.resultados.insert("end", "\n" + "\n".join(lineas) + "\n\nGuardado en reporte_ganadores.txt\n")
        self.resultados.see("end")


def evidencia(app, carpeta):
    import os
    from captura import capturar_ventana
    os.chdir(carpeta)
    random.seed(6)
    alumnos = ["Ana Torres", "Luis Quispe", "María Díaz", "Jorge Ramos", "Rosa Vargas",
               "Pedro Castillo", "Lucía Flores", "Diego Chávez", "Carla Rojas", "Miguel Soto"]
    pasos = [
        ("c1_01_registro", lambda: [app.registrar(f"N00{431001 + i}", a) for i, a in enumerate(alumnos)]),
        ("c1_02_sorteo", lambda: (app.becas.set(3), app.sortear())),
        ("c1_03_segundo_sorteo", lambda: (app.becas.set(2), app.sortear())),
        ("c1_04_reporte", app.reporte),
    ]

    def paso(i=0):
        if i == len(pasos):
            return app.destroy()
        pasos[i][1]()
        app.after(600, lambda: (capturar_ventana(app, f"{pasos[i][0]}.png"), paso(i + 1)))
    app.after(1000, paso)


if __name__ == "__main__":
    app = SorteoBecas()
    if len(sys.argv) > 2 and sys.argv[1] == "--evidencia":
        evidencia(app, sys.argv[2])
    app.mainloop()
