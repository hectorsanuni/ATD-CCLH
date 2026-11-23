"""Genera Entregable2_ATD.docx a partir de los datos y capturas reales de este directorio."""
import os
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
CAP, DAT = AQUI / "capturas", AQUI / "datos"
HOY = pd.Timestamp("2026-11-02")

# ------------------------------------------------------------------ datos reales
cc = pd.read_csv(DAT / "conciertosclub_valencia.csv")
enr = pd.read_csv(DAT / "enriquecimiento_artistas.csv")
tm_path = DAT / "ticketmaster_valencia.csv"
tm = pd.read_csv(tm_path) if tm_path.exists() else None
cc["f"] = pd.to_datetime(cc.fecha_inicio)
cc["precio"] = cc.precio_texto.str.extract(r"(\d+(?:,\d+)?)")[0].str.replace(",", ".").astype(float)
N_CC, N_PRECIO_TXT, N_PRECIO = len(cc), cc.precio_texto.notna().sum(), cc.precio.notna().sum()
N_PASADOS = int((cc.f < HOY).sum())
N_SALAS = cc.sala.nunique()
N_ART = len(enr)
N_LFM, N_MB = int(enr.lastfm_ok.sum()), int(enr.mb_ok.fillna(False).sum())
pct = lambda a, b: f"{100 * a / b:.0f} %".replace(".", ",")

# ------------------------------------------------------------------ diagrama arquitectura
fig, ax = plt.subplots(figsize=(10, 3.3)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 3.3)
def caja(x, y, w, h, t, c):
    ax.add_patch(plt.Rectangle((x, y), w, h, fc=c, ec="#333", lw=1.2)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9)
def flecha(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", lw=1.4))
for i, t in enumerate(["Ticketmaster\nAPI REST", "Conciertos.club\nscraping", "Last.fm +\nMusicBrainz"]):
    caja(0.1, 2.2 - i * 1.0, 2.0, 0.8, t, "#dbe8f5"); flecha(2.1, 2.6 - i * 1.0, 2.9, 1.65)
caja(2.9, 1.25, 1.8, 0.8, "Datos crudos\n(JSON / HTML)", "#fdf0c8"); flecha(4.7, 1.65, 5.2, 1.65)
caja(5.2, 1.25, 1.8, 0.8, "Limpieza +\nmodelo común\n(pandas)", "#d9f0d9"); flecha(7.0, 1.65, 7.5, 1.65)
caja(7.5, 1.25, 1.1, 0.8, "SQLite", "#e8d9f0"); flecha(8.05, 1.25, 8.05, 0.75)
caja(6.3, 0.0, 3.5, 0.75, "Servidor Flask + sockets TCP\n→ cliente / panel de gráficas", "#f5dbdb")
fig.savefig(CAP / "arquitectura.png", dpi=140, bbox_inches="tight"); plt.close(fig)

# ------------------------------------------------------------------ utilidades docx
doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.5); s.top_margin = s.bottom_margin = Cm(2.3)
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
for n, sz in (("Heading 1", 16), ("Heading 2", 13)):
    doc.styles[n].font.name = "Calibri"; doc.styles[n].font.size = Pt(sz); doc.styles[n].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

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

def tabla(cab, filas, anchos=None, titulo=None):
    if titulo: pie("Tabla", titulo).paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=len(cab)); t.style = "Light Grid Accent 1"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for c, h in zip(t.rows[0].cells, cab):
        c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9.5)
    for f in filas:
        cs = t.add_row().cells
        for c, v in zip(cs, f):
            c.text = ""; c.paragraphs[0].add_run(str(v)).font.size = Pt(9.5)
    if anchos:
        for row in t.rows:
            for c, w in zip(row.cells, anchos): c.width = Cm(w)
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
    if negrita: p.add_run(negrita).bold = True
    p.add_run(t); return p

# ------------------------------------------------------------------ portada
for _ in range(4): doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ConcertFinder"); r.bold = True; r.font.size = Pt(32); r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
p = doc.add_paragraph("Agregación, limpieza y consulta de conciertos en vivo de Valencia"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.runs[0].font.size = Pt(14)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Entregable 2 — Propuesta formal y primera obtención de datos"); r.bold = True; r.font.size = Pt(16)
doc.add_paragraph()
for n in ["Héctor Sánchez Gómez", "Candela Aparisi Franch", "Candela Bonastre Godoy", "Laura Monroig Morales"]:
    p = doc.add_paragraph(n); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph()
p = doc.add_paragraph("Adquisición y Transmisión de Datos (ATD) — Grado en Ciencia de Datos\nUniversitat Politècnica de València · Curso 2026/2027\n2 de noviembre de 2026")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_page_break()

# ------------------------------------------------------------------ índices (marcadores; se rellenan abajo)
marcas = {}
for clave, titulo in (("toc", "Índice de contenidos"), ("tablas", "Índice de tablas"), ("figuras", "Índice de figuras")):
    h = doc.add_paragraph(); r = h.add_run(titulo); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    marcas[clave] = doc.add_paragraph("@@" + clave)
doc.add_page_break()

# ------------------------------------------------------------------ cuerpo
H1("1. Integrantes del grupo")
tabla(["Nombre y apellidos", "Titulación"],
      [[n, "Grado en Ciencia de Datos (UPV)"] for n in
       ["Héctor Sánchez Gómez", "Candela Aparisi Franch", "Candela Bonastre Godoy", "Laura Monroig Morales"]],
      [8, 7], "Integrantes del grupo")
P("Cada fase se reparte entre los cuatro integrantes y todos deben poder explicar y defender cualquier parte del código. "
  "Para esta entrega, el repositorio del grupo ya tiene scripts de prueba de Last.fm y de scraping en ramas separadas.")

H1("2. Descripción final del proyecto")
H2("2.1. Contexto y motivación")
P("La oferta de música en vivo de una ciudad está repartida entre muchas plataformas: grandes vendedores de entradas, agendas "
  "locales y webs de las propias salas. Para un aficionado es difícil verla toda junta, comparar precios o buscar por estilo y "
  "presupuesto. Además, cada fuente publica los datos de forma distinta: una API devuelve JSON con su propia clasificación de "
  "géneros y de precios, mientras que una agenda web los presenta en HTML con nombres de artista escritos de otra manera, "
  "estilos propios y campos vacíos. Integrar fuentes heterogéneas es el reto técnico central de ConcertFinder.")
H2("2.2. Objetivo principal")
P("Diseñar e implementar un sistema que adquiera de forma automática datos de conciertos de Valencia desde fuentes heterogéneas "
  "(APIs REST y web scraping), los limpie y unifique en un modelo de datos común, los almacene en una base de datos y los ofrezca "
  "mediante una arquitectura cliente/servidor que responda a búsquedas con filtros (ciudad, fecha, precio máximo y estilo), "
  "acompañado de gráficas comparativas entre fuentes.")
H2("2.3. Objetivos específicos")
for n, t in [("OE1 · Adquisición por API. ", "Obtener los conciertos de gran formato de la Ticketmaster Discovery API, con paginación, clave de acceso y respeto del límite de peticiones."),
             ("OE2 · Web scraping. ", "Extraer la agenda de salas independientes de Conciertos.club con requests y BeautifulSoup, respetando su robots.txt y espaciando las peticiones."),
             ("OE3 · Enriquecimiento. ", "Completar cada artista con género y popularidad (oyentes) de Last.fm y con su identificador único de MusicBrainz."),
             ("OE4 · Limpieza y normalización. ", "Eliminar eventos pasados y registros incompletos; convertir precios a número en euros; unificar fechas, ciudades, nombres de artista y una taxonomía común de géneros; detectar los conciertos repetidos entre fuentes."),
             ("OE5 · Almacenamiento. ", "Guardar los datos normalizados en SQLite con un esquema común."),
             ("OE6 · Cliente/servidor. ", "Servidor (Flask y sockets TCP) que reciba una búsqueda con filtros y devuelva los conciertos en JSON."),
             ("OE7 · Visualización. ", "Gráficas comparativas: cobertura de cada fuente, precio por estilo y relación entre popularidad y precio.")]:
    B(t, n)
H2("2.4. Preguntas que el sistema permitirá responder")
for t in ["¿Qué conciertos hay en Valencia en un rango de fechas, de un estilo y por debajo de un precio?",
          "¿Qué parte de la oferta cubre cada fuente y cuánto se solapan? ¿Qué eventos solo aparecen en la agenda local?",
          "¿Hay relación entre la popularidad de un artista (oyentes en Last.fm) y el precio de su entrada?",
          "¿Qué estilos son más frecuentes o más caros según la fuente?"]:
    B(t)

H1("3. Fuentes de datos")
P("Las fuentes son públicas y gratuitas y de naturaleza distinta (dos APIs con clave, una API abierta y una web con HTML). "
  "En la sección 4 se demuestra con capturas el acceso real a cada una.")
tabla(["Fuente", "Acceso", "Datos que aporta", "Requisitos", "Estado (2/11/2026)"],
      [["Conciertos.club", "Web scraping (requests + BeautifulSoup)", "Artista, estilo, sala, ciudad, fecha, precio", "HTML con microdatos schema.org; robots.txt permite /valencia", "Obtenida: " + f"{N_CC} eventos"],
       ["Last.fm", "API REST (JSON)", "Etiquetas de género, oyentes, MBID", "Clave gratuita", f"Obtenida: {N_LFM} de {N_ART} artistas"],
       ["MusicBrainz", "API REST (JSON)", "MBID y nombre canónico, país", "Sin clave; 1 petición/s y User-Agent", f"Obtenida: {N_MB} de {N_ART} artistas"],
       ["Ticketmaster Discovery", "API REST (JSON)", "Conciertos de gran formato, recinto, género, precio", "Clave gratuita; 5 peticiones/s",
        (f"Obtenida: {len(tm)} eventos" if tm is not None else "Script listo; falta la clave de API")]],
      [2.6, 3.0, 3.6, 3.6, 3.2], "Fuentes de datos del proyecto")

H1("4. Obtención de datos: demostración")
P("Hemos escrito un módulo de adquisición por fuente y lo hemos ejecutado el 2 de noviembre de 2026. Todos los datos crudos se "
  "guardan con la fecha de descarga, para poder repetir el proceso y revisar errores.")
H2("4.1. Conciertos.club (web scraping)")
P("La agenda de Valencia (https://conciertos.club/valencia) es una página HTML. Antes de descargarla se consulta su robots.txt, "
  "que solo prohíbe /promotores y /flamenco, y se usa un User-Agent propio. Cada concierto viene marcado con microdatos schema.org "
  "(tipo MusicEvent), lo que permite extraer los campos con BeautifulSoup sin depender de la maquetación visual.")
figura(CAP / "web_conciertosclub.png", 8.5, "Agenda de Valencia en Conciertos.club, que es la página que scrapeamos (captura del 2/11/2026; se ha ocultado el aviso de cookies)")
figura(CAP / "consola_conciertosclub.png", 15, "Ejecución real del scraper: 298 eventos extraídos")
muestra = cc.head(8)
tabla(["Fecha", "Artista", "Estilo", "Sala", "Precio"],
      [[r.fecha_inicio.replace("T", " "), r.artista, r.estilo, r.sala, r.precio_texto if isinstance(r.precio_texto, str) else "no publicado"] for r in muestra.itertuples()],
      [3.0, 4.2, 3.4, 3.6, 2.0], "Muestra de los primeros eventos extraídos (datos reales, sin limpiar)")
P(f"Resultado: {N_CC} eventos de {N_SALAS} salas distintas, entre el {cc.f.min():%d/%m/%Y} y el {cc.f.max():%d/%m/%Y}. "
  f"El precio aparece publicado en {N_PRECIO_TXT} eventos ({pct(N_PRECIO_TXT, N_CC)}); de ellos, {N_PRECIO} se convierten directamente a número.")
H2("4.2. Last.fm y MusicBrainz (APIs REST)")
P(f"Con los artistas extraídos de la agenda se consultaron ambas APIs para una muestra de {N_ART} artistas, respetando el límite de "
  "1 petición por segundo de MusicBrainz. Last.fm aporta etiquetas de género y número de oyentes (popularidad), y MusicBrainz un "
  "identificador único (MBID).")
figura(CAP / "api_lastfm.png", 15.5, "Respuesta JSON de Last.fm (artist.getInfo) para The Vintage Caravan: oyentes = 48 560")
figura(CAP / "api_musicbrainz.png", 15.5, "Respuesta JSON de MusicBrainz para el mismo artista; el MBID coincide con el que devuelve Last.fm")
figura(CAP / "consola_enriquecimiento.png", 15.5, "Ejecución real del enriquecimiento de los 25 primeros artistas")
tabla(["Fuente", "Consultas", "Con resultado", "Cobertura"],
      [["Conciertos.club (eventos con precio)", N_CC, N_PRECIO_TXT, pct(N_PRECIO_TXT, N_CC)],
       ["Last.fm (artista encontrado)", N_ART, N_LFM, pct(N_LFM, N_ART)],
       ["MusicBrainz (MBID encontrado)", N_ART, N_MB, pct(N_MB, N_ART)]],
      [6.5, 3, 3.5, 3], "Resumen de cobertura de la primera adquisición")
H2("4.3. Ticketmaster Discovery API")
if tm is not None:
    P(f"Con la clave de API se descargaron {len(tm)} eventos de música de Valencia (Roig Arena, Sala Jerusalem, Sala Moon…), con paginación y guardando el JSON crudo. "
      f"En esta consulta {int(tm.precio_min.notna().sum())} eventos traen rango de precios: Ticketmaster no lo publica para estos conciertos, así que el precio dependerá sobre todo de Conciertos.club.")
    figura(CAP / "api_ticketmaster.png", 15.5, "Respuesta JSON de la Ticketmaster Discovery API (events.json, música en Valencia)")
    figura(CAP / "consola_ticketmaster.png", 15.5, "Ejecución real del cliente de la Ticketmaster Discovery API: 32 eventos")
else:
    P("El script adq_ticketmaster.py está escrito (paginación, filtro país ES + ciudad Valencia + clasificación música, almacenamiento del JSON "
      "crudo y pausa para respetar las 5 peticiones/s), pero a fecha de este entregable todavía no tenemos la clave de API de Ticketmaster, "
      "que se obtiene gratis en el portal de desarrolladores. Por eso no podemos mostrar todavía datos de esta fuente. Lo "
      "haremos en cuanto la tengamos, y no condiciona el resto del diseño: las otras tres fuentes ya funcionan.")
H2("4.4. Problemas encontrados y qué implican")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
cc["e1"] = cc.estilo.str.split("/").str[0]
top = cc.e1.value_counts().head(8)[::-1]; ax[0].barh(top.index, top.values, color="#4c72b0"); ax[0].set_title("Eventos por estilo (Conciertos.club)")
ax[1].hist(cc.precio.dropna().clip(upper=60), bins=20, color="#dd8452"); ax[1].set_title("Precio publicado (€, truncado a 60)")
plt.tight_layout(); fig.savefig(CAP / "grafico_resumen.png", dpi=130); plt.close(fig)
figura(CAP / "grafico_resumen.png", 15.5, "Primer análisis de los datos obtenidos: estilos más frecuentes y distribución de precios")
for t, n in [(f" {N_PASADOS} eventos de la lista ya han pasado (fecha anterior al 2/11/2026), así que hay que filtrarlos.", "Eventos pasados."),
             (f" el precio falta en {N_CC - N_PRECIO_TXT} eventos y en otros {N_PRECIO_TXT - N_PRECIO} viene en un formato que no es un simple número.", "Precio incompleto:"),
             (" Last.fm no encuentra los carteles dobles («Pagafantas + Teen Dwayne»), los tributos («BLISS. Tributo a Muse») ni las jam sessions. Hay que separar y normalizar el nombre del artista antes de enriquecer.", "Nombres de artista:"),
             (" hay salas fuera de la capital («Dublín. Gandía (Valencia)»), por lo que hay que distinguir entre ciudad y provincia al filtrar.", "Ciudad:"),
             (" cada fuente usa estilos distintos («Pop-rock/Indie», «Rock/Rock Alternativo»…), lo que obliga a una taxonomía común de géneros.", "Géneros:")]:
    B(t, n)

H1("5. Arquitectura y modelo de datos")
P("El sistema sigue un flujo ETL (extracción, transformación y carga) y una capa de servicio cliente/servidor. Cada fuente tiene su "
  "módulo de adquisición, que guarda los datos crudos; un módulo común los transforma al modelo unificado y los carga en SQLite, "
  "que consulta el servidor.")
figura(CAP / "arquitectura.png", 15.5, "Arquitectura general de ConcertFinder")
tabla(["Campo", "Tipo", "Descripción y normalización"],
      [["id_evento", "texto", "Identificador interno único"],
       ["fuente", "texto", "ticketmaster | conciertos_club (ambas si el evento está duplicado)"],
       ["artista / artista_norm", "texto", "Nombre original y normalizado (minúsculas, sin tildes ni signos; carteles dobles separados)"],
       ["mbid", "texto", "Identificador de MusicBrainz, si se encuentra"],
       ["fecha_hora", "ISO 8601", "Unificada a la zona horaria Europe/Madrid"],
       ["ciudad / recinto", "texto", "Nombres normalizados; distinción ciudad/provincia"],
       ["genero", "categoría", "Taxonomía común (Rock, Pop, Electrónica, Hip-hop, Jazz/Blues, Metal, Otros…)"],
       ["precio_min / precio_max", "decimal (EUR)", "Convertidos a número; nulo si la fuente no lo publica"],
       ["oyentes_lastfm", "entero", "Popularidad del artista"],
       ["url", "texto", "Enlace a la ficha original"]],
      [4, 2.8, 9.2], "Modelo de datos común (esquema unificado)")

H1("6. Fases de desarrollo y planificación")
tabla(["Fase", "Contenido", "Entrega"],
      [["1. Adquisición", "Módulos por fuente (API, scraping), datos crudos con fecha de descarga. Primera versión hecha en este entregable.", "Proyecto II / III"],
       ["2. Limpieza y normalización", "pandas (y OpenRefine para explorar): eventos pasados, precios, fechas, ciudades, géneros, duplicados entre fuentes.", "Proyecto III"],
       ["3. Almacenamiento", "Carga en SQLite sin duplicados entre ejecuciones y con fecha de actualización.", "Proyecto III"],
       ["4. Cliente/servidor", "Servidor Flask con endpoint /eventos con filtros y un servicio equivalente sobre sockets TCP con mensajes JSON.", "Proyecto IV"],
       ["5. Visualización", "Gráficas de cobertura, precio por estilo y popularidad frente a precio.", "Proyecto IV"],
       ["6. Documentación y presentación", "Portafolio, código en el repositorio y exposición oral.", "Presentación"]],
      [3.8, 9.2, 3], "Fases de desarrollo y entregas")

H1("7. Riesgos y plan de contingencia")
tabla(["Riesgo", "Impacto", "Medida"],
      [["Eventos sin precio publicado (hoy: " + f"{N_CC - N_PRECIO_TXT} de {N_CC}" + ")", "Medio en el filtro por precio", "Tratar el precio como opcional e indicar «precio no disponible»"],
       ["Cambio en el HTML de Conciertos.club", "Alto en el scraper", "Guardar el HTML crudo, aislar el parseo en una función y apoyarse en microdatos schema.org, que son más estables que las clases CSS"],
       ["Límites de las APIs", "Medio", "Pausas entre peticiones y caché de las respuestas"],
       ["Artistas que Last.fm/MusicBrainz no reconocen (hoy: " + f"{N_ART - N_LFM} de {N_ART}" + ")", "Medio en la popularidad", "Normalizar y separar nombres; dejar el campo vacío si no hay coincidencia fiable"],
       ["Ticketmaster no publica precios en los eventos de Valencia (0 de 32)", "Medio en el filtro por precio", "Usar el precio de Conciertos.club y mostrar «precio no disponible» en el resto"],
       ["Falsos duplicados entre fuentes", "Medio", "Comparar artista + fecha + ciudad y revisar una muestra a mano"]],
      [5.2, 3.6, 7.2], "Riesgos identificados y medidas de contingencia")

H1("8. Herramientas y tecnologías")
P("Python 3 con requests, BeautifulSoup4, pandas, sqlite3, Flask, socket, matplotlib/plotly, OpenRefine para la exploración inicial, "
  "y Git/GitHub para el control de versiones.")

H1("9. Uso de inteligencia artificial")
tabla(["Elemento", "Herramienta / modelo", "Uso"],
      [["Redacción y estructura de este documento", "Claude (Sonnet 5.5, Anthropic)", "Borrador a partir de la propuesta del grupo y de los datos obtenidos; revisado por el equipo"],
       ["Scripts de adquisición (scraping, Last.fm/MusicBrainz, Ticketmaster)", "Claude (Sonnet 5.5, Anthropic)", "Generación del código, ejecutado por el grupo; resultados verificados con las capturas"],
       ["Diagrama de arquitectura y gráficas", "Claude (Sonnet 5.5, Anthropic) con matplotlib", "Generados con código a partir de los datos reales"]],
      [5.2, 4.3, 6.5], "Uso de inteligencia artificial en este entregable")
P("En el código, cada bloque generado con IA se marcará con comentarios «INICIO/FIN BLOQUE GENERADO CON IA».")

H1("10. Referencias")
for r in ["Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/",
          "Conciertos.club, agenda de Valencia: https://conciertos.club/valencia",
          "Last.fm API: https://www.last.fm/api",
          "MusicBrainz API: https://musicbrainz.org/doc/MusicBrainz_API",
          "Mitchell, R. (2018). Web Scraping with Python (2.ª ed.). O'Reilly Media."]:
    B(r)

# ------------------------------------------------------------------ rellenar índices
def sustituir(par, lineas, instr):
    """Convierte el marcador en un campo de Word (TOC) con resultado en caché."""
    par.text = ""
    primero = par
    anterior = par
    for k, l in enumerate(lineas):
        p = primero if k == 0 else OxmlElement("w:p")
        if k == 0:
            r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "begin"); r._r.append(e)
            r = par.add_run(); i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = instr; r._r.append(i)
            r = par.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "separate"); r._r.append(e)
            par.add_run(l)
        else:
            from docx.text.paragraph import Paragraph
            anterior._p.addnext(p); pp = Paragraph(p, par._parent); pp.add_run(l)
            if k == len(lineas) - 1:
                r = pp.add_run(); e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end"); r._r.append(e)
            anterior = pp
            continue
        anterior = par

heads = [(p.style.name, p.text) for p in doc.paragraphs if p.style.name in ("Heading 1", "Heading 2")]
lin = [("    " if s == "Heading 2" else "") + t for s, t in heads]
sustituir(marcas["toc"], lin, ' TOC \\o "1-2" \\h \\z \\u ')
sustituir(marcas["tablas"], indice["Tabla"], ' TOC \\h \\z \\c "Tabla" ')
sustituir(marcas["figuras"], indice["Figura"], ' TOC \\h \\z \\c "Figura" ')

# pie de página con número de página + actualizar campos al abrir
fp = doc.sections[0].footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fp.add_run("ConcertFinder · Entregable 2 · página "); campo(fp, " PAGE ", "1")
s = doc.settings.element; u = OxmlElement("w:updateFields"); u.set(qn("w:val"), "true"); s.append(u)

salida = AQUI / "Entregable2_ATD.docx"
doc.save(salida); print("OK", salida)
