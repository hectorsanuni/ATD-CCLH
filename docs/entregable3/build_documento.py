"""Genera el documento del Entregable 3 (Entregable3_ATD.docx) y sus figuras.

Usa solo datos reales de la última ejecución de main.py:
  - docs/entregable3/capturas/salida_main.txt   (salida por consola)
  - data/processed/eventos_limpios.csv           (resultado)
  - data/processed/informe_filtros.csv           (filas antes/después de cada filtro)
Uso (desde la carpeta del proyecto):  python docs/entregable3/build_documento.py
Después, Word actualiza los índices y exporta a PDF (ver exportar_pdf.ps1).
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
CAP = AQUI / "capturas"
CAP.mkdir(exist_ok=True)
AZUL = "#1F3A5F"

# ------------------------------------------------------------------ datos reales
salida = (CAP / "salida_main.txt").read_text(encoding="utf-8")
N_CC = int(re.search(r"Conciertos\.club: (\d+) eventos", salida).group(1))
N_TM = int(re.search(r"Ticketmaster: (\d+) eventos", salida).group(1))
N_ART = int(re.search(r"Last\.fm \+ MusicBrainz: (\d+) artistas", salida).group(1))
N_UNIDA = int(re.search(r"Tabla unida: (\d+)", salida).group(1))

df = pd.read_csv(RAIZ / "data/processed/eventos_limpios.csv")
informe = pd.read_csv(RAIZ / "data/processed/informe_filtros.csv")
N_FINAL = len(df)
N_PRECIO = int(df["precio_min"].notna().sum())
N_TAGS = int(df["tags_lastfm"].notna().sum())
arts = df.drop_duplicates("artista")
N_ART_FINAL = len(arts)
N_ART_OY = int(arts["oyentes"].notna().sum())
N_ART_MBID = int(arts["mbid"].notna().sum())
POR_FUENTE = df["fuente"].value_counts().to_dict()
pct = lambda a, b: f"{100 * a / b:.0f} %"


# ------------------------------------------------------------------ figuras
def figura_flujo(ruta):
    """Diagrama del flujo de los datos: fuentes -> fase 1 -> fase 2 -> resultado."""
    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=200)
    ax.set_xlim(0, 110); ax.set_ylim(0, 56); ax.axis("off")

    def caja(x, y, w, h, titulo, texto, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5",
                                    fc=color, ec=AZUL, lw=1.2))
        ax.text(x + w / 2, y + h - 2.3, titulo, ha="center", va="top", fontsize=10, weight="bold", color=AZUL)
        ax.text(x + w / 2, y + h - 6.2, texto, ha="center", va="top", fontsize=8, color="#222", linespacing=1.35)

    def flecha(x1, y1, x2, y2, texto=""):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.3, mutation_scale=14))
        if texto:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.2, texto, ha="center", fontsize=7.5, color="#555", style="italic")

    ax.text(1, 54, "Usuario:  python main.py  →  elige la ciudad  →  elige los filtros", fontsize=9.5, color=AZUL, weight="bold")
    ax.text(40, 50, "FASE 1 · Adquisición  (crudos → data/raw/)", ha="center", fontsize=9, weight="bold", color="#555")
    ax.text(70, 50, "FASE 2 · Limpieza", ha="center", fontsize=9, weight="bold", color="#555")
    # Fuentes
    caja(1, 34, 20, 13, "Conciertos.club", "web (HTML)\nsalas pequeñas", "#EEF3F9")
    caja(1, 16, 20, 13, "Ticketmaster", "API REST (JSON)\nconciertos grandes", "#EEF3F9")
    caja(1, 1, 20, 11, "Last.fm + MusicBrainz", "API REST (JSON)\ndatos de artistas", "#EEF3F9")
    # Fase 1
    caja(29, 34, 22, 13, "conciertosclub.py", "scraping con\nBeautifulSoup", "#FFFFFF")
    caja(29, 16, 22, 13, "ticketmaster.py", "requests +\npaginación", "#FFFFFF")
    caja(59, 1, 22, 11, "enriquecimiento.py", "oyentes, tags, MBID\n(caché)", "#FFFFFF")
    # Fase 2
    caja(59, 22, 22, 25, "limpiar.py", "1. unir(): una tabla\ncon el mismo formato\n(fecha, hora, municipio,\nprecio en €)\n\n2. filtros elegidos\npor el usuario\n\n3. guardar()", "#FFFFFF")
    # Resultado
    caja(89, 26, 20, 21, "data/processed/", "eventos_limpios.csv\n\ninforme_filtros.csv\n(antes / después)", "#EAF5EC")
    caja(89, 4, 20, 15, "Proyecto IV", "siguiente entrega\n(pendiente)", "#F4F4F4")

    # fuentes -> extractores
    flecha(21, 40.5, 29, 40.5); flecha(21, 22.5, 29, 22.5)
    flecha(21, 6.5, 59, 6.5, "búsqueda de cada artista")
    # extractores -> limpieza (los conciertos)
    flecha(51, 43, 59, 43, "conciertos"); flecha(51, 25, 59, 25, "conciertos")
    # extractores -> enriquecimiento (los artistas de las DOS fuentes)
    flecha(50, 34, 62, 12.4); flecha(51, 17, 64, 12.4)
    ax.text(52.5, 30.5, "artistas", fontsize=7.5, color="#555", style="italic")
    ax.text(53.5, 15.2, "artistas", fontsize=7.5, color="#555", style="italic")
    # enriquecimiento -> limpieza, limpieza -> resultado
    flecha(76, 12.4, 76, 21.6); ax.text(77, 16.3, "datos de\nartistas", fontsize=7.5, color="#555", style="italic")
    flecha(81, 36, 89, 36); flecha(99, 26, 99, 19.3)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white"); plt.close(fig)


def figura_consola(ruta, texto):
    """Dibuja la salida real de main.py como una ventana de terminal."""
    fuente = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 26)
    lineas = ["PS C:\\...\\ATD-CCLH> python main.py"] + texto.rstrip("\n").split("\n")
    alto_linea, margen = 34, 28
    ancho = max(fuente.getlength(l) for l in lineas) + 2 * margen
    img = Image.new("RGB", (int(ancho), alto_linea * len(lineas) + 2 * margen + 30), "#0C0C0C")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, 30], fill="#2B2B2B")
    for k, l in enumerate(lineas):
        color = "#F2F2F2"
        if l.startswith("=====") or l.startswith("PS "):
            color = "#61D6D6"
        elif l.startswith("¿"):
            color = "#F9F1A5"
        d.text((margen, 30 + margen + k * alto_linea), l, font=fuente, fill=color)
    img.save(ruta)


def figura_filtros(ruta):
    """Conciertos que quita cada filtro (una sola serie: un color, valor escrito junto a la barra)."""
    quitados = informe["antes"] - informe["despues"]
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=200)
    y = range(len(informe))[::-1]
    ax.barh(list(y), quitados, color=AZUL, height=0.55)
    ax.set_yticks(list(y)); ax.set_yticklabels(informe["filtro"], fontsize=8.5)
    for yy, v in zip(y, quitados):
        ax.text(v + 0.3, yy, str(v), va="center", fontsize=8.5, color="#333")
    ax.set_xlabel("Conciertos quitados", fontsize=8.5, color="#333")
    ax.tick_params(axis="x", labelsize=8, colors="#555")
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#999"); ax.spines["bottom"].set_color("#999")
    ax.set_xlim(0, max(quitados) * 1.15 + 1)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white"); plt.close(fig)


figura_flujo(CAP / "flujo_datos.png")
figura_consola(CAP / "ejecucion_main.png", salida)
figura_filtros(CAP / "filtros.png")

# ------------------------------------------------------------------ utilidades docx
doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.3)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
for n, sz in (("Heading 1", 16), ("Heading 2", 13)):
    doc.styles[n].font.name = "Calibri"; doc.styles[n].font.size = Pt(sz)
    doc.styles[n].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)


def campo(par, instr, resultado=""):
    def fc(t):
        r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); r._r.append(e)
    fc("begin")
    r = par.add_run(); i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = instr; r._r.append(i)
    fc("separate"); par.add_run(resultado); fc("end")


cont = {"Tabla": 0, "Figura": 0}
indice = {"Tabla": [], "Figura": []}


def pie(tipo, texto):
    cont[tipo] += 1
    p = doc.add_paragraph(style="Caption")
    p.add_run(f"{tipo} ")
    campo(p, f" SEQ {tipo} \\* ARABIC ", str(cont[tipo]))
    p.add_run(f". {texto}")
    indice[tipo].append(f"{tipo} {cont[tipo]}. {texto}")
    return p


def tabla(cab, filas, anchos=None, titulo=None, letra=9.5):
    if titulo:
        pie("Tabla", titulo).paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(cab)); t.style = "Light Grid Accent 1"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, cab):
        c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(letra)
    for f in filas:
        cs = t.add_row().cells
        for c, v in zip(cs, f):
            c.text = ""; c.paragraphs[0].add_run("" if v is None else str(v)).font.size = Pt(letra)
    if anchos:
        for row in t.rows:
            for c, w in zip(row.cells, anchos):
                c.width = Cm(w)
    doc.add_paragraph()
    return t


def figura(ruta, ancho, texto):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ruta), width=Cm(ancho))
    c = pie("Figura", texto); c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def H1(t): doc.add_heading(t, 1)
def H2(t): doc.add_heading(t, 2)
def P(t): return doc.add_paragraph(t)


def B(t, negrita=None):
    p = doc.add_paragraph(style="List Bullet")
    if negrita:
        p.add_run(negrita).bold = True
    p.add_run(t)
    return p


def codigo(t):
    p = doc.add_paragraph(); r = p.add_run(t); r.font.name = "Consolas"; r.font.size = Pt(9)
    p.paragraph_format.left_indent = Cm(0.6)
    return p


def salto():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ------------------------------------------------------------------ portada e índices
p = doc.add_paragraph(); r = p.add_run("Proyecto ATD — ConcertFinder"); r.bold = True; r.font.size = Pt(24)
r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
p = doc.add_paragraph(); r = p.add_run("Entregable Proyecto III — Adquisición completa y limpieza de los datos"); r.font.size = Pt(14)
doc.add_paragraph("Adquisición y Transmisión de Datos (ATD) · Grado en Ciencia de Datos · UPV · 23 de noviembre de 2026")
p = doc.add_paragraph(); p.add_run("Integrantes: ").bold = True
p.add_run("Héctor Sánchez Gómez · Candela Aparisi Franch · Candela Bonastre Godoy · Laura Monroig Morales")
p = doc.add_paragraph(); p.add_run("Repositorio: ").bold = True
p.add_run("https://github.com/hectorsanuni/ATD-CCLH (rama entrega3)")

marcas = {}
for clave, titulo in (("toc", "Índice"), ("tablas", "Índice de tablas"), ("figuras", "Índice de figuras")):
    h = doc.add_paragraph(); r = h.add_run(titulo); r.bold = True; r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    marcas[clave] = doc.add_paragraph("@@" + clave)
salto()

# ------------------------------------------------------------------ 1. Integrantes
H1("1. Integrantes")
tabla(["Nombre y apellidos"], [["Héctor Sánchez Gómez"], ["Candela Aparisi Franch"],
                               ["Candela Bonastre Godoy"], ["Laura Monroig Morales"]],
      [9], "Integrantes del grupo")

# ------------------------------------------------------------------ 2. Descripción
H1("2. Descripción del proyecto")
P("Los conciertos de una ciudad están repartidos entre muchas webs (venta de entradas, agendas locales, salas), cada una "
  "con su formato, así que es difícil verlos todos juntos y compararlos. ConcertFinder junta automáticamente los conciertos "
  "de una ciudad de varias fuentes (web scraping y APIs), los limpia y los unifica en una sola tabla con el mismo formato.")
P("En este entregable está terminado todo el camino de los datos hasta la tabla limpia: la adquisición completa de las "
  "cuatro fuentes (fase 1) y la limpieza y normalización (fase 2). Todo se ejecuta como un único programa con un solo "
  "comando: python main.py.")
tabla(["Fuente", "Cómo se obtiene", "Qué aporta"],
      [["Conciertos.club", "Web scraping (requests + BeautifulSoup)", "Conciertos de salas pequeñas y medianas, con precio"],
       ["Ticketmaster", "API REST Discovery (JSON, con clave)", "Conciertos de gran formato"],
       ["Last.fm", "API REST artist.getInfo (JSON, con clave)", "Popularidad (oyentes) y tags de género de cada artista"],
       ["MusicBrainz", "API REST de búsqueda (JSON, sin clave)", "Identificador único del artista (MBID)"]],
      [3.2, 5.6, 7.2], "Fuentes de datos del proyecto")

H2("2.1. Flujo de los datos")
P("La figura 1 resume cómo viajan los datos por el proyecto. El usuario lanza main.py y elige la ciudad y los filtros; "
  "el resto lo encadena el programa:")
figura(CAP / "flujo_datos.png", 16, "Flujo de los datos en ConcertFinder: de las fuentes a la tabla limpia")
B(" el scraper descarga la agenda de la ciudad de Conciertos.club y el cliente de Ticketmaster pide sus eventos. "
  "Las respuestas originales (HTML y JSON) se guardan tal cual en data/raw/, con la fecha en el nombre.", "Fuentes →")
B(" de cada concierto se extraen solo los campos que interesan (artista, fecha, sala, ciudad, precio, url…). "
  "Todavía sin limpiar.", "Extractores →")
B(" los artistas de LAS DOS fuentes se buscan en Last.fm y MusicBrainz. Este paso conecta el scraping con las APIs: "
  "los grupos que salen de la web scrapeada se completan con oyentes, tags y MBID.", "Enriquecimiento →")
B(" las dos fuentes se pasan a una sola tabla con las mismas columnas y el mismo formato, se añaden los datos de los "
  "artistas y se aplican los filtros que ha elegido el usuario.", "Limpieza →")
B(" el resultado se guarda en data/processed/eventos_limpios.csv, junto con un informe de cuántas filas quitó cada filtro.",
  "Resultado →")
P("En docs/entregable3/ejemplos/ del repositorio hay un ejemplo real de cada paso: la respuesta original de cada fuente, "
  "lo que devuelve cada extractor y el resultado de la fase 1.")

# ------------------------------------------------------------------ 3. Funcionamiento
H1("3. Funcionamiento del proyecto")
H2("3.1. Interacción del usuario con los módulos")
P("Todo el proyecto se ejecuta con un único comando desde la carpeta del repositorio. El usuario interviene en dos momentos:")
codigo("python main.py")
B(" el programa pregunta de qué ciudad se quieren los conciertos (Enter = Valencia). Esa ciudad se pasa a los "
  "módulos de Conciertos.club y de Ticketmaster, y después al filtro de municipios.", "Elige la ciudad:")
B(" antes de limpiar, el programa pregunta uno a uno si se aplica cada filtro (s/n). Así se puede comparar el resultado "
  "con y sin cada filtro.", "Elige los filtros:")
P("Al terminar, se muestra por pantalla cuántos conciertos ha quitado cada filtro y dónde se ha guardado el resultado. "
  "La figura 2 es la salida real de una ejecución completa (23/11/2026) con todos los filtros activados.")
figura(CAP / "ejecucion_main.png", 16, "Ejecución completa de main.py: fase 1 (adquisición) y fase 2 (limpieza) en un solo programa")

H2("3.2. Qué hace cada módulo")
tabla(["Módulo", "Qué hace", "Recibe", "Devuelve"],
      [["main.py", "Lee las claves del .env, pregunta ciudad y filtros y llama a los módulos en orden", "lo que escribe el usuario", "—"],
       ["adquisicion/conciertosclub.py", "Descarga la agenda y lee los microdatos de cada concierto", "ciudad", "lista de conciertos"],
       ["adquisicion/ticketmaster.py", "Pide los conciertos a la API página a página", "ciudad", "lista de conciertos"],
       ["adquisicion/enriquecimiento.py", "Busca cada artista en Last.fm y MusicBrainz (con caché)", "artistas de las dos fuentes", "oyentes, tags y MBID por artista"],
       ["limpieza/limpiar.py", "Une las fuentes en una tabla, aplica los filtros y guarda", "conciertos + datos de artistas + filtros elegidos", "eventos_limpios.csv + informe"]],
      [3.6, 5.6, 3.4, 3.4], "Módulos del proyecto, en el orden en que se ejecutan", letra=8.5)

H2("3.3. Herramientas")
P("El proyecto está escrito en Python. Usamos requests para las descargas y las APIs, BeautifulSoup para leer el HTML, "
  "json para guardar las respuestas y la caché, re para extraer los precios del texto, datetime para las fechas, "
  "unicodedata para quitar tildes al comparar nombres, os para las carpetas y las claves, y pandas para toda la limpieza. "
  "No ha hecho falta Selenium: Conciertos.club entrega la agenda completa en una sola página HTML.")

# ------------------------------------------------------------------ 4. Adquisición
H1("4. Fase 1: adquisición")
tabla(["Fuente", "Resultado de la ejecución del 23/11/2026"],
      [["Conciertos.club", f"{N_CC} conciertos de la agenda de Valencia (una sola página HTML)"],
       ["Ticketmaster", f"{N_TM} conciertos de música en Valencia (1 página de la API); ninguno con precio publicado"],
       ["Last.fm + MusicBrainz", f"{N_ART} artistas distintos de las dos fuentes, consultados o leídos de la caché"]],
      [4, 12], "Datos obtenidos de cada fuente")
P("Decisiones y problemas encontrados al obtener los datos:")
B(" cada concierto de la web lleva sus datos ordenados en etiquetas <meta itemprop=…> (el estándar schema.org que leen los "
  "buscadores). Se leen de ahí en lugar del texto visible, que mezcla datos ('16 Toneladas. Valencia').", "Microdatos de Conciertos.club:")
B(" sin el parámetro locale=* la API devuelve 11 eventos en lugar de 30 (solo los publicados en inglés).", "Ticketmaster y el idioma:")
B(" el título del evento puede llevar texto extra ('Bunbury - Nuevas Mutaciones Tour 2026'); el nombre del grupo "
  "se toma de la lista attractions de la respuesta.", "Artista en Ticketmaster:")
B(" MusicBrainz solo permite una petición por segundo y responde a menudo '503: servidor ocupado'. Se espera 1,1 s entre "
  "peticiones, se reintenta hasta 3 veces y las respuestas se guardan en una caché (data/raw/cache_artistas.json). "
  "La primera ejecución tarda unos 15 minutos; las siguientes, segundos.", "Límite de MusicBrainz:")
B(" las claves de las APIs están en un fichero .env que no se sube al repositorio, y no se imprimen en los mensajes de error.",
  "Claves:")

# ------------------------------------------------------------------ 5. Limpieza
H1("5. Fase 2: limpieza y filtrado")
H2("5.1. Normalización: una sola tabla con el mismo formato")
P("Cada fuente da los datos a su manera. La función unir() pasa los conciertos de las dos fuentes a una tabla de pandas "
  "con las mismas columnas (fuente, artista, título, fecha, hora, sala, ciudad, precio mínimo y máximo, url) y les añade "
  "los tags de Last.fm, los oyentes y el MBID de su artista. La tabla siguiente muestra ejemplos reales de cada transformación.")
tabla(["Campo", "Fuente", "Antes (tal cual llega)", "Después"],
      [["Precio", "Conciertos.club", "'25€'", "25 – 25"],
       ["Precio", "Conciertos.club", "'18/23€'", "18 – 23"],
       ["Precio", "Conciertos.club", "'19-38€Comprar entradas'", "19 – 38"],
       ["Precio", "Conciertos.club", "'19,80€'", "19,8 – 19,8"],
       ["Precio", "Conciertos.club", "'Entrada libre'", "0 – 0"],
       ["Precio", "Conciertos.club", "'Entradas agotadas' / vacío", "sin precio"],
       ["Fecha y hora", "Conciertos.club", "'2026-11-24T20:00'", "2026-11-24 | 20:00"],
       ["Fecha y hora", "Ticketmaster", "'2026-12-07' y '20:30:00'", "2026-12-07 | 20:30"],
       ["Fecha (POSIX)", "Conciertos.club", "startDate '2026-12-12T21:00' y url …/111294-melendi/1797192000", "2026-12-13 | 21:00"],
       ["Ciudad", "Conciertos.club", "'Gandía, Valencia'", "Gandía"],
       ["Género", "Last.fm", "lista de tags", "'rock, Rock en Espanol, spanish…'"]],
      [2.4, 2.8, 6.6, 4.2], "Ejemplos reales de normalización (antes → después)", letra=8.5)
P("El caso de la fecha POSIX es el problema más interesante que encontramos: cuando un concierto se repite en varias fechas "
  "(Melendi toca el 12 y el 13 de diciembre; algunas jams son semanales), Conciertos.club pone a todas la misma fecha en sus "
  "datos. La fecha real de cada una está al final de la url como fecha POSIX (segundos desde el 1/1/1970) "
  "y se convierte con datetime.fromtimestamp. Sin esta corrección, 11 jams futuras habrían "
  "parecido conciertos de septiembre y el filtro de pasados las habría borrado.")

H2("5.2. Filtros")
P("Después de unir las fuentes se pueden aplicar cinco filtros. Son opcionales: main.py pregunta por cada uno y solo se "
  "aplican los que elige el usuario. Cada filtro anota cuántos conciertos había antes y después:")
tabla(["Filtro", "Qué quita", "Antes", "Después"],
      [[f, q, a, d] for (f, a, d), q in zip(informe[["filtro", "antes", "despues"]].values.tolist(), [
          "Conciertos con fecha anterior a hoy",
          "Conciertos de otro municipio (la agenda de Valencia incluye Gandía, Mislata, Sagunto…)",
          "Entradas VIP de Ticketmaster, que aparecen como eventos aparte ('TINI - Paquetes VIP')",
          "El mismo concierto dos veces en la misma fuente (mismo artista, día, hora y sala)",
          "Conciertos de Ticketmaster que ya están en Conciertos.club (mismo artista y día); se deja el de Conciertos.club, que trae precio"])],
      [4.2, 7.6, 1.6, 1.6], "Filtros aplicados en la ejecución del 23/11/2026 (con todos activados)", letra=8.5)
figura(CAP / "filtros.png", 15, "Conciertos que quita cada filtro en la ejecución del 23/11/2026")
P("Lo que se ve en los resultados:")
B(f" la agenda de Valencia de Conciertos.club incluye conciertos de otros municipios de la provincia; el filtro de municipios "
  f"es el que más filas quita ({int(informe.iloc[1]['antes'] - informe.iloc[1]['despues'])}).", "Otros municipios:")
B(" el filtro de pasados no quita ninguno, porque los conciertos que parecían pasados eran en realidad las fechas mal "
  "puestas que se corrigen con la fecha POSIX.", "Pasados:")
B(" Bunbury, Jay Wheeler y Alex Ubago (Roig Arena) aparecen en las dos fuentes con el mismo nombre y día. Se detectan "
  "comparando el artista en minúsculas y sin tildes más la fecha; con estos datos no hacía falta una distancia de edición "
  "(Levenshtein), porque los tres coinciden exactamente.", "Entre fuentes:")
B(" Conciertos.club publica el concierto de Melendi dos veces por fecha, con horas distintas (20:30 y 21:00). No se "
  "quitan porque, si el filtro ignorase la hora, juntaría también conciertos distintos con el mismo nombre (los "
  "'Candlelight' de las 19:00 y de las 21:00 son tributos diferentes). Preferimos que sobren dos filas a perder conciertos reales.",
  "Límite conocido:")

# ------------------------------------------------------------------ 6. Resultado
H1("6. Resultado")
P(f"Con todos los filtros activados, la tabla final tiene {N_FINAL} conciertos de Valencia de hoy en adelante: "
  f"{POR_FUENTE.get('conciertos_club', 0)} de Conciertos.club y {POR_FUENTE.get('ticketmaster', 0)} de Ticketmaster. "
  f"{N_PRECIO} ({pct(N_PRECIO, N_FINAL)}) tienen precio y {N_TAGS} ({pct(N_TAGS, N_FINAL)}) tienen tags de Last.fm. "
  f"De los {N_ART_FINAL} artistas distintos, {N_ART_OY} tienen oyentes en Last.fm y {N_ART_MBID} tienen MBID.")
muestra = df.sort_values(["fecha", "hora"]).head(8)
filas = []
for _, f in muestra.iterrows():
    precio = "" if pd.isna(f["precio_min"]) else (f"{f['precio_min']:g}" if f["precio_min"] == f["precio_max"]
                                                  else f"{f['precio_min']:g}–{f['precio_max']:g}")
    tags = "" if pd.isna(f["tags_lastfm"]) else ", ".join(str(f["tags_lastfm"]).split(", ")[:2])
    oy = "" if pd.isna(f["oyentes"]) else f"{int(f['oyentes']):,}".replace(",", ".")
    filas.append([f["fecha"], f["hora"], f["artista"], f["sala"], precio, tags, oy])
tabla(["Fecha", "Hora", "Artista", "Sala", "Precio (€)", "Tags Last.fm", "Oyentes"], filas,
      [2.1, 1.2, 3.4, 2.8, 1.7, 3.2, 1.6], "Primeros conciertos de data/processed/eventos_limpios.csv", letra=8)

# ------------------------------------------------------------------ 7. Estado y siguientes pasos
H1("7. Estado y siguientes pasos")
B(" fases 1 (adquisición) y 2 (limpieza), ejecutadas como un solo programa.", "Hecho:")
B(" servidor que reciba búsquedas con filtros y devuelva los conciertos, y panel con los resultados y gráficas.",
  "Proyecto IV:")
B(" los conciertos del ciclo 'Candlelight' tienen como artista el nombre del ciclo y no el del grupo; en los festivales "
  "de Ticketmaster el primer 'artista' puede ser el propio festival; Ticketmaster ya trae el MBID de muchos artistas, "
  "que podría ahorrar búsquedas en MusicBrainz.", "Mejoras posibles:")

# ------------------------------------------------------------------ 8. Uso de IA
H1("8. Uso de IA")
P("Hemos usado Claude Opus 5.5 (Anthropic), a través de Claude Code, como ayuda para programar y para redactar este "
  "documento. Todo el código generado con IA está marcado en los ficheros entre los comentarios "
  "# INICIO BLOQUE GENERADO CON IA y # FIN BLOQUE GENERADO CON IA.")

# ------------------------------------------------------------------ 9. Referencias
H1("9. Referencias")
for t in ["Repositorio del proyecto: https://github.com/hectorsanuni/ATD-CCLH (rama entrega3)",
          "Conciertos.club, agenda de Valencia: https://conciertos.club/valencia",
          "Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/",
          "Last.fm API, artist.getInfo: https://www.last.fm/api/show/artist.getInfo",
          "MusicBrainz API: https://musicbrainz.org/doc/MusicBrainz_API",
          "Material de la asignatura ATD: prácticas L1–L7 y temas UD1–UD5"]:
    B(t)


# ------------------------------------------------------------------ rellenar índices (campos TOC de Word)
def sustituir(par, lineas, instr):
    """Convierte el marcador en un campo de Word (TOC); Word lo actualiza al exportar."""
    from docx.text.paragraph import Paragraph
    par.text = ""
    anterior = par
    for k, l in enumerate(lineas):
        if k == 0:
            r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "begin"); r._r.append(e)
            r = par.add_run(); i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = instr; r._r.append(i)
            r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "separate"); r._r.append(e)
            par.add_run(l)
            if len(lineas) == 1:
                r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r._r.append(e)
            continue
        p = OxmlElement("w:p"); anterior._p.addnext(p); pp = Paragraph(p, par._parent); pp.add_run(l)
        if k == len(lineas) - 1:
            r = pp.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r._r.append(e)
        anterior = pp


heads = [(p.style.name, p.text) for p in doc.paragraphs if p.style.name in ("Heading 1", "Heading 2")]
sustituir(marcas["toc"], [("    " if s == "Heading 2" else "") + t for s, t in heads], ' TOC \\o "1-2" \\h \\z \\u ')
sustituir(marcas["tablas"], indice["Tabla"], ' TOC \\h \\z \\c "Tabla" ')
sustituir(marcas["figuras"], indice["Figura"], ' TOC \\h \\z \\c "Figura" ')

fp = doc.sections[0].footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run("ConcertFinder · Entregable Proyecto III · página "); campo(fp, " PAGE ", "1")

ruta = AQUI / "Entregable3_ATD.docx"
doc.save(ruta)
print("OK", ruta, "|", cont)
# FIN BLOQUE GENERADO CON IA
