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
  "de una ciudad de varias fuentes (web scraping y APIs), los limpia, los unifica en una sola tabla y permite hacer "
  "búsquedas sobre ellos: por género, por precio máximo, por día o mes y por artista.")
P("En las entregas anteriores dejamos hecha la adquisición de las cuatro fuentes (fase 1) y la limpieza y normalización "
  "(fase 2), todo en un único programa (main.py) que preguntaba al usuario la ciudad y, uno a uno, qué filtros de limpieza "
  "quería aplicar. En esta entrega el proyecto pasa a funcionar con un modelo cliente/servidor sobre sockets TCP:")
B(" se queda escuchando en el puerto 10000. Cuando le llega una petición, ejecuta el flujo completo (scraping, APIs y "
  "limpieza) con los parámetros que trae, busca los conciertos que encajan y los devuelve.", "El servidor (servidor.py)")
B(" hace las preguntas con input(), como el cliente de la práctica L7: ciudad, filtros de limpieza, género, precio "
  "máximo, fecha y artista. Las respuestas ya no se usan dentro del programa, sino que viajan al servidor como "
  "parámetros de la petición. El cliente muestra y guarda la respuesta.", "El cliente (cliente.py)")
tabla(["Fuente", "Cómo se obtiene", "Qué aporta"],
      [["Conciertos.club", "Web scraping (requests + BeautifulSoup)", "Conciertos de salas pequeñas y medianas, con precio"],
       ["Ticketmaster", "API REST Discovery (JSON, con clave)", "Conciertos de gran formato"],
       ["Last.fm", "API REST artist.getInfo (JSON, con clave)", "Popularidad (oyentes) y tags de género de cada artista"],
       ["MusicBrainz", "API REST de búsqueda (JSON, sin clave)", "Identificador único del artista (MBID)"]],
      [3.2, 5.6, 7.2], "Fuentes de datos del proyecto")

H2("2.1. Flujo de los datos")
P("La figura 1 resume el recorrido de los datos desde que el usuario lanza una búsqueda hasta que ve el resultado. "
  "Todo lo que está dentro del recuadro azul se ejecuta en el servidor:")
figura(CAP / "flujo_datos.png", 16.5, "Flujo de los datos en ConcertFinder: del cliente a las fuentes y vuelta")
B(" el usuario lanza cliente.py y responde a sus preguntas. El cliente convierte las respuestas en un mensaje JSON y "
  "lo manda al servidor por un socket TCP.", "1. Petición →")
B(" el servidor lee la ciudad y los filtros de limpieza que se piden y llama a main.ejecutar(ciudad, filtros).",
  "2. Servidor →")
B(" el scraper descarga la agenda de la ciudad de Conciertos.club y el cliente de Ticketmaster pide sus eventos. Las "
  "respuestas originales se guardan en data/raw/. Los artistas de LAS DOS fuentes se buscan en Last.fm y MusicBrainz, "
  "que es lo que conecta el scraping con las APIs.", "3. Fase 1, adquisición →")
B(" las dos fuentes se pasan a una tabla con las mismas columnas y el mismo formato, se añaden los datos de los artistas, "
  "se aplican los filtros pedidos y se guarda la tabla limpia en data/processed/.", "4. Fase 2, limpieza →")
B(" de la tabla limpia, el servidor se queda con los conciertos que cumplen la búsqueda (género, precio, fecha, artista).",
  "5. Búsqueda →")
B(" el servidor manda un JSON con el informe de la limpieza y los conciertos encontrados, y cierra la conexión. El "
  "cliente lo muestra por pantalla y lo guarda en data/processed/respuesta_cliente.json.", "6. Respuesta →")

# ------------------------------------------------------------------ 3. Sockets
H1("3. Comunicación cliente/servidor con sockets")
H2("3.1. Por qué TCP")
P("En la práctica L7 usamos sockets UDP (cliente del factorial y ping) y en la L8 un servidor TCP. Para este proyecto "
  "elegimos TCP por dos motivos:")
B(" la respuesta con todos los conciertos de Valencia ocupa unas decenas de KB. Con UDP habría que partirla en "
  "datagramas y controlar a mano los que se pierden o llegan desordenados; TCP entrega un flujo de bytes fiable y en orden.",
  "La respuesta es grande:")
B(" el cliente necesita saber cuándo ha terminado de llegar la respuesta. Con TCP es sencillo: el servidor cierra la "
  "conexión al acabar y el cliente lo nota porque recv() devuelve b'' (vacío).", "Fin de mensaje:")
P("Igual que en la L8, cada petición usa su propia conexión: el cliente se conecta, manda la petición, recibe la "
  "respuesta y se cierra la conexión. El servidor vuelve a quedarse esperando en accept() al siguiente cliente.")

H2("3.2. Protocolo de mensajes")
P("Definimos un protocolo propio muy sencillo: un mensaje JSON en cada sentido, codificado en UTF-8. En la L8 las "
  "peticiones eran texto separado por ';' (ENVIAR;destino;mensaje). Aquí usamos JSON (como en la L4) porque los "
  "parámetros son opcionales y uno de ellos es una lista (los filtros), y porque la respuesta lleva una tabla entera.")
tabla(["Campo", "Tipo", "Obligatorio", "Para qué sirve"],
      [["ciudad", "texto", "no (Valencia)", "Ciudad que se descarga de Conciertos.club y Ticketmaster"],
       ["filtros", "lista", "no (todos)", "Filtros de limpieza: pasados, municipios, vip, repetidos, entre_fuentes"],
       ["genero", "texto", "no", "Texto que tiene que aparecer en los tags de Last.fm del artista"],
       ["precio_max", "número", "no", "Precio máximo en euros (se compara con la entrada más barata)"],
       ["fecha", "texto", "no", "Un día (2026-12-12) o un mes entero (2026-12)"],
       ["artista", "texto", "no", "Texto que tiene que aparecer en el nombre del artista"]],
      [2.4, 1.8, 2.6, 9.2], "Campos de la petición (cliente → servidor)", letra=9)
P("Ejemplo real de petición, cuando el usuario contesta «rock» al género, «20» al precio máximo y Enter al resto:")
codigo('{"ciudad": "Valencia", "filtros": ["pasados", "municipios", "vip", "repetidos", "entre_fuentes"],\n'
       ' "genero": "rock", "precio_max": 20.0}')
P("Y la respuesta (recortada a un concierto):")
codigo('{"estado": "OK", "ciudad": "Valencia",\n'
       ' "informe": [{"filtro": "Quitar conciertos ya pasados", "antes": 206, "despues": 206}, ...],\n'
       ' "limpios": 178,\n'
       ' "conciertos": [{"fuente": "conciertos_club", "artista": "LITTLE BARRIE", "fecha": "2026-12-08",\n'
       '                 "hora": "21:00", "sala": "16 Toneladas", "precio_min": 17.6, "precio_max": 20.0,\n'
       '                 "tags_lastfm": "british, indie, rock, ...", "oyentes": ..., ...}, ...]}')
P("Si algo va mal, la respuesta es {\"estado\": \"ERROR\", \"mensaje\": \"...\"} y el cliente muestra el mensaje.")

H2("3.3. El servidor")
P("El servidor sigue la estructura del servidor TCP de la práctica L8: crear el socket, enlazarlo al puerto, escuchar y "
  "atender peticiones en un bucle infinito. Este es el bucle principal de servidor.py, algo simplificado:")
codigo('''socket_servidor = socket(AF_INET, SOCK_STREAM)
socket_servidor.bind(('', PUERTO))          # PUERTO = 10000; '' = cualquier interfaz de red
socket_servidor.listen()

while True:
    (socket_conexion, direccion) = socket_servidor.accept()
    socket_conexion.settimeout(10)          # un cliente que no manda nada no bloquea el servidor
    try:
        recibido = socket_conexion.recv(4096).decode("utf-8")
        respuesta = responder(json.loads(recibido))
    except Exception as error:
        respuesta = {"estado": "ERROR", "mensaje": f"... ({type(error).__name__})"}
    socket_conexion.sendall(json.dumps(respuesta, ensure_ascii=False).encode("utf-8"))
    socket_conexion.close()''')
P("La función responder() es la que conecta los sockets con el resto del proyecto: comprueba la petición, ejecuta "
  "main.ejecutar(ciudad, filtros), que es el flujo de las entregas anteriores (adquisición + limpieza), y después "
  "buscar() se queda con los conciertos que cumplen la búsqueda. Por último convierte la tabla de pandas a JSON.")
P("Algunos detalles que añadimos respecto a la práctica:")
B(" se usa sendall() en lugar de send(), porque send() puede mandar solo una parte de un mensaje grande.", "sendall():")
B(" el socket de escucha tiene settimeout(1), de forma que accept() se despierta cada segundo. En Windows, si no, Ctrl+C "
  "no para el servidor mientras espera.", "settimeout() en accept():")
B(" cualquier error de una petición (JSON mal escrito, bytes que no son UTF-8, fallo de una fuente) se contesta con un "
  "mensaje de error y el servidor sigue funcionando. Solo se manda el tipo de error, nunca el texto completo, porque el "
  "error de requests incluye la url con la clave de la API.", "Errores:")
B(" la ciudad termina en una url y en el nombre de los ficheros de data/raw/, así que solo se aceptan letras, espacios "
  "y guiones (expresión regular). Así nadie puede mandar una ciudad como '../../fichero'.", "Ciudad validada:")

H2("3.4. El cliente")
P("En las entregas anteriores main.py preguntaba la ciudad y, después, cinco veces «¿aplicar este filtro? (s/n)», y "
  "usaba las respuestas en el mismo programa. Ahora las preguntas las hace el cliente, igual que el cliente de la L7 lee "
  "el número con input() y lo manda al servidor. Las respuestas no se usan en el cliente: se meten en la petición y "
  "viajan al servidor. Con Enter se salta cada pregunta. Los filtros se preguntan en una sola línea, pero antes se "
  "enseñan todos con lo que hace cada uno, para que el usuario vea qué se va a aplicar aunque deje los de por defecto:")
codigo('''Servidor (Enter = localhost, o la IP del ordenador del servidor):
Ciudad (Enter = Valencia):

Filtros de limpieza (por defecto se aplican todos):
  pasados        Quitar conciertos ya pasados
  municipios     Quitar conciertos de otros municipios
  vip            Quitar entradas VIP de Ticketmaster
  repetidos      Quitar repetidos dentro de cada fuente
  entre_fuentes  Quitar los de Ticketmaster que ya están en Conciertos.club
¿Cuáles aplicar? (Enter = todos, 'ninguno' o nombres separados por comas):
Se aplicarán: pasados, municipios, vip, repetidos, entre_fuentes

Búsqueda (Enter para no filtrar por ese campo):
  Género, en los tags de Last.fm (ej. rock, indie, jazz): rock
  Precio máximo en € (ej. 20): 20
  Día o mes (ej. 2026-12-12 o 2026-12):
  Artista (ej. melendi):''')
P("Si el precio no es un número, el cliente avisa y no lo manda (try/except ValueError). La comprobación de los "
  "nombres de los filtros la hace el servidor, que es quien los conoce (ver 4.4).")
P("La parte de comunicación del cliente es la de las transparencias de UD5, con una diferencia importante: la "
  "respuesta no cabe en un solo recv(4096), así que se lee en un bucle hasta que el servidor cierra la conexión:")
codigo('''socket_cliente = socket(AF_INET, SOCK_STREAM)
socket_cliente.connect((servidor, PUERTO))
socket_cliente.sendall(json.dumps(peticion, ensure_ascii=False).encode("utf-8"))

trozos = []
while True:
    trozo = socket_cliente.recv(4096)
    if not trozo:              # b'': el servidor ha cerrado, ya ha llegado toda la respuesta
        break
    trozos.append(trozo)
socket_cliente.close()
respuesta = json.loads(b"".join(trozos).decode("utf-8"))''')
P("Con un único recv(4096), como en la práctica, solo se leerían los primeros 4096 bytes de una respuesta de decenas "
  "de KB y json.loads() fallaría. TCP es un flujo de bytes y no respeta los «mensajes» de la aplicación: lo que se "
  "manda con un sendall() puede llegar en varios trozos. La petición, en cambio, ocupa unos 150 bytes y el servidor sí "
  "la lee con un solo recv(4096), como en la L8.")

H2("3.5. Secuencia de una petición")
P("La figura 2 muestra en orden las llamadas que hace cada programa durante una petición completa.")
figura(CAP / "secuencia_sockets.png", 14.5, "Secuencia de llamadas de socket en una petición")

# ------------------------------------------------------------------ 4. Funcionamiento
H1("4. Funcionamiento del proyecto")
H2("4.1. Cómo se usa")
P("Se necesitan dos terminales abiertas en la carpeta del proyecto (o dos ordenadores, indicando la IP del servidor):")
codigo('''Terminal 1:   python servidor.py
Terminal 2:   python cliente.py          (y se contestan las preguntas)''')
P("El usuario solo trata con el cliente. Todo lo demás lo encadena el servidor en cada petición, como muestra la tabla:")
tabla(["Módulo", "Qué hace", "Recibe", "Devuelve"],
      [["cliente.py", "Pregunta los parámetros, manda la petición y muestra la respuesta", "lo que escribe el usuario (input)", "pantalla + respuesta_cliente.json"],
       ["servidor.py", "Espera peticiones, ejecuta el flujo y aplica la búsqueda", "petición JSON (socket)", "respuesta JSON (socket)"],
       ["main.py", "ejecutar(): llama a los módulos de las fases 1 y 2 en orden", "ciudad y filtros", "tabla limpia + informe"],
       ["adquisicion/conciertosclub.py", "Descarga la agenda y lee los microdatos de cada concierto", "ciudad", "lista de conciertos"],
       ["adquisicion/ticketmaster.py", "Pide los conciertos a la API página a página", "ciudad", "lista de conciertos"],
       ["adquisicion/enriquecimiento.py", "Busca cada artista en Last.fm y MusicBrainz (con caché)", "artistas de las dos fuentes", "oyentes, tags y MBID"],
       ["limpieza/limpiar.py", "Une las fuentes, aplica los filtros y guarda", "conciertos + datos de artistas + filtros", "eventos_limpios.csv + informe"]],
      [3.6, 5.6, 3.4, 3.4], "Módulos del proyecto, en el orden en que intervienen", letra=8.5)

H2("4.2. Ejecución real")
P(f"Las figuras 3 y 4 son la salida real de una petición hecha el 07/12/2026. El servidor descarga {N_CC} conciertos de "
  f"Conciertos.club y {N_TM} de Ticketmaster y completa los datos de {N_ART} artistas: {N_ART - N_FALLOS} se leen de la "
  f"caché, por eso tarda unos 13 segundos, y {N_FALLOS} artistas nuevos se quedan sin datos porque Last.fm ya no acepta "
  f"nuestra clave (sección 7). Une las fuentes en {N_UNIDA} filas y, tras los filtros, se queda con {N_FINAL}. De esos, "
  f"{encontrados('salida_cliente_rock.txt')} son de rock y cuestan 20 € o menos, que es lo que recibe el cliente.")
figura(CAP / "ejecucion_servidor.png", 16, "Terminal 1: el servidor recibe la petición y ejecuta las fases 1 y 2")
figura(CAP / "ejecucion_cliente.png", 16, "Terminal 2: el cliente manda la búsqueda y muestra la respuesta")

H2("4.3. Búsquedas de ejemplo")
P("Para comprobar que los parámetros llegan de verdad al servidor y cambian el resultado, hicimos varias peticiones "
  "seguidas sin reiniciar el servidor:")
tabla(["Respuestas en el cliente", "Conciertos limpios", "Encontrados", "Qué se comprueba"],
      [["Enter a todo", N_FINAL, encontrados("salida_cliente_defecto.txt"), "Valores por defecto: Valencia y todos los filtros"],
       ["género: rock · precio: 20", N_FINAL, encontrados("salida_cliente_rock.txt"), "Búsqueda por tags de Last.fm y precio"],
       ["fecha: 2026-12-12", N_FINAL, encontrados("salida_cliente_fecha.txt"), "Búsqueda por día"],
       ["filtros: ninguno · fecha: 2026-12-12", N_UNIDA, encontrados("salida_cliente_sinfiltros.txt"),
        "Sin limpiar salen 2 conciertos más ese día (FURIOSA PAT y 31 Fam) que la limpieza quita"]],
      [5, 2.6, 2.2, 6.2], "Peticiones de prueba y número de conciertos devueltos", letra=8.5)

H2("4.4. Errores controlados")
P("También probamos qué pasa cuando algo va mal. En todos los casos el servidor contesta con un error y sigue atendiendo "
  "peticiones; la figura 5 muestra dos de ellos desde el cliente.")
tabla(["Situación", "Qué pasa"],
      [["El cliente se lanza con el servidor apagado", "connect() lanza ConnectionRefusedError y el cliente avisa de que hay que lanzar el servidor"],
       ["Filtro que no existe (se contesta «pasados, festivos»)", "El servidor responde con los nombres de filtro posibles"],
       ["Precio que no es un número («veinte»)", "El cliente avisa y manda la petición sin precio máximo"],
       ["Mensaje que no es JSON (probado con un socket a mano)", "ERROR (JSONDecodeError); el servidor sigue funcionando"],
       ["Bytes que no son UTF-8", "ERROR (UnicodeDecodeError); el servidor sigue funcionando"],
       ["Ciudad con caracteres raros ('../../etc')", "ERROR: ciudad no válida"],
       ["Un cliente se conecta y no manda nada", "A los 10 s se corta esa conexión (TimeoutError) y el servidor vuelve a accept()"]],
      [6.5, 9.5], "Pruebas de errores", letra=8.5)
figura(CAP / "cliente_errores.png", 16, "Errores controlados vistos desde el cliente")

# ------------------------------------------------------------------ 5. Fases anteriores
H1("5. Adquisición y limpieza (resumen de las fases 1 y 2)")
P("Estas dos fases están explicadas en detalle en el Entregable III; aquí recordamos lo principal, porque es lo que "
  "ejecuta el servidor en cada petición.")
B(" de Conciertos.club se leen los microdatos schema.org de cada concierto (<meta itemprop=…>); Ticketmaster necesita "
  "locale=* para devolver todos los eventos; MusicBrainz solo admite una petición por segundo, así que guardamos los "
  "artistas en una caché (data/raw/cache_artistas.json). La primera petición para una ciudad nueva tarda unos 15 minutos; "
  "las siguientes, segundos.", "Adquisición:")
B(" unir() pasa las dos fuentes a una tabla con las mismas columnas (fecha AAAA-MM-DD, hora HH:MM, municipio, precio "
  "mínimo y máximo en euros) y les añade los tags de Last.fm, los oyentes y el MBID. La fecha real de los conciertos con "
  "varias fechas se saca del número POSIX del final de la url.", "Normalización:")
B(" cinco filtros opcionales que ahora se eligen en el cliente y viajan en el campo filtros. Cada uno anota cuántas filas había "
  "antes y después (tabla 7 y figura 6).", "Filtros:")
tabla(["Filtro (nombre en la petición)", "Antes", "Después"],
      [[f"{f} ({n})", a, d] for (f, a, d), n in zip(informe[["filtro", "antes", "despues"]].values.tolist(),
                                                     ["pasados", "municipios", "vip", "repetidos", "entre_fuentes"])],
      [11, 2, 2], "Filtros de limpieza en la ejecución del 07/12/2026", letra=9)
figura(CAP / "filtros.png", 14, "Conciertos que quita cada filtro (07/12/2026)")
P(f"Resultado: {N_FINAL} conciertos de Valencia de hoy en adelante, {POR_FUENTE.get('conciertos_club', 0)} de "
  f"Conciertos.club y {POR_FUENTE.get('ticketmaster', 0)} de Ticketmaster. {N_PRECIO} ({pct(N_PRECIO, N_FINAL)}) "
  f"tienen precio y {N_TAGS} ({pct(N_TAGS, N_FINAL)}) tienen tags de Last.fm, que son los que se pueden buscar por género.")

# ------------------------------------------------------------------ 6. Decisiones
H1("6. Decisiones y cambios respecto al plan")
B(" en el plan inicial la fase 3 era guardar los datos en SQLite. Lo hemos quitado: no se ha visto en la asignatura y, "
  "con unos 200 conciertos por ciudad, la tabla de pandas y el CSV de data/processed/ son suficientes para responder "
  "las búsquedas.", "Sin base de datos:")
B(" el plan también hablaba de una API con Flask (práctica L5). La entrega pide sockets, así que el servidor es un "
  "servidor TCP como el de la L8.", "Sockets en lugar de Flask:")
B(" el servidor ejecuta el flujo entero en cada petición, así que los datos siempre están al día. El precio es el tiempo: "
  "unos 13 s con la caché llena.", "Datos frescos en cada petición:")
B(" el servidor atiende las peticiones de una en una, como el de la práctica. Si llegan dos a la vez, la segunda espera "
  "a que termine la primera.", "Un cliente cada vez:")
B(" las preguntas al usuario salen del flujo (main.py) y pasan al cliente, como en las prácticas L7 y UD5: el cliente "
  "pregunta y manda lo que se contesta; el servidor solo recibe parámetros.", "Las preguntas, en el cliente:")

H2("6.1. Herramientas y de dónde salen")
tabla(["Herramienta", "Para qué", "Dónde se vio"],
      [["socket (AF_INET, SOCK_STREAM)", "Cliente y servidor TCP", "UD5 (programación de sockets), L7, L8"],
       ["settimeout()", "No bloquear el servidor", "L7 (cliente ping UDP)"],
       ["json (dumps, loads)", "Mensajes de la petición y la respuesta", "L4"],
       ["requests, BeautifulSoup", "APIs y scraping (fase 1)", "UD2, L2–L4"],
       ["input()", "Preguntas del cliente", "L7 y UD5 (cliente UDP/TCP)"],
       ["pandas, re, unicodedata", "Limpieza (fase 2) y búsqueda", "UD3, L6"]],
      [4.6, 5.4, 6], "Herramientas usadas en esta entrega", letra=9)

# ------------------------------------------------------------------ 7. Estado
H1("7. Estado y mejoras posibles")
B(" adquisición, limpieza y cliente/servidor con sockets, ejecutados como un único flujo que empieza en el cliente.", "Hecho:")
B(" atender varios clientes a la vez (un hilo por conexión); que el servidor guarde la última tabla limpia y solo "
  "vuelva a descargar si han pasado unas horas; añadir un panel con gráficas de los resultados.", "Mejoras posibles:")
B(" al preparar esta entrega, Last.fm ha dejado de aceptar nuestra clave: ahora responde con el error 33 («Pro Required»), "
  "porque exige que el dueño de la clave tenga una suscripción de pago. El proyecto sigue funcionando con la caché "
  f"(data/raw/cache_artistas.json, {N_CACHE} artistas guardados, {N_CACHE_TAGS} con tags), que cubre los artistas de "
  f"Valencia. Los artistas nuevos (hoy, {N_FALLOS}) se quedan sin oyentes, tags ni MBID: el código pasa al siguiente "
  "artista en cuanto falla Last.fm y no llega a consultar MusicBrainz. No hay que quitar la clave del .env: sin "
  "clave, el módulo no lee tampoco la caché.", "Last.fm:")
B(" los conciertos del ciclo 'Candlelight' tienen como artista el nombre del ciclo; muchos artistas pequeños no tienen "
  "tags en Last.fm, y por eso no salen en las búsquedas por género.", "Límites conocidos:")

# ------------------------------------------------------------------ 8. Uso de IA
H1("8. Uso de IA")
P("Hemos usado Claude Opus 5.5 (Anthropic), a través de Claude Code, en estas tareas:")
B(" adaptar main.py para que reciba la ciudad y los filtros como parámetros en lugar de preguntarlos, y escribir "
  "servidor.py (a partir del servidor de la práctica L8) y cliente.py (a partir del cliente de la L7 y de UD5).", "Código:")
B(" revisar los casos de error del servidor (bytes no UTF-8, cliente que no manda nada, ciudad con caracteres raros) y "
  "probar las peticiones de la sección 4.", "Pruebas:")
B(" generar las figuras y redactar este documento y las transparencias a partir de los datos reales de la ejecución.",
  "Documentación:")
P("Todo el código generado con IA está marcado en los ficheros entre los comentarios # INICIO BLOQUE GENERADO CON IA y "
  "# FIN BLOQUE GENERADO CON IA, y el grupo lo ha revisado.")

# ------------------------------------------------------------------ 9. Referencias
H1("9. Referencias")
for t in ["Repositorio del proyecto: https://github.com/hectorsanuni/ATD-CCLH",
          "Material de la asignatura ATD: prácticas L7 y L8 (programación de sockets I y II) y tema UD5 (protocolos de extremo a extremo)",
          "J. F. Kurose, K. W. Ross. Computer Networking: A Top-Down Approach, 7.ª ed., capítulo 2 (programación de sockets)",
          "Documentación de Python, módulo socket: https://docs.python.org/3/library/socket.html",
          "Conciertos.club, agenda de Valencia: https://conciertos.club/valencia",
          "Ticketmaster Discovery API: https://developer.ticketmaster.com/products-and-docs/apis/discovery-api/v2/",
          "Last.fm API: https://www.last.fm/api · MusicBrainz API: https://musicbrainz.org/doc/MusicBrainz_API"]:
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
