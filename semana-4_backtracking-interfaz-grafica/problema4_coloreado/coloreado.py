import argparse
import math
import os
import sys
import time


class Grafo:
    def __init__(self):
        self.nodos = []
        self.aristas = set()

    def agregar_nodo(self, x, y, etiqueta=None):
        self.nodos.append([x, y, etiqueta or str(len(self.nodos) + 1)])
        return len(self.nodos) - 1

    def alternar_arista(self, i, j):
        if i == j:
            return
        par = (min(i, j), max(i, j))
        if par in self.aristas:
            self.aristas.discard(par)
        else:
            self.aristas.add(par)

    def eliminar_nodo(self, i):
        del self.nodos[i]
        nuevas = set()
        for a, b in self.aristas:
            if i in (a, b):
                continue
            nuevas.add((a - (a > i), b - (b > i)))
        self.aristas = nuevas
        for k, nodo in enumerate(self.nodos):
            if nodo[2].isdigit():
                nodo[2] = str(k + 1)

    def adyacencia(self):
        ady = [[] for _ in self.nodos]
        for a, b in sorted(self.aristas):
            ady[a].append(b)
            ady[b].append(a)
        return ady


def ejemplo_sudamerica():
    paises = [("PE", 250, 290), ("BR", 520, 260), ("CO", 290, 110), ("EC", 170, 190),
              ("BO", 390, 360), ("CL", 300, 520), ("AR", 410, 540), ("PY", 480, 430),
              ("UY", 540, 530), ("VE", 420, 70), ("GY", 540, 60), ("SR", 620, 90), ("GF", 690, 140)]
    fronteras = [("AR", "BO"), ("AR", "BR"), ("AR", "CL"), ("AR", "PY"), ("AR", "UY"),
                 ("BO", "BR"), ("BO", "CL"), ("BO", "PY"), ("BO", "PE"), ("BR", "CO"),
                 ("BR", "GF"), ("BR", "GY"), ("BR", "PY"), ("BR", "PE"), ("BR", "SR"),
                 ("BR", "UY"), ("BR", "VE"), ("CL", "PE"), ("CO", "EC"), ("CO", "PE"),
                 ("CO", "VE"), ("EC", "PE"), ("GY", "SR"), ("GY", "VE"), ("SR", "GF")]
    g = Grafo()
    idx = {}
    for nombre, x, y in paises:
        idx[nombre] = g.agregar_nodo(x, y, nombre)
    for a, b in fronteras:
        g.alternar_arista(idx[a], idx[b])
    return g


def ejemplo_circular(n_ext, conexiones, centro=False, interior=None):
    g = Grafo()
    cx, cy, r = 400, 300, 230
    for k in range(n_ext):
        ang = -math.pi / 2 + 2 * math.pi * k / n_ext
        g.agregar_nodo(cx + r * math.cos(ang), cy + r * math.sin(ang))
    if interior:
        for k in range(interior):
            ang = -math.pi / 2 + 2 * math.pi * k / interior
            g.agregar_nodo(cx + r * 0.45 * math.cos(ang), cy + r * 0.45 * math.sin(ang))
    if centro:
        g.agregar_nodo(cx, cy)
    for a, b in conexiones(len(g.nodos)):
        g.alternar_arista(a, b)
    return g


EJEMPLOS = {
    "Mapa de Sudamérica (13 países)": ejemplo_sudamerica,
    "Grafo de Petersen": lambda: ejemplo_circular(
        5, lambda n: [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
        + [(5 + i, 5 + (i + 2) % 5) for i in range(5)], interior=5),
    "Rueda W5 (ciclo impar + centro)": lambda: ejemplo_circular(
        5, lambda n: [(i, (i + 1) % 5) for i in range(5)] + [(i, 5) for i in range(5)], centro=True),
    "Ciclo C6 (par)": lambda: ejemplo_circular(6, lambda n: [(i, (i + 1) % 6) for i in range(6)]),
    "Completo K5": lambda: ejemplo_circular(5, lambda n: [(i, j) for i in range(5) for j in range(i + 1, 5)]),
}


class ColoreadoBacktracking:
    def __init__(self, ady, k):
        self.ady, self.k, self.n = ady, k, len(ady)
        self.color = [-1] * self.n
        self.intentos = 0
        self.asignaciones = 0
        self.retrocesos = 0

    def pasos(self):
        ok = yield from self._backtrack(0)
        yield ("fin", ok, None, None)

    def _backtrack(self, i):
        if i == self.n:
            return True
        for c in range(self.k):
            self.intentos += 1
            yield ("probar", i, c, None)

            vecino = next((j for j in self.ady[i] if self.color[j] == c), None)
            if vecino is not None:
                yield ("conflicto", i, c, vecino)
                continue
            self.color[i] = c
            self.asignaciones += 1
            yield ("asignar", i, c, None)
            if (yield from self._backtrack(i + 1)):
                return True
            self.color[i] = -1
            self.retrocesos += 1
            yield ("retroceder", i, c, None)
        return False


def colorear(ady, k):
    r = ColoreadoBacktracking(ady, k)
    t0 = time.perf_counter()
    ok = False
    for ev in r.pasos():
        if ev[0] == "fin":
            ok = ev[1]
    return ok, r, time.perf_counter() - t0


def numero_cromatico(ady):
    if not ady:
        return 0
    for k in range(1, len(ady) + 1):
        if colorear(ady, k)[0]:
            return k


def es_coloreo_valido(ady, color, k):
    return all(0 <= c < k for c in color) and \
        all(color[i] != color[j] for i in range(len(ady)) for j in ady[i])


from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (QApplication, QColorDialog, QComboBox, QGraphicsScene,
                               QGraphicsView, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
                               QMainWindow, QPushButton, QSlider, QSpinBox, QVBoxLayout,
                               QWidget)

PALETA_INICIAL = ["#6d28d9", "#a855f7", "#c026d3", "#8b5cf6",
                  "#d946ef", "#4c1d95", "#a21caf", "#e9d5ff"]
VELOCIDADES = [1, 2, 4, 8, 15, 30, 60, 150, 500]
RADIO = 24
ANCHO_ESCENA, ALTO_ESCENA = 760, 640

ESTILO = """
QMainWindow, QWidget#raiz { background: #f6f3fa; }
QGroupBox { background: white; border: 1px solid #d6cbe6; border-radius: 10px;
            margin-top: 14px; padding: 8px; font-weight: bold; color: #1c142d; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }
QPushButton { background: #6d28d9; color: white; border: none; border-radius: 7px;
              padding: 7px 10px; font-weight: bold; }
QPushButton:hover { background: #8b5cf6; }
QPushButton:disabled { background: #b8a6d9; }
QSpinBox, QComboBox { padding: 3px 6px; border: 1px solid #b8a6d9; border-radius: 6px; background: white; }
QLabel { color: #1c142d; }
"""


def texto_contraste(color):
    lum = 0.299 * color.red() + 0.587 * color.green() + 0.114 * color.blue()
    return QColor(28, 20, 45) if lum > 150 else QColor(255, 255, 255)


class VistaGrafo(QGraphicsView):
    def __init__(self, ventana):
        super().__init__()
        self.v = ventana
        self.escena = QGraphicsScene(0, 0, ANCHO_ESCENA, ALTO_ESCENA)
        self.setScene(self.escena)
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(QColor(255, 255, 255))
        self.seleccionado = None
        self.arrastre = None
        self.movido = False

    def nodo_en(self, p):
        for i in range(len(self.v.grafo.nodos) - 1, -1, -1):
            x, y, _ = self.v.grafo.nodos[i]
            if math.hypot(p.x() - x, p.y() - y) <= RADIO:
                return i
        return None

    def arista_en(self, p):
        for a, b in self.v.grafo.aristas:
            x1, y1, _ = self.v.grafo.nodos[a]
            x2, y2, _ = self.v.grafo.nodos[b]
            dx, dy = x2 - x1, y2 - y1
            largo2 = dx * dx + dy * dy or 1
            t = max(0, min(1, ((p.x() - x1) * dx + (p.y() - y1) * dy) / largo2))
            if math.hypot(p.x() - (x1 + t * dx), p.y() - (y1 + t * dy)) <= 6:
                return (a, b)
        return None

    def mousePressEvent(self, e):
        if not self.v.puede_editar():
            return
        p = self.mapToScene(e.position().toPoint())
        i = self.nodo_en(p)
        if e.button() == Qt.RightButton:
            if i is not None:
                self.v.grafo.eliminar_nodo(i)
                self.seleccionado = None
                self.v.grafo_cambiado("Nodo eliminado")
            else:
                arista = self.arista_en(p)
                if arista:
                    self.v.grafo.aristas.discard(arista)
                    self.v.grafo_cambiado("Arista eliminada")
            return
        if i is not None:
            self.arrastre, self.movido, self.inicio = i, False, p
        else:
            self.v.grafo.agregar_nodo(p.x(), p.y())
            self.seleccionado = None
            self.v.grafo_cambiado(f"Nodo {len(self.v.grafo.nodos)} agregado")

    def mouseMoveEvent(self, e):
        if self.arrastre is None:
            return
        p = self.mapToScene(e.position().toPoint())
        if self.movido or math.hypot(p.x() - self.inicio.x(), p.y() - self.inicio.y()) > 4:
            self.movido = True
            nodo = self.v.grafo.nodos[self.arrastre]
            nodo[0] = min(max(p.x(), RADIO), ANCHO_ESCENA - RADIO)
            nodo[1] = min(max(p.y(), RADIO), ALTO_ESCENA - RADIO)
            self.redibujar()

    def mouseReleaseEvent(self, e):
        if self.arrastre is None:
            return
        i, self.arrastre = self.arrastre, None
        if self.movido:
            return

        if self.seleccionado is None:
            self.seleccionado = i
            self.redibujar()
        elif self.seleccionado == i:
            self.seleccionado = None
            self.redibujar()
        else:
            a = self.seleccionado
            self.seleccionado = None
            self.v.grafo.alternar_arista(a, i)
            g = self.v.grafo
            self.v.grafo_cambiado(f"Arista {g.nodos[a][2]} - {g.nodos[i][2]}")

    def redibujar(self):
        esc = self.escena
        esc.clear()
        g, v = self.v.grafo, self.v
        ev = v.evento
        tipo = ev[0] if ev else None

        for a, b in g.aristas:
            x1, y1, _ = g.nodos[a]
            x2, y2, _ = g.nodos[b]
            pen = QPen(QColor(184, 166, 217), 2.5)
            if tipo == "conflicto" and {a, b} == {ev[1], ev[3]}:
                pen = QPen(QColor(190, 24, 93), 6)
            esc.addLine(x1, y1, x2, y2, pen)

        fuente = QFont("Helvetica", 11, QFont.Bold)
        for i, (x, y, etiqueta) in enumerate(g.nodos):
            c = v.colores[i] if i < len(v.colores) else -1
            relleno = QColor(v.paleta[c]) if c >= 0 else QColor(255, 255, 255)
            borde = QPen(QColor(28, 20, 45), 2)
            texto = etiqueta
            if ev and tipo != "fin" and ev[1] == i:
                col = QColor(v.paleta[ev[2]])
                if tipo in ("probar", "conflicto"):
                    relleno = QColor(col.red(), col.green(), col.blue(), 90)
                    borde = QPen(col.darker(130), 5, Qt.DashLine)
                elif tipo == "asignar":
                    borde = QPen(QColor(28, 20, 45), 4)
                elif tipo == "retroceder":
                    relleno = QColor(226, 214, 240)
                    borde = QPen(QColor(124, 58, 237), 4)
                    texto = "↩"
            if i == self.seleccionado:
                borde = QPen(QColor(190, 24, 93), 5)
            esc.addEllipse(x - RADIO, y - RADIO, 2 * RADIO, 2 * RADIO, borde, QBrush(relleno))
            t = esc.addText(texto, fuente)
            t.setDefaultTextColor(texto_contraste(relleno) if relleno.alpha() == 255 else QColor(28, 20, 45))
            br = t.boundingRect()
            t.setPos(x - br.width() / 2, y - br.height() / 2)
        if not g.nodos:
            t = esc.addText("Haga clic para agregar nodos · clic en dos nodos para unirlos\n"
                            "o cargue un grafo de ejemplo desde el panel izquierdo", QFont("Helvetica", 13))
            t.setDefaultTextColor(QColor(112, 101, 130))
            t.setPos(180, 280)


class VentanaColoreado(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Problema 4 - Coloreado de grafos con backtracking")
        self.resize(1120, 720)
        self.grafo = ejemplo_sudamerica()
        self.paleta = list(PALETA_INICIAL)
        self.colores = []
        self.evento = None
        self.res = None
        self.gen = None
        self.estado = "edicion"
        self.acum = 0.0
        self.t_inicio = None
        self.t_anim = 0.0

        raiz = QWidget(objectName="raiz")
        self.setCentralWidget(raiz)
        principal = QHBoxLayout(raiz)
        principal.setContentsMargins(14, 14, 14, 14)
        principal.setSpacing(12)

        izq = QVBoxLayout()
        titulo = QLabel("Coloreado de grafos")
        titulo.setStyleSheet("font-size: 22px; font-weight: bold;")
        izq.addWidget(titulo)

        g_con = QGroupBox("1. Construir el grafo")
        lc = QVBoxLayout(g_con)
        ayuda = QLabel("Clic: agregar nodo · clic en 2 nodos: arista\nArrastrar: mover · clic derecho: borrar")
        ayuda.setStyleSheet("font-weight: normal; color: #6f6585;")
        lc.addWidget(ayuda)
        self.combo = QComboBox()
        self.combo.addItems(EJEMPLOS.keys())
        lc.addWidget(self.combo)
        fila = QHBoxLayout()
        b = QPushButton("Cargar ejemplo"); b.clicked.connect(self.cargar_ejemplo); fila.addWidget(b)
        b = QPushButton("Grafo vacío"); b.clicked.connect(self.vaciar); fila.addWidget(b)
        lc.addLayout(fila)
        izq.addWidget(g_con)

        g_col = QGroupBox("2. Colores disponibles")
        lk = QVBoxLayout(g_col)
        fila = QHBoxLayout()
        fila.addWidget(QLabel("k (máx. colores):"))
        self.spin_k = QSpinBox()
        self.spin_k.setRange(1, 8)
        self.spin_k.setValue(4)
        self.spin_k.valueChanged.connect(self.actualizar_paleta)
        fila.addWidget(self.spin_k)
        lk.addLayout(fila)
        rejilla = QGridLayout()
        self.muestras = []
        for i in range(8):
            m = QPushButton(str(i + 1))
            m.setFixedSize(54, 34)
            m.clicked.connect(lambda _=False, i=i: self.elegir_color(i))
            rejilla.addWidget(m, i // 4, i % 4)
            self.muestras.append(m)
        lk.addLayout(rejilla)
        nota = QLabel("Clic en una muestra para cambiar su color")
        nota.setStyleSheet("font-weight: normal; color: #6f6585;")
        lk.addWidget(nota)
        izq.addWidget(g_col)

        g_ej = QGroupBox("3. Ejecutar backtracking")
        le = QGridLayout(g_ej)
        self.btn_colorear = QPushButton("Colorear")
        self.btn_colorear.clicked.connect(self.colorear)
        self.btn_pausa = QPushButton("Pausa")
        self.btn_pausa.clicked.connect(self.pausa)
        b_paso = QPushButton("Paso"); b_paso.clicked.connect(self.paso)
        b_rein = QPushButton("Quitar colores"); b_rein.clicked.connect(self.quitar_colores)
        le.addWidget(self.btn_colorear, 0, 0); le.addWidget(self.btn_pausa, 0, 1)
        le.addWidget(b_paso, 1, 0); le.addWidget(b_rein, 1, 1)
        le.addWidget(QLabel("Velocidad:"), 2, 0)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, len(VELOCIDADES) - 1)
        self.slider.setValue(4)
        le.addWidget(self.slider, 2, 1)
        izq.addWidget(g_ej)

        self.lbl_resultado = QLabel("")
        self.lbl_resultado.setWordWrap(True)
        self.lbl_resultado.setStyleSheet("font-size: 15px; font-weight: bold; padding: 6px;")
        izq.addWidget(self.lbl_resultado)
        izq.addStretch(1)
        cont = QWidget(); cont.setLayout(izq); cont.setFixedWidth(310)
        principal.addWidget(cont)

        self.vista = VistaGrafo(self)
        principal.addWidget(self.vista, 1)

        self.timer = QTimer(self)
        self.timer.timeout.connect(lambda: self.tick(0.016))
        self.setStyleSheet(ESTILO)
        self.actualizar_paleta()
        self.grafo_cambiado("Ejemplo: mapa de Sudamérica")

    def actualizar_paleta(self):
        k = self.spin_k.value()
        for i, m in enumerate(self.muestras):
            activo = i < k
            color = QColor(self.paleta[i])
            m.setStyleSheet(f"background: {self.paleta[i] if activo else '#ece7f5'};"
                            f"color: {texto_contraste(color).name() if activo else '#b8a6d9'};"
                            f"border: 2px solid {'#1c142d' if activo else '#d6cbe6'};")
        self.vista.redibujar()

    def elegir_color(self, i):
        color = QColorDialog.getColor(QColor(self.paleta[i]), self, f"Color {i + 1}")
        if color.isValid():
            self.paleta[i] = color.name()
            self.actualizar_paleta()

    def puede_editar(self):
        if self.estado in ("corriendo", "pausado"):
            return False
        if self.estado == "terminado":
            self.quitar_colores()
        return True

    def grafo_cambiado(self, mensaje=None):
        self.colores = [-1] * len(self.grafo.nodos)
        self.evento = None
        self.vista.redibujar()

    def cargar_ejemplo(self):
        if self.estado in ("corriendo", "pausado"):
            return
        self.grafo = EJEMPLOS[self.combo.currentText()]()
        self.quitar_colores()
        self.grafo_cambiado()

    def vaciar(self):
        if self.estado in ("corriendo", "pausado"):
            return
        self.grafo = Grafo()
        self.quitar_colores()
        self.grafo_cambiado()

    def colorear(self):
        if not self.grafo.nodos:
            return
        self.quitar_colores()
        k = self.spin_k.value()
        self.res = ColoreadoBacktracking(self.grafo.adyacencia(), k)
        self.colores = self.res.color
        self.gen = self.res.pasos()
        self.estado = "corriendo"
        self.t_anim = 0.0
        self.lbl_resultado.setText("Coloreando...")
        self.lbl_resultado.setStyleSheet("font-size: 15px; font-weight: bold; color: #6d28d9; padding: 6px;")
        self.timer.start(16)

    def pausa(self):
        if self.estado == "corriendo":
            self.estado = "pausado"
            self.btn_pausa.setText("Continuar")
        elif self.estado == "pausado":
            self.estado = "corriendo"
            self.btn_pausa.setText("Pausa")

    def paso(self):
        if self.estado == "edicion":
            self.colorear()
        if self.estado in ("corriendo", "pausado"):
            self.estado = "pausado"
            self.btn_pausa.setText("Continuar")
            self.avanzar()

    def quitar_colores(self):
        self.timer.stop()
        self.estado = "edicion"
        self.res = None
        self.gen = None
        self.evento = None
        self.colores = [-1] * len(self.grafo.nodos)
        self.btn_pausa.setText("Pausa")
        self.lbl_resultado.setText("")
        self.vista.redibujar()

    def tick(self, dt, parar=None):
        if self.estado != "corriendo":
            return
        self.t_anim += dt
        self.acum += dt * VELOCIDADES[self.slider.value()]
        k = int(self.acum)
        self.acum -= k
        for _ in range(k):
            if not self.avanzar() or (parar and parar()):
                break
        if k:
            self.refrescar()

    def avanzar(self):
        ev = next(self.gen)
        self.evento = ev
        tipo, i, c, vecino = ev
        if tipo == "fin":
            self.terminar(i)
            return False
        return True

    def terminar(self, ok):
        self.timer.stop()
        self.estado = "terminado"
        k = self.spin_k.value()
        if ok:
            usados = len(set(self.colores))
            self.lbl_resultado.setText(f"✔ SÍ es posible colorear el grafo con k = {k} "
                                       f"(se usaron {usados} colores).")
            self.lbl_resultado.setStyleSheet("font-size: 15px; font-weight: bold; color: #4c1d95; padding: 6px;")
        else:
            self.colores = [-1] * len(self.grafo.nodos)
            self.lbl_resultado.setText(f"✘ NO es posible colorear el grafo con k = {k}: se agotaron "
                                       f"todas las combinaciones.")
            self.lbl_resultado.setStyleSheet("font-size: 15px; font-weight: bold; color: #be185d; padding: 6px;")
        self.evento = None
        self.refrescar()

    def refrescar(self):
        self.vista.redibujar()


def main_evidencia(carpeta):
    from PySide6.QtCore import QPoint
    from PySide6.QtTest import QTest
    os.makedirs(carpeta, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv)
    v = VentanaColoreado()
    v.show()
    app.processEvents()

    def captura(nombre):
        app.processEvents()
        v.grab().save(os.path.join(carpeta, nombre))

    def correr_hasta(cond, limite=10 ** 6):
        for _ in range(limite):
            v.tick(1 / 60, cond)
            if cond() or v.estado != "corriendo":
                break
        v.refrescar()

    captura("p4_01_sudamerica_inicial.png")
    v.spin_k.setValue(3)
    v.colorear()
    v.slider.setValue(3)
    correr_hasta(lambda: v.evento and v.evento[0] == "retroceder" and v.res.retrocesos >= 3)
    v.pausa(); captura("p4_02_k3_retroceso.png"); v.pausa()
    v.slider.setValue(8)
    correr_hasta(lambda: False)
    captura("p4_03_k3_imposible.png")

    v.paleta[:4] = ["#6d28d9", "#a855f7", "#c026d3", "#8b5cf6"]
    v.spin_k.setValue(4)
    v.actualizar_paleta()
    v.colorear()
    v.slider.setValue(3)
    correr_hasta(lambda: v.evento and v.evento[0] == "conflicto" and v.res.intentos > 12)
    v.pausa(); captura("p4_04_k4_conflicto.png"); v.pausa()
    v.slider.setValue(8)
    correr_hasta(lambda: False)
    captura("p4_05_k4_resuelto.png")

    v.vaciar()
    vp = v.vista.viewport()
    puntos = [(200, 150), (420, 110), (600, 230), (540, 450), (300, 470), (150, 320), (390, 300)]
    for x, y in puntos:
        pos = v.vista.mapFromScene(QPointF(x, y))
        QTest.mouseClick(vp, Qt.LeftButton, Qt.NoModifier, pos)

    aristas = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (0, 2)]
    for a, b in aristas:
        for n in (a, b):
            x, y, _ = v.grafo.nodos[n]
            QTest.mouseClick(vp, Qt.LeftButton, Qt.NoModifier, v.vista.mapFromScene(QPointF(x, y)))
    captura("p4_06_grafo_usuario.png")
    v.spin_k.setValue(3)
    v.slider.setValue(8)
    v.colorear(); correr_hasta(lambda: False)
    captura("p4_07_usuario_k3.png")
    v.spin_k.setValue(4)
    v.colorear(); correr_hasta(lambda: False)
    captura("p4_08_usuario_k4.png")

    lineas = ["grafo;nodos;aristas;k;posible;intentos;asignaciones;retrocesos;tiempo_ms;cromatico;valido"]
    for nombre, fabrica in EJEMPLOS.items():
        g = fabrica()
        ady = g.adyacencia()
        chi = numero_cromatico(ady)
        for k in sorted({chi - 1, chi}):
            if k < 1:
                continue
            ok, r, t = colorear(ady, k)
            valido = es_coloreo_valido(ady, r.color, k) if ok else "-"
            lineas.append(f"{nombre};{len(g.nodos)};{len(g.aristas)};{k};{'Sí' if ok else 'No'};{r.intentos};"
                          f"{r.asignaciones};{r.retrocesos};{t * 1000:.3f};{chi};{valido}")
    with open(os.path.join(carpeta, "p4_resultados.csv"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Coloreado de grafos con backtracking")
    ap.add_argument("--evidencia", metavar="CARPETA", help="genera capturas automáticas")
    args = ap.parse_args()
    if args.evidencia:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        main_evidencia(args.evidencia)
    else:
        app = QApplication(sys.argv)
        ventana = VentanaColoreado()
        ventana.show()
        sys.exit(app.exec())
