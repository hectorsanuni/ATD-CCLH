"""ConcertFinder: punto de entrada único del proyecto (ATD, UPV 2026/27).

Uso (desde la carpeta del proyecto):   python main.py

El usuario elige la ciudad y el programa ejecuta en orden:
  FASE 1 · Adquisición
    1. Conciertos.club       (web scraping)  -> conciertos de salas pequeñas
    2. Ticketmaster          (API REST)      -> conciertos grandes
    3. Last.fm + MusicBrainz (APIs REST)     -> datos de los artistas de 1 y 2
  FASE 2 · Limpieza y normalización
    4. Unir las dos fuentes en una tabla con el mismo formato
    5. Filtros que el usuario elige aplicar (pasados, otros municipios, VIP, repetidos en cada fuente y entre fuentes)
    6. Guardar en data/processed/
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import os
import sys

from adquisicion import conciertosclub, enriquecimiento, ticketmaster
from limpieza import limpiar


def cargar_env():
    """Lee el fichero .env (líneas CLAVE=valor) y guarda cada clave como variable de entorno."""
    if not os.path.exists(".env"):
        print("Aviso: no existe el fichero .env (copia .env.example y pon vuestras claves)")
        return
    with open(".env", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if linea and not linea.startswith("#") and "=" in linea:
                clave, valor = linea.split("=", 1)
                os.environ[clave] = valor


def main():
    # La consola de Windows no usa UTF-8: así las tildes salen bien también al guardar la salida en un fichero
    sys.stdout.reconfigure(encoding="utf-8")
    cargar_env()

    ciudad = input("¿De qué ciudad quieres los conciertos? (Enter = Valencia): ").strip() or "Valencia"

    print(f"\n===== FASE 1: ADQUISICIÓN ({ciudad}) =====")
    eventos_cc = conciertosclub.obtener(ciudad)
    eventos_tm = ticketmaster.obtener(ciudad)

    # Aquí se conectan las fuentes: los artistas de AMBAS se buscan en Last.fm y MusicBrainz
    artistas = set()
    for evento in eventos_cc + eventos_tm:
        if evento["artista"]:
            artistas.add(evento["artista"])
    info_artistas = enriquecimiento.obtener(sorted(artistas))

    print(f"\n===== FASE 2: LIMPIEZA =====")
    df = limpiar.unir(eventos_cc, eventos_tm, info_artistas)
    print(f"Tabla unida: {len(df)} conciertos")

    # El usuario elige qué filtros aplicar
    elegidos = []
    for descripcion, filtro in limpiar.FILTROS:
        respuesta = input(f"¿{descripcion}? (s/n, Enter = s): ").strip().lower()
        if respuesta in ("", "s"):
            elegidos.append((descripcion, filtro))

    df, informe = limpiar.aplicar_filtros(df, elegidos, ciudad)

    print("\nFiltros aplicados (filas antes -> después):")
    for paso in informe:
        print(f"  {paso['filtro']:60s} {paso['antes']:4d} -> {paso['despues']:4d}")
    print(f"\nResultado: {len(df)} conciertos · con precio: {df['precio_min'].notna().sum()}"
          f" · con tags de Last.fm: {df['tags_lastfm'].notna().sum()}")
    limpiar.guardar(df, informe)


if __name__ == "__main__":
    main()
# FIN BLOQUE GENERADO CON IA
