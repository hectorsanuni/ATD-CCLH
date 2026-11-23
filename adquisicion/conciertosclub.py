"""Fuente 1: web scraping de la agenda de Conciertos.club.

Herramientas de clase: requests (L1) y BeautifulSoup con find, find_all y get_text (L2).
Este módulo solo EXTRAE los datos tal cual vienen; se limpian en la fase 2.
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import os
from datetime import datetime

import requests
from bs4 import BeautifulSoup

URL = "https://conciertos.club/"
HEADERS = {"User-Agent": "Mozilla/5.0 (proyecto academico ATD, UPV)"}


def leer_meta(bloque, propiedad):
    """Devuelve el valor de <meta itemprop="propiedad" content="..."> o None si no existe."""
    if bloque is None:
        return None
    etiqueta = bloque.find("meta", itemprop=propiedad)
    if etiqueta is None:
        return None
    return etiqueta.get("content")


def leer_texto(bloque, etiqueta, clase):
    """Devuelve el texto visible de <etiqueta class="clase"> o None si no existe."""
    elemento = bloque.find(etiqueta, class_=clase)
    if elemento is None:
        return None
    return elemento.get_text(strip=True)


def obtener(ciudad):
    """Descarga la agenda de la ciudad y devuelve una lista de eventos (diccionarios)."""
    url = URL + ciudad.lower()

    # 1. Descargar la página (con control de errores, como getTitle en la L2)
    try:
        respuesta = requests.get(url, headers=HEADERS, timeout=30)
        respuesta.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"No se ha podido descargar {url}: {e}")
        return []

    # 2. Guardar el HTML original en data/raw, con la fecha y hora en el nombre
    os.makedirs("data/raw", exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d_%H%M")
    with open(f"data/raw/conciertosclub_{ciudad.lower()}_{fecha}.html", "w", encoding="utf-8") as f:
        f.write(respuesta.text)

    # 3. Recorrer los conciertos. La web marca cada uno con itemtype="http://schema.org/MusicEvent"
    #    y guarda sus datos en etiquetas <meta itemprop="..." content="...">
    soup = BeautifulSoup(respuesta.text, "html.parser")
    eventos = []
    for concierto in soup.find_all(itemtype="http://schema.org/MusicEvent"):
        lugar = concierto.find(itemprop="location")
        direccion = concierto.find(itemprop="address")
        eventos.append({
            "fuente": "conciertos_club",
            "artista": leer_meta(concierto, "name"),
            "fecha": leer_meta(concierto, "startDate"),
            "sala": leer_meta(lugar, "name"),
            "ciudad": leer_meta(direccion, "addressLocality"),
            "estilo": leer_texto(concierto, "span", "estilo"),
            "precio": leer_texto(concierto, "span", "precio_wrap"),
            "url": leer_meta(concierto, "url"),
        })

    print(f"Conciertos.club: {len(eventos)} eventos")
    return eventos


# Para probar este módulo solo: python adquisicion/conciertosclub.py
if __name__ == "__main__":
    for evento in obtener("valencia")[:5]:
        print(evento)
# FIN BLOQUE GENERADO CON IA
