import argparse
import os
import random
import time
from collections import deque

FILAS, COLS = 13, 17
LIBRE, MURO = 0, 1


LIMITE_CAMINOS = 5000
LIMITE_NODOS = 400_000


EJEMPLO = [
    "S...#.....#......",
    ".##.#.###.#.####.",
    ".#..........#....",
    ".#.####.###.#.##.",
    ".#....#...#...#..",
    ".####.###.#####.#",
    "......#.......#..",
    "#.###.#.#####.##.",
    "..#...#.#...#....",
    ".##.###.#.#.####.",
    "....#.....#....#.",
    ".##.#.#####.##.#.",
    "....#.......#...E",
]


def cargar_ejemplo():
    grid = [[LIBRE] * COLS for _ in range(FILAS)]
    inicio = salida = None
    for f, fila in enumerate(EJEMPLO):
        for c, ch in enumerate(fila):
            if ch == "#":
                grid[f][c] = MURO
            elif ch == "S":
                inicio = (f, c)
            elif ch == "E":
                salida = (f, c)
    return grid, inicio, salida


def laberinto_aleatorio(semilla, aperturas=8):
    rnd = random.Random(semilla)
    grid = [[MURO] * COLS for _ in range(FILAS)]
    pila = [(0, 0)]
    grid[0][0] = LIBRE
    while pila:
        f, c = pila[-1]
        vecinos = [(f + df, c + dc, f + df // 2, c + dc // 2)
                   for df, dc in ((0, 2), (2, 0), (0, -2), (-2, 0))
                   if 0 <= f + df < FILAS and 0 <= c + dc < COLS and grid[f + df][c + dc] == MURO]
        if not vecinos:
            pila.pop()
            continue
        nf, nc, mf, mc = rnd.choice(vecinos)
        grid[mf][mc] = LIBRE
        grid[nf][nc] = LIBRE
        pila.append((nf, nc))
    muros_internos = [(f, c) for f in range(FILAS) for c in range(COLS)
                      if grid[f][c] == MURO and (f % 2 == 1) != (c % 2 == 1)]
    for f, c in rnd.sample(muros_internos, min(aperturas, len(muros_internos))):
        grid[f][c] = LIBRE
    return grid, (0, 0), (FILAS - 1, COLS - 1)


MOVIMIENTOS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


class ResolutorLaberinto:
    def __init__(self, grid, inicio, salida, limite=LIMITE_CAMINOS):
        self.grid, self.inicio, self.salida, self.limite = grid, inicio, salida, limite
        self.caminos = []
        self.camino = []
        self.en_camino = set()
        self.visitadas = set()
        self.explorados = 0
        self.retrocesos = 0
        self.podas = 0
        self.detenido = False

    def pasos(self):
        if self.inicio is None or self.salida is None:
            yield ("fin", None)
            return
        self._entrar(self.inicio)
        yield ("avanzar", self.inicio)
        yield from self._backtrack(self.inicio)
        yield ("fin", None)

    def _entrar(self, celda):
        self.camino.append(celda)
        self.en_camino.add(celda)
        self.visitadas.add(celda)
        self.explorados += 1
        if self.explorados >= LIMITE_NODOS:
            self.detenido = True

    def _backtrack(self, celda):
        if celda == self.salida:
            self.caminos.append(list(self.camino))
            if len(self.caminos) >= self.limite:
                self.detenido = True
            yield ("camino", self.caminos[-1])
            return
        f, c = celda
        for df, dc in MOVIMIENTOS:
            if self.detenido:
                return
            nf, nc = f + df, c + dc

            if not (0 <= nf < FILAS and 0 <= nc < COLS) or self.grid[nf][nc] == MURO \
                    or (nf, nc) in self.en_camino:
                self.podas += 1
                continue
            self._entrar((nf, nc))
            yield ("avanzar", (nf, nc))
            yield from self._backtrack((nf, nc))
            self.camino.pop()
            self.en_camino.discard((nf, nc))
            self.retrocesos += 1
            yield ("retroceder", (nf, nc))


def resolver_sin_animacion(grid, inicio, salida):
    r = ResolutorLaberinto(grid, inicio, salida)
    t0 = time.perf_counter()
    for _ in r.pasos():
        pass
    return r, time.perf_counter() - t0


def es_camino_valido(grid, camino, inicio, salida):
    if camino[0] != inicio or camino[-1] != salida or len(set(camino)) != len(camino):
        return False
    pares = zip(camino, camino[1:])
    return all(grid[f][c] == LIBRE for f, c in camino) and \
        all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in pares)


VELOCIDADES = [2, 5, 10, 25, 60, 150, 400, 1500, 6000, 30000]

FONDO = (246, 243, 250)
BLANCO = (255, 255, 255)
TINTA = (28, 20, 45)
GRIS = (112, 101, 130)
LINEA = (203, 190, 220)
C_MURO = (45, 35, 65)
C_VISITADA = (237, 233, 254)
C_ACTUAL = (124, 58, 237)
C_RETRO = (251, 207, 232)
C_FINAL = (76, 29, 149)
C_ENTRADA = (109, 40, 217)
C_SALIDA = (190, 24, 93)
PRIMARIO = (109, 40, 217)
ACTIVO = (139, 92, 246)


class Boton:
    def __init__(self, rect, texto, accion, modo=None):
        self.rect, self.texto, self.accion, self.modo = rect, texto, accion, modo

    def dibujar(self, pg, sup, fuente, raton, activo=False):
        color = ACTIVO if activo else ((139, 92, 246) if self.rect.collidepoint(raton) else PRIMARIO)
        pg.draw.rect(sup, color, self.rect, border_radius=8)
        t = fuente.render(self.texto, True, BLANCO)
        sup.blit(t, t.get_rect(center=self.rect.center))


class AppLaberinto:
    ANCHO, ALTO = 1060, 640
    CELDA = 36
    X0, Y0 = 30, 100

    def __init__(self, pantalla):
        import pygame
        self.pg, self.sup = pygame, pantalla
        fam = "segoeui,helveticaneue,arial"
        self.f_titulo = pygame.font.SysFont(fam, 30, bold=True)
        self.f_sub = pygame.font.SysFont(fam, 17)
        self.f_dato = pygame.font.SysFont(fam, 18)
        self.f_grande = pygame.font.SysFont(fam, 36, bold=True)
        self.f_boton = pygame.font.SysFont(fam, 16, bold=True)
        self.f_celda = pygame.font.SysFont(fam, 20, bold=True)
        self.f_peq = pygame.font.SysFont("menlo,consolas,couriernew", 13)
        self.modo = "muro"
        self.vel = 4
        self.pintando = None
        self.grid, self.inicio, self.salida = cargar_ejemplo()
        self._crear_botones()
        self.limpiar()


    def limpiar(self):
        self.res = None
        self.gen = None
        self.estado = "edicion"
        self.evento = None
        self.ultimo_camino = None
        self.idx_camino = 0
        self.orden = []
        self.t_anim = 0.0
        self.acum = 0.0
        self.t_puro = None
        self.mensaje = "Diseñe el laberinto y presione Resolver"

    def preparar(self):
        self.limpiar()
        self.res = ResolutorLaberinto(self.grid, self.inicio, self.salida)
        self.gen = self.res.pasos()

    def avanzar(self):
        if self.estado == "terminado":
            return False
        if self.gen is None:
            self.preparar()
        ev = next(self.gen)
        self.evento = ev
        if ev[0] == "camino":
            self.ultimo_camino = ev[1]
            self.mensaje = f"Camino #{len(self.res.caminos)} encontrado (longitud {len(ev[1]) - 1})"
        elif ev[0] == "fin":
            self.terminar()
            return False
        return True

    def terminar(self):
        self.estado = "terminado"
        _, self.t_puro = resolver_sin_animacion(self.grid, self.inicio, self.salida)

        self.orden = sorted(range(len(self.res.caminos)), key=lambda i: len(self.res.caminos[i]))
        self.idx_camino = 0
        n = len(self.res.caminos)
        if n == 0 and self.res.detenido:
            self.mensaje = "Sin caminos hasta el tope de seguridad de nodos explorados"
        elif n == 0:
            self.mensaje = "No existe ningún camino de la entrada a la salida"
        else:
            extra = " (detenida por tope de seguridad)" if self.res.detenido else ""
            self.mensaje = f"Búsqueda terminada: {n} camino(s){extra}"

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


    def resolver(self):
        if self.estado == "edicion":
            if self.inicio is None or self.salida is None:
                self.mensaje = "Falta ubicar la entrada o la salida"
                return
            self.preparar()
            self.estado = "corriendo"
        elif self.estado == "corriendo":
            self.estado = "pausado"
        elif self.estado == "pausado":
            self.estado = "corriendo"
        elif self.estado == "terminado":
            self.preparar()
            self.estado = "corriendo"

    def paso(self):
        if self.estado == "edicion":
            self.preparar()
        if self.estado in ("edicion", "pausado"):
            self.estado = "pausado"
            self.avanzar()

    def ejemplo(self):
        self.grid, self.inicio, self.salida = cargar_ejemplo()
        self.limpiar()

    def vaciar(self):
        self.grid = [[LIBRE] * COLS for _ in range(FILAS)]
        self.limpiar()

    def cambiar_camino(self, d):
        if self.estado == "terminado" and self.orden:
            self.idx_camino = (self.idx_camino + d) % len(self.orden)

    def velocidad(self, d):
        self.vel = max(0, min(len(VELOCIDADES) - 1, self.vel + d))

    def set_modo(self, m):
        self.modo = m

    def _crear_botones(self):
        R = self.pg.Rect
        x, y = 680, 392
        self.botones = [
            Boton(R(x, y, 108, 38), "Muro", lambda: self.set_modo("muro"), "muro"),
            Boton(R(x + 116, y, 108, 38), "Entrada", lambda: self.set_modo("entrada"), "entrada"),
            Boton(R(x + 232, y, 108, 38), "Salida", lambda: self.set_modo("salida"), "salida"),
            Boton(R(x, y + 44, 108, 38), "Resolver/Pausa", self.resolver),
            Boton(R(x + 116, y + 44, 108, 38), "Paso", self.paso),
            Boton(R(x + 232, y + 44, 108, 38), "Limpiar", self.limpiar),
            Boton(R(x, y + 88, 108, 38), "Ejemplo", self.ejemplo),
            Boton(R(x + 116, y + 88, 108, 38), "Vaciar", self.vaciar),
            Boton(R(x, y + 132, 78, 38), "Vel -", lambda: self.velocidad(-1)),
            Boton(R(x + 86, y + 132, 78, 38), "Vel +", lambda: self.velocidad(1)),
            Boton(R(x + 180, y + 132, 78, 38), "< Cam.", lambda: self.cambiar_camino(-1)),
            Boton(R(x + 266, y + 132, 78, 38), "Cam. >", lambda: self.cambiar_camino(1)),
        ]

    def celda_en(self, pos):
        c = (pos[0] - self.X0) // self.CELDA
        f = (pos[1] - self.Y0) // self.CELDA
        if 0 <= f < FILAS and 0 <= c < COLS:
            return f, c
        return None

    def editar(self, celda, inicio_trazo):
        if self.estado in ("corriendo", "pausado"):
            return
        if self.estado == "terminado":
            self.limpiar()
        f, c = celda
        if self.modo == "muro":
            if celda in (self.inicio, self.salida):
                return
            if inicio_trazo:
                self.pintando = MURO if self.grid[f][c] == LIBRE else LIBRE
            self.grid[f][c] = self.pintando
        elif self.modo == "entrada" and celda != self.salida:
            self.grid[f][c] = LIBRE
            self.inicio = celda
        elif self.modo == "salida" and celda != self.inicio:
            self.grid[f][c] = LIBRE
            self.salida = celda

    def manejar(self, e):
        pg = self.pg
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            for b in self.botones:
                if b.rect.collidepoint(e.pos):
                    b.accion()
                    return
            celda = self.celda_en(e.pos)
            if celda:
                self.editar(celda, True)
        elif e.type == pg.MOUSEMOTION and e.buttons[0] and self.modo == "muro" and self.pintando is not None:
            celda = self.celda_en(e.pos)
            if celda:
                self.editar(celda, False)
        elif e.type == pg.MOUSEBUTTONUP:
            self.pintando = None
        elif e.type == pg.KEYDOWN:
            teclas = {pg.K_SPACE: self.resolver, pg.K_p: self.paso, pg.K_c: self.limpiar,
                      pg.K_m: lambda: self.set_modo("muro"), pg.K_e: lambda: self.set_modo("entrada"),
                      pg.K_s: lambda: self.set_modo("salida"),
                      pg.K_LEFT: lambda: self.cambiar_camino(-1), pg.K_RIGHT: lambda: self.cambiar_camino(1),
                      pg.K_PLUS: lambda: self.velocidad(1), pg.K_EQUALS: lambda: self.velocidad(1),
                      pg.K_KP_PLUS: lambda: self.velocidad(1), pg.K_MINUS: lambda: self.velocidad(-1),
                      pg.K_KP_MINUS: lambda: self.velocidad(-1)}
            if e.key in teclas:
                teclas[e.key]()


    def camino_mostrado(self):
        if self.estado == "terminado" and self.orden:
            return self.res.caminos[self.orden[self.idx_camino]]
        return None

    def dibujar(self):
        pg, sup = self.pg, self.sup
        sup.fill(FONDO)
        sup.blit(self.f_titulo.render("Laberinto - todos los caminos (backtracking)", True, TINTA), (self.X0, 26))
        sup.blit(self.f_sub.render(self.mensaje, True, GRIS), (self.X0, 68))
        self._dibujar_grilla()
        self._dibujar_panel()

    def _dibujar_grilla(self):
        pg, sup, T = self.pg, self.sup, self.CELDA
        final = self.camino_mostrado()
        set_final = set(final) if final else set()
        actual = set(self.res.camino) if self.res and self.estado != "terminado" else set()
        visitadas = self.res.visitadas if self.res else set()
        recien = self.evento[1] if self.evento and self.evento[0] == "retroceder" else None
        hallado = set(self.ultimo_camino) if (self.evento and self.evento[0] == "camino") else set()
        for f in range(FILAS):
            for c in range(COLS):
                r = pg.Rect(self.X0 + c * T, self.Y0 + f * T, T, T)
                if self.grid[f][c] == MURO:
                    color = C_MURO
                elif (f, c) in set_final or (f, c) in hallado:
                    color = C_FINAL
                elif (f, c) in actual:
                    color = C_ACTUAL
                elif (f, c) == recien:
                    color = C_RETRO
                elif (f, c) in visitadas:
                    color = C_VISITADA
                else:
                    color = BLANCO
                pg.draw.rect(sup, color, r)
                pg.draw.rect(sup, LINEA, r, 1)

        if final:
            for (f1, c1), (f2, c2) in zip(final, final[1:]):
                a = (self.X0 + c1 * T + T // 2, self.Y0 + f1 * T + T // 2)
                b = (self.X0 + c2 * T + T // 2, self.Y0 + f2 * T + T // 2)
                pg.draw.line(sup, C_FINAL, a, b, 4)
        for celda, color, letra in ((self.inicio, C_ENTRADA, "E"), (self.salida, C_SALIDA, "S")):
            if celda:
                f, c = celda
                centro = (self.X0 + c * T + T // 2, self.Y0 + f * T + T // 2)
                pg.draw.circle(sup, color, centro, T // 2 - 3)
                t = self.f_celda.render(letra, True, BLANCO)
                sup.blit(t, t.get_rect(center=centro))
        pg.draw.rect(sup, TINTA, (self.X0, self.Y0, COLS * T, FILAS * T), 2)

    def _dibujar_panel(self):
        pg, sup = self.pg, self.sup
        x, ancho = 680, 350
        caja = pg.Rect(x, 100, ancho, 100)
        pg.draw.rect(sup, BLANCO, caja, border_radius=12)
        n = len(self.res.caminos) if self.res else 0
        sup.blit(self.f_sub.render("Caminos encontrados", True, GRIS), (x + 16, 108))
        sup.blit(self.f_grande.render(f"{n:,}", True, C_FINAL if n else TINTA), (x + 16, 128))
        estados = {"edicion": ("EDICIÓN", GRIS), "corriendo": ("EXPLORANDO...", C_ENTRADA),
                   "pausado": ("EN PAUSA", ACTIVO), "terminado": ("TERMINADO", C_FINAL)}
        txt, col = estados[self.estado]
        t = self.f_boton.render(txt, True, col)
        sup.blit(t, (caja.right - t.get_width() - 16, 110))
        sup.blit(self.f_sub.render(f"Velocidad: {VELOCIDADES[self.vel]:,} pasos/s", True, GRIS), (x + 16, 174))

        r = self.res
        final = self.camino_mostrado()
        if final:
            mostrado = f"{self.idx_camino + 1} de {len(self.orden)} (long. {len(final) - 1})"
        else:
            mostrado = "-"
        tiempo = f"{self.t_anim:.1f} s / " + (f"{self.t_puro * 1000:.1f} ms" if self.t_puro is not None else "-")
        datos = [
            ("Explorados", f"{r.explorados:,}" if r else "-"),
            ("Retrocesos", f"{r.retrocesos:,}" if r else "-"),
            ("Camino mostrado", mostrado),
            ("Tiempo (anim. / algoritmo)", tiempo),
        ]
        y = 216
        for etiqueta, valor in datos:
            sup.blit(self.f_dato.render(etiqueta, True, TINTA), (x, y))
            v = self.f_dato.render(valor, True, PRIMARIO)
            sup.blit(v, (x + ancho - v.get_width(), y))
            y += 26

        y = 322
        xx, fila = x, 0
        for color, nombre in ((C_MURO, "Muro"), (C_VISITADA, "Visitada"), (C_ACTUAL, "Actual"),
                              (C_RETRO, "Retroceso"), (C_FINAL, "Final")):
            paso = 19 + self.f_peq.size(nombre)[0] + 8
            if xx + paso > x + ancho and fila == 0:
                xx, fila = x, 1
                y += 20
            pg.draw.rect(sup, color, (xx, y, 14, 14), border_radius=3)
            sup.blit(self.f_peq.render(nombre, True, TINTA), (xx + 18, y))
            xx += paso
        sup.blit(self.f_peq.render(f"Modo de edición: {self.modo.upper()}  (clic en la grilla)", True, GRIS),
                 (x, 358))
        raton = pg.mouse.get_pos()
        for b in self.botones:
            b.dibujar(pg, sup, self.f_boton, raton, activo=(b.modo == self.modo))
        ayuda = "ESPACIO resolver/pausa · P paso · +/- velocidad · M/E/S modo · C limpiar · flechas: camino"
        sup.blit(self.f_peq.render(ayuda, True, GRIS), (self.X0, self.ALTO - 26))


def main_interactivo():
    import pygame
    pygame.init()
    pantalla = pygame.display.set_mode((AppLaberinto.ANCHO, AppLaberinto.ALTO))
    pygame.display.set_caption("Problema 3 - Laberinto con backtracking")
    app = AppLaberinto(pantalla)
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
    pantalla = pygame.display.set_mode((AppLaberinto.ANCHO, AppLaberinto.ALTO))
    app = AppLaberinto(pantalla)

    def guardar(nombre):
        app.dibujar()
        pygame.image.save(pantalla, os.path.join(carpeta, nombre))

    def correr_hasta(cond, limite=10 ** 7):
        app.estado = "corriendo"
        for _ in range(limite):
            app.actualizar(1 / 60, cond)
            if cond() or app.estado == "terminado":
                break

    def clic(celda, arrastre=False):
        f, c = celda
        pos = (app.X0 + c * app.CELDA + 5, app.Y0 + f * app.CELDA + 5)
        tipo = pygame.MOUSEMOTION if arrastre else pygame.MOUSEBUTTONDOWN
        datos = {"pos": pos, "buttons": (1, 0, 0)} if arrastre else {"pos": pos, "button": 1}
        app.manejar(pygame.event.Event(tipo, datos))

    guardar("p3_01_ejemplo.png")
    app.vel = 3
    app.resolver()
    correr_hasta(lambda: app.res.explorados > 70 and app.evento[0] == "retroceder")
    app.estado = "pausado"
    guardar("p3_02_explorando.png")
    app.vel = 6
    correr_hasta(lambda: app.evento[0] == "camino" and len(app.res.caminos) == 3)
    app.estado = "pausado"
    guardar("p3_03_camino_hallado.png")
    app.vel = 9
    correr_hasta(lambda: False)
    guardar("p3_04_mas_corto.png")
    app.cambiar_camino(-1)
    guardar("p3_05_mas_largo.png")

    def soltar():
        app.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, {"pos": (0, 0), "button": 1}))


    app.vaciar()
    app.set_modo("entrada"); clic((0, 0))
    app.set_modo("salida"); clic((FILAS - 1, COLS - 1))
    app.set_modo("muro")
    for k, col in enumerate(range(1, COLS, 2)):
        hueco = FILAS - 1 if k % 2 == 0 else 0
        trazo = [(f, col) for f in range(FILAS) if f != hueco]
        clic(trazo[0])
        for celda in trazo[1:]:
            clic(celda, arrastre=True)
        soltar()
    for celda in ((6, 5), (4, 11), (8, 11)):
        clic(celda); soltar()
    guardar("p3_06_diseno_usuario.png")
    app.vel = 9
    app.resolver()
    correr_hasta(lambda: False)
    guardar("p3_07_diseno_resuelto.png")

    app.limpiar(); clic((0, 15)); soltar()
    app.resolver(); correr_hasta(lambda: False)
    guardar("p3_08_sin_camino.png")

    lineas = ["laberinto;caminos;explorados;retrocesos;podas;mas_corto;mas_largo;tiempo_ms;todos_validos"]
    casos = [("Ejemplo", cargar_ejemplo())] + [(f"Aleatorio semilla {s}", laberinto_aleatorio(s)) for s in (2, 3, 4)]
    for nombre, (g, ini, sal) in casos:
        r, t = resolver_sin_animacion(g, ini, sal)
        largos = [len(cm) - 1 for cm in r.caminos] or [0]
        ok = all(es_camino_valido(g, cm, ini, sal) for cm in r.caminos)
        lineas.append(f"{nombre};{len(r.caminos)};{r.explorados};{r.retrocesos};{r.podas};"
                      f"{min(largos)};{max(largos)};{t * 1000:.2f};{ok}")
    with open(os.path.join(carpeta, "p3_resultados.csv"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lineas) + "\n")
    print("\n".join(lineas))
    pygame.quit()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Laberinto con backtracking")
    ap.add_argument("--evidencia", metavar="CARPETA", help="genera capturas automáticas")
    args = ap.parse_args()
    if args.evidencia:
        main_evidencia(args.evidencia)
    else:
        main_interactivo()
