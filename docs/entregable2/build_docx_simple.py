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

# ------------------------------------------------------------------ portada simple
p = doc.add_paragraph(); r = p.add_run("Proyecto ATD — ConcertFinder"); r.bold = True; r.font.size = Pt(22); r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
p = doc.add_paragraph(); r = p.add_run("Entregable 2 — Propuesta formal y primera obtención de datos"); r.font.size = Pt(14)
doc.add_paragraph("Adquisición y Transmisión de Datos (ATD) · Grado en Ciencia de Datos · UPV · 2 de noviembre de 2026")
marcas = {}
for clave, titulo in (("toc", "Índice"), ("tablas", "Índice de tablas"), ("figuras", "Índice de figuras")):
    h = doc.add_paragraph(); r = h.add_run(titulo); r.bold = True; r.font.size = Pt(13); r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    marcas[clave] = doc.add_paragraph("@@" + clave)

H1("1. Integrantes")
for n in ["Héctor Sánchez Gómez", "Candela Aparisi Franch", "Candela Bonastre Godoy", "Laura Monroig Morales"]: B(n)

H1("2. Descripción del proyecto")
P("Los conciertos de una ciudad están repartidos entre muchas webs (venta de entradas, agendas locales, salas), cada una con su formato, "
  "así que es difícil verlos todos juntos y compararlos. ConcertFinder junta automáticamente los conciertos de Valencia de varias fuentes "
  "(APIs y web scraping), los limpia y unifica en un mismo formato, los guarda en una base de datos SQLite y permite buscarlos por ciudad, "
  "fecha, precio y estilo desde un cliente conectado a un servidor, con algunas gráficas comparativas.")

H1("3. Fuentes de datos")
tabla(["Fuente", "Cómo", "Para qué", "¿Hemos podido obtener datos?"],
      [["Conciertos.club", "Web scraping (BeautifulSoup)", "Conciertos de salas pequeñas", f"Sí: {N_CC} eventos"],
       ["Last.fm", "API REST", "Género y popularidad del artista", f"Sí: {N_LFM} de {N_ART} artistas"],
       ["MusicBrainz", "API REST", "Identificador único del artista", f"Sí: {N_MB} de {N_ART} artistas"],
       ["Ticketmaster", "API REST", "Conciertos grandes", f"Sí: {len(tm)} eventos"]],
      [3, 4, 4.5, 4.5], "Fuentes de datos y estado de la obtención")

H1("4. Obtención de datos (capturas)")
P(f"Hemos ejecutado los scripts el 2 de noviembre de 2026. De Conciertos.club salieron {N_CC} eventos con artista, estilo, sala, fecha y precio "
  f"(el precio aparece en {N_PRECIO_TXT}). De Ticketmaster, {len(tm)} eventos de Valencia (sin precio publicado). Para los primeros {N_ART} artistas consultamos Last.fm (oyentes y género) y MusicBrainz (identificador).")
figura(CAP / "web_conciertosclub.png", 7.5, "Agenda de Valencia en Conciertos.club, la web que scrapeamos (se ha ocultado el aviso de cookies)")
figura(CAP / "consola_conciertosclub.png", 14.5, "Salida del scraper: 298 eventos extraídos")
figura(CAP / "api_ticketmaster.png", 14.5, "Respuesta de la API de Ticketmaster (eventos de música en Valencia)")
figura(CAP / "consola_ticketmaster.png", 14.5, "Salida del cliente de la Ticketmaster Discovery API: 32 eventos de Valencia")
figura(CAP / "api_lastfm.png", 14.5, "Respuesta de la API de Last.fm para The Vintage Caravan (48 560 oyentes)")
figura(CAP / "api_musicbrainz.png", 14.5, "Respuesta de MusicBrainz para el mismo artista; el identificador coincide con el de Last.fm")
P("Problemas vistos en los datos, que resolveremos en la fase de limpieza: hay eventos ya pasados, faltan precios en algunos eventos, "
  "los carteles dobles y los tributos no se encuentran en Last.fm y cada fuente usa sus propios estilos.")

H1("5. Fases")
for t in ["Fase 1 — Obtener los datos (ya probada en este entregable): APIs y scraping con requests y BeautifulSoup.",
          "Fase 2 — Limpiar: quitar duplicados y eventos pasados, pasar precios a euros y unificar fechas, ciudades y géneros.",
          "Fase 3 — Guardar los datos en SQLite.",
          "Fase 4 — Cliente/servidor: un servidor recibe la búsqueda con filtros y devuelve los conciertos.",
          "Fase 5 — Mostrar los resultados y algunas gráficas."]: B(t)

H1("6. Uso de IA")
P("Hemos usado Claude (Sonnet 5.5) para ayudarnos a redactar este documento y a escribir los scripts de obtención de datos; "
  "los hemos ejecutado nosotros y las capturas son de esas ejecuciones.")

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

salida = AQUI / "Entregable2_ATD_simple.docx"
doc.save(salida); print("OK", salida)
