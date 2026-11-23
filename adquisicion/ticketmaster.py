"""Fuente 2: API Discovery de Ticketmaster (conciertos grandes).

Herramientas de clase: API REST con clave en los parámetros y respuesta en JSON (L4).
Este módulo solo EXTRAE los datos tal cual vienen; se limpian en la fase 2.
La clave se lee de la variable de entorno TICKETMASTER_API_KEY (fichero .env).
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import json
import os
import time
from datetime import datetime

import requests

URL = "https://app.ticketmaster.com/discovery/v2/events.json"


def convertir(evento):
    """Pasa un evento del JSON de Ticketmaster a un diccionario sencillo.

    Se usa .get(clave, valor_por_defecto) para que no falle si falta algún dato.
    """
    inicio = evento["dates"]["start"]
    embebido = evento.get("_embedded", {})
    sala = embebido.get("venues", [{}])[0]
    artistas = embebido.get("attractions", [])
    clasificacion = evento.get("classifications", [{}])[0]
    precio = evento.get("priceRanges", [{}])[0]

    return {
        "fuente": "ticketmaster",
        "artista": artistas[0]["name"] if artistas else evento["name"],
        "titulo": evento["name"],
        "fecha": inicio.get("localDate"),     # '2026-12-07'
        "hora": inicio.get("localTime"),      # '20:30:00' (hora local de la sala)
        "sala": sala.get("name"),
        "ciudad": sala.get("city", {}).get("name"),
        "genero": clasificacion.get("genre", {}).get("name"),
        "precio_min": precio.get("min"),
        "precio_max": precio.get("max"),
        "url": evento.get("url"),
    }


def obtener(ciudad):
    """Pide a la API todos los conciertos de la ciudad, página a página."""
    clave = os.getenv("TICKETMASTER_API_KEY")
    if not clave:
        print("Ticketmaster: falta TICKETMASTER_API_KEY en el fichero .env")
        return []

    os.makedirs("data/raw", exist_ok=True)
    fecha = datetime.now().strftime("%Y%m%d_%H%M")
    eventos = []
    pagina = 0
    total_paginas = 1

    while pagina < total_paginas:
        parametros = {
            "apikey": clave,
            "city": ciudad,
            "countryCode": "ES",
            "classificationName": "music",
            "locale": "*",      # sin esto la API solo devuelve los eventos publicados en inglés
            "size": 100,        # eventos por página (el máximo)
            "page": pagina,
        }
        try:
            respuesta = requests.get(URL, params=parametros, timeout=30)
            respuesta.raise_for_status()
        except requests.exceptions.HTTPError:
            # No se imprime el error completo porque incluye la URL con la clave
            print(f"Ticketmaster: error HTTP {respuesta.status_code} en la página {pagina}")
            break
        except requests.exceptions.RequestException:
            print(f"Ticketmaster: no se ha podido conectar (página {pagina})")
            break

        datos = respuesta.json()

        # Guardar la respuesta original en data/raw (la respuesta no incluye la clave)
        with open(f"data/raw/ticketmaster_{ciudad.lower()}_p{pagina}_{fecha}.json", "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)

        # Si no hay eventos, la respuesta no trae "_embedded"
        for evento in datos.get("_embedded", {}).get("events", []):
            eventos.append(convertir(evento))

        total_paginas = datos["page"]["totalPages"]
        pagina += 1
        time.sleep(0.25)    # la API permite como máximo 5 peticiones por segundo

    print(f"Ticketmaster: {len(eventos)} eventos")
    return eventos


# Para probar este módulo solo: python adquisicion/ticketmaster.py
# (la terminal de VS Code carga el .env; ver .vscode/settings.json)
if __name__ == "__main__":
    for evento in obtener("Valencia")[:5]:
        print(evento)
# FIN BLOQUE GENERADO CON IA
