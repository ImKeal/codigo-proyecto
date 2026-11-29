#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera el informe Word de la práctica de campo de la semana 5.

Parte de la carátula UPN (plantilla_caratula.docx) y agrega el desarrollo, las evidencias
(capturas de evidencias/) y el código fuente. Los números de las tablas se calculan llamando a
algoritmos_dp.py, así el informe siempre coincide con el programa.

    python informe/generar_informe.py
"""
import inspect
import io
import re
import shutil
import subprocess
import tempfile
import keyword
import os
import sys
import tokenize
from collections import Counter

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(RAIZ, "smartoptimizer"))
import algoritmos_dp as dp  # noqa: E402

EVID = os.path.join(RAIZ, "evidencias")
SALIDA = os.path.join(RAIZ, "Informe_Practica_Campo_Semana5.docx")
AZUL = RGBColor(0x1F, 0x3A, 0x5F)
GRIS = RGBColor(0x55, 0x5F, 0x6D)
FUENTE = "Calibri"
MONO = "Courier New"  # existe en Windows y macOS (Word y LibreOffice)

doc = None
contador = {"figura": 0, "tabla": 0}
SOFFICE = "/Applications/LibreOffice.app/Contents/MacOS/soffice"


def nuevo_documento():
    global doc
    doc = Document(os.path.join(AQUI, "plantilla_caratula.docx"))
    contador["figura"] = contador["tabla"] = 0


# ═══════════════════════════════════════════════════════════════════════════════════
# Estilos y utilidades
# ═══════════════════════════════════════════════════════════════════════════════════
def configurar_estilos():
    normal = doc.styles["Normal"]
    normal.font.name = FUENTE
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for nombre, tam, antes in (("Heading 1", 16, 18), ("Heading 2", 13, 12), ("Heading 3", 11.5, 10)):
        est = doc.styles[nombre]
        est.font.name = FUENTE
        est.font.size = Pt(tam)
        est.font.bold = True
        est.font.color.rgb = AZUL
        est.paragraph_format.space_before = Pt(antes)
        est.paragraph_format.space_after = Pt(6)
        est.paragraph_format.keep_with_next = True
        rpr = est.element.get_or_add_rPr()
        fuentes = rpr.find(qn("w:rFonts"))
        if fuentes is None:
            fuentes = OxmlElement("w:rFonts")
            rpr.append(fuentes)
        for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            fuentes.set(qn(atributo), FUENTE)
        for atributo in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if fuentes.get(qn(atributo)) is not None:
                del fuentes.attrib[qn(atributo)]


def salto_pagina():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def parrafo(texto="", negrita_inicial=None, alinear=WD_ALIGN_PARAGRAPH.JUSTIFY, estilo=None):
    """Párrafo justificado. negrita_inicial: texto en negrita antes del resto."""
    p = doc.add_paragraph(style=estilo)
    p.alignment = alinear
    if negrita_inicial:
        p.add_run(negrita_inicial).bold = True
    agregar_texto_con_formato(p, texto)
    return p


def agregar_texto_con_formato(p, texto):
    """Permite **negrita** dentro del texto."""
    partes = texto.split("**")
    for k, parte in enumerate(partes):
        if parte:
            p.add_run(parte).bold = (k % 2 == 1)


def vinetas(items, numerada=False):
    for item in items:
        p = doc.add_paragraph(style="List Number" if numerada else "List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(3)
        agregar_texto_con_formato(p, item)


def sombrear(celda, color):
    tc_pr = celda._tc.get_or_add_tcPr()
    sombra = OxmlElement("w:shd")
    sombra.set(qn("w:val"), "clear")
    sombra.set(qn("w:color"), "auto")
    sombra.set(qn("w:fill"), color)
    tc_pr.append(sombra)


def bordes_tabla(tabla, color="B7C3D3"):
    tbl_pr = tabla._tbl.tblPr
    bordes = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:color"), color)
        bordes.append(b)
    tbl_pr.append(bordes)


def leyenda_tabla(titulo):
    """Título de tabla al estilo APA: 'Tabla N' en negrita y el título en cursiva, arriba."""
    contador["tabla"] += 1
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run(f"Tabla {contador['tabla']}").bold = True
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_after = Pt(4)
    p2.paragraph_format.keep_with_next = True
    p2.add_run(titulo).italic = True


def tabla(encabezados, filas, anchos_cm, titulo=None, resaltar=(), tam=10, alinear=None):
    """Tabla con encabezado sombreado; `resaltar` = índices de filas a marcar en ámbar."""
    if titulo:
        leyenda_tabla(titulo)
    t = doc.add_table(rows=1, cols=len(encabezados))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(t)
    for k, texto in enumerate(encabezados):
        celda = t.rows[0].cells[k]
        celda.text = ""
        run = celda.paragraphs[0].add_run(texto)
        run.bold = True
        run.font.size = Pt(tam)
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        celda.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        celda.paragraphs[0].paragraph_format.space_after = Pt(0)
        sombrear(celda, "1F3A5F")
    for i, fila in enumerate(filas):
        celdas = t.add_row().cells
        for k, valor in enumerate(fila):
            celdas[k].text = ""
            par = celdas[k].paragraphs[0]
            agregar_texto_con_formato(par, str(valor))
            for run in par.runs:
                run.font.size = Pt(tam)
            par.paragraph_format.space_after = Pt(0)
            par.alignment = (alinear[k] if alinear else WD_ALIGN_PARAGRAPH.CENTER)
            if i in resaltar:
                sombrear(celdas[k], "FFF1D1")
            elif i % 2:
                sombrear(celdas[k], "F3F6FA")
    # la tabla no se parte entre páginas: cada fila "se mantiene con la siguiente"
    for n_fila, fila in enumerate(t.rows):
        for celda in fila.cells:
            for par in celda.paragraphs:
                par.paragraph_format.keep_with_next = n_fila < len(t.rows) - 1
                par.paragraph_format.keep_together = True
    t.autofit = False
    for k, ancho in enumerate(anchos_cm):
        t.columns[k].width = Cm(ancho)
    for fila in t.rows:
        for k, ancho in enumerate(anchos_cm):
            fila.cells[k].width = Cm(ancho)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figura(archivo, titulo, nota=None, ancho_cm=16.0):
    """Figura al estilo APA: número en negrita y título en cursiva arriba, imagen y nota."""
    contador["figura"] += 1
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run(f"Figura {contador['figura']}").bold = True
    p2 = doc.add_paragraph()
    p2.paragraph_format.keep_with_next = True
    p2.paragraph_format.space_after = Pt(4)
    p2.add_run(titulo).italic = True
    pi = doc.add_paragraph()
    pi.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pi.paragraph_format.keep_with_next = bool(nota)
    pi.paragraph_format.space_after = Pt(2)
    pi.add_run().add_picture(os.path.join(EVID, archivo), width=Cm(ancho_cm))
    if nota:
        pn = doc.add_paragraph()
        pn.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = pn.add_run("Nota. ")
        r.italic = True
        r.font.size = Pt(9.5)
        r2 = pn.add_run(nota)
        r2.font.size = Pt(9.5)
        pn.paragraph_format.space_after = Pt(10)


# ── Código fuente con resaltado de sintaxis (colores tipo editor) ──────────────────────
COLORES = {"kw": RGBColor(0x00, 0x33, 0xB3), "str": RGBColor(0x06, 0x7D, 0x17),
           "com": RGBColor(0x8C, 0x8C, 0x8C), "num": RGBColor(0x17, 0x50, 0xEB),
           "def": RGBColor(0x00, 0x62, 0x7A)}


def colorear_linea(codigo):
    """Devuelve [(texto, tipo)] por línea, usando el tokenizador de Python."""
    lineas = codigo.split("\n")
    marcas = [[] for _ in lineas]
    try:
        anterior = None
        for tok in tokenize.generate_tokens(io.StringIO(codigo).readline):
            tipo = None
            if tok.type == tokenize.COMMENT:
                tipo = "com"
            elif tok.type == tokenize.STRING:
                tipo = "str"
            elif tok.type == tokenize.NUMBER:
                tipo = "num"
            elif tok.type == tokenize.NAME and keyword.iskeyword(tok.string):
                tipo = "kw"
            elif tok.type == tokenize.NAME and anterior in ("def", "class"):
                tipo = "def"
            if tok.type == tokenize.NAME:
                anterior = tok.string
            if tipo:
                (fi, ci), (ff, cf) = tok.start, tok.end
                for f in range(fi, ff + 1):
                    ini = ci if f == fi else 0
                    fin = cf if f == ff else len(lineas[f - 1])
                    marcas[f - 1].append((ini, fin, tipo))
    except (tokenize.TokenError, IndentationError):
        pass
    resultado = []
    for texto, ms in zip(lineas, marcas):
        trozos, pos = [], 0
        for ini, fin, tipo in sorted(ms):
            if ini > pos:
                trozos.append((texto[pos:ini], None))
            trozos.append((texto[ini:fin], tipo))
            pos = fin
        trozos.append((texto[pos:], None))
        resultado.append(trozos)
    return resultado


def limpiar_codigo(codigo):
    """Quita comentarios y deja los docstrings en una sola línea (solo para el informe)."""
    import ast
    import textwrap
    codigo = textwrap.dedent(codigo)
    lineas = codigo.split("\n")
    # docstrings: módulo -> se quita; funciones/clases -> solo la primera línea
    reemplazos = {}
    arbol = ast.parse(codigo)
    for nodo in ast.walk(arbol):
        if isinstance(nodo, (ast.Module, ast.FunctionDef, ast.ClassDef)) and nodo.body:
            primero = nodo.body[0]
            if (isinstance(primero, ast.Expr) and isinstance(primero.value, ast.Constant)
                    and isinstance(primero.value.value, str)):
                ini, fin = primero.lineno - 1, primero.end_lineno - 1
                if isinstance(nodo, ast.Module):
                    reemplazos[ini] = (fin, None)
                else:
                    sangria = lineas[ini][:len(lineas[ini]) - len(lineas[ini].lstrip())]
                    resumen = primero.value.value.strip().split("\n")[0].strip()
                    reemplazos[ini] = (fin, f'{sangria}"""{resumen}"""')
    # comentarios: se corta la línea donde empieza el comentario
    cortes = {}
    for tok in tokenize.generate_tokens(io.StringIO(codigo).readline):
        if tok.type == tokenize.COMMENT:
            cortes[tok.start[0] - 1] = tok.start[1]
    salida, i = [], 0
    while i < len(lineas):
        if i in reemplazos:
            fin, nuevo = reemplazos[i]
            if nuevo is not None:
                salida.append(nuevo)
            i = fin + 1
            continue
        linea = lineas[i]
        if i in cortes:
            linea = linea[:cortes[i]].rstrip()
            if not linea.strip():
                i += 1
                continue
        salida.append(linea)
        i += 1
    # sin líneas en blanco repetidas
    limpio = []
    for linea in salida:
        if linea.strip() == "" and limpio and limpio[-1].strip() == "":
            continue
        limpio.append(linea)
    return "\n".join(limpio).strip("\n") + "\n"


def bloque_codigo(codigo, titulo_archivo=None, tam=7.5, numerar=True):
    if titulo_archivo:
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(titulo_archivo)
        r.font.name = MONO
        r.font.size = Pt(9)
        r.font.color.rgb = GRIS
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    bordes_tabla(t, "D5DCE6")
    celda = t.rows[0].cells[0]
    celda.width = Cm(16.6)
    sombrear(celda, "F7F9FC")
    lineas = colorear_linea(limpiar_codigo(codigo).rstrip("\n"))
    ancho_num = len(str(len(lineas)))
    for k, trozos in enumerate(lineas):
        par = celda.paragraphs[0] if k == 0 else celda.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.space_before = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        if numerar:
            rn = par.add_run(f"{k + 1:>{ancho_num}}  ")
            rn.font.name = MONO
            rn.font.size = Pt(tam)
            rn.font.color.rgb = RGBColor(0xB0, 0xB8, 0xC4)
        for texto, tipo in trozos:
            if not texto:
                continue
            r = par.add_run(texto)
            r.font.name = MONO
            r.font.size = Pt(tam)
            if tipo:
                r.font.color.rgb = COLORES[tipo]
                if tipo in ("kw", "def"):
                    r.bold = True
                if tipo == "com":
                    r.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def bloque_consola(texto, tam=8.5):
    """Salida de consola en un recuadro oscuro."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    celda = t.rows[0].cells[0]
    celda.width = Cm(16.6)
    sombrear(celda, "1E2430")
    for k, linea in enumerate(texto.rstrip("\n").split("\n")):
        par = celda.paragraphs[0] if k == 0 else celda.add_paragraph()
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(linea if linea else " ")
        r.font.name = MONO
        r.font.size = Pt(tam)
        color = RGBColor(0xE6, 0xEA, 0xF0)
        if "[OK" in linea:
            color = RGBColor(0x7E, 0xE0, 0x9F)
        elif linea.startswith(("CASUÍSTICA", "EFICIENCIA", "RESULTADO", "SMARTOPTIMIZER")):
            color = RGBColor(0xF2, 0xC0, 0x5C)
        r.font.color.rgb = color
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def campo(parrafo_destino, instruccion, texto_previo=""):
    """Inserta un campo de Word (TOC, PAGE...)."""
    r = parrafo_destino.add_run()
    ini = OxmlElement("w:fldChar")
    ini.set(qn("w:fldCharType"), "begin")
    r._r.append(ini)
    r2 = parrafo_destino.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruccion
    r2._r.append(instr)
    r3 = parrafo_destino.add_run()
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    r3._r.append(sep)
    parrafo_destino.add_run(texto_previo)
    r4 = parrafo_destino.add_run()
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    r4._r.append(fin)


def numeracion_pie():
    pie = doc.sections[0].footer
    p = pie.paragraphs[0] if pie.paragraphs else pie.add_paragraph()
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo(p, "PAGE", "1")
    for r in p.runs:
        r.font.size = Pt(10)
        r.font.color.rgb = GRIS
    # la carátula no lleva número de página
    doc.sections[0].different_first_page_header_footer = True
    # mantener el encabezado (banner UPN) también en la primera página
    import copy
    s = doc.sections[0]
    origen, destino = s.header, s.first_page_header
    destino.is_linked_to_previous = False
    # las imágenes del encabezado se referencian por rId: se re-relacionan en la nueva parte
    equivalencias = {}
    for rid, rel in origen.part.rels.items():
        if not rel.is_external:
            equivalencias[rid] = destino.part.relate_to(rel.target_part, rel.reltype)
    cuerpo_destino = destino._element
    for hijo in list(cuerpo_destino):
        cuerpo_destino.remove(hijo)
    for hijo in origen._element:
        nuevo = copy.deepcopy(hijo)
        for elemento in nuevo.iter():
            for atributo, valor in list(elemento.attrib.items()):
                if valor in equivalencias and atributo.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"):
                    elemento.set(atributo, equivalencias[valor])
        cuerpo_destino.append(nuevo)


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return f.read()


# ═══════════════════════════════════════════════════════════════════════════════════
# Contenido (versión directa: lo que pide el enunciado + evidencias)
# ═══════════════════════════════════════════════════════════════════════════════════
def formula(texto):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(texto)
    r.bold = True
    r.font.size = Pt(12)
    r.font.color.rgb = AZUL


def introduccion():
    doc.add_heading("Sistema SmartOptimizer S.A.C.", level=1)
    parrafo("Aplicación en Python con interfaz **Tkinter** que resuelve, con **Programación "
            "Dinámica**, las tres casuísticas de la práctica. Desde el menú lateral el usuario elige "
            "el módulo, ingresa los datos y presiona «Calcular» para ver la respuesta, el gráfico, la "
            "tabla DP y el procedimiento paso a paso.")
    figura("01_inicio.png", "Pantalla de inicio y selección de módulos")


def caso1():
    datos = dp.DATOS_CASO1
    r = dp.costo_minimo_ruta(**datos)
    movs = datos["movimientos"]
    salto_pagina()
    doc.add_heading("Casuística 01 – Optimización de rutas de desplazamiento", level=1)
    parrafo("Costo mínimo para ir de la posición **0** a la **10** avanzando 1, 2 o 3 posiciones "
            "(S/ 10, S/ 18 y S/ 25).")
    doc.add_heading("Modelo y código", level=2)
    formula("dp[i] = mín( dp[i − p] + costo(p) ),     dp[0] = 0")
    bloque_codigo(inspect.getsource(dp.costo_minimo_ruta), "algoritmos_dp.py · costo_minimo_ruta()")
    doc.add_heading("Tabla DP y resultado", level=2)
    relativas = set(p - r["inicio"] for p in r["ruta"])
    filas = []
    for i in range(len(r["dp"])):
        cands = ",  ".join(f"{v:,.0f}" for _, _, v in r["candidatos"][i]) or "caso base"
        filas.append((i, cands, dp.soles(r["dp"][i]),
                      "—" if r["previo"][i] is None else r["previo"][i],
                      "—" if r["mov_usado"][i] is None else f"+{r['mov_usado'][i]}"))
    tabla(["Posición i", "Candidatos dp[i−p] + costo(p)", "dp[i]", "Llega desde", "Movimiento"],
          filas, [2.2, 6.2, 2.4, 2.6, 2.6],
          titulo="Tabla DP (en ámbar, la ruta óptima)",
          resaltar={i for i in range(len(filas)) if i in relativas})
    vinetas([
        f"**Costo mínimo:** {dp.soles(r['costo_minimo'])}.",
        "**Ruta óptima:** " + " → ".join(map(str, r["ruta"])) + "  ("
        + " + ".join(dp.soles(movs[s]) for s in r["saltos"]) + ").",
        f"**Rutas con el mismo costo mínimo:** {r['rutas_optimas']}.",
    ])
    doc.add_heading("Análisis", level=2)
    parrafo("Avanzar 3 posiciones es lo más barato por posición (S/ 8.33 frente a S/ 9 y S/ 10), por "
            "eso la solución usa tres saltos de 3 y completa con uno de 1. Solo con saltos de 1 "
            "costaría S/ 100 y solo con saltos de 2, S/ 90.")
    doc.add_heading("Evidencias", level=2)
    figura("02_caso1_enunciado.png", "Datos del enunciado: S/ 85")
    figura("03_caso1_otros_costos.png", "Costos modificados (S/ 10, S/ 15, S/ 32): S/ 75")
    figura("04_caso1_sin_ruta.png", "Destino 7 con saltos de 2 y 4: no existe ruta")
    figura("05_caso1_validacion.png", "Validación de un dato no numérico")


def caso2():
    datos = dp.DATOS_CASO2
    r = dp.formas_certificacion(**datos)
    salto_pagina()
    doc.add_heading("Casuística 02 – Optimización del ingreso de técnicos", level=1)
    parrafo("Número de formas de llegar al **nivel 8** avanzando 1, 2 o 3 niveles por etapa.")
    doc.add_heading("Relación de recurrencia y código", level=2)
    formula("f(n) = f(n − 1) + f(n − 2) + f(n − 3),     f(0) = 1")
    bloque_codigo(inspect.getsource(dp.formas_certificacion), "algoritmos_dp.py · formas_certificacion()")
    doc.add_heading("Resultados parciales y resultado", level=2)
    filas = [(i, r["detalle"][i].split(" = ", 1)[1] if i else "caso base", f"{v:,}")
             for i, v in enumerate(r["tabla"])]
    tabla(["Nivel i", "Cálculo", "f(i)"], filas, [2.5, 10, 3],
          titulo="Resultados parciales f(0) a f(8)", resaltar={len(filas) - 1})
    vinetas([f"**Número de formas posibles:** {r['formas']}.",
             f"**Cantidad de niveles:** {r['niveles']}.",
             "**Relación de recurrencia:** f(n) = f(n − 1) + f(n − 2) + f(n − 3)."])
    doc.add_heading("Análisis", level=2)
    parrafo("Cada nivel suma las formas de los tres anteriores (sucesión de Tribonacci). La DP "
            f"obtiene f(8) con {r['operaciones']} sumas, mientras que la recursión sin memoria "
            f"necesita {dp.llamadas_recursion_formas(datos['niveles'])} llamadas; el resultado se "
            "confirmó enumerando las 81 secuencias.")
    doc.add_heading("Evidencias", level=2)
    figura("06_caso2_enunciado.png", "Datos del enunciado: 81 formas")
    figura("07_caso2_n12_saltos12.png", "12 niveles con saltos de 1 y 2: 233 formas")
    figura("08_caso2_validacion.png", "Validación sin saltos marcados")


def caso3():
    datos = dp.DATOS_CASO3
    r = dp.seleccion_proyectos(datos)
    salto_pagina()
    doc.add_heading("Casuística 03 – Selección óptima de proyectos tecnológicos", level=1)
    parrafo("Máximo beneficio sin seleccionar **dos proyectos consecutivos**.")
    doc.add_heading("Estrategia y código", level=2)
    parrafo("Programación Dinámica: en cada proyecto se elige entre **omitirlo** (dp[i − 1]) o "
            "**tomarlo** (dp[i − 2] + b(i)). Al final la tabla se recorre de atrás hacia adelante "
            "para saber qué proyectos se tomaron.")
    formula("dp[i] = máx( dp[i − 1] ,  dp[i − 2] + b(i) ),     dp[0] = 0,  dp[1] = b(1)")
    bloque_codigo(inspect.getsource(dp.seleccion_proyectos), "algoritmos_dp.py · seleccion_proyectos()")
    doc.add_heading("Tabla DP y resultado", level=2)
    filas = [("0", "—", "—", "—", "—", "S/ 0", "caso base")]
    for fila in r["filas"]:
        nombre, ben = datos[fila["i"] - 1]
        filas.append((fila["i"], nombre, f"{ben:,}", f"{fila['omitir']:,}", f"{fila['tomar']:,}",
                      f"S/ {fila['dp']:,}", fila["decision"]))
    tabla(["i", "Proyecto", "b(i)", "Omitir: dp[i−1]", "Tomar: dp[i−2]+b(i)", "dp[i]", "Decisión"],
          filas, [1.0, 1.9, 1.9, 2.9, 3.4, 2.4, 2.5],
          titulo="Tabla DP (en ámbar, los proyectos seleccionados)",
          resaltar=set(r["indices_seleccionados"]), tam=9.5)
    vinetas([
        f"**Beneficio máximo:** {dp.soles(r['beneficio_maximo'])}.",
        "**Seleccionados:** " + ", ".join(n for n, _ in r["seleccionados"]) + "  ("
        + " + ".join(f"{b:,}" for _, b in r["seleccionados"]) + ").",
        "**Descartados:** " + ", ".join(n for n, _ in r["descartados"]) + ".",
        "**Estrategia:** Programación Dinámica (tomar/omitir) con reconstrucción inversa.",
    ])
    doc.add_heading("Análisis", level=2)
    parrafo("Con los datos del enunciado conviene tomar los proyectos impares (S/ 22,000 frente a "
            "S/ 13,500 de los pares), pero al cambiar un beneficio la selección óptima cambia por "
            "completo; la DP lo resuelve en O(n) en lugar de revisar los 2ⁿ subconjuntos.")
    doc.add_heading("Evidencias", level=2)
    figura("09_caso3_enunciado.png", "Datos del enunciado: S/ 22,000")
    figura("10_caso3_modificado.png", "P2 = S/ 9,000 y nuevo P9: S/ 27,500 con P2, P5, P7, P9")
    figura("11_caso3_validacion.png", "Validación de beneficio negativo")


def conclusiones():
    doc.add_heading("Conclusiones", level=1)
    vinetas([
        "Casuística 01: el costo mínimo de 0 a 10 es **S/ 85** (0 → 3 → 6 → 9 → 10).",
        "Casuística 02: hay **81 formas** de llegar al nivel 8 con f(n) = f(n−1) + f(n−2) + f(n−3).",
        "Casuística 03: el beneficio máximo es **S/ 22,000** con P1, P3, P5 y P7.",
        "La Programación Dinámica guarda y reutiliza los subproblemas: convierte cálculos "
        "exponenciales en lineales y todos los resultados coincidieron con la fuerza bruta.",
    ])


def anexos():
    salto_pagina()
    doc.add_heading("Anexo. Código de la interfaz (app.py)", level=1)
    bloque_codigo(leer(os.path.join(RAIZ, "smartoptimizer", "app.py")), tam=7)


def construir(salida):
    nuevo_documento()
    configurar_estilos()
    numeracion_pie()
    introduccion()
    caso1()
    caso2()
    caso3()
    conclusiones()
    anexos()
    doc.save(salida)


def main():
    construir(SALIDA)
    subprocess.run([SOFFICE, "--headless", "--convert-to", "pdf", "--outdir", RAIZ, SALIDA],
                   capture_output=True, check=True)
    print("Informe generado:", SALIDA)
    print("PDF generado:    ", SALIDA.replace(".docx", ".pdf"))


if __name__ == "__main__":
    main()
