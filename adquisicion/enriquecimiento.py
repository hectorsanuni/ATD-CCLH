"""Fuente 3: datos de los artistas en Last.fm y MusicBrainz.

Recibe los artistas de las DOS fuentes de conciertos (Conciertos.club y Ticketmaster):
este paso es el que conecta el scraping con las APIs. Para cada artista busca:
  - Last.fm: número de oyentes (popularidad) y tags (géneros).
  - MusicBrainz: MBID, el identificador único del artista.

Herramientas de clase: APIs REST con respuesta en JSON (L4).
Las respuestas se guardan en una caché (data/raw/cache_artistas.json) para no repetir
consultas: MusicBrainz solo permite 1 petición por segundo y la primera vez tarda varios minutos.
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import json
import os
import time

import requests

LASTFM_URL = "https://ws.audioscrobbler.com/2.0/"
MUSICBRAINZ_URL = "https://musicbrainz.org/ws/2/artist/"
HEADERS = {"User-Agent": "ConcertFinder/1.0 (proyecto academico ATD, UPV)"}  # MusicBrainz exige identificarse
CACHE = "data/raw/cache_artistas.json"


def buscar_lastfm(nombre, clave):
    """Devuelve (oyentes, tags) del artista en Last.fm, o (None, []) si no lo conoce."""
    parametros = {"method": "artist.getinfo", "artist": nombre, "api_key": clave,
                  "format": "json", "autocorrect": 1}
    respuesta = requests.get(LASTFM_URL, params=parametros, headers=HEADERS, timeout=30)
    datos = respuesta.json()
    if datos.get("error") == 6:          # error 6 de Last.fm = artista no encontrado
        return None, []
    artista = datos["artist"]
    oyentes = int(artista["stats"]["listeners"])
    tags = [tag["name"] for tag in artista["tags"]["tag"]]
    return oyentes, tags


def buscar_musicbrainz(nombre):
    """Devuelve el MBID del artista, o None si MusicBrainz no lo encuentra con seguridad."""
    parametros = {"query": f'artist:"{nombre}"', "fmt": "json", "limit": 1}
    # MusicBrainz responde a menudo 503 ("servidor ocupado"): esperamos 2 s y repetimos (hasta 3 veces)
    for intento in range(3):
        respuesta = requests.get(MUSICBRAINZ_URL, params=parametros, headers=HEADERS, timeout=30)
        if respuesta.status_code != 503:
            break
        time.sleep(2)
    respuesta.raise_for_status()
    resultados = respuesta.json()["artists"]
    # MusicBrainz puntúa cada resultado de 0 a 100: solo aceptamos coincidencias casi exactas
    if resultados and resultados[0]["score"] >= 90:
        return resultados[0]["id"]
    return None


def obtener(artistas):
    """Devuelve {artista: {"oyentes", "tags", "mbid"}} para la lista de artistas recibida."""
    clave = os.getenv("LASTFM_API_KEY")
    if not clave:
        print("Last.fm: falta LASTFM_API_KEY en el fichero .env")
        return {}

    # 1. Cargar la caché de ejecuciones anteriores (si existe)
    cache = {}
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)

    # 2. Consultar solo los artistas que no estén ya en la caché
    nuevos = 0
    fallos = 0
    for artista in artistas:
        if artista in cache:
            continue
        nombre = artista.split(" + ")[0]   # carteles con varios grupos ("A + B"): se busca el primero
        try:
            oyentes, tags = buscar_lastfm(nombre, clave)
            time.sleep(0.25)
            mbid = buscar_musicbrainz(nombre)
            time.sleep(1.1)                # MusicBrainz: máximo 1 petición por segundo
        except (requests.exceptions.RequestException, KeyError):
            # No se imprime el error completo porque puede incluir la URL con la clave.
            # El artista no se guarda en la caché, así que se volverá a intentar la próxima vez.
            fallos += 1
            continue

        cache[artista] = {"oyentes": oyentes, "tags": tags, "mbid": mbid}
        nuevos += 1
        # Se guarda la caché después de cada artista, por si se corta la ejecución
        os.makedirs("data/raw", exist_ok=True)
        with open(CACHE, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
        if nuevos % 20 == 0:
            print(f"  ... {nuevos} artistas consultados")

    print(f"Last.fm + MusicBrainz: {len(artistas)} artistas "
          f"({nuevos} consultados ahora, {fallos} fallos, el resto ya estaban en la caché)")

    # 3. Devolver solo los artistas pedidos que tenemos
    resultado = {}
    for artista in artistas:
        if artista in cache:
            resultado[artista] = cache[artista]
    return resultado


# Para probar este módulo solo: python adquisicion/enriquecimiento.py
if __name__ == "__main__":
    print(obtener(["Bunbury", "Estopa", "Grupoquenoexiste xyz123"]))
# FIN BLOQUE GENERADO CON IA
