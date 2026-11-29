#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SmartOptimizer S.A.C. - Sistema inteligente de optimización (interfaz gráfica Tkinter).

La ventana tiene un menú lateral desde el que el usuario elige el módulo de optimización:

    • Inicio ............. presentación del sistema
    • Rutas .............. Casuística 01: costo mínimo de desplazamiento
    • Certificación ...... Casuística 02: formas de llegar a un nivel
    • Proyectos .......... Casuística 03: selección óptima de proyectos

Cada módulo tiene: datos de entrada editables, botón "Calcular", tarjetas con la respuesta,
un gráfico (Canvas), la tabla DP (Treeview) y el procedimiento paso a paso.
La lógica de Programación Dinámica está en algoritmos_dp.py.

    python app.py                       -> abre la aplicación
    python app.py --evidencia ../evidencias
                                        -> ejecuta escenarios automáticos y guarda capturas
"""
import argparse
import os
import sys
import tkinter as tk
from tkinter import ttk

import algoritmos_dp as dp

# ── Paleta y tipografías de la aplicación ─────────────────────────────────────────────
COLOR_FONDO = "#F3F5F9"
COLOR_PANEL = "#FFFFFF"
COLOR_PRIMARIO = "#1F3A5F"     # azul marino de la marca SmartOptimizer
COLOR_PRIMARIO_2 = "#2C5282"
COLOR_ACENTO = "#F2A007"       # ámbar: resalta la solución óptima
COLOR_EXITO = "#2E9E6A"
COLOR_ERROR = "#C53030"
COLOR_TEXTO = "#1E2430"
COLOR_SUAVE = "#6B7685"
COLOR_BORDE = "#DCE1E8"
COLOR_NODO = "#C9D6E8"

FUENTE = "Helvetica"
F_NORMAL = (FUENTE, 12)
F_NEGRITA = (FUENTE, 12, "bold")
F_PEQUENA = (FUENTE, 11)
F_TITULO = (FUENTE, 20, "bold")
F_SUBTITULO = (FUENTE, 13)
F_TARJETA = (FUENTE, 22, "bold")
F_MONO = ("Menlo", 10)

ANCHO, ALTO = 1420, 880


# ═══════════════════════════════════════════════════════════════════════════════════
# Utilidades de la interfaz
# ═══════════════════════════════════════════════════════════════════════════════════
def leer_entero(texto, campo, minimo=None, maximo=None):
    """Convierte el texto de un campo en entero y valida su rango.

    Lanza ValueError con un mensaje entendible para el usuario si el dato no es válido.
    """
    texto = str(texto).strip().replace(",", "").replace("S/", "").strip()
    if texto == "":
        raise ValueError(f"El campo «{campo}» está vacío.")
    try:
        valor = int(texto)
    except ValueError:
        raise ValueError(f"El campo «{campo}» debe ser un número entero (se ingresó «{texto}»).")
    if minimo is not None and valor < minimo:
        raise ValueError(f"El campo «{campo}» debe ser mayor o igual a {minimo}.")
    if maximo is not None and valor > maximo:
        raise ValueError(f"El campo «{campo}» debe ser menor o igual a {maximo}.")
    return valor


def tarjeta(padre, titulo):
    """Crea un recuadro blanco con borde y un título; devuelve el frame interior."""
    marco = tk.Frame(padre, bg=COLOR_PANEL, highlightbackground=COLOR_BORDE,
                     highlightthickness=1, bd=0)
    tk.Label(marco, text=titulo, font=F_NEGRITA, bg=COLOR_PANEL, fg=COLOR_PRIMARIO,
             anchor="w").pack(fill="x", padx=12, pady=(10, 4))
    interior = tk.Frame(marco, bg=COLOR_PANEL)
    interior.pack(fill="both", expand=True, padx=12, pady=(0, 10))
    return marco, interior


class TarjetaResultado(tk.Frame):
    """Pequeño indicador con un título y un valor grande (respuesta del problema)."""

    def __init__(self, padre, titulo, color=COLOR_PRIMARIO):
        super().__init__(padre, bg=COLOR_PANEL, highlightbackground=COLOR_BORDE,
                         highlightthickness=1)
        tk.Frame(self, bg=color, width=6).pack(side="left", fill="y")
        cuerpo = tk.Frame(self, bg=COLOR_PANEL)
        cuerpo.pack(side="left", fill="both", expand=True, padx=12, pady=8)
        tk.Label(cuerpo, text=titulo, font=F_PEQUENA, bg=COLOR_PANEL, fg=COLOR_SUAVE,
                 anchor="w").pack(fill="x")
        self.valor = tk.Label(cuerpo, text="—", font=F_TARJETA, bg=COLOR_PANEL, fg=color,
                              anchor="w", justify="left", wraplength=200)
        self.valor.pack(fill="x")
        self.detalle = tk.Label(cuerpo, text="", font=F_PEQUENA, bg=COLOR_PANEL,
                                fg=COLOR_SUAVE, anchor="w", justify="left", wraplength=195)
        self.detalle.pack(fill="x")

    def mostrar(self, valor, detalle="", fuente=F_TARJETA):
        self.valor.config(text=valor, font=fuente)
        self.detalle.config(text=detalle)


def colocar_tarjetas(padre, tarjetas):
    """Ubica las tarjetas en columnas del mismo ancho (uniform) para que ninguna se corte."""
    for col, t in enumerate(tarjetas):
        padre.columnconfigure(col, weight=1, uniform="tarjetas")
        t.grid(row=0, column=col, sticky="nsew", padx=(0, 10 if col < len(tarjetas) - 1 else 0))


# ═══════════════════════════════════════════════════════════════════════════════════
# Clase base de los módulos de optimización
# ═══════════════════════════════════════════════════════════════════════════════════
class ModuloBase(tk.Frame):
    """Arma la distribución común: entrada + procedimiento (izquierda) y resultados (derecha)."""

    titulo = ""
    descripcion = ""
    columnas = ()   # (identificador, encabezado, ancho, alineación) de la tabla DP

    def __init__(self, padre, app):
        super().__init__(padre, bg=COLOR_FONDO)
        self.app = app

        # ── Encabezado del módulo
        tk.Label(self, text=self.titulo, font=F_TITULO, bg=COLOR_FONDO, fg=COLOR_TEXTO,
                 anchor="w").pack(fill="x", padx=18, pady=(14, 0))
        tk.Label(self, text=self.descripcion, font=F_SUBTITULO, bg=COLOR_FONDO,
                 fg=COLOR_SUAVE, anchor="w", justify="left", wraplength=1060
                 ).pack(fill="x", padx=18, pady=(2, 10))

        cuerpo = tk.Frame(self, bg=COLOR_FONDO)
        cuerpo.pack(fill="both", expand=True, padx=18, pady=(0, 14))
        cuerpo.columnconfigure(1, weight=1)
        cuerpo.rowconfigure(0, weight=1)

        # ── Columna izquierda: datos de entrada + procedimiento
        izquierda = tk.Frame(cuerpo, bg=COLOR_FONDO, width=360)
        izquierda.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        izquierda.grid_propagate(False)
        izquierda.pack_propagate(False)

        marco_entrada, self.entrada = tarjeta(izquierda, "Datos de entrada")
        marco_entrada.pack(fill="x")
        self.construir_entrada(self.entrada)

        botones = tk.Frame(self.entrada, bg=COLOR_PANEL)
        botones.pack(fill="x", pady=(10, 0))
        ttk.Button(botones, text="Calcular", style="Primario.TButton",
                   command=self.calcular).pack(side="left")
        ttk.Button(botones, text="Datos del enunciado", style="Secundario.TButton",
                   command=self.restablecer).pack(side="left", padx=(8, 0))
        self.mensaje = tk.Label(self.entrada, text="", font=F_PEQUENA, bg=COLOR_PANEL,
                                fg=COLOR_ERROR, anchor="w", justify="left", wraplength=320)
        self.mensaje.pack(fill="x", pady=(8, 0))

        marco_proc, interior_proc = tarjeta(izquierda, "Procedimiento paso a paso")
        marco_proc.pack(fill="both", expand=True, pady=(12, 0))
        self.texto = tk.Text(interior_proc, font=F_MONO, bg="#FAFBFD", fg=COLOR_TEXTO,
                             relief="flat", wrap="word", highlightthickness=0, padx=8, pady=6,
                             insertbackground=COLOR_TEXTO)
        barra_txt = ttk.Scrollbar(interior_proc, orient="vertical", command=self.texto.yview)
        self.texto.configure(yscrollcommand=barra_txt.set)
        barra_txt.pack(side="right", fill="y")
        self.texto.pack(fill="both", expand=True)
        self.texto.tag_configure("titulo", font=(FUENTE, 12, "bold"), foreground=COLOR_PRIMARIO)
        self.texto.tag_configure("resaltado", foreground="#9A5B00", font=("Menlo", 10, "bold"))

        # ── Columna derecha: tarjetas de resultado, gráfico y tabla DP
        derecha = tk.Frame(cuerpo, bg=COLOR_FONDO)
        derecha.grid(row=0, column=1, sticky="nsew")
        self.fila_tarjetas = tk.Frame(derecha, bg=COLOR_FONDO)
        self.fila_tarjetas.pack(fill="x")
        self.construir_tarjetas(self.fila_tarjetas)

        marco_graf, interior_graf = tarjeta(derecha, "Representación gráfica")
        marco_graf.pack(fill="x", pady=(12, 0))
        self.canvas = tk.Canvas(interior_graf, height=200, bg=COLOR_PANEL, highlightthickness=0)
        self.canvas.pack(fill="x")

        marco_tabla, interior_tabla = tarjeta(derecha, "Tabla de Programación Dinámica")
        marco_tabla.pack(fill="both", expand=True, pady=(12, 0))
        self.tabla = ttk.Treeview(interior_tabla, columns=[c[0] for c in self.columnas],
                                  show="headings", style="DP.Treeview")
        for ident, encabezado, ancho, alin in self.columnas:
            self.tabla.heading(ident, text=encabezado)
            self.tabla.column(ident, width=ancho, anchor=alin, stretch=True)
        self.tabla.tag_configure("par", background="#F6F8FB")
        self.tabla.tag_configure("optimo", background="#FFF1D1")
        barra_tab = ttk.Scrollbar(interior_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=barra_tab.set)
        barra_tab.pack(side="right", fill="y")
        self.tabla.pack(fill="both", expand=True)

        self.restablecer()

    # Métodos que cada módulo redefine
    def construir_entrada(self, padre):
        raise NotImplementedError

    def construir_tarjetas(self, padre):
        raise NotImplementedError

    def restablecer(self):
        raise NotImplementedError

    def resolver(self):
        """Lee los datos, ejecuta el algoritmo y actualiza la interfaz (puede lanzar ValueError)."""
        raise NotImplementedError

    # ── Flujo común del botón "Calcular"
    def calcular(self):
        try:
            self.resolver()
            self.mensaje.config(text="✔ Solución calculada con Programación Dinámica.",
                                fg=COLOR_EXITO)
            self.app.estado(f"{self.titulo}: cálculo completado.")
        except ValueError as error:
            # los datos inválidos no detienen el programa: se informa al usuario
            self.mensaje.config(text=f"⚠ {error}", fg=COLOR_ERROR)
            self.app.estado(f"{self.titulo}: revise los datos de entrada.")

    # ── Ayudas para escribir el procedimiento y llenar la tabla
    def escribir(self, lineas):
        self.texto.configure(state="normal")
        self.texto.delete("1.0", "end")
        for linea in lineas:
            if isinstance(linea, tuple):
                contenido, etiqueta = linea
                self.texto.insert("end", contenido + "\n", etiqueta)
            else:
                self.texto.insert("end", linea + "\n")
        self.texto.configure(state="disabled")
        self.texto.yview_moveto(0)

    def llenar_tabla(self, filas, optimas=()):
        self.tabla.delete(*self.tabla.get_children())
        for k, fila in enumerate(filas):
            etiqueta = "optimo" if k in optimas else ("par" if k % 2 else "")
            self.tabla.insert("", "end", values=fila, tags=(etiqueta,))

    def ancho_canvas(self):
        self.canvas.update_idletasks()
        return max(self.canvas.winfo_width(), 600)


# ═══════════════════════════════════════════════════════════════════════════════════
# CASUÍSTICA 01 - Rutas de desplazamiento
# ═══════════════════════════════════════════════════════════════════════════════════
class ModuloRutas(ModuloBase):
    titulo = "Casuística 01 · Optimización de rutas de desplazamiento"
    descripcion = ("Calcula el costo mínimo acumulado para que un técnico llegue desde la posición "
                   "inicial hasta el destino, avanzando con los movimientos permitidos.")
    columnas = (("pos", "Posición i", 80, "center"),
                ("dp", "dp[i]", 70, "center"),
                ("desde", "Desde", 60, "center"),
                ("mov", "Mov.", 55, "center"),
                ("cand", "Candidatos evaluados: dp[i-p] + costo(p)", 360, "w"))
    MAX_MOVIMIENTOS = 5

    def construir_entrada(self, padre):
        fila = tk.Frame(padre, bg=COLOR_PANEL)
        fila.pack(fill="x")
        self.var_inicio = tk.StringVar()
        self.var_destino = tk.StringVar()
        for col, (texto, var) in enumerate((("Posición inicial", self.var_inicio),
                                            ("Destino", self.var_destino))):
            tk.Label(fila, text=texto, font=F_PEQUENA, bg=COLOR_PANEL, fg=COLOR_TEXTO
                     ).grid(row=0, column=col, sticky="w", padx=(0, 10))
            ttk.Entry(fila, textvariable=var, width=12, font=F_NORMAL
                      ).grid(row=1, column=col, sticky="w", padx=(0, 10))

        tk.Label(padre, text="Movimientos permitidos", font=F_NEGRITA, bg=COLOR_PANEL,
                 fg=COLOR_TEXTO, anchor="w").pack(fill="x", pady=(10, 2))
        self.zona_mov = tk.Frame(padre, bg=COLOR_PANEL)
        self.zona_mov.pack(fill="x")
        tk.Label(self.zona_mov, text="Avanzar (posiciones)", font=F_PEQUENA, bg=COLOR_PANEL,
                 fg=COLOR_SUAVE).grid(row=0, column=0, sticky="w")
        tk.Label(self.zona_mov, text="Costo (S/)", font=F_PEQUENA, bg=COLOR_PANEL,
                 fg=COLOR_SUAVE).grid(row=0, column=1, sticky="w", padx=(10, 0))
        self.filas_mov = []  # lista de pares (StringVar pasos, StringVar costo, widgets)

        acciones = tk.Frame(padre, bg=COLOR_PANEL)
        acciones.pack(fill="x", pady=(6, 0))
        ttk.Button(acciones, text="+ Movimiento", style="Chico.TButton",
                   command=self.agregar_movimiento).pack(side="left")
        ttk.Button(acciones, text="− Quitar último", style="Chico.TButton",
                   command=self.quitar_movimiento).pack(side="left", padx=(6, 0))

    def agregar_movimiento(self, pasos="", costo=""):
        if len(self.filas_mov) >= self.MAX_MOVIMIENTOS:
            self.mensaje.config(text=f"⚠ Se permiten como máximo {self.MAX_MOVIMIENTOS} movimientos.",
                                fg=COLOR_ERROR)
            return
        v_pasos, v_costo = tk.StringVar(value=str(pasos)), tk.StringVar(value=str(costo))
        fila = len(self.filas_mov) + 1
        e1 = ttk.Entry(self.zona_mov, textvariable=v_pasos, width=10, font=F_NORMAL)
        e2 = ttk.Entry(self.zona_mov, textvariable=v_costo, width=10, font=F_NORMAL)
        e1.grid(row=fila, column=0, sticky="w", pady=2)
        e2.grid(row=fila, column=1, sticky="w", padx=(10, 0), pady=2)
        self.filas_mov.append((v_pasos, v_costo, e1, e2))

    def quitar_movimiento(self):
        if self.filas_mov:
            *_, e1, e2 = self.filas_mov.pop()
            e1.destroy()
            e2.destroy()

    def construir_tarjetas(self, padre):
        self.t_costo = TarjetaResultado(padre, "Costo mínimo acumulado", COLOR_ACENTO)
        self.t_ruta = TarjetaResultado(padre, "Ruta óptima (posiciones)")
        self.t_efic = TarjetaResultado(padre, "Eficiencia de la DP", COLOR_EXITO)
        colocar_tarjetas(padre, (self.t_costo, self.t_ruta, self.t_efic))

    def cargar(self, inicio, destino, movimientos):
        """Coloca valores en el formulario (lo usa 'Datos del enunciado' y el modo evidencia)."""
        self.var_inicio.set(str(inicio))
        self.var_destino.set(str(destino))
        while self.filas_mov:
            self.quitar_movimiento()
        for pasos, costo in movimientos.items():
            self.agregar_movimiento(pasos, costo)

    def restablecer(self):
        self.cargar(**dp.DATOS_CASO1)
        self.calcular()

    def resolver(self):
        # 1) Lectura y validación de los datos ingresados
        inicio = leer_entero(self.var_inicio.get(), "Posición inicial", 0, 1000)
        destino = leer_entero(self.var_destino.get(), "Destino", 0, 1000)
        if destino < inicio:
            raise ValueError("El destino debe ser mayor o igual que la posición inicial.")
        if destino - inicio > 40:
            raise ValueError("Para mostrar el gráfico, la distancia (destino − inicio) debe ser ≤ 40.")
        movimientos = {}
        for k, (v_pasos, v_costo, *_) in enumerate(self.filas_mov, start=1):
            pasos = leer_entero(v_pasos.get(), f"Avanzar del movimiento {k}", 1, 40)
            costo = leer_entero(v_costo.get(), f"Costo del movimiento {k}", 0, 100000)
            if pasos in movimientos:
                raise ValueError(f"El movimiento de {pasos} posición(es) está repetido.")
            movimientos[pasos] = costo
        if not movimientos:
            raise ValueError("Debe registrar al menos un movimiento permitido.")

        # 2) Programación Dinámica
        r = dp.costo_minimo_ruta(inicio, destino, movimientos)
        n = destino - inicio
        llamadas = dp.llamadas_recursion_ruta(n, tuple(movimientos)) if n <= 22 else None

        # 3) Tarjetas de resultado
        if r["alcanzable"]:
            self.t_costo.mostrar(dp.soles(r["costo_minimo"]),
                                 f"{len(r['saltos'])} movimiento(s) · {r['rutas_optimas']} ruta(s) óptima(s)")
            ruta = " → ".join(map(str, r["ruta"]))
            self.t_ruta.mostrar(ruta, "saltos: " + " + ".join(map(str, r["saltos"])),
                                fuente=(FUENTE, 16 if len(ruta) < 20 else 13, "bold"))
        else:
            self.t_costo.mostrar("Sin ruta", "el destino no se alcanza con esos movimientos")
            self.t_ruta.mostrar("—", "no existe combinación de movimientos")
        detalle = (f"recursión sin memoria: {llamadas:,} llamadas" if llamadas is not None
                   else "la recursión sin memoria es exponencial")
        self.t_efic.mostrar(f"{r['operaciones']} operaciones", detalle, fuente=(FUENTE, 16, "bold"))

        # 4) Tabla DP: una fila por posición, resaltando las que forman la ruta óptima
        filas, optimas = [], set()
        relativas = [p - inicio for p in r["ruta"]]
        for i in range(n + 1):
            cand = "  |  ".join(f"dp[{origen}]+{movimientos[p]:,}={valor:,.0f}"
                                for p, origen, valor in r["candidatos"][i])
            filas.append((inicio + i, dp.soles(r["dp"][i]),
                          "—" if r["previo"][i] is None else inicio + r["previo"][i],
                          "—" if r["mov_usado"][i] is None else f"+{r['mov_usado'][i]}",
                          cand if i else "caso base: dp[0] = 0"))
            if i in relativas:
                optimas.add(i)
        self.llenar_tabla(filas, optimas)

        # 5) Procedimiento paso a paso
        lineas = [("Modelo de Programación Dinámica", "titulo"),
                  "Estado: dp[i] = costo mínimo para",
                  "        avanzar i posiciones",
                  "Caso base: dp[0] = 0",
                  "Recurrencia:",
                  "  dp[i] = min( dp[i-p] + costo(p) )",
                  "  para cada movimiento p, i-p >= 0",
                  "",
                  ("Cálculo de la tabla", "titulo")]
        for i in range(1, n + 1):
            if r["candidatos"][i]:
                partes = ", ".join(f"{valor:,.0f}" for _, _, valor in r["candidatos"][i])
                lineas.append(f"dp[{i}] = min({partes}) = {r['dp'][i]:,.0f}")
            else:
                lineas.append(f"dp[{i}] = ∞ (no se puede llegar)")
        lineas += ["", ("Reconstrucción de la ruta", "titulo")]
        if r["alcanzable"]:
            i = n
            while i > 0:
                lineas.append(f"pos {inicio + i} ← viene de {inicio + r['previo'][i]} "
                              f"(+{r['mov_usado'][i]}, {dp.soles(movimientos[r['mov_usado'][i]])})")
                i = r["previo"][i]
            lineas.append((f"Costo mínimo = {dp.soles(r['costo_minimo'])}", "resaltado"))
        else:
            lineas.append(("No existe una ruta hacia el destino.", "resaltado"))
        self.escribir(lineas)
        self.dibujar(r, n)
        self.resultado = r

    def dibujar(self, r, n):
        """Recta de posiciones: nodos con su dp[i] y arcos de la ruta óptima."""
        c = self.canvas
        c.delete("all")
        ancho = self.ancho_canvas()
        margen = 40
        paso_x = (ancho - 2 * margen) / max(n, 1)
        y = 130
        radio = max(7, min(16, paso_x * 0.32))
        x_de = lambda i: margen + i * paso_x  # noqa: E731
        c.create_line(margen, y, x_de(n), y, fill=COLOR_BORDE, width=3)
        relativas = [p - r["inicio"] for p in r["ruta"]]
        # arcos de la ruta óptima, con el movimiento y su costo
        for a, b in zip(relativas, relativas[1:]):
            xa, xb = x_de(a), x_de(b)
            alto = 22 + (b - a) * 14
            c.create_arc(xa, y - alto, xb, y + alto, start=0, extent=180, style="arc",
                         outline=COLOR_ACENTO, width=3)
            c.create_text((xa + xb) / 2, y - alto - 10,
                          text=f"+{b - a} · {dp.soles(r['movimientos'][b - a])}",
                          font=(FUENTE, 10, "bold"), fill="#9A5B00")
        # nodos con el costo mínimo acumulado debajo
        for i in range(n + 1):
            x = x_de(i)
            en_ruta = i in relativas
            c.create_oval(x - radio, y - radio, x + radio, y + radio,
                          fill=COLOR_ACENTO if en_ruta else COLOR_NODO,
                          outline=COLOR_PRIMARIO if en_ruta else "#9FB3CC", width=2)
            c.create_text(x, y, text=str(r["inicio"] + i), font=(FUENTE, 10, "bold"),
                          fill=COLOR_TEXTO)
            valor = "∞" if r["dp"][i] == dp.INF else f"{r['dp'][i]:,.0f}"
            if n <= 20 or i % 2 == 0 or i == n:
                c.create_text(x, y + radio + 14, text=valor, font=(FUENTE, 10), fill=COLOR_SUAVE)
        c.create_text(margen - 6, y + radio + 32, text="Inicio", anchor="w",
                      font=(FUENTE, 10, "bold"), fill=COLOR_PRIMARIO)
        c.create_text(x_de(n) + 6, y + radio + 32, text="Destino", anchor="e",
                      font=(FUENTE, 10, "bold"), fill=COLOR_PRIMARIO)
        c.create_text(ancho / 2, y + radio + 32, text="número bajo cada nodo = dp[i] (costo mínimo en S/)",
                      font=(FUENTE, 10), fill=COLOR_SUAVE)


# ═══════════════════════════════════════════════════════════════════════════════════
# CASUÍSTICA 02 - Formas de alcanzar una certificación
# ═══════════════════════════════════════════════════════════════════════════════════
class ModuloCertificacion(ModuloBase):
    titulo = "Casuística 02 · Optimización del ingreso de técnicos"
    descripcion = ("Cuenta cuántas formas diferentes tiene un técnico de llegar a un nivel de "
                   "certificación avanzando 1, 2 o 3 niveles en cada etapa.")
    columnas = (("nivel", "Nivel i", 80, "center"),
                ("formas", "Formas f(i)", 120, "center"),
                ("calc", "Cálculo con la relación de recurrencia", 520, "w"))

    def construir_entrada(self, padre):
        tk.Label(padre, text="Cantidad de niveles", font=F_PEQUENA, bg=COLOR_PANEL,
                 fg=COLOR_TEXTO, anchor="w").pack(fill="x")
        self.var_niveles = tk.StringVar()
        ttk.Spinbox(padre, from_=0, to=40, textvariable=self.var_niveles, width=10,
                    font=F_NORMAL).pack(anchor="w")
        tk.Label(padre, text="Saltos permitidos (niveles por etapa)", font=F_NEGRITA,
                 bg=COLOR_PANEL, fg=COLOR_TEXTO, anchor="w").pack(fill="x", pady=(10, 2))
        fila = tk.Frame(padre, bg=COLOR_PANEL)
        fila.pack(fill="x")
        self.vars_saltos = {}
        for s in range(1, 6):
            var = tk.BooleanVar()
            ttk.Checkbutton(fila, text=f"{s}", variable=var, style="Panel.TCheckbutton"
                            ).pack(side="left", padx=(0, 10))
            self.vars_saltos[s] = var
        self.var_listar = tk.BooleanVar(value=True)
        ttk.Checkbutton(padre, text="Listar las secuencias de saltos", variable=self.var_listar,
                        style="Panel.TCheckbutton").pack(anchor="w", pady=(10, 0))

    def construir_tarjetas(self, padre):
        self.t_formas = TarjetaResultado(padre, "Número de formas posibles", COLOR_ACENTO)
        self.t_niveles = TarjetaResultado(padre, "Cantidad de niveles")
        self.t_rec = TarjetaResultado(padre, "Relación de recurrencia", COLOR_EXITO)
        colocar_tarjetas(padre, (self.t_formas, self.t_niveles, self.t_rec))

    def cargar(self, niveles, saltos):
        self.var_niveles.set(str(niveles))
        for s, var in self.vars_saltos.items():
            var.set(s in saltos)

    def restablecer(self):
        self.cargar(**dp.DATOS_CASO2)
        self.calcular()

    def resolver(self):
        niveles = leer_entero(self.var_niveles.get(), "Cantidad de niveles", 0, 40)
        saltos = [s for s, var in self.vars_saltos.items() if var.get()]
        if not saltos:
            raise ValueError("Marque al menos un salto permitido.")

        r = dp.formas_certificacion(niveles, saltos)
        llamadas = dp.llamadas_recursion_formas(niveles, saltos) if niveles <= 22 else None

        self.t_formas.mostrar(f"{r['formas']:,}", f"maneras de llegar al nivel {niveles}")
        self.t_niveles.mostrar(str(niveles), "saltos: " + ", ".join(map(str, saltos)))
        self.t_rec.mostrar(r["recurrencia"], "caso base: f(0) = 1",
                           fuente=(FUENTE, 13 if len(saltos) <= 3 else 11, "bold"))

        filas = [(i, f"{v:,}", r["detalle"][i].split(" = ", 1)[1] if i else "caso base")
                 for i, v in enumerate(r["tabla"])]
        self.llenar_tabla(filas, optimas={niveles})

        lineas = [("Relación de recurrencia", "titulo"),
                  r["recurrencia"].replace(" - ", "-"),
                  "(solo se suman los f(n-s) con n-s >= 0)",
                  "Caso base: f(0) = 1",
                  "",
                  ("Resultados parciales", "titulo")] + [
                  d.replace(" + ", "+") for d in r["detalle"]] + [
                  ("", None),
                  (f"Formas de llegar al nivel {niveles}: {r['formas']:,}", "resaltado"),
                  ""]
        lineas = [l for l in lineas if l != ("", None)]
        if llamadas is not None:
            lineas += [("Eficiencia", "titulo"),
                       f"DP: {r['operaciones']} sumas",
                       f"Recursión sin memoria: {llamadas:,} llamadas", ""]
        if self.var_listar.get():
            limite = 200
            secuencias = dp.listar_secuencias(niveles, saltos, limite)
            lineas.append((f"Secuencias de saltos ({min(r['formas'], limite)} de {r['formas']:,})",
                           "titulo"))
            for k, seq in enumerate(secuencias, start=1):
                lineas.append(f"{k:>3}. " + " + ".join(map(str, seq)))
        self.escribir(lineas)
        self.dibujar(r)
        self.resultado = r

    def dibujar(self, r):
        """Gráfico de barras de f(i): muestra cómo crecen los resultados parciales."""
        c = self.canvas
        c.delete("all")
        ancho = self.ancho_canvas()
        tabla = r["tabla"]
        n = len(tabla)
        base, tope, margen = 170, 22, 30
        ancho_barra = (ancho - 2 * margen) / n
        maximo = max(tabla) or 1
        c.create_line(margen, base, ancho - margen, base, fill=COLOR_BORDE, width=2)
        for i, v in enumerate(tabla):
            x0 = margen + i * ancho_barra + ancho_barra * 0.15
            x1 = margen + (i + 1) * ancho_barra - ancho_barra * 0.15
            alto = (base - tope - 14) * v / maximo
            color = COLOR_ACENTO if i == n - 1 else COLOR_PRIMARIO_2
            c.create_rectangle(x0, base - alto, x1, base, fill=color, outline="")
            if n <= 25 or i == n - 1:
                c.create_text((x0 + x1) / 2, base - alto - 9, text=f"{v:,}",
                              font=(FUENTE, 9 if n > 15 else 10, "bold"), fill=COLOR_TEXTO)
            c.create_text((x0 + x1) / 2, base + 12, text=str(i), font=(FUENTE, 10),
                          fill=COLOR_SUAVE)
        c.create_text(margen, 8, anchor="w", font=(FUENTE, 10), fill=COLOR_SUAVE,
                      text="f(i) = formas de llegar al nivel i  (eje X: nivel)")


# ═══════════════════════════════════════════════════════════════════════════════════
# CASUÍSTICA 03 - Selección óptima de proyectos
# ═══════════════════════════════════════════════════════════════════════════════════
class ModuloProyectos(ModuloBase):
    titulo = "Casuística 03 · Selección óptima de proyectos tecnológicos"
    descripcion = ("Elige los proyectos que maximizan el beneficio económico sin seleccionar dos "
                   "proyectos consecutivos (comparten el mismo equipo especializado).")
    columnas = (("i", "i", 40, "center"),
                ("proy", "Proyecto", 80, "center"),
                ("ben", "Beneficio b(i)", 105, "center"),
                ("omitir", "Omitir: dp[i-1]", 120, "center"),
                ("tomar", "Tomar: dp[i-2]+b(i)", 140, "center"),
                ("dp", "dp[i]", 100, "center"),
                ("dec", "Decisión", 80, "center"))
    MAX_PROYECTOS = 14

    def construir_entrada(self, padre):
        self.lista = ttk.Treeview(padre, columns=("nombre", "beneficio"), show="headings",
                                  height=8, style="DP.Treeview", selectmode="browse")
        self.lista.heading("nombre", text="Proyecto")
        self.lista.heading("beneficio", text="Beneficio (S/)")
        self.lista.column("nombre", width=120, anchor="center")
        self.lista.column("beneficio", width=170, anchor="center")
        self.lista.pack(fill="x")
        self.lista.bind("<<TreeviewSelect>>", self.al_seleccionar)

        campos = tk.Frame(padre, bg=COLOR_PANEL)
        campos.pack(fill="x", pady=(8, 0))
        self.var_nombre, self.var_beneficio = tk.StringVar(), tk.StringVar()
        tk.Label(campos, text="Nombre", font=F_PEQUENA, bg=COLOR_PANEL, fg=COLOR_TEXTO
                 ).grid(row=0, column=0, sticky="w")
        tk.Label(campos, text="Beneficio (S/)", font=F_PEQUENA, bg=COLOR_PANEL, fg=COLOR_TEXTO
                 ).grid(row=0, column=1, sticky="w", padx=(10, 0))
        ttk.Entry(campos, textvariable=self.var_nombre, width=10, font=F_NORMAL
                  ).grid(row=1, column=0, sticky="w")
        ttk.Entry(campos, textvariable=self.var_beneficio, width=14, font=F_NORMAL
                  ).grid(row=1, column=1, sticky="w", padx=(10, 0))
        acciones = tk.Frame(padre, bg=COLOR_PANEL)
        acciones.pack(fill="x", pady=(6, 0))
        for texto, comando in (("Agregar", self.agregar), ("Modificar", self.modificar),
                               ("Eliminar", self.eliminar)):
            ttk.Button(acciones, text=texto, style="Chico.TButton", command=comando
                       ).pack(side="left", padx=(0, 6))

    # ── Mantenimiento de la lista de proyectos
    def proyectos(self):
        return [(self.lista.set(item, "nombre"),
                 leer_entero(self.lista.set(item, "beneficio"), "Beneficio"))
                for item in self.lista.get_children()]

    def al_seleccionar(self, _evento=None):
        sel = self.lista.selection()
        if sel:
            self.var_nombre.set(self.lista.set(sel[0], "nombre"))
            self.var_beneficio.set(self.lista.set(sel[0], "beneficio").replace(",", ""))

    def leer_formulario(self):
        nombre = self.var_nombre.get().strip()
        if not nombre:
            raise ValueError("Ingrese el nombre del proyecto.")
        beneficio = leer_entero(self.var_beneficio.get(), "Beneficio", 0, 10_000_000)
        return nombre, beneficio

    def accion_lista(self, funcion):
        """Ejecuta agregar/modificar/eliminar mostrando los errores y recalculando."""
        try:
            funcion()
            self.calcular()
        except ValueError as error:
            self.mensaje.config(text=f"⚠ {error}", fg=COLOR_ERROR)
            self.app.estado(f"{self.titulo}: revise los datos del proyecto.")

    def agregar(self):
        def _agregar():
            if len(self.lista.get_children()) >= self.MAX_PROYECTOS:
                raise ValueError(f"Se permiten como máximo {self.MAX_PROYECTOS} proyectos.")
            nombre, beneficio = self.leer_formulario()
            self.lista.insert("", "end", values=(nombre, f"{beneficio:,}"))
        self.accion_lista(_agregar)

    def modificar(self):
        def _modificar():
            sel = self.lista.selection()
            if not sel:
                raise ValueError("Seleccione en la lista el proyecto que desea modificar.")
            nombre, beneficio = self.leer_formulario()
            self.lista.item(sel[0], values=(nombre, f"{beneficio:,}"))
        self.accion_lista(_modificar)

    def eliminar(self):
        def _eliminar():
            sel = self.lista.selection()
            if not sel:
                raise ValueError("Seleccione en la lista el proyecto que desea eliminar.")
            self.lista.delete(sel[0])
        self.accion_lista(_eliminar)

    def cargar(self, proyectos):
        self.lista.delete(*self.lista.get_children())
        for nombre, beneficio in proyectos:
            self.lista.insert("", "end", values=(nombre, f"{beneficio:,}"))
        self.var_nombre.set("")
        self.var_beneficio.set("")

    def construir_tarjetas(self, padre):
        self.t_benef = TarjetaResultado(padre, "Beneficio máximo", COLOR_ACENTO)
        self.t_sel = TarjetaResultado(padre, "Proyectos seleccionados", COLOR_EXITO)
        self.t_desc = TarjetaResultado(padre, "Proyectos descartados", COLOR_SUAVE)
        colocar_tarjetas(padre, (self.t_benef, self.t_sel, self.t_desc))

    def restablecer(self):
        self.cargar(dp.DATOS_CASO3)
        self.calcular()

    def resolver(self):
        proyectos = self.proyectos()
        if not proyectos:
            raise ValueError("Registre al menos un proyecto en la lista.")
        r = dp.seleccion_proyectos(proyectos)

        nombres_sel = ", ".join(n for n, _ in r["seleccionados"]) or "—"
        nombres_desc = ", ".join(n for n, _ in r["descartados"]) or "—"
        suma_desc = sum(b for _, b in r["descartados"])
        fuente_lista = (FUENTE, 15 if len(nombres_sel) <= 18 else 12, "bold")
        self.t_benef.mostrar(dp.soles(r["beneficio_maximo"]),
                             f"{len(r['seleccionados'])} de {len(proyectos)} proyectos")
        self.t_sel.mostrar(nombres_sel, " + ".join(f"{b:,}" for _, b in r["seleccionados"]),
                           fuente=fuente_lista)
        self.t_desc.mostrar(nombres_desc, f"dejan de aportar {dp.soles(suma_desc)}",
                            fuente=(FUENTE, 15 if len(nombres_desc) <= 18 else 12, "bold"))

        filas = []
        for fila in r["filas"]:
            nombre, ben = proyectos[fila["i"] - 1]
            filas.append((fila["i"], nombre, f"{ben:,}", f"{fila['omitir']:,}",
                          f"{fila['tomar']:,}", f"{fila['dp']:,}", fila["decision"]))
        self.llenar_tabla(filas, optimas={k - 1 for k in r["indices_seleccionados"]})

        lineas = [("Estrategia: Programación Dinámica", "titulo"),
                  "dp[i] = mejor beneficio con P1..Pi",
                  "dp[0] = 0 ;  dp[1] = b(1)",
                  "dp[i] = max(dp[i-1], dp[i-2]+b(i))",
                  " omitir Pi -> queda dp[i-1]",
                  " tomar Pi  -> dp[i-2] + b(i)",
                  "              (se salta P(i-1))",
                  "",
                  ("Llenado de la tabla", "titulo")]
        for fila in r["filas"]:
            if fila["i"] == 1:
                lineas.append(f"dp[1] = {fila['dp']:,}")
            else:
                lineas.append(f"dp[{fila['i']}] = max({fila['omitir']:,}, {fila['tomar']:,}) "
                              f"= {fila['dp']:,}")
        lineas += ["", ("Reconstrucción (de atrás hacia adelante)", "titulo")]
        lineas += r["reconstruccion"]
        lineas += ["", (f"Beneficio máximo = {dp.soles(r['beneficio_maximo'])}", "resaltado"),
                   (f"Seleccionados: {nombres_sel}", "resaltado"),
                   f"Descartados:   {nombres_desc}"]
        self.escribir(lineas)
        self.dibujar(r)
        self.resultado = r

    def dibujar(self, r):
        """Una caja por proyecto: verde = seleccionado, gris = descartado; debajo dp[i]."""
        c = self.canvas
        c.delete("all")
        ancho = self.ancho_canvas()
        n = len(r["proyectos"])
        margen = 16
        celda = (ancho - 2 * margen) / n
        caja = min(celda - 10, 96)
        y0, y1 = 34, 120
        for k, (nombre, beneficio) in enumerate(r["proyectos"], start=1):
            cx = margen + (k - 0.5) * celda
            elegido = k in r["indices_seleccionados"]
            relleno = "#D8F3E6" if elegido else "#EEF1F5"
            borde = COLOR_EXITO if elegido else "#B8C2CF"
            c.create_rectangle(cx - caja / 2, y0, cx + caja / 2, y1, fill=relleno,
                               outline=borde, width=2)
            c.create_text(cx, y0 + 18, text=nombre, font=(FUENTE, 12, "bold"),
                          fill=COLOR_TEXTO)
            c.create_text(cx, y0 + 42, text=f"S/ {beneficio:,}", font=(FUENTE, 10),
                          fill=COLOR_TEXTO)
            if caja >= 88:
                etiqueta = "✔ elegido" if elegido else "✗ descartado"
            else:
                etiqueta = "✔ sí" if elegido else "✗ no"
            c.create_text(cx, y0 + 66, text=etiqueta,
                          font=(FUENTE, 10, "bold"), fill=COLOR_EXITO if elegido else COLOR_SUAVE)
            c.create_text(cx, y1 + 22, text=f"dp[{k}]", font=(FUENTE, 9), fill=COLOR_SUAVE)
            c.create_text(cx, y1 + 40, text=f"{r['dp'][k]:,}", font=(FUENTE, 11, "bold"),
                          fill=COLOR_PRIMARIO)
        c.create_text(margen, 12, anchor="w", font=(FUENTE, 10), fill=COLOR_SUAVE,
                      text="Proyectos en orden · los elegidos nunca son vecinos · debajo: valor de la tabla dp[i]")


# ═══════════════════════════════════════════════════════════════════════════════════
# Pantalla de inicio
# ═══════════════════════════════════════════════════════════════════════════════════
class ModuloInicio(tk.Frame):
    titulo = "Inicio"

    def __init__(self, padre, app):
        super().__init__(padre, bg=COLOR_FONDO)
        tk.Label(self, text="Sistema inteligente de optimización", font=(FUENTE, 26, "bold"),
                 bg=COLOR_FONDO, fg=COLOR_TEXTO, anchor="w").pack(fill="x", padx=28, pady=(26, 0))
        tk.Label(self, text=("Herramienta de SmartOptimizer S.A.C. para administrar recursos de forma "
                             "eficiente. Cada módulo resuelve su problema con Programación Dinámica: "
                             "divide el problema en subproblemas, guarda sus soluciones en una tabla "
                             "y las reutiliza para obtener la solución óptima sin cálculos repetidos."),
                 font=F_SUBTITULO, bg=COLOR_FONDO, fg=COLOR_SUAVE, justify="left",
                 wraplength=1000, anchor="w").pack(fill="x", padx=28, pady=(6, 22))

        fila = tk.Frame(self, bg=COLOR_FONDO)
        fila.pack(fill="x", padx=28)
        modulos = (
            ("01", "Rutas de desplazamiento", "Costo mínimo acumulado para llegar del punto "
             "inicial al destino avanzando 1, 2 o 3 posiciones.", "dp[i] = min(dp[i-p] + costo(p))",
             "rutas"),
            ("02", "Ingreso de técnicos", "Número de formas de alcanzar un nivel de certificación "
             "avanzando 1, 2 o 3 niveles.", "f(n) = f(n-1) + f(n-2) + f(n-3)", "certificacion"),
            ("03", "Selección de proyectos", "Beneficio máximo eligiendo proyectos sin tomar dos "
             "consecutivos.", "dp[i] = max(dp[i-1], dp[i-2]+b)", "proyectos"),
        )
        for num, nombre, texto, formula, clave in modulos:
            marco = tk.Frame(fila, bg=COLOR_PANEL, highlightbackground=COLOR_BORDE,
                             highlightthickness=1)
            marco.pack(side="left", fill="both", expand=True, padx=(0, 16))
            tk.Label(marco, text=f"CASUÍSTICA {num}", font=(FUENTE, 11, "bold"), bg=COLOR_PANEL,
                     fg=COLOR_ACENTO, anchor="w").pack(fill="x", padx=16, pady=(16, 0))
            tk.Label(marco, text=nombre, font=(FUENTE, 17, "bold"), bg=COLOR_PANEL,
                     fg=COLOR_PRIMARIO, anchor="w").pack(fill="x", padx=16)
            tk.Label(marco, text=texto, font=F_NORMAL, bg=COLOR_PANEL, fg=COLOR_TEXTO,
                     wraplength=270, justify="left", anchor="w").pack(fill="x", padx=16, pady=8)
            tk.Label(marco, text=formula, font=("Menlo", 10), bg="#F3F6FA", fg=COLOR_PRIMARIO,
                     anchor="w", padx=8, pady=6).pack(fill="x", padx=16)
            ttk.Button(marco, text="Abrir módulo →", style="Primario.TButton",
                       command=lambda k=clave: app.mostrar(k)).pack(anchor="w", padx=16, pady=16)

        marco, interior = tarjeta(self, "¿Cómo usar el sistema?")
        marco.pack(fill="x", padx=(28, 44), pady=(22, 0))
        pasos = ("1.  Elija un módulo en el menú de la izquierda o con el botón «Abrir módulo».",
                 "2.  Ingrese o modifique los datos de entrada (vienen cargados los del enunciado).",
                 "3.  Presione «Calcular»: verá la respuesta, el gráfico, la tabla DP y el procedimiento.",
                 "4.  «Datos del enunciado» restaura los valores originales de la casuística.")
        for paso in pasos:
            tk.Label(interior, text=paso, font=F_NORMAL, bg=COLOR_PANEL, fg=COLOR_TEXTO,
                     anchor="w").pack(fill="x", pady=2)


# ═══════════════════════════════════════════════════════════════════════════════════
# Ventana principal
# ═══════════════════════════════════════════════════════════════════════════════════
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SmartOptimizer S.A.C. – Sistema de optimización")
        self.geometry(f"{ANCHO}x{ALTO}+40+30")
        self.minsize(1200, 800)
        self.configure(bg=COLOR_FONDO)
        self.configurar_estilos()

        # ── Barra superior
        cabecera = tk.Frame(self, bg=COLOR_PRIMARIO, height=58)
        cabecera.pack(fill="x")
        cabecera.pack_propagate(False)
        tk.Label(cabecera, text="◆ SmartOptimizer S.A.C.", font=(FUENTE, 18, "bold"),
                 bg=COLOR_PRIMARIO, fg="white").pack(side="left", padx=18)
        tk.Label(cabecera, text="Optimización de recursos con Programación Dinámica · Python + Tkinter",
                 font=F_PEQUENA, bg=COLOR_PRIMARIO, fg="#C9D6E8").pack(side="right", padx=18)

        # ── Barra de estado inferior
        self.var_estado = tk.StringVar(value="Listo.")
        tk.Label(self, textvariable=self.var_estado, font=F_PEQUENA, bg="#E6EAF0",
                 fg=COLOR_SUAVE, anchor="w", padx=12, pady=4).pack(side="bottom", fill="x")

        # ── Menú lateral
        lateral = tk.Frame(self, bg=COLOR_PANEL, width=210, highlightbackground=COLOR_BORDE,
                           highlightthickness=1)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        tk.Label(lateral, text="MÓDULOS", font=(FUENTE, 10, "bold"), bg=COLOR_PANEL,
                 fg=COLOR_SUAVE, anchor="w").pack(fill="x", padx=18, pady=(18, 6))

        contenedor = tk.Frame(self, bg=COLOR_FONDO)
        contenedor.pack(side="left", fill="both", expand=True)
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)

        self.modulos, self.botones_menu = {}, {}
        definicion = (("inicio", "⌂  Inicio", ModuloInicio),
                      ("rutas", "①  Rutas", ModuloRutas),
                      ("certificacion", "②  Certificación", ModuloCertificacion),
                      ("proyectos", "③  Proyectos", ModuloProyectos))
        for clave, texto, clase in definicion:
            boton = tk.Label(lateral, text=texto, font=(FUENTE, 13), bg=COLOR_PANEL,
                             fg=COLOR_TEXTO, anchor="w", padx=18, pady=10, cursor="hand2")
            boton.pack(fill="x")
            boton.bind("<Button-1>", lambda _e, k=clave: self.mostrar(k))
            self.botones_menu[clave] = boton
        for clave, texto, clase in definicion:
            modulo = clase(contenedor, self)
            modulo.grid(row=0, column=0, sticky="nsew")  # todos en la misma celda
            self.modulos[clave] = modulo

        tk.Label(lateral, text="Práctica de campo\nSemana 5 · UPN\nAnálisis de Algoritmos", font=(FUENTE, 10), bg=COLOR_PANEL,
                 fg=COLOR_SUAVE, justify="left", anchor="w").pack(side="bottom", fill="x",
                                                                  padx=18, pady=16)
        self.mostrar("inicio")
        # los gráficos dependen del ancho real del Canvas: se redibujan al mostrar la ventana
        self.after(150, self.recalcular_todo)

    def configurar_estilos(self):
        estilo = ttk.Style(self)
        estilo.theme_use("clam")  # tema que respeta los colores en todos los sistemas
        estilo.configure(".", font=F_NORMAL, background=COLOR_PANEL, foreground=COLOR_TEXTO)
        estilo.configure("TEntry", fieldbackground="white", foreground=COLOR_TEXTO, padding=4)
        estilo.configure("TSpinbox", fieldbackground="white", foreground=COLOR_TEXTO, padding=4,
                         arrowcolor=COLOR_PRIMARIO)
        estilo.configure("Primario.TButton", background=COLOR_PRIMARIO, foreground="white",
                         font=F_NEGRITA, padding=(14, 6), borderwidth=0)
        estilo.map("Primario.TButton", background=[("active", COLOR_PRIMARIO_2)])
        estilo.configure("Secundario.TButton", background="#E8EDF4", foreground=COLOR_PRIMARIO,
                         font=F_NORMAL, padding=(12, 6), borderwidth=0)
        estilo.map("Secundario.TButton", background=[("active", "#DCE3EE")])
        estilo.configure("Chico.TButton", background="#EEF2F7", foreground=COLOR_TEXTO,
                         font=F_PEQUENA, padding=(8, 3), borderwidth=0)
        estilo.map("Chico.TButton", background=[("active", "#DCE3EE")])
        estilo.configure("Panel.TCheckbutton", background=COLOR_PANEL, foreground=COLOR_TEXTO,
                         font=F_NORMAL, indicatorbackground="white")
        estilo.map("Panel.TCheckbutton", background=[("active", COLOR_PANEL)],
                   indicatorbackground=[("selected", COLOR_PRIMARIO)])
        estilo.configure("DP.Treeview", background="white", fieldbackground="white",
                         foreground=COLOR_TEXTO, rowheight=24, font=F_PEQUENA, borderwidth=0)
        estilo.configure("DP.Treeview.Heading", background="#E8EDF4", foreground=COLOR_PRIMARIO,
                         font=(FUENTE, 11, "bold"), relief="flat", padding=(4, 5))
        estilo.map("DP.Treeview", background=[("selected", "#BFD3EE")],
                   foreground=[("selected", COLOR_TEXTO)])
        estilo.configure("TScrollbar", background="#E3E8EF", troughcolor=COLOR_PANEL,
                         arrowcolor=COLOR_SUAVE, borderwidth=0)

    def mostrar(self, clave):
        """Muestra el módulo elegido (los demás quedan debajo) y marca su botón en el menú."""
        self.modulos[clave].tkraise()
        for k, boton in self.botones_menu.items():
            activo = k == clave
            boton.config(bg="#E8EEF7" if activo else COLOR_PANEL,
                         fg=COLOR_PRIMARIO if activo else COLOR_TEXTO,
                         font=(FUENTE, 13, "bold" if activo else "normal"))
        self.estado(f"Módulo activo: {self.modulos[clave].titulo}")

    def recalcular_todo(self):
        for modulo in self.modulos.values():
            if isinstance(modulo, ModuloBase):
                modulo.calcular()
        self.estado("Listo. Seleccione un módulo de optimización.")

    def estado(self, texto):
        self.var_estado.set(texto)


# ═══════════════════════════════════════════════════════════════════════════════════
# Modo evidencia: ejecuta escenarios de prueba y guarda capturas de la ventana
# ═══════════════════════════════════════════════════════════════════════════════════
def modo_evidencia(app, carpeta):
    from captura import capturar_ventana

    os.makedirs(carpeta, exist_ok=True)
    rutas, cert, proy = (app.modulos[k] for k in ("rutas", "certificacion", "proyectos"))
    registro = []

    def anotar(nombre, modulo):
        texto = modulo.mensaje.cget("text") if isinstance(modulo, ModuloBase) else ""
        registro.append(f"{nombre}: {texto}")

    def caso1_otros():
        app.mostrar("rutas")
        rutas.cargar(0, 10, {1: 10, 2: 15, 3: 32})
        rutas.calcular()

    def caso1_sin_ruta():
        rutas.cargar(0, 7, {2: 18, 4: 30})
        rutas.calcular()

    def caso1_error():
        rutas.cargar(0, 10, {1: 10, 2: 18, 3: 25})
        rutas.var_destino.set("diez")
        rutas.calcular()

    def caso2_n12():
        app.mostrar("certificacion")
        cert.cargar(12, (1, 2))
        cert.calcular()

    def caso2_error():
        cert.cargar(8, ())
        cert.calcular()

    def caso3_modificado():
        app.mostrar("proyectos")
        proy.restablecer()
        # el usuario cambia el beneficio de P2 y agrega un noveno proyecto
        primero = proy.lista.get_children()[1]
        proy.lista.selection_set(primero)
        proy.al_seleccionar()
        proy.var_beneficio.set("9000")
        proy.modificar()
        proy.var_nombre.set("P9")
        proy.var_beneficio.set("5500")
        proy.agregar()

    def caso3_error():
        proy.var_nombre.set("P10")
        proy.var_beneficio.set("-800")
        proy.agregar()

    escenarios = [
        ("01_inicio", lambda: app.mostrar("inicio"), None),
        ("02_caso1_enunciado", lambda: (app.mostrar("rutas"), rutas.restablecer()), rutas),
        ("03_caso1_otros_costos", caso1_otros, rutas),
        ("04_caso1_sin_ruta", caso1_sin_ruta, rutas),
        ("05_caso1_validacion", caso1_error, rutas),
        ("06_caso2_enunciado", lambda: (app.mostrar("certificacion"), cert.restablecer()), cert),
        ("07_caso2_n12_saltos12", caso2_n12, cert),
        ("08_caso2_validacion", caso2_error, cert),
        ("09_caso3_enunciado", lambda: (app.mostrar("proyectos"), proy.restablecer()), proy),
        ("10_caso3_modificado", caso3_modificado, proy),
        ("11_caso3_validacion", caso3_error, proy),
    ]

    def siguiente(k=0):
        if k == len(escenarios):
            with open(os.path.join(carpeta, "escenarios_gui.txt"), "w", encoding="utf-8") as f:
                f.write("\n".join(registro) + "\n")
            print("Evidencias guardadas en", os.path.abspath(carpeta))
            app.destroy()
            return
        nombre, accion, modulo = escenarios[k]
        accion()

        def tomar():
            ok = capturar_ventana(app, os.path.join(carpeta, nombre + ".png"))
            anotar(nombre, modulo)
            print(f"[{'OK' if ok else '--'}] {nombre}.png")
            app.after(300, lambda: siguiente(k + 1))
        app.after(700, tomar)

    app.after(1200, siguiente)


def main():
    parser = argparse.ArgumentParser(description="SmartOptimizer - Programación Dinámica")
    parser.add_argument("--evidencia", metavar="CARPETA",
                        help="ejecuta escenarios de prueba y guarda capturas en CARPETA")
    args = parser.parse_args()
    app = App()
    if args.evidencia:
        app.attributes("-topmost", True)
        modo_evidencia(app, args.evidencia)
    app.mainloop()


if __name__ == "__main__":
    sys.exit(main())
