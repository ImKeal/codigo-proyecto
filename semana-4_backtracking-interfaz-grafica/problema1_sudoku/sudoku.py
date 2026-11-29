import argparse
import os
import sys
import time


TABLEROS = {
    9: [
        ("Fácil", "020538009008001032000090518010876000070050600004100075043285190100009820200407356"),
        ("Medio", "705090000020010050306000082008304000643080270290765003000030508004609000900008064"),
        ("Difícil", "530070000600195000098000060800060003400803001700020006060000280000419005000080079"),
    ],
    6: [
        ("Fácil", "200546064310600001140030020003000254"),
        ("Medio", "400020001005500000210300100000634000"),
        ("Difícil", "400361130000000040000005000020601500"),
    ],
}


CAJA = {9: (3, 3), 6: (2, 3)}


def cargar(cadena, n):
    return [[int(cadena[f * n + c]) for c in range(n)] for f in range(n)]


def buscar_conflicto(tab, f, c, v, n):
    for j in range(n):
        if tab[f][j] == v:
            return (f, j)
    for i in range(n):
        if tab[i][c] == v:
            return (i, c)
    bf, bc = CAJA[n]
    f0, c0 = (f // bf) * bf, (c // bc) * bc
    for i in range(f0, f0 + bf):
        for j in range(c0, c0 + bc):
            if tab[i][j] == v:
                return (i, j)
    return None


def siguiente_vacia(tab, n):
    for f in range(n):
        for c in range(n):
            if tab[f][c] == 0:
                return f, c
    return None


class ResolutorSudoku:
    def __init__(self, tablero, n):
        self.tab = [fila[:] for fila in tablero]
        self.n = n
        self.intentos = 0
        self.retrocesos = 0

    def pasos(self):
        resuelto = yield from self._backtrack()
        yield ("fin", resuelto, None, None, None)

    def _backtrack(self):
        celda = siguiente_vacia(self.tab, self.n)
        if celda is None:
            return True
        f, c = celda
        for v in range(1, self.n + 1):
            self.intentos += 1
            yield ("probar", f, c, v, None)
            choque = buscar_conflicto(self.tab, f, c, v, self.n)
            if choque is not None:
                yield ("conflicto", f, c, v, choque)
                continue
            self.tab[f][c] = v
            yield ("colocar", f, c, v, None)
            if (yield from self._backtrack()):
                return True
            self.tab[f][c] = 0
            self.retrocesos += 1
            yield ("retroceder", f, c, v, None)
        return False


def resolver_sin_animacion(tablero, n):
    tab = [fila[:] for fila in tablero]
    cont = {"intentos": 0, "retrocesos": 0}

    def bt():
        celda = siguiente_vacia(tab, n)
        if celda is None:
            return True
        f, c = celda
        for v in range(1, n + 1):
            cont["intentos"] += 1
            if buscar_conflicto(tab, f, c, v, n) is not None:
                continue
            tab[f][c] = v
            if bt():
                return True
            tab[f][c] = 0
            cont["retrocesos"] += 1
        return False

    t0 = time.perf_counter()
    ok = bt()
    return ok, tab, cont, time.perf_counter() - t0


def es_solucion_valida(tab, n):
    objetivo = set(range(1, n + 1))
    bf, bc = CAJA[n]
    filas = all(set(tab[f]) == objetivo for f in range(n))
    cols = all({tab[f][c] for f in range(n)} == objetivo for c in range(n))
    cajas = all({tab[i][j] for i in range(f0, f0 + bf) for j in range(c0, c0 + bc)} == objetivo
                for f0 in range(0, n, bf) for c0 in range(0, n, bc))
    return filas and cols and cajas


VELOCIDADES = [1, 3, 8, 20, 50, 150, 500, 2000, 10000]


FONDO = (246, 243, 250)
BLANCO = (255, 255, 255)
TINTA = (28, 20, 45)
GRIS = (112, 101, 130)
LINEA = (196, 181, 213)
FIJA = (226, 214, 240)
AZUL = (109, 40, 217)
VERDE = (76, 29, 149)
VERDE_FONDO = (237, 233, 254)
AMARILLO = (233, 213, 255)
NARANJA = (124, 58, 237)
ROJO = (190, 24, 93)
ROJO_FONDO = (251, 207, 232)
ROSADO = (216, 180, 254)
PRIMARIO = (109, 40, 217)


class Boton:
    def __init__(self, rect, texto, accion):
        self.rect = rect
        self.texto = texto
        self.accion = accion

    def dibujar(self, sup, fuente, raton):
        import pygame
        encima = self.rect.collidepoint(raton)
        pygame.draw.rect(sup, (139, 92, 246) if encima else PRIMARIO, self.rect, border_radius=8)
        txt = fuente.render(self.texto, True, BLANCO)
        sup.blit(txt, txt.get_rect(center=self.rect.center))


class AppSudoku:
    ANCHO, ALTO = 980, 640
    TAM_TABLERO = 520
    X0, Y0 = 36, 96

    def __init__(self, pantalla):
        import pygame
        self.pg = pygame
        self.sup = pantalla
        familia = "segoeui,helveticaneue,arial"
        self.f_titulo = pygame.font.SysFont(familia, 30, bold=True)
        self.f_sub = pygame.font.SysFont(familia, 17)
        self.f_dato = pygame.font.SysFont(familia, 19)
        self.f_grande = pygame.font.SysFont(familia, 40, bold=True)
        self.f_boton = pygame.font.SysFont(familia, 17, bold=True)
        self.f_peq = pygame.font.SysFont(familia, 12)
        self.f_log = pygame.font.SysFont("menlo,consolas,couriernew", 14)
        self._fuentes = {}
        self.n = 9
        self.idx = 1
        self.vel = 4
        self._crear_botones()
        self.reiniciar()


    def reiniciar(self):
        self.nombre, cadena = TABLEROS[self.n][self.idx]
        self.inicial = cargar(cadena, self.n)
        self.fijas = {(f, c) for f in range(self.n) for c in range(self.n) if self.inicial[f][c]}
        self.res = ResolutorSudoku(self.inicial, self.n)
        self.gen = self.res.pasos()
        self.estado = "listo"
        self.evento = None
        self.pasos = 0
        self.t_anim = 0.0
        self.acum = 0.0

        _, _, self.cont_puro, self.t_puro = resolver_sin_animacion(self.inicial, self.n)

    def avanzar(self):
        if self.estado in ("resuelto", "sin_solucion"):
            return False
        ev = next(self.gen)
        self.evento = ev
        self.pasos += 1
        tipo, f, c, v, choque = ev
        if tipo == "fin":
            self.estado = "resuelto" if f else "sin_solucion"
            return False
        return True

    def actualizar(self, dt, parar=None):
        if self.estado != "corriendo":
            return
        self.t_anim += dt
        self.acum += dt * VELOCIDADES[self.vel]
        k = int(self.acum)
        self.acum -= k
        for _ in range(k):
            if not self.avanzar() or (parar and parar()):
                break


    def alternar(self):
        if self.estado in ("listo", "pausado"):
            self.estado = "corriendo"
        elif self.estado == "corriendo":
            self.estado = "pausado"

    def paso(self):
        if self.estado in ("listo", "pausado"):
            self.estado = "pausado"
            self.avanzar()

    def siguiente_tablero(self):
        self.idx = (self.idx + 1) % len(TABLEROS[self.n])
        self.reiniciar()

    def cambiar_tamano(self):
        self.n = 6 if self.n == 9 else 9
        self.idx = min(self.idx, len(TABLEROS[self.n]) - 1)
        self.reiniciar()

    def velocidad(self, d):
        self.vel = max(0, min(len(VELOCIDADES) - 1, self.vel + d))

    def _crear_botones(self):
        R = self.pg.Rect
        x, y = 600, 380
        self.botones = [
            Boton(R(x, y, 164, 42), "Iniciar/Pausa", self.alternar),
            Boton(R(x + 180, y, 164, 42), "Paso", self.paso),
            Boton(R(x, y + 52, 164, 42), "Reiniciar", self.reiniciar),
            Boton(R(x + 180, y + 52, 77, 42), "Vel -", lambda: self.velocidad(-1)),
            Boton(R(x + 267, y + 52, 77, 42), "Vel +", lambda: self.velocidad(1)),
        ]

    def manejar(self, e):
        pg = self.pg
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.botones:
                if b.rect.collidepoint(e.pos):
                    b.accion()
        elif e.type == pg.KEYDOWN:
            teclas = {pg.K_SPACE: self.alternar, pg.K_p: self.paso, pg.K_r: self.reiniciar,
                      pg.K_PLUS: lambda: self.velocidad(1), pg.K_KP_PLUS: lambda: self.velocidad(1),
                      pg.K_EQUALS: lambda: self.velocidad(1), pg.K_MINUS: lambda: self.velocidad(-1),
                      pg.K_KP_MINUS: lambda: self.velocidad(-1)}
            if e.key in teclas:
                teclas[e.key]()


    def _fuente(self, tam, negrita):
        clave = (tam, negrita)
        if clave not in self._fuentes:
            self._fuentes[clave] = self.pg.font.SysFont("segoeui,helveticaneue,arial", tam, bold=negrita)
        return self._fuentes[clave]

    def dibujar(self):
        pg, sup = self.pg, self.sup
        sup.fill(FONDO)
        titulo = self.f_titulo.render(f"Sudoku {self.n}x{self.n} - Backtracking", True, TINTA)
        sup.blit(titulo, (self.X0, 24))
        sub = self.f_sub.render(f"Tablero: {self.nombre}   |   pistas fijas: {len(self.fijas)}", True, GRIS)
        sup.blit(sub, (self.X0, 64))
        self._dibujar_tablero()
        self._dibujar_panel()

    def _dibujar_tablero(self):
        pg, sup, n = self.pg, self.sup, self.n
        celda = self.TAM_TABLERO // n
        tam = celda * n
        x0, y0 = self.X0, self.Y0
        tipo = self.evento[0] if self.evento else None
        ef, ec = (self.evento[1], self.evento[2]) if tipo not in (None, "fin") else (-1, -1)
        fuente = self._fuente(int(celda * 0.55), True)
        fuente_n = self._fuente(int(celda * 0.55), False)
        pg.draw.rect(sup, BLANCO, (x0, y0, tam, tam))
        for f in range(n):
            for c in range(n):
                r = pg.Rect(x0 + c * celda, y0 + f * celda, celda, celda)
                valor = self.res.tab[f][c]
                color_txt = AZUL
                fondo = BLANCO
                if (f, c) in self.fijas:
                    fondo, color_txt = FIJA, TINTA
                elif self.estado == "resuelto":
                    fondo, color_txt = VERDE_FONDO, VERDE
                if (f, c) == (ef, ec):
                    if tipo == "probar":
                        fondo, valor, color_txt = AMARILLO, self.evento[3], NARANJA
                    elif tipo == "conflicto":
                        fondo, valor, color_txt = ROJO_FONDO, self.evento[3], ROJO
                    elif tipo == "colocar":
                        fondo = (237, 233, 254)
                    elif tipo == "retroceder":
                        fondo = ROSADO
                pg.draw.rect(sup, fondo, r)
                if valor:
                    f_uso = fuente if (f, c) in self.fijas else fuente_n
                    t = f_uso.render(str(valor), True, color_txt)
                    sup.blit(t, t.get_rect(center=r.center))
                elif (f, c) == (ef, ec) and tipo == "retroceder":
                    t = fuente_n.render(str(self.evento[3]), True, (190, 24, 93))
                    t.set_alpha(110)
                    sup.blit(t, t.get_rect(center=r.center))

        bf, bc = CAJA[n]
        for i in range(n + 1):
            grosor_h = 4 if i % bf == 0 else 1
            grosor_v = 4 if i % bc == 0 else 1
            pg.draw.line(sup, TINTA if grosor_h > 1 else LINEA, (x0, y0 + i * celda), (x0 + tam, y0 + i * celda), grosor_h)
            pg.draw.line(sup, TINTA if grosor_v > 1 else LINEA, (x0 + i * celda, y0), (x0 + i * celda, y0 + tam), grosor_v)

        if tipo == "conflicto":
            cf, cc = self.evento[4]
            pg.draw.rect(sup, ROJO, (x0 + cc * celda + 2, y0 + cf * celda + 2, celda - 3, celda - 3), 4)

    def _dibujar_panel(self):
        pg, sup = self.pg, self.sup
        x = 600
        etiquetas_estado = {"listo": ("LISTO", GRIS), "corriendo": ("RESOLVIENDO...", AZUL),
                            "pausado": ("EN PAUSA", NARANJA), "resuelto": ("¡RESUELTO!", VERDE),
                            "sin_solucion": ("SIN SOLUCIÓN", ROJO)}
        txt, col = etiquetas_estado[self.estado]
        caja = pg.Rect(x, 96, 344, 122)
        pg.draw.rect(sup, BLANCO, caja, border_radius=12)
        sup.blit(self.f_sub.render("Retrocesos (backtracks)", True, GRIS), (x + 18, 108))
        sup.blit(self.f_grande.render(f"{self.res.retrocesos:,}", True, ROJO), (x + 18, 130))
        est = self.f_boton.render(txt, True, col)
        sup.blit(est, (caja.right - est.get_width() - 18, 110))
        sup.blit(self.f_sub.render(f"Tiempo: {self.t_anim:,.2f} s", True, TINTA), (x + 18, 188))

        sup.blit(self.f_dato.render("Intentos (valores probados)", True, TINTA), (x, 242))
        v = self.f_dato.render(f"{self.res.intentos:,}", True, PRIMARIO)
        sup.blit(v, (x + 344 - v.get_width(), 242))
        sup.blit(self.f_dato.render("Tiempo del algoritmo", True, TINTA), (x, 270))
        v = self.f_dato.render(f"{self.t_puro * 1000:,.2f} ms", True, PRIMARIO)
        sup.blit(v, (x + 344 - v.get_width(), 270))
        sup.blit(self.f_sub.render(f"Velocidad: {VELOCIDADES[self.vel]:,} pasos/s", True, GRIS), (x, 306))

        y = 342
        leyenda = [(FIJA, "Fija"), (AMARILLO, "Probando"), (ROJO_FONDO, "Conflicto"),
                   ((237, 233, 254), "Colocado"), (ROSADO, "Retroceso")]
        xx, fila = x, 0
        for color, nombre in leyenda:
            ancho = 20 + self.f_peq.size(nombre)[0] + 14
            if xx + ancho > x + 344 and fila == 0:
                xx, fila = x, 1
                y += 22
            pg.draw.rect(sup, color, (xx, y + 2, 14, 14), border_radius=3)
            pg.draw.rect(sup, LINEA, (xx, y + 2, 14, 14), 1, border_radius=3)
            sup.blit(self.f_peq.render(nombre, True, TINTA), (xx + 18, y + 3))
            xx += ancho

        raton = pg.mouse.get_pos()
        for b in self.botones:
            b.dibujar(sup, self.f_boton, raton)
        ayuda = "ESPACIO iniciar/pausa · P paso · +/- velocidad · R reiniciar"
        sup.blit(self.f_peq.render(ayuda, True, GRIS), (self.X0, self.ALTO - 26))


def main_interactivo():
    import pygame
    pygame.init()
    pantalla = pygame.display.set_mode((AppSudoku.ANCHO, AppSudoku.ALTO))
    pygame.display.set_caption("Problema 1 - Sudoku con backtracking")
    app = AppSudoku(pantalla)
    reloj = pygame.time.Clock()
    while True:
        dt = reloj.tick(60) / 1000.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            app.manejar(e)
        app.actualizar(dt)
        app.dibujar()
        pygame.display.flip()


def main_evidencia(carpeta):
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    import pygame
    pygame.init()
    os.makedirs(carpeta, exist_ok=True)
    pantalla = pygame.display.set_mode((AppSudoku.ANCHO, AppSudoku.ALTO))
    app = AppSudoku(pantalla)

    def guardar(nombre):
        app.dibujar()
        pygame.image.save(pantalla, os.path.join(carpeta, nombre))

    def correr_hasta(condicion, limite=10 ** 7):
        app.estado = "corriendo"
        for _ in range(limite):
            app.actualizar(1 / 60, condicion)
            if condicion() or app.estado in ("resuelto", "sin_solucion"):
                break


    guardar("p1_01_inicial_9x9.png")
    app.vel = 3
    correr_hasta(lambda: app.evento and app.evento[0] == "conflicto" and app.pasos > 40)
    app.estado = "pausado"
    guardar("p1_02_conflicto_9x9.png")
    correr_hasta(lambda: app.evento and app.evento[0] == "retroceder" and app.res.retrocesos >= 25)
    app.estado = "pausado"
    guardar("p1_03_retroceso_9x9.png")
    app.vel = 6
    correr_hasta(lambda: False)
    guardar("p1_04_resuelto_9x9.png")

    app.cambiar_tamano()
    app.idx = 2
    app.reiniciar()
    guardar("p1_05_inicial_6x6.png")
    app.vel = 5
    correr_hasta(lambda: False)
    guardar("p1_06_resuelto_6x6.png")


    lineas = ["tamano;tablero;pistas;intentos;retrocesos;tiempo_ms;valida"]
    for n, lista in TABLEROS.items():
        for nombre, cad in lista:
            tab = cargar(cad, n)
            ok, sol, cont, t = resolver_sin_animacion(tab, n)
            pistas = sum(1 for fila in tab for x in fila if x)
            lineas.append(f"{n}x{n};{nombre};{pistas};{cont['intentos']};{cont['retrocesos']};"
                          f"{t * 1000:.2f};{ok and es_solucion_valida(sol, n)}")
    with open(os.path.join(carpeta, "p1_resultados.csv"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))
    pygame.quit()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Sudoku con backtracking")
    ap.add_argument("--evidencia", metavar="CARPETA", help="genera capturas automáticas")
    args = ap.parse_args()
    if args.evidencia:
        main_evidencia(args.evidencia)
    else:
        main_interactivo()
