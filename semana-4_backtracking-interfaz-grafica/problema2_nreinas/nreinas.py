import argparse
import os
import sys
import time


VALIDO, PODADO = "valido", "podado"


class NReinas:
    def __init__(self, n, registrar_podados=False, registrar_explorados=True):
        self.n = n
        self.registrar_podados = registrar_podados
        self.registrar_explorados = registrar_explorados
        self.soluciones = []
        self.explorados = 0
        self.podados = 0
        self.explorados_nivel = [0] * (n + 1)
        self.podados_nivel = [0] * (n + 1)

        self.nodos = [(-1, 0, -1, VALIDO)]
        self.id_prefijo = {(): 0}
        self.tiempo = 0.0

    def resolver(self):
        cols = []
        usadas = set()
        diag1 = set()
        diag2 = set()
        self.explorados = 1
        self.explorados_nivel[0] = 1

        def backtrack(f, id_padre):
            if f == self.n:
                self.soluciones.append(tuple(cols))
                return
            for c in range(self.n):
                if c in usadas or (f - c) in diag1 or (f + c) in diag2:
                    self.podados += 1
                    self.podados_nivel[f + 1] += 1
                    if self.registrar_podados:
                        self.nodos.append((id_padre, f + 1, c, PODADO))
                    continue

                cols.append(c)
                usadas.add(c); diag1.add(f - c); diag2.add(f + c)
                self.explorados += 1
                self.explorados_nivel[f + 1] += 1
                id_nodo = id_padre
                if self.registrar_explorados:
                    id_nodo = len(self.nodos)
                    self.nodos.append((id_padre, f + 1, c, VALIDO))
                    self.id_prefijo[tuple(cols)] = id_nodo
                backtrack(f + 1, id_nodo)

                cols.pop()
                usadas.discard(c); diag1.discard(f - c); diag2.discard(f + c)

        t0 = time.perf_counter()
        backtrack(0, 0)
        self.tiempo = time.perf_counter() - t0
        if not self.registrar_explorados:
            self._arbol_de_soluciones()
        return self.soluciones

    def _arbol_de_soluciones(self):
        for sol in self.soluciones:
            for k in range(1, self.n + 1):
                pref = sol[:k]
                if pref not in self.id_prefijo:
                    self.id_prefijo[pref] = len(self.nodos)
                    self.nodos.append((self.id_prefijo[sol[:k - 1]], k, sol[k - 1], VALIDO))

    def pasos(self):
        self.soluciones = []
        self.explorados = 1
        self.podados = 0
        cols = []
        usadas = set()
        diag1 = set()
        diag2 = set()
        t0 = time.perf_counter()

        def backtrack(f):
            if f == self.n:
                self.soluciones.append(tuple(cols))
                yield ("solucion", tuple(cols))
                return
            for c in range(self.n):
                yield ("probar", f, c)
                if c in usadas or (f - c) in diag1 or (f + c) in diag2:
                    self.podados += 1
                    yield ("podar", f, c)
                    continue
                cols.append(c)
                usadas.add(c); diag1.add(f - c); diag2.add(f + c)
                self.explorados += 1
                yield ("colocar", f, c)
                yield from backtrack(f + 1)
                cols.pop()
                usadas.discard(c); diag1.discard(f - c); diag2.discard(f + c)
                yield ("retroceder", f, c)

        yield from backtrack(0)
        self.tiempo = time.perf_counter() - t0
        yield ("fin",)


def es_solucion_valida(cols):
    n = len(cols)
    return all(cols[i] != cols[j] and abs(cols[i] - cols[j]) != j - i
               for i in range(n) for j in range(i + 1, n))


def crear_resolutor(n):
    if n <= 6:
        return NReinas(n, registrar_podados=True, registrar_explorados=True)
    if n <= 8:
        return NReinas(n, registrar_podados=False, registrar_explorados=True)
    return NReinas(n, registrar_podados=False, registrar_explorados=False)


from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QIntValidator, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QGroupBox, QHBoxLayout,
                               QLabel, QLineEdit, QMainWindow, QPushButton, QSlider, QVBoxLayout,
                               QWidget)

C_TINTA = QColor(28, 20, 45)
C_GRIS = QColor(112, 101, 130)
C_AZUL = QColor(109, 40, 217)
C_VERDE = QColor(76, 29, 149)
C_ROJO = QColor(190, 24, 93)
C_CLARA = QColor(237, 233, 254)
C_OSCURA = QColor(196, 181, 213)
C_PROBAR = QColor(254, 240, 138)
C_PODAR = QColor(251, 207, 232)
C_COLOCAR = QColor(216, 180, 254)
C_RETRO = QColor(226, 214, 240)

VELOCIDADES = [10, 30, 100, 300, 800, 2000, 5000, 12000, 30000]

ESTILO = """
QMainWindow, QWidget#raiz { background: #f6f3fa; }
QGroupBox { background: white; border: 1px solid #d6cbe6; border-radius: 10px;
            margin-top: 14px; padding: 10px; font-weight: bold; color: #1c142d; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }
QPushButton { background: #6d28d9; color: white; border: none; border-radius: 8px;
              padding: 8px 12px; font-weight: bold; }
QPushButton:hover { background: #8b5cf6; }
QPushButton:disabled { background: #b8a6d9; }
QLineEdit { padding: 4px 8px; font-size: 16px; border: 1px solid #b8a6d9; border-radius: 6px; background: white; }
QLabel { color: #1c142d; }
"""


def dibujar_corona(p, rect):
    x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
    puntos = [(0.12, 0.78), (0.18, 0.34), (0.34, 0.58), (0.50, 0.22), (0.66, 0.58),
              (0.82, 0.34), (0.88, 0.78)]
    poligono = QPolygonF([QPointF(x + px * w, y + py * h) for px, py in puntos])
    p.setPen(QPen(QColor(255, 255, 255), max(1.5, w * 0.04)))
    p.setBrush(QBrush(C_TINTA))
    p.drawPolygon(poligono)
    p.drawRoundedRect(QRectF(x + 0.12 * w, y + 0.76 * h, 0.76 * w, 0.12 * h), 3, 3)
    for px, py in ((0.18, 0.30), (0.50, 0.18), (0.82, 0.30)):
        p.drawEllipse(QPointF(x + px * w, y + py * h), w * 0.06, w * 0.06)


class TableroWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.n = 8
        self.cols = None
        self.resaltado = None
        self.color_resaltado = QColor(233, 213, 255)
        self.setMinimumSize(420, 420)

    def mostrar(self, n, cols, resaltado=None, color=None):
        self.n, self.cols = n, cols
        self.resaltado = resaltado
        if color is not None:
            self.color_resaltado = color
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        margen = 26
        lado = min(self.width(), self.height()) - 2 * margen
        celda = lado / self.n
        x0 = (self.width() - lado) / 2
        y0 = (self.height() - lado) / 2
        p.setFont(QFont("Helvetica", 10))
        for f in range(self.n):
            for c in range(self.n):
                color = C_CLARA if (f + c) % 2 == 0 else C_OSCURA
                if self.resaltado == (f, c):
                    color = self.color_resaltado
                p.fillRect(QRectF(x0 + c * celda, y0 + f * celda, celda, celda), color)
            p.setPen(C_GRIS)
            p.drawText(QRectF(x0 - margen, y0 + f * celda, margen - 6, celda),
                       Qt.AlignRight | Qt.AlignVCenter, str(f + 1))
            p.drawText(QRectF(x0 + f * celda, y0 + lado + 2, celda, margen - 6),
                       Qt.AlignHCenter | Qt.AlignTop, str(f + 1))
        p.setPen(QPen(C_TINTA, 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(QRectF(x0, y0, lado, lado))
        if self.cols:
            for f, c in enumerate(self.cols):
                r = QRectF(x0 + c * celda, y0 + f * celda, celda, celda)
                dibujar_corona(p, r.adjusted(celda * 0.1, celda * 0.08, -celda * 0.1, -celda * 0.08))
        p.end()


class LineaN(QLineEdit):
    def focusInEvent(self, e):
        super().focusInEvent(e)
        self.selectAll()

    def mousePressEvent(self, e):
        super().mousePressEvent(e)
        self.selectAll()


class VentanaNReinas(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Problema 2 - N-Reinas con backtracking")
        self.resize(1040, 740)
        self.res = None
        self.gen = None
        self.res_anim = None
        self.estado = "edicion"
        self.cols = []
        self.actual = 0
        self.acum = 0.0
        self.timer = QTimer(self)
        self.timer.timeout.connect(lambda: self.tick(0.016))

        raiz = QWidget(objectName="raiz")
        self.setCentralWidget(raiz)
        principal = QHBoxLayout(raiz)
        principal.setContentsMargins(18, 18, 18, 18)
        principal.setSpacing(16)

        izq = QVBoxLayout()
        titulo = QLabel("N-Reinas")
        titulo.setStyleSheet("font-size: 24px; font-weight: bold;")
        izq.addWidget(titulo)

        g_entrada = QGroupBox("Entrada")
        le = QVBoxLayout(g_entrada)
        fila_n = QHBoxLayout()
        fila_n.addWidget(QLabel("N (4 a 10):"))
        self.n_edit = LineaN("8")
        self.n_edit.setValidator(QIntValidator(4, 10, self))
        self.n_edit.setMaxLength(2)
        self.n_edit.setFixedWidth(80)
        self.n_edit.setAlignment(Qt.AlignCenter)
        self.n_edit.returnPressed.connect(self.alternar)
        fila_n.addWidget(self.n_edit)
        fila_n.addStretch(1)
        le.addLayout(fila_n)
        fila_b = QHBoxLayout()
        self.btn_resolver = QPushButton("Resolver")
        self.btn_resolver.clicked.connect(self.alternar)
        self.btn_paso = QPushButton("Paso")
        self.btn_paso.clicked.connect(self.paso)
        fila_b.addWidget(self.btn_resolver)
        fila_b.addWidget(self.btn_paso)
        le.addLayout(fila_b)
        fila_v = QHBoxLayout()
        fila_v.addWidget(QLabel("Velocidad:"))
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, len(VELOCIDADES) - 1)
        self.slider.setValue(5)
        fila_v.addWidget(self.slider)
        le.addLayout(fila_v)
        izq.addWidget(g_entrada)

        g_estado = QGroupBox("Estado")
        lgest = QVBoxLayout(g_estado)
        self.lbl_estado = QLabel("Elija N y presione Resolver para ver cómo el algoritmo "
                                 "prueba, coloca y retrocede reinas paso a paso.")
        self.lbl_estado.setWordWrap(True)
        self.lbl_estado.setStyleSheet("font-weight: normal; color: #3f3459;")
        self.lbl_estado.setMinimumHeight(64)
        lgest.addWidget(self.lbl_estado)
        izq.addWidget(g_estado)

        g_stats = QGroupBox("Resultados")
        ls = QGridLayout(g_stats)
        self.lbl = {}
        filas = [("sol", "Soluciones totales"), ("exp", "Nodos explorados"),
                 ("pod", "Nodos podados"), ("t", "Tiempo de búsqueda")]
        for k, (clave, texto) in enumerate(filas):
            ls.addWidget(QLabel(texto), k, 0)
            v = QLabel("-")
            v.setAlignment(Qt.AlignRight)
            v.setStyleSheet("font-size: 17px; font-weight: bold; color: #6d28d9;")
            ls.addWidget(v, k, 1)
            self.lbl[clave] = v
        izq.addWidget(g_stats)

        g_nav = QGroupBox("Soluciones")
        ln = QVBoxLayout(g_nav)
        self.lbl_nav = QLabel("Solución - de -")
        self.lbl_nav.setAlignment(Qt.AlignCenter)
        self.lbl_nav.setStyleSheet("font-size: 18px; font-weight: bold;")
        ln.addWidget(self.lbl_nav)
        self.lbl_vector = QLabel("")
        self.lbl_vector.setAlignment(Qt.AlignCenter)
        self.lbl_vector.setStyleSheet("color: #6f6585;")
        self.lbl_vector.setWordWrap(True)
        ln.addWidget(self.lbl_vector)
        botones = QHBoxLayout()
        self.btn_ant = QPushButton("◀ Anterior")
        self.btn_sig = QPushButton("Siguiente ▶")
        self.btn_ant.clicked.connect(lambda: self.mover(-1))
        self.btn_sig.clicked.connect(lambda: self.mover(1))
        botones.addWidget(self.btn_ant)
        botones.addWidget(self.btn_sig)
        ln.addLayout(botones)
        izq.addWidget(g_nav)
        izq.addStretch(1)

        contenedor_izq = QWidget()
        contenedor_izq.setLayout(izq)
        contenedor_izq.setFixedWidth(320)
        principal.addWidget(contenedor_izq)

        derecha = QVBoxLayout()
        self.lbl_tablero = QLabel("Tablero")
        self.lbl_tablero.setStyleSheet("font-weight: bold; color: #3f3459;")
        derecha.addWidget(self.lbl_tablero)
        self.tablero = TableroWidget()
        marco = QFrame()
        marco.setStyleSheet("background: white; border-radius: 12px;")
        lm = QVBoxLayout(marco)
        lm.setContentsMargins(10, 10, 10, 10)
        lm.addWidget(self.tablero)
        derecha.addWidget(marco, 1)
        principal.addLayout(derecha, 1)

        self.setStyleSheet(ESTILO)
        self.vista_inicial()

    def vista_inicial(self):
        self.timer.stop()
        self.estado = "edicion"
        self.res = None
        self.res_anim = None
        self.gen = None
        self.cols = []
        self.acum = 0.0
        self.btn_resolver.setText("Resolver")
        self.n_edit.setEnabled(True)
        for clave in self.lbl:
            self.lbl[clave].setText("-")
        self.lbl_nav.setText("Solución - de -")
        self.lbl_vector.setText("")
        self.lbl_estado.setText("Elija N y presione Resolver para ver cómo el algoritmo "
                                "prueba, coloca y retrocede reinas paso a paso.")
        self.tablero.mostrar(self.valor_n(), None)

    def valor_n(self):
        try:
            n = int(self.n_edit.text())
        except ValueError:
            n = 8
        n = max(4, min(10, n))
        self.n_edit.setText(str(n))
        return n

    def alternar(self):
        if self.estado == "corriendo":
            self.estado = "pausado"
            self.btn_resolver.setText("Continuar")
        elif self.estado == "pausado":
            self.estado = "corriendo"
            self.btn_resolver.setText("Pausa")
        else:
            self.iniciar()

    def iniciar(self):
        n = self.valor_n()
        self.res_anim = NReinas(n)
        self.gen = self.res_anim.pasos()
        self.cols = []
        self.estado = "corriendo"
        self.acum = 0.0
        self.n_edit.setEnabled(False)
        self.btn_resolver.setText("Pausa")
        self.lbl["sol"].setText("0")
        self.lbl["exp"].setText("1")
        self.lbl["pod"].setText("0")
        self.lbl["t"].setText("-")
        self.lbl_nav.setText("Solución - de -")
        self.lbl_vector.setText("")
        self.lbl_estado.setText(f"Explorando el tablero {n}x{n}...")
        self.lbl_tablero.setText("Tablero · exploración en curso (celda resaltada = intento actual)")
        self.tablero.mostrar(n, self.cols)
        self.timer.start(16)

    def paso(self):
        if self.estado in ("edicion", "terminado"):
            self.iniciar()
        if self.estado in ("corriendo", "pausado"):
            self.estado = "pausado"
            self.btn_resolver.setText("Continuar")
            self.avanzar()

    def tick(self, dt, parar=None):
        if self.estado != "corriendo":
            return
        self.acum += dt * VELOCIDADES[self.slider.value()]
        k = int(self.acum)
        self.acum -= k
        for _ in range(k):
            if not self.avanzar() or (parar and parar()):
                break
            if self.estado != "corriendo":
                break

    def avanzar(self):
        if self.gen is None:
            return False
        ev = next(self.gen, ("fin",))
        tipo = ev[0]
        r = self.res_anim
        if tipo == "probar":
            f, c = ev[1], ev[2]
            self.tablero.mostrar(r.n, self.cols, (f, c), C_PROBAR)
            self.lbl_estado.setText(f"Fila {f + 1}: probando la columna {c + 1}...")
        elif tipo == "podar":
            f, c = ev[1], ev[2]
            self.tablero.mostrar(r.n, self.cols, (f, c), C_PODAR)
            self.lbl_estado.setText(f"Conflicto en fila {f + 1}, columna {c + 1}: "
                                    f"esa posición se descarta (poda).")
        elif tipo == "colocar":
            f, c = ev[1], ev[2]
            self.cols.append(c)
            self.tablero.mostrar(r.n, self.cols, (f, c), C_COLOCAR)
            self.lbl_estado.setText(f"Reina colocada en fila {f + 1}, columna {c + 1}.")
        elif tipo == "retroceder":
            f, c = ev[1], ev[2]
            if self.cols:
                self.cols.pop()
            self.tablero.mostrar(r.n, self.cols, (f, c), C_RETRO)
            self.lbl_estado.setText(f"Retroceso: se quita la reina de la fila {f + 1}, "
                                    f"columna {c + 1}.")
        elif tipo == "solucion":
            self.lbl_estado.setText(f"¡Solución {len(r.soluciones)} encontrada! "
                                    f"El algoritmo sigue buscando las demás.")
            self.tablero.mostrar(r.n, list(ev[1]))
        elif tipo == "fin":
            self.terminar_animacion()
            return False
        self.refrescar()
        return True

    def refrescar(self):
        r = self.res_anim
        if r:
            self.lbl["sol"].setText(f"{len(r.soluciones):,}")
            self.lbl["exp"].setText(f"{r.explorados:,}")
            self.lbl["pod"].setText(f"{r.podados:,}")

    def terminar_animacion(self):
        self.timer.stop()
        self.estado = "terminado"
        self.res = self.res_anim
        self.n_edit.setEnabled(True)
        self.btn_resolver.setText("Resolver")
        self.lbl["t"].setText(f"{self.res.tiempo * 1000:.2f} ms")
        self.refrescar()
        self.lbl_estado.setText(f"Búsqueda terminada: {len(self.res.soluciones)} soluciones, "
                                f"{self.res.explorados:,} nodos explorados y {self.res.podados:,} podados. "
                                f"Use Anterior/Siguiente para revisar cada solución.")
        self.actual = 0
        self.mostrar_solucion()

    def resolver(self):
        n = self.valor_n()
        self.timer.stop()
        self.res = NReinas(n)
        self.res.resolver()
        self.estado = "terminado"
        self.res_anim = self.res
        self.btn_resolver.setText("Resolver")
        self.n_edit.setEnabled(True)
        self.lbl["sol"].setText(f"{len(self.res.soluciones):,}")
        self.lbl["exp"].setText(f"{self.res.explorados:,}")
        self.lbl["pod"].setText(f"{self.res.podados:,}")
        self.lbl["t"].setText(f"{self.res.tiempo * 1000:.2f} ms")
        self.lbl_estado.setText(f"Búsqueda terminada: {len(self.res.soluciones)} soluciones, "
                                f"{self.res.explorados:,} nodos explorados y {self.res.podados:,} podados.")
        self.actual = 0
        self.mostrar_solucion()

    def mover(self, d):
        if self.res and self.res.soluciones:
            self.actual = (self.actual + d) % len(self.res.soluciones)
            self.mostrar_solucion()

    def mostrar_solucion(self):
        sols = self.res.soluciones
        if not sols:
            self.lbl_nav.setText("Sin soluciones")
            self.lbl_vector.setText("")
            self.tablero.mostrar(self.res.n, None)
            return
        sol = sols[self.actual]
        self.lbl_nav.setText(f"Solución {self.actual + 1} de {len(sols)}")
        self.lbl_vector.setText("Columna por fila: (" + ", ".join(str(c + 1) for c in sol) + ")")
        self.tablero.mostrar(self.res.n, sol)
        self.lbl_tablero.setText("Tablero · solución final (use Anterior/Siguiente)")



def main_evidencia(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    app = QApplication.instance() or QApplication(sys.argv)
    v = VentanaNReinas()
    v.show()

    def captura(nombre):
        app.processEvents()
        v.grab().save(os.path.join(carpeta, nombre))

    v.n_edit.setText("4"); v.resolver(); captura("p2_01_n4_sol1.png")
    v.mover(1); captura("p2_02_n4_sol2.png")
    v.n_edit.setText("6"); v.resolver(); v.mover(2); captura("p2_03_n6.png")
    v.n_edit.setText("8"); v.resolver(); v.mover(4); captura("p2_04_n8_sol5.png")
    v.n_edit.setText("10"); v.resolver(); v.mover(99); captura("p2_05_n10.png")

    lineas = ["n;soluciones;explorados;podados;tiempo_ms;todas_validas"]
    for n in range(4, 11):
        r = NReinas(n, registrar_explorados=False)
        r.resolver()
        ok = all(es_solucion_valida(s) for s in r.soluciones)
        lineas.append(f"{n};{len(r.soluciones)};{r.explorados};{r.podados};{r.tiempo * 1000:.2f};{ok}")
    with open(os.path.join(carpeta, "p2_resultados.csv"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="N-Reinas con backtracking")
    ap.add_argument("--evidencia", metavar="CARPETA", help="genera capturas automáticas")
    args = ap.parse_args()
    if args.evidencia:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        main_evidencia(args.evidencia)
    else:
        app = QApplication(sys.argv)
        ventana = VentanaNReinas()
        ventana.show()
        sys.exit(app.exec())
