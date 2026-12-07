"""Genera el documento del Entregable 4 (Entregable4_ATD.docx).

Usa solo datos reales de la última ejecución del servidor y del cliente:
  - docs/entregable4/capturas/salida_*.txt       (salidas por consola)
  - data/processed/eventos_limpios.csv           (tabla limpia)
  - data/processed/informe_filtros.csv           (filas antes/después de cada filtro)
Uso (desde la carpeta del proyecto):
  python docs/entregable4/figuras.py
  python docs/entregable4/build_documento.py
  pwsh docs/entregable4/exportar_pdf.ps1          (Word actualiza los índices y exporta a PDF)
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import json
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
CAP = AQUI / "capturas"

# ------------------------------------------------------------------ datos reales
servidor = (CAP / "salida_servidor.txt").read_text(encoding="utf-8")
N_CC = int(re.search(r"Conciertos\.club: (\d+) eventos", servidor).group(1))
N_TM = int(re.search(r"Ticketmaster: (\d+) eventos", servidor).group(1))
N_ART = int(re.search(r"Last\.fm \+ MusicBrainz: (\d+) artistas", servidor).group(1))
N_UNIDA = int(re.search(r"Tabla unida: (\d+)", servidor).group(1))
N_FALLOS = int(re.search(r"(\d+) fallos", servidor).group(1))
cache = json.loads((RAIZ / "data/raw/cache_artistas.json").read_text(encoding="utf-8"))
N_CACHE = len(cache)
N_CACHE_TAGS = sum(1 for a in cache.values() if a["tags"])


def encontrados(fichero):
    texto = (CAP / fichero).read_text(encoding="utf-8")
    return int(re.search(r"(\d+) cumplen la búsqueda", texto).group(1))


df = pd.read_csv(RAIZ / "data/processed/eventos_limpios.csv")
informe = pd.read_csv(RAIZ / "data/processed/informe_filtros.csv")
N_FINAL = len(df)
N_PRECIO = int(df["precio_min"].notna().sum())
N_TAGS = int(df["tags_lastfm"].notna().sum())
POR_FUENTE = df["fuente"].value_counts().to_dict()
pct = lambda a, b: f"{100 * a / b:.0f} %"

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
    for row in t.rows[:-1]:          # la tabla no se parte entre dos páginas
        for c in row.cells:
            for par in c.paragraphs:
                par.paragraph_format.keep_with_next = True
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
    """Bloque de código: fondo gris claro, letra Consolas."""
    for linea in t.strip("\n").split("\n"):
        p = doc.add_paragraph(); r = p.add_run(linea if linea else " "); r.font.name = "Consolas"; r.font.size = Pt(8.5)
        pf = p.paragraph_format; pf.left_indent = Cm(0.4); pf.space_after = Pt(0); pf.space_before = Pt(0)
        pPr = p._p.get_or_add_pPr(); shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "F2F4F7"); pPr.append(shd)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def salto():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ------------------------------------------------------------------ portada e índices
p = doc.add_paragraph(); r = p.add_run("Proyecto ATD — ConcertFinder"); r.bold = True; r.font.size = Pt(24)
r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
p = doc.add_paragraph(); r = p.add_run("Entregable Proyecto IV — Modelo cliente/servidor con sockets TCP"); r.font.size = Pt(14)
doc.add_paragraph("Adquisición y Transmisión de Datos (ATD) · Grado en Ciencia de Datos · UPV · 7 de diciembre de 2026")
p = doc.add_paragraph(); p.add_run("Integrantes: ").bold = True
p.add_run("Héctor Sánchez Gómez · Candela Aparisi Franch · Candela Bonastre Godoy · Laura Monroig Morales")
p = doc.add_paragraph(); p.add_run("Repositorio (público): ").bold = True
p.add_run("https://github.com/hectorsanuni/ATD-CCLH")

marcas = {}
for clave, titulo in (("toc", "Índice"), ("tablas", "Índice de tablas"), ("figuras", "Índice de figuras")):
    h = doc.add_paragraph(); r = h.add_run(titulo); r.bold = True; r.font.size = Pt(13)
    r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    marcas[clave] = doc.add_paragraph("@@" + clave)

# ------------------------------------------------------------------ 1. Integrantes
doc.add_heading("1. Integrantes", 1).paragraph_format.page_break_before = True   # el texto empieza en una página nueva
tabla(["Nombre y apellidos"], [["Héctor Sánchez Gómez"], ["Candela Aparisi Franch"],
                               ["Candela Bonastre Godoy"], ["Laura Monroig Morales"]],
      [9], "Integrantes del grupo")

# ------------------------------------------------------------------ 2. Descripción
H1("2. Descripción del proyecto")
P("Los conciertos de una ciudad están repartidos entre muchas webs, cada una con su formato, así que es difícil verlos "
  "todos juntos. ConcertFinder junta los conciertos de una ciudad de varias fuentes (web scraping y APIs), los limpia, "
  "los une en una sola tabla y permite buscar en ella por género, precio máximo, fecha y artista.")
P("En las entregas anteriores hicimos la adquisición (fase 1) y la limpieza (fase 2) en un único programa, main.py, que "
  "preguntaba la ciudad y los filtros. En esta entrega el proyecto pasa a un modelo cliente/servidor con sockets TCP: "
  "el cliente (cliente.py) hace las preguntas y las manda al servidor (servidor.py), que ejecuta todo el flujo y le "
  "devuelve los conciertos que ha pedido.")
tabla(["Fuente", "Cómo se obtiene", "Qué aporta"],
      [["Conciertos.club", "Web scraping (requests + BeautifulSoup)", "Conciertos de salas pequeñas y medianas, con precio"],
       ["Ticketmaster", "API REST Discovery (JSON, con clave)", "Conciertos de gran formato"],
       ["Last.fm", "API REST artist.getInfo (JSON, con clave)", "Popularidad (oyentes) y tags de género de cada artista"],
       ["MusicBrainz", "API REST de búsqueda (JSON, sin clave)", "Identificador único del artista (MBID)"]],
      [3.2, 5.6, 7.2], "Fuentes de datos del proyecto")

H2("2.1. Flujo de los datos")
P("La figura 1 resume el recorrido de los datos. Todo lo que está dentro del recuadro azul pasa en el servidor:")
figura(CAP / "flujo_datos.png", 16, "Flujo de los datos en ConcertFinder: del cliente a las fuentes y vuelta")
B(" el usuario contesta las preguntas de cliente.py y el cliente las manda al servidor en un mensaje JSON por un socket TCP.",
  "Petición →")
B(" el servidor descarga los conciertos de Conciertos.club y Ticketmaster y busca los artistas de las dos fuentes en "
  "Last.fm y MusicBrainz. Las respuestas originales se guardan en data/raw/.", "Fase 1, adquisición →")
B(" une las dos fuentes en una tabla con el mismo formato, añade los datos de los artistas y aplica los filtros pedidos.",
  "Fase 2, limpieza →")
B(" se queda con los conciertos que cumplen la búsqueda y se los manda al cliente en otro JSON. El cliente los muestra y "
  "los guarda en data/processed/respuesta_cliente.json.", "Búsqueda y respuesta →")

# ------------------------------------------------------------------ 3. Sockets
H1("3. Comunicación con sockets")
P("Usamos sockets TCP, como en la práctica L8. Elegimos TCP y no UDP (L7) porque la respuesta con todos los conciertos "
  "ocupa decenas de KB: con UDP habría que partirla y controlar a mano los trozos perdidos o desordenados, mientras que "
  "TCP los entrega todos y en orden. Cada petición usa su propia conexión: el cliente se conecta, manda la petición, "
  "recibe la respuesta y la conexión se cierra.")

H2("3.1. Protocolo de mensajes")
P("Va un mensaje JSON en cada sentido, en UTF-8. Usamos JSON (visto en la L4) porque los parámetros son opcionales y "
  "uno de ellos es una lista. La tabla 3 muestra los campos de la petición:")
tabla(["Campo", "Si no se manda", "Para qué sirve"],
      [["ciudad", "Valencia", "Ciudad que se descarga de Conciertos.club y Ticketmaster"],
       ["filtros", "todos", "Filtros de limpieza: pasados, municipios, vip, repetidos, entre_fuentes"],
       ["genero", "no se filtra", "Texto que tiene que aparecer en los tags de Last.fm del artista"],
       ["precio_max", "no se filtra", "Precio máximo en euros (se compara con la entrada más barata)"],
       ["fecha", "no se filtra", "Un día (2026-12-12) o un mes entero (2026-12)"],
       ["artista", "no se filtra", "Texto que tiene que aparecer en el nombre del artista"]],
      [2.4, 2.8, 10.8], "Campos de la petición (cliente → servidor)", letra=9)
P("Ejemplo real de petición (género «rock» y precio «20») y de respuesta, recortada:")
codigo('{"ciudad": "Valencia", "filtros": ["pasados", "municipios", "vip", "repetidos", "entre_fuentes"],\n'
       ' "genero": "rock", "precio_max": 20.0}\n'
       '\n'
       '{"estado": "OK", "ciudad": "Valencia", "informe": [...], "limpios": 178,\n'
       ' "conciertos": [{"artista": "LITTLE BARRIE", "fecha": "2026-12-08", "sala": "16 Toneladas", ...}, ...]}')
P("Si algo va mal, el servidor contesta {\"estado\": \"ERROR\", \"mensaje\": \"...\"} y el cliente enseña el mensaje.")

H2("3.2. Servidor y cliente")
P("El servidor sigue la estructura del servidor TCP de la L8: crea el socket, lo enlaza al puerto 10000, escucha y "
  "atiende las peticiones en un bucle. Este es su bucle principal, algo simplificado:")
codigo('''socket_servidor = socket(AF_INET, SOCK_STREAM)
socket_servidor.bind(('', PUERTO))          # PUERTO = 10000
socket_servidor.listen()
while True:
    (socket_conexion, direccion) = socket_servidor.accept()
    socket_conexion.settimeout(10)          # si el cliente no manda nada, se le corta
    try:
        respuesta = responder(json.loads(socket_conexion.recv(4096).decode("utf-8")))
    except Exception as error:
        respuesta = {"estado": "ERROR", "mensaje": f"... ({type(error).__name__})"}
    socket_conexion.sendall(json.dumps(respuesta, ensure_ascii=False).encode("utf-8"))
    socket_conexion.close()''')
P("La función responder() es la que une los sockets con el resto del proyecto: llama a main.ejecutar(ciudad, filtros), "
  "que es el flujo de las entregas anteriores, y después buscar() se queda con los conciertos que cumplen la búsqueda. "
  "Si una petición falla, el servidor contesta con un error y sigue funcionando; solo manda el tipo de error, porque el "
  "texto completo de requests incluye la url con la clave de la API.")
P("El cliente pregunta con input(), como el cliente de la L7: servidor, ciudad, los cinco filtros uno a uno (s/n) y "
  "los cuatro campos de búsqueda. Con Enter se deja el valor por defecto. Las respuestas no se usan en el cliente: van "
  "en la petición. Como la respuesta no cabe en un solo recv(4096), el cliente lee en un bucle hasta que el servidor "
  "cierra la conexión (recv() devuelve b''):")
codigo('''socket_cliente = socket(AF_INET, SOCK_STREAM)
socket_cliente.connect((servidor, PUERTO))
socket_cliente.sendall(json.dumps(peticion, ensure_ascii=False).encode("utf-8"))
trozos = []
while True:
    trozo = socket_cliente.recv(4096)
    if not trozo:              # el servidor ha cerrado: ya ha llegado toda la respuesta
        break
    trozos.append(trozo)
socket_cliente.close()''')
P("La figura 2 muestra en orden las llamadas de cada programa durante una petición.")
figura(CAP / "secuencia_sockets.png", 13.5, "Secuencia de llamadas de socket en una petición")

# ------------------------------------------------------------------ 4. Funcionamiento
H1("4. Funcionamiento del proyecto")
H2("4.1. Un único flujo")
P("Se abren dos terminales en la carpeta del proyecto (o dos ordenadores, dando la IP del servidor): en la primera "
  "python servidor.py y en la segunda python cliente.py. El usuario solo trata con el cliente; el resto de módulos los "
  "encadena el servidor en cada petición, en este orden:")
tabla(["Módulo", "Qué hace", "Recibe", "Devuelve"],
      [["cliente.py", "Pregunta, manda la petición y muestra la respuesta", "lo que escribe el usuario", "pantalla + .json"],
       ["servidor.py", "Espera peticiones, ejecuta el flujo y busca", "petición JSON (socket)", "respuesta JSON (socket)"],
       ["main.py", "ejecutar(): llama a las fases 1 y 2 en orden", "ciudad y filtros", "tabla limpia + informe"],
       ["adquisicion/conciertosclub.py", "Descarga la agenda y lee cada concierto", "ciudad", "lista de conciertos"],
       ["adquisicion/ticketmaster.py", "Pide los conciertos a la API", "ciudad", "lista de conciertos"],
       ["adquisicion/enriquecimiento.py", "Busca cada artista en Last.fm y MusicBrainz", "artistas de las dos fuentes", "oyentes, tags y MBID"],
       ["limpieza/limpiar.py", "Une las fuentes, aplica los filtros y guarda", "conciertos, artistas y filtros", "eventos_limpios.csv"]],
      [4.2, 5.4, 3.4, 3.0], "Módulos del proyecto, en el orden en que intervienen", letra=8.5)

H2("4.2. Ejecución y pruebas")
P(f"Las figuras 3 y 4 son una petición real del 07/12/2026. El servidor descarga {N_CC} conciertos de Conciertos.club y "
  f"{N_TM} de Ticketmaster, completa {N_ART} artistas (casi todos desde la caché, por eso tarda unos 13 segundos), une "
  f"{N_UNIDA} filas y, tras los filtros, se queda con {N_FINAL}. De ellos, {encontrados('salida_cliente_rock.txt')} son "
  "de rock y cuestan 20 € o menos, que es lo que recibe el cliente.")
figura(CAP / "ejecucion_servidor.png", 15.5, "Terminal 1: el servidor recibe la petición y ejecuta las fases 1 y 2")
figura(CAP / "ejecucion_cliente_corta.png", 15.5, "Terminal 2: el cliente manda la búsqueda y muestra la respuesta")
P("Hicimos más peticiones seguidas, sin reiniciar el servidor, para comprobar que los parámetros cambian el resultado "
  "y que los errores no lo tumban:")
tabla(["Respuestas en el cliente", "Resultado"],
      [["Enter a todo", f"{encontrados('salida_cliente_defecto.txt')} conciertos (Valencia, todos los filtros)"],
       ["género: rock · precio: 20", f"{encontrados('salida_cliente_rock.txt')} conciertos"],
       ["fecha: 2026-12-12", f"{encontrados('salida_cliente_fecha.txt')} conciertos"],
       ["n a los 5 filtros · fecha: 2026-12-12", f"{encontrados('salida_cliente_sinfiltros.txt')} conciertos: sin limpiar salen 2 más"],
       ["ciudad: ../../x", "ERROR: ciudad no válida (solo letras, espacios y guiones)"],
       ["precio: veinte", "el cliente avisa y manda la petición sin precio"],
       ["servidor apagado", "el cliente avisa de que hay que lanzar python servidor.py"],
       ["mensaje que no es JSON o cliente que no manda nada", "ERROR o corte a los 10 s; el servidor sigue"]],
      [6.5, 9.5], "Peticiones de prueba", letra=9)

# ------------------------------------------------------------------ 5. Fases 1 y 2, decisiones y estado
H1("5. Fases anteriores, decisiones y estado")
P(f"Las fases 1 y 2 están explicadas en el Entregable III y no han cambiado: solo ahora reciben la ciudad y los filtros "
  f"como parámetros. Los cinco filtros dejan {N_UNIDA} conciertos en {N_FINAL}; {N_PRECIO} ({pct(N_PRECIO, N_FINAL)}) "
  f"tienen precio y {N_TAGS} ({pct(N_TAGS, N_FINAL)}) tienen tags de Last.fm, que son los que se pueden buscar por género.")
B(" el plan tenía una fase con SQLite, pero no se ha visto en clase y con unos 200 conciertos la tabla de pandas es "
  "suficiente. Tampoco usamos Flask: la entrega pide sockets.", "Sin base de datos ni Flask:")
B(" el servidor ejecuta el flujo entero en cada petición, así que los datos están siempre al día, y atiende las "
  "peticiones de una en una, como el de la práctica.", "Una petición cada vez:")
B(" Last.fm ha empezado a responder a nuestra clave con el error 33 («Pro Required»). El proyecto sigue funcionando con "
  f"la caché de artistas ({N_CACHE} guardados); los artistas nuevos (hoy, {N_FALLOS}) se quedan sin datos.", "Last.fm:")
B(" atender varios clientes a la vez con hilos y no repetir la descarga si los datos son recientes.", "Mejoras posibles:")
B(" requests y BeautifulSoup (UD2, L2–L4), json (L4), pandas y re (UD3, L6), socket, input() y settimeout() "
  "(UD5, L7, L8).", "Herramientas de clase:")

# ------------------------------------------------------------------ 6. Uso de IA
H1("6. Uso de IA")
P("Hemos usado Claude Opus 5.5 (Anthropic), a través de Claude Code, para escribir servidor.py y cliente.py a partir "
  "de las prácticas L7 y L8, adaptar main.py para que reciba parámetros, revisar los casos de error y preparar este "
  "documento y las transparencias con los datos reales. El código generado está marcado entre los comentarios "
  "# INICIO BLOQUE GENERADO CON IA y # FIN BLOQUE GENERADO CON IA, y el grupo lo ha revisado.")

# ------------------------------------------------------------------ 7. Referencias
H1("7. Referencias")
for t in ["Repositorio del proyecto (público): https://github.com/hectorsanuni/ATD-CCLH",
          "Material de ATD: prácticas L7 y L8 (programación de sockets) y tema UD5",
          "Documentación de Python, módulo socket: https://docs.python.org/3/library/socket.html",
          "Conciertos.club (https://conciertos.club/valencia), Ticketmaster Discovery API, Last.fm API y MusicBrainz API"]:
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
fp.add_run("ConcertFinder · Entregable Proyecto IV · página "); campo(fp, " PAGE ", "1")

ruta = AQUI / "Entregable4_ATD.docx"
doc.save(ruta)
print("OK", ruta, "|", cont)
# FIN BLOQUE GENERADO CON IA
