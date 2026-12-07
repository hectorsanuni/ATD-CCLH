# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
"""Genera las transparencias de la exposición del Proyecto IV (ConcertFinder).

Uso (desde la carpeta del proyecto):   python docs/entregable4/build_transparencias.py
Salida: docs/entregable4/Transparencias_ConcertFinder.pptx (la versión PDF se exporta desde PowerPoint).
Usa las figuras ya hechas de docs/entregable4/capturas/.
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

CARPETA = Path(__file__).resolve().parent
CAPTURAS = CARPETA / "capturas"
SALIDA = CARPETA / "Transparencias_ConcertFinder.pptx"

# Colores de los documentos y de las figuras
AZUL = RGBColor(0x1F, 0x3A, 0x5F)
VERDE = RGBColor(0x2E, 0x7D, 0x4F)
NARANJA = RGBColor(0xB3, 0x54, 0x1E)
TEXTO = RGBColor(0x22, 0x2B, 0x36)
GRIS = RGBColor(0x6B, 0x75, 0x80)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
FONDO_AZUL = RGBColor(0xEE, 0xF3, 0xF9)
FONDO_VERDE = RGBColor(0xEA, 0xF4, 0xEE)
FONDO_NARANJA = RGBColor(0xFB, 0xF0, 0xE9)
FONDO_CODIGO = RGBColor(0x14, 0x1B, 0x26)
AZUL_CLARO = RGBColor(0xCF, 0xDD, 0xEE)

FUENTE = "Calibri"
MONO = "Courier New"
TOTAL = 14

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
VACIA = prs.slide_layouts[6]


# ---------- piezas reutilizables ----------
def texto(slide, x, y, w, h, contenido, size=16, color=TEXTO, bold=False, align=PP_ALIGN.LEFT,
          anchor=MSO_ANCHOR.TOP, fuente=FUENTE, italic=False, espacio=0):
    """Caja de texto. 'contenido' es un str o una lista de párrafos; cada párrafo es un str
    o una lista de trozos (texto, {opciones})."""
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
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
    return caja


def caja(slide, x, y, w, h, relleno=FONDO_AZUL, borde=None, forma=MSO_SHAPE.ROUNDED_RECTANGLE, radio=0.08):
    s = slide.shapes.add_shape(forma, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = relleno
    if borde is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = borde
        s.line.width = Pt(1.25)
    s.shadow.inherit = False
    if forma == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radio
    return s


def circulo(slide, x, y, d, etiqueta, relleno=AZUL, size=18):
    c = caja(slide, x, y, d, d, relleno=relleno, forma=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = etiqueta
    r.font.name = FUENTE
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = BLANCO
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return c


def flecha(slide, x, y, w, h, color=GRIS):
    f = caja(slide, x, y, w, h, relleno=color, forma=MSO_SHAPE.RIGHT_ARROW)
    return f


def imagen(slide, ruta, x, y, w, h, borde=None):
    """Coloca la imagen dentro de la caja (x, y, w, h) sin deformarla y centrada."""
    ancho, alto = Image.open(ruta).size
    escala = min(w / ancho, h / alto)
    iw, ih = ancho * escala, alto * escala
    pic = slide.shapes.add_picture(str(ruta), Inches(x + (w - iw) / 2), Inches(y + (h - ih) / 2),
                                   Inches(iw), Inches(ih))
    if borde is not None:
        pic.line.color.rgb = borde
        pic.line.width = Pt(1)
    return pic


def nueva(numero, etiqueta, titulo):
    """Diapositiva de contenido: etiqueta de sección, titular con la idea y pie."""
    s = prs.slides.add_slide(VACIA)
    texto(s, 0.6, 0.32, 12.1, 0.35, etiqueta.upper(), size=13, color=NARANJA, bold=True)
    texto(s, 0.6, 0.62, 12.1, 0.9, titulo, size=30, color=AZUL, bold=True, anchor=MSO_ANCHOR.TOP)
    texto(s, 0.6, 7.0, 6, 0.3, "ConcertFinder · ATD 2026/27", size=10, color=GRIS)
    texto(s, 11.73, 7.0, 1.0, 0.3, f"{numero} / {TOTAL}", size=10, color=GRIS, align=PP_ALIGN.RIGHT)
    return s


def fondo(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def codigo(slide, x, y, w, h, lineas, titulo, color_titulo=VERDE, size=14):
    caja(slide, x, y, w, h, relleno=FONDO_CODIGO, radio=0.04)
    texto(slide, x + 0.25, y + 0.15, w - 0.5, 0.4, titulo, size=14, color=color_titulo, bold=True)
    texto(slide, x + 0.25, y + 0.6, w - 0.5, h - 0.75, lineas, size=size, color=RGBColor(0xE6, 0xED, 0xF3),
          fuente=MONO)


# ---------- 1. Portada ----------
s = prs.slides.add_slide(VACIA)
fondo(s, AZUL)
texto(s, 0.9, 1.25, 11.5, 0.4, "ADQUISICIÓN Y TRANSMISIÓN DE DATOS · PROYECTO IV", size=14, color=AZUL_CLARO, bold=True)
texto(s, 0.9, 1.75, 11.5, 1.3, "ConcertFinder", size=66, color=BLANCO, bold=True)
texto(s, 0.9, 3.05, 11.5, 0.7, "Todos los conciertos de tu ciudad en una sola consulta", size=28, color=BLANCO)
fuentes = [("Conciertos.club", VERDE), ("Ticketmaster", VERDE), ("Last.fm", NARANJA), ("MusicBrainz", NARANJA)]
xp = 0.9
for nombre, col in fuentes:
    ancho = 0.25 + 0.13 * len(nombre)
    c = caja(s, xp, 4.05, ancho, 0.45, relleno=col, radio=0.5)
    texto(s, xp, 4.05, ancho, 0.45, nombre, size=14, color=BLANCO, bold=True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
    xp += ancho + 0.2
texto(s, 0.9, 5.15, 11.5, 0.4, "Héctor Sánchez Gómez · Candela Aparisi Franch · Candela Bonastre Godoy · Laura Monroig Morales",
      size=16, color=BLANCO)
texto(s, 0.9, 5.6, 11.5, 0.4, "Grado en Ciencia de Datos · Universitat Politècnica de València · Curso 2026/27 · Diciembre 2026",
      size=14, color=AZUL_CLARO)

# ---------- 2. Problema e idea ----------
s = nueva(2, "El problema y la idea", "Conciertos repartidos en muchas webs → una sola consulta")
caja(s, 0.6, 1.8, 4.6, 4.9, relleno=FONDO_NARANJA)
texto(s, 0.9, 2.0, 4.0, 0.5, "Hoy: buscar web a web", size=22, color=NARANJA, bold=True)
texto(s, 0.9, 2.65, 4.1, 3.9, [
    "Cada web con su formato: HTML, JSON…",
    "Precios, fechas y ciudades escritos de formas distintas",
    "El mismo concierto aparece en varias webs",
    "No dicen el género del artista ni lo conocido que es",
], size=17, espacio=14)
flecha(s, 5.45, 3.95, 0.7, 0.6, color=AZUL)
pasos = [("1", "Adquirir", "4 fuentes: scraping y APIs REST", VERDE),
         ("2", "Limpiar", "Un formato común y 5 filtros opcionales", AZUL),
         ("3", "Consultar", "Cliente/servidor TCP: el usuario pide y recibe solo lo que busca", NARANJA)]
texto(s, 6.4, 1.85, 6.3, 0.5, "ConcertFinder", size=22, color=AZUL, bold=True)
for i, (n, cab, desc, col) in enumerate(pasos):
    y = 2.6 + i * 1.4
    caja(s, 6.4, y, 6.3, 1.2, relleno=FONDO_AZUL)
    circulo(s, 6.6, y + 0.25, 0.7, n, relleno=col, size=22)
    texto(s, 7.55, y + 0.12, 5.0, 0.45, cab, size=20, color=col, bold=True)
    texto(s, 7.55, y + 0.55, 5.0, 0.6, desc, size=16)

# ---------- 3. Fuentes ----------
s = nueva(3, "Fuentes de datos", "Cuatro fuentes y tres formas de obtener los datos")
texto(s, 0.6, 1.65, 6.0, 0.4, "CONCIERTOS", size=13, color=VERDE, bold=True)
texto(s, 6.8, 1.65, 6.0, 0.4, "DATOS DE LOS ARTISTAS", size=13, color=NARANJA, bold=True)
tarjetas = [
    ("Conciertos.club", "Web scraping · HTML", "requests + BeautifulSoup\nmicrodatos schema.org",
     "Artista, fecha, sala, ciudad, estilo y precio", VERDE, FONDO_VERDE),
    ("Ticketmaster", "API REST · JSON", "Discovery API\npaginación y locale=*",
     "Conciertos con precio mínimo y máximo y género", VERDE, FONDO_VERDE),
    ("Last.fm", "API REST · JSON", "artist.getInfo\ncon caché",
     "Oyentes y tags del artista (su género)", NARANJA, FONDO_NARANJA),
    ("MusicBrainz", "API REST · JSON", "1 petición por segundo\ncon caché",
     "MBID: un identificador único del artista", NARANJA, FONDO_NARANJA),
]
for i, (nombre, tipo, como, aporta, col, fon) in enumerate(tarjetas):
    x = 0.6 + i * 3.1
    caja(s, x, 2.1, 2.85, 4.6, relleno=fon)
    texto(s, x + 0.2, 2.3, 2.5, 0.5, nombre, size=21, color=col, bold=True)
    caja(s, x + 0.2, 2.9, 2.45, 0.42, relleno=col, radio=0.5)
    texto(s, x + 0.2, 2.9, 2.45, 0.42, tipo, size=13, color=BLANCO, bold=True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
    texto(s, x + 0.2, 3.55, 2.5, 0.3, "CÓMO", size=11, color=GRIS, bold=True)
    texto(s, x + 0.2, 3.85, 2.5, 0.9, como, size=15)
    texto(s, x + 0.2, 4.9, 2.5, 0.3, "QUÉ APORTA", size=11, color=GRIS, bold=True)
    texto(s, x + 0.2, 5.2, 2.5, 1.3, aporta, size=16, bold=True, color=TEXTO)

# ---------- 4. Arquitectura ----------
s = nueva(4, "Arquitectura y flujo de datos", "Un único flujo: el cliente pide y el servidor adquiere, limpia y busca")
imagen(s, CAPTURAS / "flujo_datos.png", 0.6, 1.6, 12.1, 5.3)

# ---------- 5. Fase 1 ----------
s = nueva(5, "Fase 1 · Adquisición", "206 conciertos y 147 artistas, sacados de cuatro fuentes")
cifras = [("176", "eventos de Conciertos.club", "web scraping", VERDE, FONDO_VERDE),
          ("30", "eventos de Ticketmaster", "API REST", VERDE, FONDO_VERDE),
          ("147", "artistas en Last.fm + MusicBrainz", "APIs REST con caché", NARANJA, FONDO_NARANJA)]
for i, (num, cab, sub, col, fon) in enumerate(cifras):
    x = 0.6 + i * 4.1
    caja(s, x, 1.7, 3.85, 2.0, relleno=fon)
    texto(s, x + 0.25, 1.75, 3.4, 1.1, num, size=60, color=col, bold=True)
    texto(s, x + 0.25, 2.8, 3.4, 0.4, cab, size=17, bold=True)
    texto(s, x + 0.25, 3.2, 3.4, 0.4, sub, size=14, color=GRIS)
texto(s, 0.6, 3.95, 12, 0.4, "TRES PROBLEMAS QUE RESOLVIMOS", size=13, color=NARANJA, bold=True)
problemas = [("La web no tiene API", "Leemos los microdatos schema.org del HTML (etiquetas itemprop)"),
             ("Ticketmaster solo daba 11 de 30", "Sin locale=* solo devuelve los eventos publicados en inglés"),
             ("MusicBrainz: 1 petición/s y errores 503", "Pausa de 1,1 s, reintento y caché: de ~15 min a ~13 s")]
for i, (prob, sol) in enumerate(problemas):
    y = 4.4 + i * 0.82
    circulo(s, 0.6, y + 0.06, 0.55, str(i + 1), relleno=AZUL, size=16)
    texto(s, 1.35, y, 4.6, 0.7, prob, size=17, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    flecha(s, 6.0, y + 0.2, 0.45, 0.3, color=GRIS)
    texto(s, 6.6, y, 6.1, 0.7, sol, size=16, anchor=MSO_ANCHOR.MIDDLE)

# ---------- 6. Fase 2 ----------
s = nueva(6, "Fase 2 · Limpieza", "Una tabla común y 5 filtros: de 206 a 178 conciertos")
caja(s, 0.6, 1.7, 3.3, 2.75, relleno=FONDO_AZUL)
texto(s, 0.6, 1.85, 3.3, 0.9, "206", size=48, color=GRIS, bold=True, align=PP_ALIGN.CENTER)
texto(s, 0.6, 2.65, 3.3, 0.5, "↓", size=28, color=GRIS, align=PP_ALIGN.CENTER)
texto(s, 0.6, 3.05, 3.3, 0.9, "178", size=54, color=AZUL, bold=True, align=PP_ALIGN.CENTER)
texto(s, 0.6, 3.95, 3.3, 0.4, "conciertos limpios", size=15, color=TEXTO, align=PP_ALIGN.CENTER)
texto(s, 4.2, 1.65, 8.5, 0.35, "Conciertos que quita cada filtro", size=14, color=GRIS, bold=True)
imagen(s, CAPTURAS / "filtros.png", 4.2, 2.0, 8.5, 2.55)
texto(s, 0.6, 4.75, 12, 0.4, "NORMALIZACIÓN: CADA DATO CON UN MISMO FORMATO", size=13, color=NARANJA, bold=True)
ejemplos = [("Precio", "'18/23€'", "18 – 23 €"),
            ("Fecha (POSIX en la url)", "…/111294-melendi/1797192000", "2026-12-13 · 21:00"),
            ("Ciudad", "'Gandía, Valencia'", "Gandía")]
for i, (campo, antes, despues) in enumerate(ejemplos):
    x = 0.6 + i * 4.1
    caja(s, x, 5.2, 3.85, 1.6, relleno=FONDO_VERDE)
    texto(s, x + 0.2, 5.28, 3.5, 0.35, campo, size=14, color=VERDE, bold=True)
    texto(s, x + 0.2, 5.65, 3.5, 0.45, antes, size=13, fuente=MONO, color=GRIS)
    texto(s, x + 0.2, 6.15, 3.5, 0.5, [[("→ ", {"color": VERDE}), (despues, {})]], size=20, bold=True)

# ---------- 7. Cliente/servidor ----------
s = nueva(7, "Novedad del Proyecto IV · cliente/servidor", "Las preguntas pasan al cliente y las respuestas viajan al servidor")
caja(s, 0.6, 1.7, 5.6, 3.1, relleno=FONDO_NARANJA)
texto(s, 0.85, 1.85, 5.1, 0.45, "Antes (Proyecto III)", size=20, color=NARANJA, bold=True)
texto(s, 0.85, 2.4, 5.1, 0.4, "python main.py", size=15, fuente=MONO)
texto(s, 0.85, 2.9, 5.2, 1.8, ["¿Ciudad? Valencia",
                               "¿Quitar pasados? (s/n)",
                               "… 5 preguntas, una por filtro",
                               "Y se usaban en el mismo programa"], size=16, espacio=4)
flecha(s, 6.35, 2.95, 0.6, 0.55, color=AZUL)
caja(s, 7.1, 1.7, 5.6, 3.1, relleno=FONDO_VERDE)
texto(s, 7.35, 1.85, 5.1, 0.45, "Ahora (Proyecto IV)", size=20, color=VERDE, bold=True)
texto(s, 7.35, 2.4, 5.2, 0.8, "python cliente.py\nCiudad · filtros (se ven todos) · género…", size=14, fuente=MONO)
texto(s, 7.35, 3.3, 5.2, 1.5, ["Como el cliente de la L7: input() y enviar",
                               "Las respuestas viajan en una petición JSON por TCP (puerto 10000)",
                               "Responde solo lo que se ha pedido"], size=16, espacio=4)
caja(s, 0.6, 5.05, 12.1, 1.75, relleno=FONDO_AZUL)
texto(s, 0.9, 5.2, 4.0, 0.5, "¿Por qué TCP y no UDP?", size=20, color=AZUL, bold=True)
texto(s, 0.9, 5.7, 3.6, 1.0, "UDP lo vimos en la práctica L7; aquí no sirve", size=15, color=GRIS)
circulo(s, 4.8, 5.4, 0.5, "1", relleno=AZUL, size=15)
texto(s, 5.45, 5.25, 3.2, 1.4, "Entrega fiable y en orden: no se puede perder ni desordenar un trozo", size=16,
      anchor=MSO_ANCHOR.MIDDLE)
circulo(s, 8.8, 5.4, 0.5, "2", relleno=AZUL, size=15)
texto(s, 9.45, 5.25, 3.15, 1.4, "La respuesta ocupa decenas de KB: no cabe en un datagrama de 2048 bytes", size=16,
      anchor=MSO_ANCHOR.MIDDLE)

# ---------- 8. Protocolo ----------
s = nueva(8, "Protocolo de mensajes", "Un mensaje JSON de ida y otro de vuelta")
codigo(s, 0.6, 1.7, 5.3, 3.6, [
    '{',
    '  "ciudad": "Valencia",',
    '  "filtros": ["pasados",',
    '              "municipios", "vip",',
    '              "repetidos",',
    '              "entre_fuentes"],',
    '  "genero": "rock",',
    '  "precio_max": 20',
    '}'], "Petición · cliente → servidor", color_titulo=RGBColor(0x7F, 0xD1, 0x9B))
flecha(s, 6.05, 3.25, 0.55, 0.5, color=AZUL)
codigo(s, 6.75, 1.7, 5.95, 3.6, [
    '{',
    '  "estado": "OK",',
    '  "ciudad": "Valencia",',
    '  "informe": [{"filtro": "Quitar …",',
    '               "antes": 206, "despues": 206}, …],',
    '  "limpios": 178,',
    '  "conciertos": [{"artista": "Radio Kaos",',
    '                  "sala": "Black Note Club", …}, …]',
    '}'], "Respuesta · servidor → cliente", color_titulo=RGBColor(0xF2, 0xA6, 0x7A), size=13)
caja(s, 0.6, 5.55, 12.1, 1.25, relleno=FONDO_AZUL)
texto(s, 0.9, 5.65, 11.6, 0.45, [[("Parámetros opcionales:  ", {"bold": True, "color": AZUL}),
                                  ("ciudad · filtros · genero · precio_max · fecha · artista", {"fuente": MONO, "size": 15})]],
      size=16)
texto(s, 0.9, 6.15, 11.6, 0.5, [[("Si algo falla:  ", {"bold": True, "color": NARANJA}),
                                 ('{"estado": "ERROR", "mensaje": "Filtros desconocidos: …"}', {"fuente": MONO, "size": 15})]],
      size=16)

# ---------- 9. Sockets ----------
s = nueva(9, "Cómo hablan los sockets", "Conectar, pedir, responder y cerrar: igual que en la práctica L8")
imagen(s, CAPTURAS / "secuencia_sockets.png", 0.6, 1.6, 8.4, 5.3)
notas = [("socket(AF_INET, SOCK_STREAM)", "TCP, igual que en L8"),
         ("bind(('', 10000)) + listen()", "el servidor espera en el puerto 10000"),
         ("sendall()", "manda la respuesta entera"),
         ("recv(4096) en bucle", "el cliente lee trozos hasta que el servidor cierra"),
         ("settimeout(10)", "si el cliente no manda nada, se corta")]
for i, (cod, desc) in enumerate(notas):
    y = 1.75 + i * 1.02
    caja(s, 9.25, y, 3.45, 0.88, relleno=FONDO_AZUL)
    texto(s, 9.4, y + 0.06, 3.2, 0.35, cod, size=12, fuente=MONO, bold=True, color=AZUL)
    texto(s, 9.4, y + 0.42, 3.2, 0.42, desc, size=13)

# ---------- 10. Demo ----------
s = nueva(10, "Demo", "Una búsqueda real: rock por 20 € o menos → 8 conciertos")
imagen(s, CAPTURAS / "ejecucion_servidor.png", 0.6, 1.6, 8.1, 2.6)
imagen(s, CAPTURAS / "ejecucion_cliente_corta.png", 0.6, 4.3, 8.1, 2.6)
pasos_demo = [("1", "Terminal 1 · servidor", "python servidor.py\nRecibe la petición, ejecuta las dos fases y envía 8 conciertos", AZUL, 1.75),
              ("2", "Terminal 2 · cliente", "python cliente.py\nContesta rock y 20 €; recibe y muestra los 8 conciertos", VERDE, 4.45)]
for n, cab, desc, col, y in pasos_demo:
    circulo(s, 9.0, y, 0.55, n, relleno=col, size=16)
    texto(s, 9.7, y + 0.03, 3.0, 0.5, cab, size=17, color=col, bold=True)
    texto(s, 9.0, y + 0.7, 3.7, 1.6, desc, size=14)
texto(s, 9.0, 6.45, 3.7, 0.4, "~13 s por petición con la caché llena", size=13, color=GRIS, italic=True)

# ---------- 11. Robustez ----------
s = nueva(11, "Robustez", "Una petición mala no tumba el servidor: responde ERROR y sigue")
imagen(s, CAPTURAS / "cliente_errores.png", 0.6, 1.65, 12.1, 2.2)
errores = [("JSON inválido", "responde ERROR y sigue"),
           ("Filtro desconocido", "devuelve la lista de filtros válidos"),
           ("Ciudad no válida", "solo letras: nada de '../fichero'"),
           ("Cliente que no manda nada", "timeout de 10 s"),
           ("Falla una fuente", "error controlado; el servidor sigue"),
           ("No hay servidor", "el cliente avisa (ConnectionRefusedError)")]
for i, (cab, desc) in enumerate(errores):
    x = 0.6 + (i % 3) * 4.1
    y = 4.1 + (i // 3) * 1.2
    caja(s, x, y, 3.85, 1.05, relleno=FONDO_VERDE if i < 5 else FONDO_NARANJA)
    texto(s, x + 0.2, y + 0.1, 3.5, 0.4, cab, size=16, bold=True, color=VERDE if i < 5 else NARANJA)
    texto(s, x + 0.2, y + 0.5, 3.5, 0.5, desc, size=14)
texto(s, 0.6, 6.5, 12.1, 0.4, [[("Seguridad: ", {"bold": True, "color": AZUL}),
                                ("las claves de API nunca salen del servidor; al cliente solo le llega el tipo de error.", {})]],
      size=14)

# ---------- 12. Resultados ----------
s = nueva(12, "Resultados", "178 conciertos limpios de Valencia, listos para consultar")
kpis = [("178", "conciertos", "159 Conciertos.club · 19 Ticketmaster"),
        ("76 %", "con precio", "135 conciertos · mediana 20 €"),
        ("47 %", "con género (Last.fm)", "84 conciertos con tags"),
        ("23", "salas", "133 artistas · 85 con MBID")]
for i, (num, cab, sub) in enumerate(kpis):
    x = 0.6 + i * 3.1
    caja(s, x, 1.7, 2.85, 2.1, relleno=FONDO_AZUL)
    texto(s, x + 0.2, 1.75, 2.5, 1.0, num, size=50, color=AZUL, bold=True)
    texto(s, x + 0.2, 2.75, 2.5, 0.4, cab, size=17, bold=True)
    texto(s, x + 0.2, 3.15, 2.55, 0.55, sub, size=13, color=GRIS)
texto(s, 0.6, 4.05, 12, 0.4, "BÚSQUEDAS DE EJEMPLO DESDE EL CLIENTE", size=13, color=NARANJA, bold=True)
filas = [("Enter a todo", "178", "valores por defecto: todos los conciertos limpios"),
         ("género: rock · precio: 20", "8", "rock en los tags de Last.fm y desde 20 € o menos"),
         ("fecha: 2026-12-12", "10", "solo ese día"),
         ("filtros: ninguno · fecha: 2026-12-12", "12", "sin limpiar: 2 más que la limpieza quita")]
tabla = s.shapes.add_table(len(filas) + 1, 3, Inches(0.6), Inches(4.5), Inches(12.1), Inches(2.3)).table
tabla.columns[0].width = Inches(5.0)
tabla.columns[1].width = Inches(1.6)
tabla.columns[2].width = Inches(5.5)
for j, cab in enumerate(["Respuestas en el cliente", "Conciertos", "Qué muestra"]):
    tabla.cell(0, j).text = cab
for i, fila in enumerate(filas, start=1):
    for j, valor in enumerate(fila):
        tabla.cell(i, j).text = valor
for i in range(len(filas) + 1):
    for j in range(3):
        celda = tabla.cell(i, j)
        celda.fill.solid()
        celda.fill.fore_color.rgb = AZUL if i == 0 else (BLANCO if i % 2 else FONDO_AZUL)
        celda.vertical_anchor = MSO_ANCHOR.MIDDLE
        for p in celda.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER if j == 1 else PP_ALIGN.LEFT
            for r in p.runs:
                r.font.name = MONO if (j == 0 and i > 0) else FUENTE
                r.font.size = Pt(14 if j != 1 or i == 0 else 18)
                r.font.bold = i == 0 or j == 1
                r.font.color.rgb = BLANCO if i == 0 else (AZUL if j == 1 else TEXTO)

# ---------- 13. Decisiones, límites y mejoras ----------
s = nueva(13, "Decisiones, límites y mejoras", "Lo que decidimos, lo que todavía falla y cómo lo mejoraríamos")
columnas = [("Decisiones", VERDE, FONDO_VERDE, [
    "Sin SQLite (no visto en clase): el servidor usa el DataFrame de la limpieza",
    "TCP y un mensaje JSON por sentido",
    "Repetido entre fuentes: se queda el de Conciertos.club"]),
    ("Límites", NARANJA, FONDO_NARANJA, [
    "Atiende a un cliente cada vez",
    "Primera vez en una ciudad: ~15 min por MusicBrainz",
    "'Candlelight' aparece como artista (es el nombre del ciclo)",
    "Last.fm ahora exige cuenta Pro: solo usamos la caché (198 artistas)"]),
    ("Mejoras", AZUL, FONDO_AZUL, [
    "Hilos para atender varios clientes a la vez",
    "Guardar el resultado y no repetir el scraping en cada petición",
    "Sacar el artista real del título en ciclos y festivales"])]
for i, (cab, col, fon, items) in enumerate(columnas):
    x = 0.6 + i * 4.1
    caja(s, x, 1.7, 3.85, 5.1, relleno=fon)
    texto(s, x + 0.25, 1.9, 3.4, 0.5, cab, size=22, color=col, bold=True)
    for k, item in enumerate(items):
        y = 2.6 + k * 1.05
        caja(s, x + 0.25, y + 0.07, 0.16, 0.16, relleno=col, forma=MSO_SHAPE.OVAL)
        texto(s, x + 0.55, y - 0.04, 3.15, 1.0, item, size=17)

# ---------- 14. Cierre ----------
s = prs.slides.add_slide(VACIA)
fondo(s, AZUL)
texto(s, 0.9, 1.1, 7.0, 1.4, "¿Preguntas?", size=60, color=BLANCO, bold=True)
texto(s, 0.9, 2.45, 7.0, 0.5, "Gracias por vuestra atención", size=24, color=AZUL_CLARO)
texto(s, 0.9, 3.6, 6.8, 0.4, "REPOSITORIO", size=13, color=AZUL_CLARO, bold=True)
texto(s, 0.9, 3.95, 6.8, 0.5, "github.com/hectorsanuni/ATD-CCLH", size=20, color=BLANCO, bold=True)
texto(s, 0.9, 4.85, 6.8, 1.2, ["Héctor Sánchez Gómez · Candela Aparisi Franch",
                               "Candela Bonastre Godoy · Laura Monroig Morales"], size=16, color=BLANCO)
caja(s, 8.1, 1.2, 4.4, 3.9, relleno=RGBColor(0x2A, 0x4B, 0x75))
texto(s, 8.4, 1.4, 3.9, 0.5, "Uso de IA", size=22, color=BLANCO, bold=True)
texto(s, 8.4, 2.0, 3.9, 0.9, "Claude Opus 5.5 (Anthropic), a través de Claude Code", size=16, color=BLANCO, bold=True)
texto(s, 8.4, 2.95, 3.9, 3.0, [
    "Ayuda para programar, redactar el documento y generar estas transparencias",
    "El código generado está marcado con comentarios y lo hemos revisado y entendido",
], size=15, color=AZUL_CLARO, espacio=10)
texto(s, 0.9, 6.75, 11.5, 0.35, "ConcertFinder · ATD 2026/27 · Grado en Ciencia de Datos · UPV", size=11, color=AZUL_CLARO)

prs.save(SALIDA)
print("Guardado en", SALIDA)
# FIN BLOQUE GENERADO CON IA
