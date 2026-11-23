"""Configuración común de ConcertFinder: ciudad, rutas, claves de las APIs y cortesía HTTP.

Las claves NO se escriben aquí: se leen del fichero .env (que no se sube al repositorio)
o de las variables de entorno. Copia .env.example como .env y rellena tus claves.
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import os
from pathlib import Path

# --- Ciudad por defecto ---------------------------------------------------------------
CIUDAD = "Valencia"

# --- Rutas ------------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent
DIR_DATOS = RAIZ / "data"
DIR_CRUDO = DIR_DATOS / "raw"              # respuestas tal cual llegan (HTML / JSON), con fecha
DIR_INTERMEDIO = DIR_DATOS / "intermedio"  # salida de la fase 1, para repetir la fase 2 sin descargar
DIR_PROCESADO = DIR_DATOS / "processed"    # salida de la fase 2: eventos limpios + informe
CACHE_ARTISTAS = DIR_CRUDO / "cache_artistas.json"  # Last.fm/MusicBrainz ya consultados


def crear_directorios():
    for d in (DIR_CRUDO, DIR_INTERMEDIO, DIR_PROCESADO):
        d.mkdir(parents=True, exist_ok=True)


# --- Claves (.env) ----------------------------------------------------------------------
def _cargar_env(ruta=RAIZ / ".env"):
    """Lee líneas CLAVE=valor del fichero .env y las pone como variables de entorno.

    Si una variable ya existe en el entorno, se respeta (no se sobrescribe).
    """
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip().strip('"').strip("'"))


_cargar_env()
TICKETMASTER_API_KEY = os.environ.get("TICKETMASTER_API_KEY")
LASTFM_API_KEY = os.environ.get("LASTFM_API_KEY")


def clave_obligatoria(nombre):
    """Devuelve la clave o para el programa con un mensaje claro si falta."""
    valor = os.environ.get(nombre)
    if not valor:
        raise SystemExit(f"Falta la clave {nombre}. Añádela al fichero .env (ver .env.example).")
    return valor


# --- Cortesía con los servidores (HTTP) -------------------------------------------------
USER_AGENT = "ConcertFinder/0.3 (proyecto academico ATD, UPV)"
HEADERS = {"User-Agent": USER_AGENT}
TIMEOUT = 30            # segundos máximos de espera por petición
PAUSA_SCRAPING = 2      # segundos entre páginas de Conciertos.club
PAUSA_TICKETMASTER = 0.25  # límite de la API: 5 peticiones/s
PAUSA_LASTFM = 0.25
PAUSA_MUSICBRAINZ = 1.1    # límite de la API: 1 petición/s
# FIN BLOQUE GENERADO CON IA
