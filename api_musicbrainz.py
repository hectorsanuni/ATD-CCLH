
# INICIO BLOQUE GENERADO CON IA

import requests
import json
import time
from datetime import datetime, timezone
from difflib import SequenceMatcher

# URL de la API REST de MusicBrainz
URL = "https://musicbrainz.org/ws/2/artist/"

# Sustituye el correo por uno de contacto del proyecto
HEADERS = {
    "User-Agent": "ConcertFinder/1.0 (cbongod@upv.es)",
    "Accept": "application/json"
}



def buscar_artista(nombre):
    """Busca un artista en MusicBrainz y reintenta si hay errores."""

    parametros = {
        "query": f'artist:"{nombre}"',
        "fmt": "json",
        "limit": 5
    }

    for intento in range(3):
        try:
            respuesta = requests.get(
                URL,
                headers=HEADERS,
                params=parametros,
                timeout=15
            )

            if respuesta.status_code in (429, 500, 502, 503, 504):
                print(f"Servidor ocupado. Reintento {intento + 1}/3")
                time.sleep(3 * (intento + 1))
                continue

            respuesta.raise_for_status()
            datos = respuesta.json()
            artistas = datos.get("artists", [])

            if not artistas:
                return {
                    "artista_original": nombre,
                    "mbid": None,
                    "nombre_canonico": None,
                    "score": None,
                    "estado": "no_encontrado"
                }

            def similitud(artista):
                return SequenceMatcher(
                    None,
                    nombre.casefold(),
                    artista.get("name", "").casefold()
                ).ratio()

            mejor = max(artistas, key=similitud)
            score = mejor.get("score", 0)

            estado = (
                "encontrado"
                if similitud(mejor) >= 0.85 and score >= 80
                else "revisar"
            )

            return {
                "artista_original": nombre,
                "mbid": mejor.get("id"),
                "nombre_canonico": mejor.get("name"),
                "score": score,
                "estado": estado
            }

        except requests.RequestException as error:
            print(f"Error de conexión: {error}")
            if intento < 2:
                time.sleep(3 * (intento + 1))

    return {
        "artista_original": nombre,
        "mbid": None,
        "nombre_canonico": None,
        "score": None,
        "estado": "error"
    }



def guardar_artistas(lista_artistas):
    """Consulta MusicBrainz y guarda los resultados en JSON."""

    resultados = []

    for nombre in dict.fromkeys(lista_artistas):
        print(f"Buscando: {nombre}")

        resultado = buscar_artista(nombre)
        resultados.append(resultado)

        print(
            f"  Nombre: {resultado['nombre_canonico']}"
            f" | MBID: {resultado['mbid']}"
            f" | Estado: {resultado['estado']}"
        )

        # MusicBrainz permite como máximo 1 petición/segundo.
        time.sleep(1.2)

    archivo = {
        "fuente": "MusicBrainz",
        "fecha_descarga": datetime.now(timezone.utc).isoformat(),
        "artistas": resultados
    }

    with open(
        "musicbrainz_artistas.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(archivo, f, ensure_ascii=False, indent=4)

    print("\nDatos guardados en musicbrainz_artistas.json")
    print(f"Artistas consultados: {len(resultados)}")

# PRUEBA INICIAL
artistas = [
    "The Vintage Caravan",
    "Coldplay",
    "Muse",
    "Metallica",
    "Rosalia"
]

guardar_artistas(artistas)

# FIN BLOQUE GENERADO CON IA
