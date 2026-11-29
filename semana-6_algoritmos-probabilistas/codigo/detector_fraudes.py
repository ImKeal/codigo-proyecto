import json
import os
import sys
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

HISTORIAL = "historial_fraudes.json"
P_FRAUDE = 0.05   # probabilidad a priori de que una operación sea fraude

# P(categoría | fraude) y P(categoría | normal) para cada variable
MODELO = {
    "monto":      {"Bajo (<500)": (0.15, 0.70), "Medio (500-3000)": (0.35, 0.25), "Alto (>3000)": (0.50, 0.05)},
    "hora":       {"Diurna (6-22h)": (0.40, 0.90), "Nocturna (23-5h)": (0.60, 0.10)},
    "frecuencia": {"Normal (0-3)": (0.20, 0.75), "Elevada (4-8)": (0.40, 0.20), "Muy alta (>8)": (0.40, 0.05)},
    "ubicacion":  {"Habitual": (0.20, 0.85), "Otra ciudad": (0.30, 0.12), "Extranjero": (0.50, 0.03)},
}
COLORES = {"Bajo": "#2e9d4f", "Medio": "#e0a400", "Alto": "#d33a2f"}


def categorizar(monto, hora, frecuencia, ubicacion):
    m = "Bajo (<500)" if monto < 500 else "Medio (500-3000)" if monto <= 3000 else "Alto (>3000)"
    h = "Diurna (6-22h)" if 6 <= hora <= 22 else "Nocturna (23-5h)"
    f = "Normal (0-3)" if frecuencia <= 3 else "Elevada (4-8)" if frecuencia <= 8 else "Muy alta (>8)"
    return {"monto": m, "hora": h, "frecuencia": f, "ubicacion": ubicacion}


def probabilidad_fraude(categorias):
    # Naive Bayes: P(F|x) = P(F)·ΠP(xi|F) / [P(F)·ΠP(xi|F) + P(N)·ΠP(xi|N)]
    pf, pn = P_FRAUDE, 1 - P_FRAUDE
    for var, cat in categorias.items():
        pf *= MODELO[var][cat][0]
        pn *= MODELO[var][cat][1]
    return pf / (pf + pn)


def nivel(p):
    return "Bajo" if p < 0.30 else "Medio" if p < 0.70 else "Alto"


class DetectorFraudes(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Detector de Fraudes")
        self.geometry("940x560")
        self.historial = json.load(open(HISTORIAL, encoding="utf-8")) if os.path.exists(HISTORIAL) else []

        arriba = ttk.Frame(self)
        arriba.pack(fill="x", padx=10, pady=6)
        form = ttk.LabelFrame(arriba, text="Nueva transacción", padding=8)
        form.pack(side="left", fill="y")
        self.v_cliente, self.v_monto = tk.StringVar(), tk.StringVar()
        self.v_hora, self.v_frec = tk.StringVar(), tk.StringVar()
        self.v_ubic = tk.StringVar(value="Habitual")
        campos = [("Cliente:", self.v_cliente), ("Monto (S/):", self.v_monto),
                  ("Hora (0-23):", self.v_hora), ("Movimientos 24h:", self.v_frec)]
        for i, (txt, var) in enumerate(campos):
            ttk.Label(form, text=txt).grid(row=i, column=0, sticky="w", pady=2)
            ttk.Entry(form, textvariable=var, width=18).grid(row=i, column=1, pady=2)
        ttk.Label(form, text="Ubicación:").grid(row=4, column=0, sticky="w")
        ttk.Combobox(form, textvariable=self.v_ubic, values=list(MODELO["ubicacion"]),
                     state="readonly", width=16).grid(row=4, column=1)
        ttk.Button(form, text="Analizar Riesgo", command=self.analizar).grid(row=5, column=0, columnspan=2, sticky="ew", pady=6)
        ttk.Button(form, text="Reporte sospechosas", command=self.reporte).grid(row=6, column=0, columnspan=2, sticky="ew")

        ind = ttk.LabelFrame(arriba, text="Nivel de riesgo", padding=8)
        ind.pack(side="left", fill="y", padx=8)
        self.semaforo = tk.Canvas(ind, width=180, height=150, bg="white", highlightthickness=0)
        self.semaforo.pack()
        self.detalle = ttk.Label(ind, justify="left", width=26)
        self.detalle.pack(anchor="w")

        graf = ttk.LabelFrame(arriba, text="Estadísticas", padding=8)
        graf.pack(side="left", fill="both", expand=True)
        self.grafico = tk.Canvas(graf, width=340, height=230, bg="white", highlightthickness=0)
        self.grafico.pack(fill="both", expand=True)

        hist = ttk.LabelFrame(self, text="Historial de operaciones", padding=6)
        hist.pack(fill="both", expand=True, padx=10, pady=6)
        cols = ("fecha", "cli", "monto", "hora", "frec", "ubic", "prob", "nivel")
        self.tabla = ttk.Treeview(hist, columns=cols, show="headings", height=7)
        for c, t, w in zip(cols, ("Fecha", "Cliente", "Monto", "Hora", "Mov.", "Ubicación", "P(fraude)", "Riesgo"),
                           (120, 130, 80, 50, 50, 100, 80, 70)):
            self.tabla.heading(c, text=t)
            self.tabla.column(c, width=w, anchor="center")
        for n in COLORES:
            self.tabla.tag_configure(n, foreground=COLORES[n])
        self.tabla.pack(fill="both", expand=True)
        self.refrescar()
        self.dibujar_semaforo(None, None)

    def analizar(self):
        try:
            monto, hora, frec = float(self.v_monto.get()), int(self.v_hora.get()), int(self.v_frec.get())
            if monto <= 0 or not 0 <= hora <= 23 or frec < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos", "Monto > 0, hora entre 0 y 23 y movimientos >= 0.")
            return
        cats = categorizar(monto, hora, frec, self.v_ubic.get())
        p = probabilidad_fraude(cats)
        self.historial.append({"fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                               "cliente": self.v_cliente.get() or "-", "monto": monto, "hora": hora,
                               "frecuencia": frec, "ubicacion": self.v_ubic.get(),
                               "probabilidad": round(p, 4), "nivel": nivel(p)})
        with open(HISTORIAL, "w", encoding="utf-8") as f:
            json.dump(self.historial, f, ensure_ascii=False, indent=1)
        self.dibujar_semaforo(p, cats)
        self.refrescar()

    def dibujar_semaforo(self, p, cats):
        c = self.semaforo
        c.delete("all")
        actual = nivel(p) if p is not None else None
        for i, n in enumerate(COLORES):
            x = 30 + i * 60
            c.create_oval(x - 22, 20, x + 22, 64, fill=COLORES[n] if n == actual else "#e3e3e3", outline="")
            c.create_text(x, 78, text=n, font=("Helvetica", 11), fill="#222")
        if p is None:
            self.detalle.config(text="Ingrese una transacción.")
            return
        c.create_rectangle(10, 100, 170, 120, outline="#999")
        c.create_rectangle(10, 100, 10 + 160 * p, 120, fill=COLORES[actual], outline="")
        c.create_text(90, 138, text=f"P(fraude) = {p * 100:.2f} %", font=("Helvetica", 12, "bold"), fill="#222")
        self.detalle.config(text="\n".join(f"{e}: {v}" for e, v in zip(("Monto", "Hora", "Frecuencia", "Ubicación"), cats.values())))

    def refrescar(self):
        self.tabla.delete(*self.tabla.get_children())
        for h in self.historial:
            self.tabla.insert("", 0, tags=(h["nivel"],), values=(
                h["fecha"], h["cliente"], f"{h['monto']:.2f}", h["hora"], h["frecuencia"],
                h["ubicacion"], f"{h['probabilidad'] * 100:.1f} %", h["nivel"]))
        self.dibujar_grafico()

    def dibujar_grafico(self):
        c = self.grafico
        c.delete("all")
        c.update_idletasks()
        w, h = max(c.winfo_width(), 340), max(c.winfo_height(), 230)
        conteo = {n: sum(1 for x in self.historial if x["nivel"] == n) for n in COLORES}
        total = max(sum(conteo.values()), 1)
        c.create_text(w / 4, 12, text="Operaciones por nivel", font=("Helvetica", 10, "bold"), fill="#222")
        for i, n in enumerate(COLORES):
            alto = (h - 70) * conteo[n] / total
            x = 20 + i * (w / 2 - 30) / 3
            c.create_rectangle(x, h - 30 - alto, x + 35, h - 30, fill=COLORES[n], outline="")
            c.create_text(x + 17, h - 38 - alto, text=conteo[n], fill="#222")
            c.create_text(x + 17, h - 18, text=n, fill="#222")
        # probabilidad de las últimas 8 operaciones
        x0 = w / 2 + 10
        c.create_text(x0 + (w / 2 - 20) / 2, 12, text="P(fraude) últimas 8", font=("Helvetica", 10, "bold"), fill="#222")
        c.create_line(x0, h - 30, w - 10, h - 30)
        ultimas = self.historial[-8:]
        for i, x in enumerate(ultimas):
            alto = (h - 70) * x["probabilidad"]
            bx = x0 + 5 + i * (w / 2 - 25) / 8
            c.create_rectangle(bx, h - 30 - alto, bx + 14, h - 30, fill=COLORES[x["nivel"]], outline="")
            c.create_text(bx + 7, h - 18, text=len(self.historial) - len(ultimas) + i + 1, font=("Helvetica", 9), fill="#222")

    def reporte(self):
        sosp = [h for h in self.historial if h["nivel"] != "Bajo"]
        lineas = ["REPORTE DE TRANSACCIONES SOSPECHOSAS", f"Generado: {datetime.now():%d/%m/%Y %H:%M}",
                  f"Analizadas: {len(self.historial)}  Sospechosas: {len(sosp)}", ""]
        lineas += [f"{h['fecha']} | {h['cliente']} | S/ {h['monto']:.2f} | {h['hora']}h | "
                   f"{h['frecuencia']} mov. | {h['ubicacion']} | {h['probabilidad'] * 100:.1f} % {h['nivel']}"
                   for h in sorted(sosp, key=lambda x: -x["probabilidad"])]
        with open("reporte_sospechosas.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(lineas))
        ventana = tk.Toplevel(self)
        ventana.title("Reporte de sospechosas")
        txt = tk.Text(ventana, width=100, height=14, font=("Menlo", 11))
        txt.insert("1.0", "\n".join(lineas))
        txt.pack(padx=8, pady=8)
        return ventana


def evidencia(app, carpeta):
    from captura import capturar_ventana
    datos = [("Ana Torres", 180, 14, 2, "Habitual"), ("Luis Quispe", 2500, 19, 3, "Habitual"),
             ("María Díaz", 1500, 23, 5, "Otra ciudad"),
             ("Rosa Vargas", 900, 2, 6, "Habitual"), ("Pedro Castillo", 4100, 15, 6, "Otra ciudad"),
             ("Jorge Ramos", 5200, 3, 10, "Extranjero")]

    def cargar(d):
        for var, val in zip((app.v_cliente, app.v_monto, app.v_hora, app.v_frec, app.v_ubic), d):
            var.set(val)
        app.analizar()

    def foto(nombre, ventana=None):
        app.update()
        capturar_ventana(ventana or app, os.path.join(carpeta, nombre + ".png"))

    pasos = [("c2_01_riesgo_bajo", lambda: cargar(datos[0])),
             ("c2_02_riesgo_medio", lambda: [cargar(d) for d in datos[1:3]]),
             ("c2_03_riesgo_alto", lambda: [cargar(d) for d in datos[3:]])]

    def paso(i=0):
        if i == len(pasos):
            v = app.reporte()
            return app.after(700, lambda: (foto("c2_04_reporte", v), app.destroy()))
        pasos[i][1]()
        app.after(600, lambda: (foto(pasos[i][0]), paso(i + 1)))
    app.after(1000, paso)


if __name__ == "__main__":
    evid = len(sys.argv) > 2 and sys.argv[1] == "--evidencia"
    if evid:
        os.chdir(sys.argv[2])
        if os.path.exists(HISTORIAL):
            os.remove(HISTORIAL)
    app = DetectorFraudes()
    if evid:
        evidencia(app, ".")
    app.mainloop()
