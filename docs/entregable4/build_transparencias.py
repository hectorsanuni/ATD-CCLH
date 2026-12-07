# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
"""Genera las transparencias de la exposición del Proyecto IV (ConcertFinder).

Uso (desde la carpeta del proyecto):   python docs/entregable4/build_transparencias.py
Salida: docs/entregable4/Transparencias_ConcertFinder.pptx (el PDF se exporta con exportar_transparencias.ps1).
Diseño oscuro, "de cartel de concierto". Los diagramas y la gráfica se dibujan con formas de PowerPoint
para que se lean bien proyectados; los iconos (Lucide, licencia ISC) están en docs/entregable4/iconos/.
"""
import re
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

CARPETA = Path(__file__).resolve().parent
ICONOS = CARPETA / "iconos"
SALIDA = CARPETA / "Transparencias_ConcertFinder.pptx"

# Paleta: fondo de sala de conciertos, un acento coral dominante y dos de apoyo
FONDO = RGBColor(0x13, 0x11, 0x1C)
TARJETA = RGBColor(0x1F, 0x1C, 0x2E)
TARJETA2 = RGBColor(0x2B, 0x27, 0x40)
TEXTO = RGBColor(0xF5, 0xF2, 0xEB)
GRIS = RGBColor(0xA7, 0xA2, 0xBD)
CORAL = RGBColor(0xFF, 0x4F, 0x6D)
AMBAR = RGBColor(0xFF, 0xB0, 0x00)
TURQUESA = RGBColor(0x2E, 0xC4, 0xB6)

TITULAR = "Bahnschrift SemiBold"
TITULAR_GRUESO = "Bahnschrift"
CUERPO = "Segoe UI"
MONO = "Consolas"
TOTAL = 14

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
VACIA = prs.slide_layouts[6]


# ---------- piezas reutilizables ----------
def texto(s, x, y, w, h, contenido, size=16, color=TEXTO, bold=False, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, fuente=CUERPO, italic=False, espacio=0):
    """Caja de texto. 'contenido' es un str o una lista de párrafos; cada párrafo es un str
    o una lista de trozos (texto, {opciones})."""
    caja_t = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caja_t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    parrafos = contenido if isinstance(contenido, list) else [contenido]
    for i, par in enumerate(parrafos):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if espacio:
            p.space_after = Pt(espacio)
        trozos = par if isinstance(par, list) else [(par, {})]
        for t, op in trozos:
            r = p.add_run()
            r.text = t
            f = r.font
            f.name = op.get("fuente", fuente)
            f.size = Pt(op.get("size", size))
            f.bold = op.get("bold", bold)
            f.italic = op.get("italic", italic)
            f.color.rgb = op.get("color", color)
    return caja_t


def caja(s, x, y, w, h, relleno=TARJETA, borde=None, forma=MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.08, grosor=1.5):
    f = s.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    if relleno is None:
        f.fill.background()
    else:
        f.fill.solid()
        f.fill.fore_color.rgb = relleno
    if borde is None:
        f.line.fill.background()
    else:
        f.line.color.rgb = borde
        f.line.width = Pt(grosor)
    f.shadow.inherit = False
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        f.adjustments[0] = radio
    return f


def icono(s, nombre, x, y, d, color):
    """Icono blanco dentro de un círculo de color (el motivo que se repite en todas las diapositivas)."""
    caja(s, x, y, d, d, relleno=color, forma=MSO_SHAPE.OVAL)
    m = d * 0.24
    s.shapes.add_picture(str(ICONOS / f"{nombre}.png"), Inches(x + m), Inches(y + m), Inches(d - 2 * m), Inches(d - 2 * m))


def numero(s, x, y, d, etiqueta, color, size=18):
    c = caja(s, x, y, d, d, relleno=color, forma=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = etiqueta
    r.font.name = TITULAR
    r.font.size = Pt(size)
    r.font.color.rgb = FONDO


def linea(s, x1, y1, x2, y2, color=GRIS, ancho=2.0, punta=True, discontinua=False):
    c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(ancho)
    if discontinua:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if punta:
        c.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle" w="med" len="med"/>'))
    return c


def chip(s, x, y, etiqueta, color, size=13, alto=0.38):
    ancho = 0.3 + 0.095 * len(etiqueta) * size / 13
    caja(s, x, y, ancho, alto, relleno=color, radio=0.5)
    texto(s, x, y, ancho, alto, etiqueta, size=size, color=FONDO, bold=True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
    return ancho


def nueva(num, etiqueta, titulo):
    """Diapositiva de contenido: etiqueta de sección, titular con la idea y pie (siempre en el mismo sitio)."""
    s = prs.slides.add_slide(VACIA)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = FONDO
    texto(s, 0.6, 0.35, 12.1, 0.3, etiqueta.upper(), size=13, color=CORAL, bold=True)
    texto(s, 0.6, 0.66, 12.1, 0.75, titulo, size=34, fuente=TITULAR)
    texto(s, 0.6, 7.05, 6, 0.25, "ConcertFinder · ATD 2026/27", size=10, color=GRIS)
    texto(s, 11.7, 7.05, 1.0, 0.25, f"{num:02d} / {TOTAL}", size=10, color=GRIS, align=PP_ALIGN.RIGHT)
    return s


def terminal(s, x, y, w, h, titulo, lineas, size=12):
    """Ventana de terminal: barra con los tres puntos y líneas en monoespaciada (cada línea: str o trozos)."""
    caja(s, x, y, w, h, relleno=RGBColor(0x0B, 0x0A, 0x12), borde=TARJETA2, radio=0.04)
    for k, col in enumerate([CORAL, AMBAR, TURQUESA]):
        caja(s, x + 0.2 + k * 0.22, y + 0.17, 0.13, 0.13, relleno=col, forma=MSO_SHAPE.OVAL)
    texto(s, x + 0.95, y + 0.1, w - 1.2, 0.3, titulo, size=11, color=GRIS, fuente=MONO)
    texto(s, x + 0.25, y + 0.5, w - 0.45, h - 0.6, lineas, size=size, fuente=MONO, color=TEXTO)


def json_coloreado(lineas):
    """Colorea un JSON a mano: claves en ámbar, textos en turquesa, números en coral."""
    parrafos = []
    for ln in lineas:
        trozos, pos = [], 0
        for m in re.finditer(r'"[^"]*"(\s*:)?|\b\d+\b', ln):
            if m.start() > pos:
                trozos.append((ln[pos:m.start()], {}))
            tok = m.group(0)
            color = AMBAR if tok.endswith(":") else (TURQUESA if tok.startswith('"') else CORAL)
            trozos.append((tok, {"color": color}))
            pos = m.end()
        if pos < len(ln):
            trozos.append((ln[pos:], {}))
        parrafos.append(trozos or [(" ", {})])
    return parrafos


def ecualizador(s, x, y_base, alturas, ancho=0.2, hueco=0.12):
    """Barras de ecualizador: el adorno musical de la portada y del cierre."""
    colores = [CORAL, CORAL, AMBAR, TURQUESA]
    for i, a in enumerate(alturas):
        caja(s, x + i * (ancho + hueco), y_base - a, ancho, a, relleno=colores[i % 4], radio=0.5)


# ---------- 1. Portada ----------
s = prs.slides.add_slide(VACIA)
s.background.fill.solid()
s.background.fill.fore_color.rgb = FONDO
texto(s, 0.9, 1.2, 8, 0.35, "ADQUISICIÓN Y TRATAMIENTO DE DATOS · PROYECTO IV", size=14, color=CORAL, bold=True)
texto(s, 0.9, 1.6, 8.2, 1.5, "ConcertFinder", size=80, fuente=TITULAR_GRUESO, bold=True)
texto(s, 0.9, 3.05, 7.8, 0.9, "Todos los conciertos de tu ciudad en una sola consulta", size=26, color=GRIS)
xp = 0.9
for nombre, col in [("Conciertos.club", TURQUESA), ("Ticketmaster", TURQUESA), ("Last.fm", AMBAR), ("MusicBrainz", AMBAR)]:
    xp += chip(s, xp, 4.2, nombre, col, size=14, alto=0.42) + 0.18
texto(s, 0.9, 5.25, 8, 0.75, ["Héctor Sánchez Gómez · Candela Aparisi Franch",
                              "Candela Bonastre Godoy · Laura Monroig Morales"], size=17)
texto(s, 0.9, 6.15, 8, 0.35, "Grado en Ciencia de Datos · UPV · Curso 2026/27 · Diciembre 2026", size=13, color=GRIS)
ecualizador(s, 9.15, 6.5, [1.4, 2.6, 3.8, 2.2, 4.6, 3.2, 1.8, 3.9, 2.7, 1.5, 2.3, 1.0])

# ---------- 2. Problema e idea ----------
s = nueva(2, "El problema y la idea", "Muchas webs de conciertos → una sola consulta")
caja(s, 0.6, 1.75, 5.3, 5.05)
texto(s, 0.95, 1.95, 4.6, 0.45, "Hoy: buscar web a web", size=22, color=GRIS, fuente=TITULAR)
dolores = [("web", "Cada web con su formato: HTML, JSON…"),
           ("tabla", "Precios, fechas y ciudades escritos de formas distintas"),
           ("copia", "El mismo concierto aparece en varias webs"),
           ("musica", "No dicen el género del artista ni lo conocido que es")]
for i, (ic, frase) in enumerate(dolores):
    y = 2.65 + i * 1.02
    icono(s, ic, 0.95, y, 0.62, TARJETA2)
    texto(s, 1.8, y, 3.85, 0.62, frase, size=16, anchor=MSO_ANCHOR.MIDDLE)
linea(s, 6.15, 4.27, 6.85, 4.27, color=CORAL, ancho=4)
texto(s, 7.15, 1.9, 5.5, 0.45, "ConcertFinder", size=22, color=CORAL, fuente=TITULAR)
pasos = [("descargar", "Adquirir", "4 fuentes: scraping y APIs REST", TURQUESA),
         ("filtro", "Limpiar", "Un formato común y 5 filtros opcionales", AMBAR),
         ("buscar", "Consultar", "Cliente/servidor TCP: el usuario pide y recibe solo lo que busca", CORAL)]
for i, (ic, cab, desc, col) in enumerate(pasos):
    y = 2.55 + i * 1.45
    caja(s, 7.15, y, 5.55, 1.25)
    icono(s, ic, 7.4, y + 0.27, 0.72, col)
    texto(s, 8.4, y + 0.17, 4.1, 0.4, cab, size=20, color=col, fuente=TITULAR)
    texto(s, 8.4, y + 0.58, 4.1, 0.6, desc, size=15)

# ---------- 3. Fuentes ----------
s = nueva(3, "Fuentes de datos", "Cuatro fuentes, tres formas de obtener los datos")
texto(s, 0.6, 1.65, 6.0, 0.3, "CONCIERTOS", size=13, color=TURQUESA, bold=True)
texto(s, 6.8, 1.65, 6.0, 0.3, "DATOS DE LOS ARTISTAS", size=13, color=AMBAR, bold=True)
tarjetas = [("web", "Conciertos.club", "Web scraping · HTML", "requests + BeautifulSoup, microdatos schema.org",
             "Artista, fecha, sala, ciudad, estilo y precio", TURQUESA),
            ("ticket", "Ticketmaster", "API REST · JSON", "Discovery API, paginación y locale=*",
             "Conciertos con precio mínimo y máximo y género", TURQUESA),
            ("cascos", "Last.fm", "API REST · JSON", "artist.getInfo, con caché",
             "Oyentes y tags del artista (su género)", AMBAR),
            ("huella", "MusicBrainz", "API REST · JSON", "1 petición por segundo, con caché",
             "MBID: un identificador único del artista", AMBAR)]
for i, (ic, nombre, tipo, como, aporta, col) in enumerate(tarjetas):
    x = 0.6 + i * 3.1
    caja(s, x, 2.05, 2.85, 4.75)
    icono(s, ic, x + 0.25, 2.3, 0.8, col)
    texto(s, x + 0.25, 3.25, 2.4, 0.45, nombre, size=21, fuente=TITULAR)
    chip(s, x + 0.25, 3.75, tipo, col, size=12, alto=0.34)
    texto(s, x + 0.25, 4.35, 2.4, 0.25, "CÓMO", size=11, color=GRIS, bold=True)
    texto(s, x + 0.25, 4.62, 2.4, 0.75, como, size=14, color=GRIS)
    texto(s, x + 0.25, 5.45, 2.4, 0.25, "QUÉ APORTA", size=11, color=GRIS, bold=True)
    texto(s, x + 0.25, 5.72, 2.4, 0.95, aporta, size=15, bold=True)

# ---------- 4. Arquitectura y flujo de datos ----------
s = nueva(4, "Arquitectura y flujo de datos", "Un único flujo: el cliente pide y el servidor hace el resto")
# cliente
caja(s, 0.6, 2.0, 2.75, 4.3, borde=CORAL)
icono(s, "portatil", 0.85, 2.2, 0.65, CORAL)
texto(s, 1.62, 2.3, 1.7, 0.45, "cliente.py", size=18, fuente=TITULAR)
texto(s, 0.85, 3.05, 2.35, 3.1, ["input() como en la L7:", "ciudad, 5 filtros (s/n), género, precio, fecha y artista",
                                 "Enseña el informe y los conciertos y los guarda en un .json"],
      size=13, espacio=8, color=GRIS)
# red
linea(s, 3.45, 3.05, 4.7, 3.05, color=CORAL, ancho=3)
texto(s, 3.4, 2.5, 1.35, 0.5, "petición JSON", size=12, color=CORAL, bold=True, align=PP_ALIGN.CENTER)
linea(s, 4.7, 5.35, 3.45, 5.35, color=TURQUESA, ancho=3)
texto(s, 3.4, 5.45, 1.35, 0.5, "respuesta JSON", size=12, color=TURQUESA, bold=True, align=PP_ALIGN.CENTER)
texto(s, 3.4, 3.85, 1.35, 0.7, ["TCP", "puerto 10000"], size=12, color=GRIS, align=PP_ALIGN.CENTER)
# servidor
caja(s, 4.8, 1.65, 7.9, 5.2, relleno=TARJETA, borde=AMBAR)
icono(s, "servidor", 5.05, 1.85, 0.6, AMBAR)
texto(s, 5.8, 1.93, 3, 0.45, "servidor.py", size=18, fuente=TITULAR)
texto(s, 8.4, 1.98, 4.1, 0.4, "main.ejecutar(ciudad, filtros)", size=13, fuente=MONO, color=AMBAR, align=PP_ALIGN.RIGHT)
bloques = [("responder()", "lee la ciudad y los filtros; los valida", CORAL),
           ("Fase 1 · adquisición", "Conciertos.club, Ticketmaster y Last.fm + MusicBrainz", TURQUESA),
           ("Fase 2 · limpieza", "unir en una tabla común y aplicar los filtros pedidos", AMBAR),
           ("buscar()", "género, precio máximo, fecha y artista", CORAL)]
for i, (cab, desc, col) in enumerate(bloques):
    x = 5.05 + i * 1.92
    caja(s, x, 2.75, 1.62, 2.75, relleno=TARJETA2)
    texto(s, x + 0.12, 2.9, 1.4, 0.65, cab, size=14, color=col, fuente=TITULAR)
    texto(s, x + 0.12, 3.6, 1.4, 1.8, desc, size=12)
    if i < 3:
        linea(s, x + 1.65, 4.1, x + 1.89, 4.1, color=GRIS, ancho=2)
caja(s, 6.97, 5.75, 3.54, 0.85, relleno=None, borde=GRIS, grosor=1)
icono(s, "web", 7.1, 5.92, 0.5, TARJETA2)
texto(s, 7.72, 5.8, 2.75, 0.75, "Internet: web y 3 APIs; caché de artistas en data/raw", size=12, color=GRIS,
      anchor=MSO_ANCHOR.MIDDLE)
texto(s, 5.05, 5.85, 1.8, 0.7, "El servidor nunca manda las claves", size=12, color=GRIS, anchor=MSO_ANCHOR.MIDDLE)
texto(s, 10.75, 5.85, 1.8, 0.7, "CSV limpio en data/processed", size=12, color=GRIS, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 5. Fase 1 ----------
s = nueva(5, "Fase 1 · Adquisición", "206 conciertos y 147 artistas de cuatro fuentes")
cifras = [("176", "eventos de Conciertos.club", "web scraping", TURQUESA),
          ("30", "eventos de Ticketmaster", "API REST", TURQUESA),
          ("147", "artistas enriquecidos", "Last.fm + MusicBrainz · con caché", AMBAR)]
for i, (num, cab, sub, col) in enumerate(cifras):
    x = 0.6 + i * 4.1
    caja(s, x, 1.7, 3.85, 2.1)
    texto(s, x + 0.3, 1.75, 3.3, 1.15, num, size=66, color=col, fuente=TITULAR_GRUESO, bold=True)
    texto(s, x + 0.3, 2.95, 3.4, 0.35, cab, size=16, bold=True)
    texto(s, x + 0.3, 3.33, 3.4, 0.35, sub, size=14, color=GRIS)
texto(s, 0.6, 4.05, 12, 0.3, "TRES PROBLEMAS QUE RESOLVIMOS", size=13, color=CORAL, bold=True)
problemas = [("La web no tiene API", "Leemos los microdatos schema.org del HTML (etiquetas itemprop)"),
             ("Ticketmaster solo daba 11 de 30", "Sin locale=* solo devuelve los eventos publicados en inglés"),
             ("MusicBrainz: 1 petición/s y errores 503", "Pausa de 1,1 s, reintento y caché: de ~15 min a ~13 s")]
for i, (prob, sol) in enumerate(problemas):
    y = 4.45 + i * 0.8
    caja(s, 0.6, y, 12.1, 0.68)
    numero(s, 0.75, y + 0.11, 0.46, str(i + 1), CORAL, size=16)
    texto(s, 1.45, y, 4.5, 0.68, prob, size=16, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    linea(s, 6.0, y + 0.34, 6.5, y + 0.34, color=CORAL, ancho=2.5)
    texto(s, 6.75, y, 5.8, 0.68, sol, size=15, color=GRIS, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 6. Fase 2 ----------
s = nueva(6, "Fase 2 · Limpieza", "Una tabla común y 5 filtros: de 206 a 178")
caja(s, 0.6, 1.7, 3.3, 2.95)
texto(s, 0.6, 1.85, 3.3, 0.8, "206", size=44, color=GRIS, fuente=TITULAR_GRUESO, align=PP_ALIGN.CENTER)
linea(s, 2.25, 2.7, 2.25, 3.05, color=CORAL, ancho=3)
texto(s, 0.6, 3.05, 3.3, 1.0, "178", size=60, color=CORAL, fuente=TITULAR_GRUESO, bold=True, align=PP_ALIGN.CENTER)
texto(s, 0.6, 4.1, 3.3, 0.35, "conciertos limpios", size=15, align=PP_ALIGN.CENTER)
caja(s, 4.15, 1.7, 8.55, 2.95)
texto(s, 4.45, 1.82, 8, 0.3, "CONCIERTOS QUE QUITA CADA FILTRO", size=12, color=GRIS, bold=True)
datos = CategoryChartData()
datos.categories = ["Ya pasados", "Otros municipios", "Entradas VIP", "Repetidos en una fuente", "Repetidos entre fuentes"]
datos.add_series("Quitados", (0, 14, 3, 3, 8))
grafica = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(4.3), Inches(2.1), Inches(8.2), Inches(2.45), datos).chart
grafica.has_legend = False
grafica.has_title = False
grafica.font.name = CUERPO
grafica.font.size = Pt(13)
grafica.font.color.rgb = TEXTO
eje_cat = grafica.category_axis
eje_cat.reverse_order = True
eje_cat.format.line.fill.background()
eje_cat.has_major_gridlines = False
eje_val = grafica.value_axis
eje_val.visible = False
eje_val.has_major_gridlines = False
eje_val.maximum_scale = 16
plot = grafica.plots[0]
plot.gap_width = 55
plot.has_data_labels = True
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
plot.data_labels.font.size = Pt(14)
plot.data_labels.font.bold = True
plot.data_labels.font.color.rgb = TEXTO
serie = plot.series[0]
serie.format.fill.solid()
serie.format.fill.fore_color.rgb = CORAL
texto(s, 0.6, 4.9, 12, 0.3, "NORMALIZACIÓN: CADA DATO CON UN MISMO FORMATO", size=13, color=CORAL, bold=True)
ejemplos = [("euro", "Precio", "'18/23€'", "18 – 23 €"),
            ("calendario", "Fecha (POSIX en la url)", "…/111294-melendi/1797192000", "2026-12-13 · 21:00"),
            ("mapa", "Ciudad", "'Gandía, Valencia'", "Gandía")]
for i, (ic, campo, antes, despues) in enumerate(ejemplos):
    x = 0.6 + i * 4.1
    caja(s, x, 5.3, 3.85, 1.5)
    icono(s, ic, x + 0.22, 5.5, 0.55, TURQUESA)
    texto(s, x + 0.95, 5.45, 2.8, 0.3, campo, size=13, color=TURQUESA, bold=True)
    texto(s, x + 0.95, 5.78, 2.8, 0.3, antes, size=12, fuente=MONO, color=GRIS)
    texto(s, x + 0.95, 6.15, 2.8, 0.45, "→ " + despues, size=18, bold=True)

# ---------- 7. Cliente/servidor ----------
s = nueva(7, "Novedad del Proyecto IV · cliente/servidor", "Las preguntas pasan al cliente y viajan al servidor")
caja(s, 0.6, 1.7, 5.6, 3.15)
texto(s, 0.9, 1.88, 5, 0.4, "Antes · Proyecto III", size=20, color=GRIS, fuente=TITULAR)
texto(s, 0.9, 2.42, 5, 0.3, "$ python main.py", size=14, fuente=MONO, color=GRIS)
texto(s, 0.9, 2.9, 5.1, 1.9, ["¿Ciudad? Valencia", "¿Quitar pasados? (s/n)", "… una pregunta por filtro",
                              "y todo pasaba en el mismo programa"], size=16, espacio=4, color=GRIS)
linea(s, 6.35, 3.27, 6.95, 3.27, color=CORAL, ancho=4)
caja(s, 7.1, 1.7, 5.6, 3.15, borde=CORAL)
texto(s, 7.4, 1.88, 5, 0.4, "Ahora · Proyecto IV", size=20, color=CORAL, fuente=TITULAR)
texto(s, 7.4, 2.42, 5, 0.3, "$ python cliente.py", size=14, fuente=MONO, color=CORAL)
texto(s, 7.4, 2.9, 5.1, 1.9, ["Pregunta con input(), como el cliente de la L7",
                              "Las respuestas viajan en una petición JSON por TCP (puerto 10000)",
                              "El servidor responde solo lo que se ha pedido"], size=16, espacio=6)
caja(s, 0.6, 5.1, 12.1, 1.7)
icono(s, "cable", 0.85, 5.45, 0.9, AMBAR)
texto(s, 1.95, 5.35, 3.2, 0.45, "¿Por qué TCP y no UDP?", size=20, fuente=TITULAR)
texto(s, 1.95, 5.85, 3.0, 0.8, "UDP lo vimos en la L7; aquí no sirve", size=14, color=GRIS)
numero(s, 5.25, 5.6, 0.5, "1", AMBAR, size=16)
texto(s, 5.95, 5.3, 2.9, 1.1, "Entrega fiable y en orden: no se pierde ni se desordena ningún trozo", size=15,
      anchor=MSO_ANCHOR.MIDDLE)
numero(s, 9.0, 5.6, 0.5, "2", AMBAR, size=16)
texto(s, 9.7, 5.3, 2.85, 1.1, "La respuesta ocupa decenas de KB: no cabe en un datagrama de 2048 bytes", size=15,
      anchor=MSO_ANCHOR.MIDDLE)

# ---------- 8. Protocolo ----------
s = nueva(8, "Protocolo de mensajes", "Un mensaje JSON de ida y otro de vuelta")
caja(s, 0.6, 1.7, 5.3, 3.75, relleno=TARJETA2, radio=0.04)
texto(s, 0.9, 1.85, 4.8, 0.35, "Petición · cliente → servidor", size=15, color=CORAL, bold=True)
texto(s, 0.9, 2.35, 4.9, 3.0, json_coloreado([
    '{', '  "ciudad": "Valencia",', '  "filtros": ["pasados",', '      "municipios", "vip",',
    '      "repetidos", "entre_fuentes"],', '  "genero": "rock",', '  "precio_max": 20', '}']), size=14, fuente=MONO)
linea(s, 6.05, 3.57, 6.6, 3.57, color=CORAL, ancho=4)
caja(s, 6.75, 1.7, 5.95, 3.75, relleno=TARJETA2, radio=0.04)
texto(s, 7.05, 1.85, 5.4, 0.35, "Respuesta · servidor → cliente", size=15, color=TURQUESA, bold=True)
texto(s, 7.05, 2.35, 5.55, 3.0, json_coloreado([
    '{', '  "estado": "OK",', '  "ciudad": "Valencia",', '  "informe": [{"filtro": "Quitar …",',
    '      "antes": 206, "despues": 206}, …],', '  "limpios": 178,', '  "conciertos": [{"artista": "Radio Kaos",',
    '      "sala": "Black Note Club", …}, …]', '}']), size=13, fuente=MONO)
caja(s, 0.6, 5.7, 12.1, 1.1)
icono(s, "json", 0.8, 5.88, 0.74, AMBAR)
texto(s, 1.8, 5.8, 10.7, 0.4, [[("Parámetros opcionales:  ", {"bold": True, "color": AMBAR}),
                                ("ciudad · filtros · genero · precio_max · fecha · artista", {"fuente": MONO})]], size=15)
texto(s, 1.8, 6.25, 10.7, 0.4, [[("Si algo falla:  ", {"bold": True, "color": CORAL}),
                                 ('{"estado": "ERROR", "mensaje": "Ciudad no válida: …"}', {"fuente": MONO})]], size=15)

# ---------- 9. Sockets ----------
s = nueva(9, "Cómo hablan los sockets", "Conectar, pedir, responder, cerrar: como en la L8")
XC, XS = 2.0, 7.4   # líneas de vida del cliente y del servidor
for x, nombre, col in [(XC, "cliente.py", CORAL), (XS, "servidor.py", AMBAR)]:
    caja(s, x - 0.95, 1.65, 1.9, 0.5, relleno=col, radio=0.3)
    texto(s, x - 0.95, 1.65, 1.9, 0.5, nombre, size=15, color=FONDO, bold=True, fuente=MONO, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
    linea(s, x, 2.2, x, 6.85, color=TARJETA2, ancho=2, punta=False, discontinua=True)


def nota(x, y, w, contenido, col=GRIS, align=PP_ALIGN.LEFT):
    texto(s, x, y, w, 0.3, contenido, size=11, fuente=MONO, color=col, align=align)


def mensaje(y, de_cliente, etiqueta, col):
    x1, x2 = (XC + 0.05, XS - 0.05) if de_cliente else (XS - 0.05, XC + 0.05)
    linea(s, x1, y, x2, y, color=col, ancho=2.5)
    texto(s, XC + 0.2, y - 0.33, XS - XC - 0.4, 0.3, etiqueta, size=12, color=col, bold=True, align=PP_ALIGN.CENTER)


nota(XS + 0.15, 2.25, 1.9, "socket() bind()")
nota(XS + 0.15, 2.5, 1.9, "listen()")
nota(XS + 0.15, 2.75, 1.9, "accept(): espera")
nota(0.2, 3.1, XC - 0.3, "socket() connect()", align=PP_ALIGN.RIGHT)
mensaje(3.25, True, "conexión TCP al puerto 10000", GRIS)
nota(0.2, 3.85, XC - 0.3, "sendall(petición)", align=PP_ALIGN.RIGHT)
mensaje(4.0, True, '{"ciudad": …, "filtros": […], "genero": …}', CORAL)
caja(s, XS - 0.12, 4.25, 0.24, 0.95, relleno=AMBAR, radio=0.3)
nota(XS + 0.2, 4.3, 1.75, "recv(4096)", col=AMBAR)
nota(XS + 0.2, 4.6, 1.75, "fases 1 y 2", col=AMBAR)
nota(XS + 0.2, 4.9, 1.75, "+ buscar()", col=AMBAR)
mensaje(5.55, False, '{"estado": "OK", "conciertos": […]}', TURQUESA)
nota(XS + 0.15, 5.4, 1.75, "sendall()")
nota(0.2, 5.75, XC - 0.3, "recv(4096) en bucle", align=PP_ALIGN.RIGHT)
mensaje(6.4, False, "fin de la conexión", GRIS)
nota(XS + 0.15, 6.25, 1.75, "close()")
nota(0.2, 6.55, XC - 0.3, "b'' → close()", align=PP_ALIGN.RIGHT)
notas = [("socket(AF_INET, SOCK_STREAM)", "TCP, igual que en la L8"),
         ("bind(('', 10000)) + listen()", "el servidor espera en el puerto 10000"),
         ("sendall()", "manda la respuesta entera"),
         ("recv(4096) en bucle", "el cliente lee trozos hasta que el servidor cierra"),
         ("settimeout(10)", "si el cliente no manda nada, se le corta")]
for i, (cod, desc) in enumerate(notas):
    y = 1.65 + i * 1.04
    caja(s, 9.55, y, 3.15, 0.9)
    texto(s, 9.75, y + 0.1, 2.85, 0.3, cod, size=12, fuente=MONO, bold=True, color=AMBAR)
    texto(s, 9.75, y + 0.42, 2.85, 0.45, desc, size=13, color=GRIS)

# ---------- 10. Demo ----------
s = nueva(10, "Demo", "Demo: rock por 20 € o menos → 8 conciertos")
C = {"color": CORAL, "bold": True}
terminal(s, 0.6, 1.65, 7.3, 5.2, "terminal 2 · python cliente.py", [
    "Servidor (Enter = localhost): ",
    "Ciudad (Enter = Valencia): ",
    "  ¿Quitar conciertos ya pasados? (s/n): ",
    "  … (Enter a los 5 filtros)",
    [("  Género, en los tags de Last.fm: ", {}), ("rock", C)],
    [("  Precio máximo en €: ", {}), ("20", C)],
    " ",
    [("178 conciertos limpios en Valencia; ", {}), ("8 cumplen la búsqueda:", {"color": TURQUESA, "bold": True})],
    " ",
    "  2026-12-08 | LITTLE BARRIE         | 17.6-20 €",
    "  2026-12-10 | Claim                 | 20 €",
    "  2026-12-18 | Apartamentos Acapulco | 15 €",
    "  2026-12-19 | Radio Kaos            | 12 €",
    "  2026-12-28 | Guadalupe Plata       | 17.6-20 €",
    "  … y 3 más (hasta enero de 2027)",
], size=14)
terminal(s, 8.15, 1.65, 4.55, 3.85, "terminal 1 · python servidor.py", [
    [(">>> Petición de 127.0.0.1", {"color": CORAL})],
    " ",
    [("FASE 1: ADQUISICIÓN", {"color": AMBAR})],
    "Conciertos.club: 176",
    "Ticketmaster: 30",
    "Last.fm + MusicBrainz: 147",
    [("FASE 2: LIMPIEZA", {"color": AMBAR})],
    "206 -> 178 conciertos",
    " ",
    [("<<< Respuesta enviada:", {"color": TURQUESA}), (" 8", {"color": TURQUESA, "bold": True})],
], size=12)
caja(s, 8.15, 5.7, 4.55, 1.15)
icono(s, "reloj", 8.35, 5.95, 0.65, TURQUESA)
texto(s, 9.2, 5.8, 3.4, 0.95, ["~13 s por petición", "con la caché de artistas llena"], size=14, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 11. Robustez ----------
s = nueva(11, "Robustez", "Una petición mala no tumba el servidor")
terminal(s, 0.6, 1.65, 12.1, 1.75, "terminal 2 · python cliente.py", [
    [("Ciudad (Enter = Valencia): ", {}), ("../../x", C)],
    [("El servidor ha respondido con un error: Ciudad no válida: solo letras, espacios y guiones", {"color": CORAL})],
    [("(sin servidor)  ", {"color": GRIS}),
     ("No hay ningún servidor escuchando en localhost:10000. Lanza antes: python servidor.py", {"color": AMBAR})],
], size=13)
errores = [("json", "JSON inválido", "responde ERROR y sigue"),
           ("filtro", "Filtro que no existe", "devuelve la lista de filtros válidos"),
           ("mapa", "Ciudad no válida", "solo letras: nada de '../fichero'"),
           ("reloj", "Cliente que no manda nada", "se le corta a los 10 s (timeout)"),
           ("aviso", "Falla una fuente", "error controlado; el servidor sigue"),
           ("desenchufado", "No hay servidor", "el cliente avisa (ConnectionRefusedError)")]
for i, (ic, cab, desc) in enumerate(errores):
    x = 0.6 + (i % 3) * 4.1
    y = 3.65 + (i // 3) * 1.25
    caja(s, x, y, 3.85, 1.1)
    icono(s, ic, x + 0.2, y + 0.22, 0.66, CORAL if i < 5 else AMBAR)
    texto(s, x + 1.05, y + 0.15, 2.7, 0.35, cab, size=15, bold=True)
    texto(s, x + 1.05, y + 0.52, 2.7, 0.5, desc, size=13, color=GRIS)
icono(s, "escudo", 0.6, 6.25, 0.5, TURQUESA)
texto(s, 1.3, 6.25, 11.3, 0.5, [[("Seguridad: ", {"bold": True, "color": TURQUESA}),
                                 ("las claves de API nunca salen del servidor; al cliente solo le llega el tipo de error.", {})]],
      size=15, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 12. Resultados ----------
s = nueva(12, "Resultados", "178 conciertos limpios de Valencia, listos para consultar")
kpis = [("178", "conciertos", "159 Conciertos.club · 19 Ticketmaster", CORAL),
        ("76 %", "con precio", "135 conciertos · mediana 20 €", AMBAR),
        ("47 %", "con género (Last.fm)", "84 conciertos con tags", TURQUESA),
        ("23", "salas", "133 artistas · 85 con MBID", GRIS)]
for i, (num, cab, sub, col) in enumerate(kpis):
    x = 0.6 + i * 3.1
    caja(s, x, 1.7, 2.85, 2.1)
    texto(s, x + 0.25, 1.75, 2.5, 1.0, num, size=50, color=col, fuente=TITULAR_GRUESO, bold=True)
    texto(s, x + 0.25, 2.82, 2.5, 0.35, cab, size=16, bold=True)
    texto(s, x + 0.25, 3.2, 2.5, 0.5, sub, size=12, color=GRIS)
texto(s, 0.6, 4.05, 12, 0.3, "BÚSQUEDAS DE EJEMPLO DESDE EL CLIENTE", size=13, color=CORAL, bold=True)
filas = [("Respuestas en el cliente", "Conciertos", "Qué muestra"),
         ("Enter a todo", "178", "valores por defecto: todos los conciertos limpios"),
         ("género: rock · precio: 20", "8", "rock en los tags de Last.fm y desde 20 € o menos"),
         ("fecha: 2026-12-12", "10", "solo ese día"),
         ("filtros: n · fecha: 2026-12-12", "12", "sin limpiar: 2 más que la limpieza quita")]
for i, fila in enumerate(filas):
    y = 4.45 + i * 0.47
    if i > 0:
        caja(s, 0.6, y, 12.1, 0.42, relleno=TARJETA if i % 2 else FONDO, radio=0.2)
    for (x, w, al), valor in zip([(0.85, 4.8, PP_ALIGN.LEFT), (5.6, 1.6, PP_ALIGN.CENTER), (7.5, 5.1, PP_ALIGN.LEFT)], fila):
        if i == 0:
            texto(s, x, y, w, 0.42, valor, size=12, color=GRIS, bold=True, align=al, anchor=MSO_ANCHOR.MIDDLE)
        elif al == PP_ALIGN.CENTER:
            texto(s, x, y, w, 0.42, valor, size=17, color=CORAL, bold=True, align=al, anchor=MSO_ANCHOR.MIDDLE,
                  fuente=TITULAR)
        else:
            texto(s, x, y, w, 0.42, valor, size=14, align=al, anchor=MSO_ANCHOR.MIDDLE,
                  fuente=MONO if x < 1 else CUERPO, color=TEXTO if x < 1 else GRIS)

# ---------- 13. Decisiones, límites y mejoras ----------
s = nueva(13, "Decisiones, límites y mejoras", "Lo que decidimos, lo que falla y cómo lo mejoraríamos")
columnas = [("balanza", "Decisiones", TURQUESA, [
    "Sin SQLite (no visto en clase): el servidor usa el DataFrame de la limpieza",
    "TCP y un mensaje JSON por sentido",
    "Repetido entre fuentes: se queda el de Conciertos.club"]),
    ("aviso", "Límites", AMBAR, [
    "Atiende a un cliente cada vez",
    "Primera vez en una ciudad: ~15 min por MusicBrainz",
    "«Candlelight» sale como artista (es el nombre del ciclo)",
    "Last.fm ahora exige cuenta Pro: usamos la caché (198 artistas)"]),
    ("bombilla", "Mejoras", CORAL, [
    "Hilos para atender a varios clientes a la vez",
    "Guardar el resultado y no repetir el scraping en cada petición",
    "Sacar el artista real del título en ciclos y festivales"])]
for i, (ic, cab, col, items) in enumerate(columnas):
    x = 0.6 + i * 4.1
    caja(s, x, 1.7, 3.85, 5.1)
    icono(s, ic, x + 0.25, 1.92, 0.65, col)
    texto(s, x + 1.1, 2.0, 2.6, 0.5, cab, size=22, color=col, fuente=TITULAR, anchor=MSO_ANCHOR.MIDDLE)
    for k, item in enumerate(items):
        y = 2.85 + k * 0.98
        caja(s, x + 0.3, y + 0.1, 0.13, 0.13, relleno=col, forma=MSO_SHAPE.OVAL)
        texto(s, x + 0.58, y, 3.05, 0.9, item, size=15)

# ---------- 14. Cierre ----------
s = prs.slides.add_slide(VACIA)
s.background.fill.solid()
s.background.fill.fore_color.rgb = FONDO
texto(s, 0.9, 1.1, 7.0, 1.3, "¿Preguntas?", size=66, fuente=TITULAR_GRUESO, bold=True)
texto(s, 0.9, 2.45, 7.0, 0.5, "Gracias por vuestra atención", size=24, color=GRIS)
icono(s, "github", 0.9, 3.55, 0.7, CORAL)
texto(s, 1.8, 3.5, 6, 0.3, "REPOSITORIO PÚBLICO", size=12, color=GRIS, bold=True)
texto(s, 1.8, 3.8, 6, 0.45, "github.com/hectorsanuni/ATD-CCLH", size=20, bold=True)
texto(s, 0.9, 4.75, 6.8, 0.8, ["Héctor Sánchez Gómez · Candela Aparisi Franch",
                               "Candela Bonastre Godoy · Laura Monroig Morales"], size=16, color=GRIS)
caja(s, 8.1, 1.2, 4.6, 3.9)
icono(s, "ia", 8.4, 1.45, 0.7, AMBAR)
texto(s, 9.3, 1.55, 3.2, 0.5, "Uso de IA", size=22, fuente=TITULAR, anchor=MSO_ANCHOR.MIDDLE)
texto(s, 8.4, 2.4, 4.05, 0.75, "Claude Opus 5.5 (Anthropic), a través de Claude Code", size=16, bold=True, color=AMBAR)
texto(s, 8.4, 3.25, 4.05, 1.8, ["Ayuda para programar, redactar el documento y generar estas transparencias",
                                "El código generado está marcado con comentarios y lo hemos revisado y entendido"],
      size=14, color=GRIS, espacio=8)
ecualizador(s, 0.9, 7.0, [0.5, 0.9, 0.7, 1.2, 0.6, 1.0, 0.4, 0.8, 1.1, 0.5, 0.7, 0.9, 0.45, 1.0, 0.6, 0.85,
                           0.5, 1.1, 0.7, 0.4, 0.9, 0.6, 1.0, 0.5, 0.75, 0.95, 0.55, 0.8, 0.45, 0.7, 1.0, 0.6,
                           0.9, 0.5, 0.8, 0.65, 1.05, 0.5], ancho=0.2, hueco=0.115)

prs.save(SALIDA)
print("Guardado en", SALIDA)
# FIN BLOQUE GENERADO CON IA
