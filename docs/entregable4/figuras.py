"""Figuras del Entregable 4 (documento y transparencias), hechas con datos de una ejecución real.

Lee las salidas guardadas en docs/entregable4/capturas/ (servidor y cliente) y data/processed/.
Uso (desde la carpeta del proyecto):  python docs/entregable4/figuras.py
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
CAP = AQUI / "capturas"
AZUL = "#1F3A5F"
VERDE = "#2E7D4F"
NARANJA = "#B3541E"


def caja(ax, x, y, w, h, titulo, texto, color, borde=AZUL, tit=10, txt=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.5", fc=color, ec=borde, lw=1.2))
    ax.text(x + w / 2, y + h - 2.0, titulo, ha="center", va="top", fontsize=tit, weight="bold", color=borde)
    if texto:
        ax.text(x + w / 2, y + h - 5.6, texto, ha="center", va="top", fontsize=txt, color="#222", linespacing=1.35)


def flecha(ax, x1, y1, x2, y2, texto="", color="#555", dy=1.2, lw=1.3, estilo="-|>"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=estilo, color=color, lw=lw, mutation_scale=14))
    if texto:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + dy, texto, ha="center", fontsize=7.5, color=color, style="italic")


def figura_flujo(ruta):
    """Flujo completo: cliente -> (TCP) -> servidor -> fase 1 -> fase 2 -> búsqueda -> (TCP) -> cliente."""
    fig, ax = plt.subplots(figsize=(13, 7), dpi=200)
    ax.set_xlim(0, 120); ax.set_ylim(0, 66); ax.axis("off")

    # Cliente y red
    caja(ax, 1, 34, 22, 26, "cliente.py", "python cliente.py\npregunta con input():\nciudad, filtros,\ngénero=rock,\nprecio máximo=20…\n\nVe los conciertos\ny se guardan en\nrespuesta_cliente.json",
         "#EAF5EC", VERDE)
    ax.add_patch(FancyBboxPatch((26, 34), 14, 26, boxstyle="round,pad=0.3,rounding_size=1.5", fc="#FFF6EE", ec=NARANJA, lw=1, ls="--"))
    ax.text(33, 58.5, "Red (TCP)", ha="center", va="top", fontsize=9.5, weight="bold", color=NARANJA)
    ax.text(33, 55, "puerto 10000", ha="center", va="top", fontsize=8, color=NARANJA)
    flecha(ax, 23.5, 50, 44.6, 50, "1. petición JSON", NARANJA)
    flecha(ax, 44.6, 42, 23.5, 42, "6. respuesta JSON", NARANJA)

    # Servidor (marco)
    ax.add_patch(FancyBboxPatch((43, 1), 76.5, 63, boxstyle="round,pad=0.3,rounding_size=2", fc="#F7F9FC", ec=AZUL, lw=1.4))
    ax.text(81, 63, "servidor.py", ha="center", va="top", fontsize=11, weight="bold", color=AZUL)
    ax.text(91, 59.2, "main.ejecutar(ciudad, filtros)", ha="center", va="top", fontsize=9, weight="bold", color="#555", family="monospace")
    caja(ax, 45, 38, 15, 16, "responder()", "lee la ciudad\ny los filtros\nde la petición", "#FFFFFF", tit=9.5)
    caja(ax, 45, 4, 15, 15, "buscar()", "género, precio\nmáximo, fecha,\nartista", "#FFFFFF", tit=9.5)

    # Fase 1 (marco discontinuo con sus tres módulos)
    ax.add_patch(FancyBboxPatch((63.5, 18.5), 27.5, 37, boxstyle="round,pad=0.3,rounding_size=1.5", fc="none", ec="#888", lw=1, ls="--"))
    ax.text(77.25, 55, "2. FASE 1 · Adquisición", ha="center", va="top", fontsize=9, weight="bold", color="#555")
    caja(ax, 65, 38, 11.5, 13, "conciertosclub", "scraping\nBeautifulSoup", "#EEF3F9", tit=8.5, txt=7.5)
    caja(ax, 78.5, 38, 11.5, 13, "ticketmaster", "API REST\nrequests", "#EEF3F9", tit=8.5, txt=7.5)
    caja(ax, 65, 20, 25, 10.5, "enriquecimiento", "Last.fm + MusicBrainz\noyentes, tags, MBID (caché)", "#EEF3F9", tit=8.5, txt=7.5)
    flecha(ax, 70.75, 37.6, 70.75, 31); flecha(ax, 84.25, 37.6, 84.25, 31)
    ax.text(77.5, 34, "artistas de\nlas dos fuentes", ha="center", va="center", fontsize=7, color="#555", style="italic")

    # Fase 2
    caja(ax, 96, 18.5, 22, 37, "3. FASE 2 · limpiar.py", "unir(): una tabla\ncon el mismo formato\n\nfiltros pedidos\npor el cliente:\npasados, municipios,\nVIP, repetidos,\nentre fuentes\n\nguardar() en\ndata/processed/", "#EEF3F9", tit=9)

    flecha(ax, 60.4, 47, 63.6, 47, "ciudad", dy=1.0)
    flecha(ax, 91.4, 37, 95.6, 37)
    ax.text(93.5, 33.5, "conciertos +\nartistas", ha="center", va="top", fontsize=7, color="#555", style="italic")
    # limpiar -> buscar, por debajo de la fase 1
    ax.plot([107, 107, 62], [18.2, 10, 10], color="#555", lw=1.3)
    flecha(ax, 62, 10, 60.4, 10)
    ax.text(84, 11, "4. tabla limpia", ha="center", fontsize=7.5, color="#555", style="italic")
    flecha(ax, 52.5, 19.4, 52.5, 37.6)
    ax.text(53.5, 28.5, "5. conciertos\nencontrados", ha="left", va="center", fontsize=7.5, color="#555", style="italic")
    ax.text(77.25, 15.5, "crudos de cada fuente → data/raw/", ha="center", fontsize=7, color="#777")
    fig.savefig(ruta, bbox_inches="tight", facecolor="white"); plt.close(fig)


def figura_secuencia(ruta):
    """Diagrama de secuencia de los sockets: qué llamada hace cada lado y en qué orden."""
    fig, ax = plt.subplots(figsize=(10, 7.4), dpi=200)
    ax.set_xlim(0, 100); ax.set_ylim(0, 76); ax.axis("off")
    xc, xs = 22, 78
    for x, nombre, color in ((xc, "cliente.py", VERDE), (xs, "servidor.py", AZUL)):
        ax.add_patch(FancyBboxPatch((x - 11, 70), 22, 5, boxstyle="round,pad=0.3,rounding_size=1", fc="white", ec=color, lw=1.4))
        ax.text(x, 72.5, nombre, ha="center", va="center", fontsize=11, weight="bold", color=color)
        ax.plot([x, x], [2, 69.5], color=color, lw=1, ls=(0, (4, 3)))

    def nota(x, y, texto, color, lado):
        ha = "right" if lado == "izq" else "left"
        ax.text(x + (-2 if lado == "izq" else 2), y, texto, ha=ha, va="center", fontsize=8.5, color="#222", family="monospace",
                bbox=dict(boxstyle="round,pad=0.3", fc="#F7F9FC", ec=color, lw=0.8))

    nota(xs, 65, "socket(AF_INET, SOCK_STREAM)\nbind(('', 10000))\nlisten()", AZUL, "der")
    nota(xs, 57.5, "accept()   ← se queda esperando", AZUL, "der")
    nota(xc, 52, "socket(AF_INET, SOCK_STREAM)\nconnect((servidor, 10000))", VERDE, "izq")
    flecha(ax, xc, 49.5, xs, 49.5, "establecer conexión (3 mensajes TCP)", NARANJA, dy=1.0)
    flecha(ax, xs, 47.5, xc, 47.5, "", NARANJA)
    nota(xc, 42, "sendall(petición JSON)", VERDE, "izq")
    flecha(ax, xc, 40, xs, 40, '{"ciudad": "Valencia", "genero": "rock", "precio_max": 20, ...}', NARANJA, dy=1.0)
    nota(xs, 36, "recv(4096) → json.loads()", AZUL, "der")
    nota(xs, 29.5, "main.ejecutar(ciudad, filtros)\n  scraping + APIs + limpieza\nbuscar(): género, precio…", AZUL, "der")
    nota(xc, 33, "recv(4096) en bucle\n(espera la respuesta)", VERDE, "izq")
    nota(xs, 22, "sendall(respuesta JSON)", AZUL, "der")
    flecha(ax, xs, 20, xc, 20, '{"estado": "OK", "informe": [...], "conciertos": [...]}  · varios trozos', NARANJA, dy=1.0)
    nota(xs, 14, "close()  → vuelve a accept()", AZUL, "der")
    flecha(ax, xs, 11.5, xc, 11.5, "fin de la conexión", NARANJA, dy=1.0)
    nota(xc, 6, "recv() == b''  → json.loads()\nmostrar() · close()", VERDE, "izq")
    fig.savefig(ruta, bbox_inches="tight", facecolor="white"); plt.close(fig)


def figura_consola(ruta, lineas, titulo):
    """Dibuja una salida real como una ventana de terminal."""
    fuente = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 26)
    fuente_tit = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
    alto_linea, margen, barra = 34, 28, 40
    ancho = max(max(fuente.getlength(l) for l in lineas) + 2 * margen, 900)
    img = Image.new("RGB", (int(ancho), alto_linea * len(lineas) + 2 * margen + barra), "#0C0C0C")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, img.width, barra], fill="#2B2B2B")
    d.text((16, 7), titulo, font=fuente_tit, fill="#DDDDDD")
    for k, l in enumerate(lineas):
        color = "#F2F2F2"
        if l.startswith("=====") or l.startswith("PS "):
            color = "#61D6D6"
        elif l.startswith(">>>") or l.startswith("Enviando"):
            color = "#F9F1A5"
        elif l.startswith("<<<") or "cumplen la búsqueda" in l:
            color = "#8FE388"
        elif "error" in l.lower() or l.startswith("No hay ningún"):
            color = "#FF8C8C"
        d.text((margen, barra + margen + k * alto_linea), l, font=fuente, fill=color)
    img.save(ruta)


def leer(nombre):
    return (CAP / nombre).read_text(encoding="utf-8").rstrip("\n").split("\n")


def figura_filtros(ruta, informe):
    quitados = informe["antes"] - informe["despues"]
    fig, ax = plt.subplots(figsize=(8, 3.2), dpi=200)
    y = list(range(len(informe)))[::-1]
    ax.barh(y, quitados, color=AZUL, height=0.55)
    ax.set_yticks(y); ax.set_yticklabels(informe["filtro"], fontsize=8.5)
    for yy, v in zip(y, quitados):
        ax.text(v + 0.2, yy, str(v), va="center", fontsize=8.5, color="#333")
    ax.set_xlabel("Conciertos quitados", fontsize=8.5, color="#333")
    ax.tick_params(axis="x", labelsize=8, colors="#555")
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#999"); ax.spines["bottom"].set_color("#999")
    ax.set_xlim(0, max(quitados) * 1.15 + 1)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    figura_flujo(CAP / "flujo_datos.png")
    figura_secuencia(CAP / "secuencia_sockets.png")

    servidor = leer("salida_servidor.txt")
    fin = next(k for k, l in enumerate(servidor) if l.startswith("<<<"))   # solo la primera petición
    figura_consola(CAP / "ejecucion_servidor.png", ["PS C:\\...\\ATD-CCLH> python servidor.py"] + servidor[:fin + 1],
                   "Terminal 1 · servidor")
    figura_consola(CAP / "ejecucion_cliente.png",
                   ["PS C:\\...\\ATD-CCLH> python cliente.py"] + leer("salida_cliente_rock.txt"),
                   "Terminal 2 · cliente")
    # Versión corta para las transparencias: lo que contesta el usuario y el resultado
    rock = leer("salida_cliente_rock.txt")
    inicio = next(k for k, l in enumerate(rock) if "cumplen la búsqueda" in l)
    figura_consola(CAP / "ejecucion_cliente_corta.png",
                   ["PS C:\\...\\ATD-CCLH> python cliente.py"]
                   + [l for l in rock if l.startswith("  Género") or l.startswith("  Precio")] + ["  (Enter al resto)", ""]
                   + rock[inicio:inicio + 10], "Terminal 2 · cliente")
    # Errores: solo las líneas que importan de cada ejecución (el resto de preguntas se contestaron con Enter)
    error = leer("salida_cliente_error.txt")
    sin_servidor = leer("salida_cliente_sinservidor.txt")
    errores = (["PS C:\\...\\ATD-CCLH> python cliente.py"]
               + [l for l in error if l.startswith("¿Cuáles") or l.startswith("Se aplicarán") or "ha respondido" in l]
               + ["", "PS C:\\...\\ATD-CCLH> python cliente.py        (con el servidor apagado)"]
               + [l for l in sin_servidor if l.startswith("  Género") or l.startswith("No hay ningún")])
    figura_consola(CAP / "cliente_errores.png", errores, "Terminal 2 · cliente: errores controlados")
    figura_filtros(CAP / "filtros.png", pd.read_csv(RAIZ / "data/processed/informe_filtros.csv"))
    print("Figuras generadas en", CAP)
# FIN BLOQUE GENERADO CON IA
