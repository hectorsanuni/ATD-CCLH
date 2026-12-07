"""Cliente TCP de ConcertFinder (Proyecto IV).

Uso (con el servidor ya en marcha en otra terminal: python servidor.py):   python cliente.py

Igual que el cliente de la práctica L7, pregunta los datos por teclado con input() y los manda al
servidor. Aquí los datos son los parámetros de la búsqueda (ciudad, filtros de limpieza, género,
precio máximo, fecha y artista); con Enter se salta cada pregunta. Viajan en UN mensaje JSON por
un socket TCP y el servidor responde con los conciertos que cumplen la búsqueda.
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import json
import os
import sys
from socket import *

PUERTO = 10000
MOSTRAR = 25   # conciertos que se escriben por pantalla (todos se guardan en el fichero)

# Filtros de limpieza que entiende el servidor: (nombre en la petición, qué hace)
FILTROS = [
    ("pasados", "Quitar conciertos ya pasados"),
    ("municipios", "Quitar conciertos de otros municipios"),
    ("vip", "Quitar entradas VIP de Ticketmaster"),
    ("repetidos", "Quitar repetidos dentro de cada fuente"),
    ("entre_fuentes", "Quitar los de Ticketmaster que ya están en Conciertos.club"),
]


def pedir_filtros():
    """Enseña los filtros que hay, pregunta cuáles aplicar y escribe los que se van a pedir."""
    print("\nFiltros de limpieza (por defecto se aplican todos):")
    for nombre, descripcion in FILTROS:
        print(f"  {nombre:14s} {descripcion}")
    respuesta = input("¿Cuáles aplicar? (Enter = todos, 'ninguno' o nombres separados por comas): ").strip().lower()

    if respuesta == "":
        filtros = [nombre for nombre, descripcion in FILTROS]
    elif respuesta == "ninguno":
        filtros = []
    else:
        filtros = [f.strip() for f in respuesta.split(",")]

    print("Se aplicarán:", ", ".join(filtros) if filtros else "ninguno")
    return filtros


def pedir_peticion():
    """Pregunta los parámetros de la búsqueda y los guarda en el diccionario que se manda al servidor."""
    peticion = {"ciudad": input("Ciudad (Enter = Valencia): ").strip() or "Valencia"}
    peticion["filtros"] = pedir_filtros()

    print("\nBúsqueda (Enter para no filtrar por ese campo):")
    genero = input("  Género, en los tags de Last.fm (ej. rock, indie, jazz): ").strip()
    if genero:
        peticion["genero"] = genero

    precio = input("  Precio máximo en € (ej. 20): ").strip()
    if precio:
        try:
            peticion["precio_max"] = float(precio.replace(",", "."))
        except ValueError:
            print("  Precio no válido: no se filtrará por precio")

    fecha = input("  Día o mes (ej. 2026-12-12 o 2026-12): ").strip()
    if fecha:
        peticion["fecha"] = fecha

    artista = input("  Artista (ej. melendi): ").strip()
    if artista:
        peticion["artista"] = artista
    return peticion


def enviar(peticion, servidor):
    """Manda la petición al servidor por TCP y devuelve su respuesta ya convertida de JSON."""
    socket_cliente = socket(AF_INET, SOCK_STREAM)
    socket_cliente.connect((servidor, PUERTO))
    socket_cliente.sendall(json.dumps(peticion, ensure_ascii=False).encode("utf-8"))

    # La respuesta puede ocupar mucho más de 4096 bytes y TCP la entrega en trozos:
    # se lee hasta que el servidor cierra la conexión (recv devuelve b'').
    trozos = []
    while True:
        trozo = socket_cliente.recv(4096)
        if not trozo:
            break
        trozos.append(trozo)
    socket_cliente.close()
    return json.loads(b"".join(trozos).decode("utf-8"))


def mostrar(respuesta):
    """Escribe por pantalla el informe de la limpieza y los conciertos encontrados."""
    if respuesta["estado"] != "OK":
        print("El servidor ha respondido con un error:", respuesta["mensaje"])
        return

    print(f"\nFiltros de limpieza aplicados en el servidor (filas antes -> después):")
    for paso in respuesta["informe"]:
        print(f"  {paso['filtro']:60s} {paso['antes']:4d} -> {paso['despues']:4d}")
    if not respuesta["informe"]:
        print("  (ninguno)")

    conciertos = respuesta["conciertos"]
    print(f"\n{respuesta['limpios']} conciertos limpios en {respuesta['ciudad']}; "
          f"{len(conciertos)} cumplen la búsqueda:\n")
    for c in conciertos[:MOSTRAR]:
        if c["precio_min"] is None:
            precio = "sin precio"
        elif c["precio_min"] == c["precio_max"]:
            precio = f"{c['precio_min']:g} €"
        else:
            precio = f"{c['precio_min']:g}-{c['precio_max']:g} €"
        tags = ", ".join((c["tags_lastfm"] or "").split(", ")[:2])
        print(f"  {c['fecha']} {c['hora'] or '--:--'} | {(c['artista'] or '')[:28]:28s} | {(c['sala'] or '')[:22]:22s} | {precio:11s} | {tags}")
    if len(conciertos) > MOSTRAR:
        print(f"  ... y {len(conciertos) - MOSTRAR} más")


sys.stdout.reconfigure(encoding="utf-8")
print("=== ConcertFinder: búsqueda de conciertos ===")
servidor = input("Servidor (Enter = localhost, o la IP del ordenador del servidor): ").strip() or "localhost"
peticion = pedir_peticion()

print(f"\nEnviando a {servidor}:{PUERTO} -> {json.dumps(peticion, ensure_ascii=False)}")
print("Esperando la respuesta (el servidor descarga y limpia los datos: puede tardar un par de minutos)...")
try:
    respuesta = enviar(peticion, servidor)
except ConnectionRefusedError:
    print(f"No hay ningún servidor escuchando en {servidor}:{PUERTO}. Lanza antes: python servidor.py")
    sys.exit(1)

mostrar(respuesta)

# Se guarda la respuesta completa para poder abrirla después
os.makedirs("data/processed", exist_ok=True)
with open("data/processed/respuesta_cliente.json", "w", encoding="utf-8") as f:
    json.dump(respuesta, f, ensure_ascii=False, indent=2)
print("\nRespuesta completa guardada en data/processed/respuesta_cliente.json")
# FIN BLOQUE GENERADO CON IA
