"""Cliente TCP de ConcertFinder (Proyecto IV).

No pregunta nada: los parámetros se escriben al lanzarlo, como clave=valor, y viajan al servidor.
Antes hay que tener el servidor en marcha en otra terminal (python servidor.py).

  python cliente.py                                         Valencia, todos los filtros, sin búsqueda
  python cliente.py ciudad=Valencia genero=rock precio_max=20
  python cliente.py fecha=2026-12-12 filtros=pasados,municipios
  python cliente.py artista=melendi filtros=ninguno
  python cliente.py servidor=192.168.1.20 genero=jazz       servidor en otro ordenador (por defecto, localhost)

Parámetros posibles:
  ciudad      ciudad de la que se buscan conciertos (por defecto Valencia)
  filtros     filtros de limpieza separados por comas, 'todos' (por defecto) o 'ninguno':
              pasados, municipios, vip, repetidos, entre_fuentes
  genero      texto que debe aparecer en los tags de Last.fm del artista (rock, indie, jazz…)
  precio_max  precio máximo en euros (se compara con la entrada más barata)
  fecha       día (2026-12-12) o mes (2026-12)
  artista     texto que debe aparecer en el nombre del artista
  servidor    nombre o IP del ordenador donde está el servidor
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import json
import os
import sys
from socket import *

PUERTO = 10000
TODOS_LOS_FILTROS = ["pasados", "municipios", "vip", "repetidos", "entre_fuentes"]
MOSTRAR = 25   # conciertos que se escriben por pantalla (todos se guardan en el fichero)


def leer_parametros():
    """['ciudad=Valencia', 'genero=rock']  ->  {'ciudad': 'Valencia', 'genero': 'rock'}"""
    parametros = {}
    for argumento in sys.argv[1:]:
        if "=" not in argumento:
            print(f"Aviso: se ignora '{argumento}' (el formato es clave=valor)")
            continue
        clave, valor = argumento.split("=", 1)
        parametros[clave.strip().lower()] = valor.strip()
    return parametros


def crear_peticion(parametros):
    """Pasa los parámetros escritos por el usuario al mensaje que entiende el servidor."""
    peticion = {"ciudad": parametros.get("ciudad", "Valencia")}

    filtros = parametros.get("filtros", "todos")
    if filtros == "todos":
        peticion["filtros"] = TODOS_LOS_FILTROS
    elif filtros == "ninguno":
        peticion["filtros"] = []
    else:
        peticion["filtros"] = filtros.split(",")

    if "precio_max" in parametros:
        peticion["precio_max"] = float(parametros["precio_max"].replace(",", "."))
    for clave in ("genero", "fecha", "artista"):
        if clave in parametros:
            peticion[clave] = parametros[clave]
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
parametros = leer_parametros()
servidor = parametros.pop("servidor", "localhost")
peticion = crear_peticion(parametros)

print(f"Enviando a {servidor}:{PUERTO} -> {json.dumps(peticion, ensure_ascii=False)}")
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
