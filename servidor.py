"""Servidor TCP de ConcertFinder (Proyecto IV).

Uso (desde la carpeta del proyecto, en una terminal aparte):   python servidor.py

Se queda esperando peticiones en el puerto 10000. Cada petición es UN mensaje JSON con los
parámetros de la búsqueda; con ellos el servidor ejecuta el flujo completo (main.ejecutar:
scraping + APIs + limpieza), se queda con los conciertos que cumplen la búsqueda y responde
con otro mensaje JSON. Después cierra la conexión, igual que el servidor de la práctica L8.

Petición  (cliente -> servidor):
  {"ciudad": "Valencia", "filtros": ["pasados", "municipios", "vip", "repetidos", "entre_fuentes"],
   "genero": "rock", "precio_max": 20, "fecha": "2026-12", "artista": "..."}
  Solo "ciudad" y "filtros" afectan a la limpieza; el resto son criterios de búsqueda opcionales.
Respuesta (servidor -> cliente):
  {"estado": "OK", "ciudad": "Valencia", "informe": [...], "limpios": 120, "conciertos": [...]}
  o, si algo falla:  {"estado": "ERROR", "mensaje": "..."}
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import json
import sys
from socket import *

import main
from limpieza import limpiar

PUERTO = 10000


def buscar(df, peticion):
    """Se queda con los conciertos que cumplen los criterios de búsqueda de la petición."""
    if peticion.get("genero"):
        # El género sale de los tags de Last.fm ('rock, indie, spanish'); los conciertos sin tags no entran
        df = df[df["tags_lastfm"].fillna("").str.contains(peticion["genero"], case=False, regex=False)]
    if peticion.get("precio_max") is not None:
        # Se compara con el precio más barato; los conciertos sin precio no entran
        df = df[df["precio_min"] <= peticion["precio_max"]]
    if peticion.get("fecha"):
        # '2026-12' -> todo diciembre; '2026-12-12' -> solo ese día
        df = df[df["fecha"].str.startswith(peticion["fecha"])]
    if peticion.get("artista"):
        df = df[df["artista"].fillna("").str.contains(peticion["artista"], case=False, regex=False)]
    return df


def responder(peticion):
    """Ejecuta el flujo con los parámetros de la petición y prepara la respuesta."""
    ciudad = peticion.get("ciudad") or "Valencia"
    # La ciudad acaba en una url y en el nombre de los ficheros de data/raw: solo letras, espacios y guiones
    # (así nadie puede mandar algo como '../../fichero'). isalpha() acepta las tildes: 'València' vale.
    if not ciudad.replace(" ", "").replace("-", "").isalpha():
        return {"estado": "ERROR", "mensaje": "Ciudad no válida: solo letras, espacios y guiones"}
    filtros = peticion.get("filtros", list(limpiar.FILTROS))   # si no se dicen, se aplican todos

    desconocidos = [f for f in filtros if f not in limpiar.FILTROS]
    if desconocidos:
        return {"estado": "ERROR", "mensaje": f"Filtros desconocidos: {desconocidos}. "
                                              f"Los posibles son: {list(limpiar.FILTROS)}"}

    df, informe = main.ejecutar(ciudad, filtros)
    encontrados = buscar(df, peticion)

    # to_json convierte los huecos de pandas (NaN) en null, que es lo que entiende JSON
    conciertos = json.loads(encontrados.to_json(orient="records", force_ascii=False))
    return {"estado": "OK", "ciudad": ciudad, "informe": informe, "limpios": len(df), "conciertos": conciertos}


sys.stdout.reconfigure(encoding="utf-8")
main.cargar_env()   # claves de Ticketmaster y Last.fm (las usa el flujo, nunca viajan al cliente)

socket_servidor = socket(AF_INET, SOCK_STREAM)
socket_servidor.bind(('', PUERTO))
socket_servidor.listen()
socket_servidor.settimeout(1)   # accept() despierta cada segundo: así Ctrl+C para el servidor también en Windows
print(f"Servidor ConcertFinder escuchando en el puerto {PUERTO} (Ctrl+C para pararlo)")

while True:
    try:
        (socket_conexion, direccion) = socket_servidor.accept()
    except TimeoutError:
        continue   # nadie se ha conectado en este segundo: se vuelve a esperar

    # Si un cliente se conecta y no manda nada, a los 10 s se le corta (si no, el servidor se quedaría bloqueado)
    socket_conexion.settimeout(10)
    try:
        recibido = socket_conexion.recv(4096).decode("utf-8")
        print(f"\n>>> Petición de {direccion[0]}:{direccion[1]}: {recibido}")
        respuesta = responder(json.loads(recibido))
    except Exception as error:
        # Una petición mal escrita (o un fallo de una fuente) no debe tumbar el servidor.
        # Solo se manda el tipo de error: el texto completo de requests incluye la url con la clave.
        respuesta = {"estado": "ERROR", "mensaje": f"El servidor no ha podido atender la petición ({type(error).__name__})"}

    try:
        socket_conexion.sendall(json.dumps(respuesta, ensure_ascii=False).encode("utf-8"))
    except OSError:
        print("El cliente se ha desconectado antes de recibir la respuesta")
    socket_conexion.close()

    if respuesta["estado"] == "OK":
        print(f"<<< Respuesta enviada a {direccion[0]}: {len(respuesta['conciertos'])} conciertos")
    else:
        print(f"<<< Respuesta enviada a {direccion[0]}: ERROR · {respuesta['mensaje']}")
# FIN BLOQUE GENERADO CON IA
