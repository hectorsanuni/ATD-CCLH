"""ConcertFinder — punto de entrada único del proyecto (ATD, UPV 2026/27).

Ejecuta en orden las dos fases del Proyecto III:

  FASE 1 · Adquisición
    1. Conciertos.club  (web scraping)      -> eventos de salas pequeñas
    2. Ticketmaster     (API REST)          -> eventos de gran formato
    3. Last.fm + MusicBrainz (API REST)     -> datos de los artistas de 1 y 2

  FASE 2 · Limpieza y normalización
    4. Modelo común, filtros, géneros y duplicados -> data/processed/

Uso:
    python main.py                       # descarga todo y limpia
    python main.py --ciudad Madrid       # otra ciudad
    python main.py --sin-descarga        # reutiliza la última descarga (data/intermedio/)
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import argparse
import json
import time

import config
from adquisicion import conciertosclub, enriquecimiento, ticketmaster
from limpieza import limpiar


def guardar_json(datos, nombre):
    """Guarda el resultado de un paso en data/intermedio/ para poder repetir la limpieza sin descargar."""
    ruta = config.DIR_INTERMEDIO / nombre
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
    return ruta


def cargar_json(nombre):
    ruta = config.DIR_INTERMEDIO / nombre
    if not ruta.exists():
        raise SystemExit(f"No existe {ruta}. Ejecuta primero 'python main.py' sin --sin-descarga.")
    return json.loads(ruta.read_text(encoding="utf-8"))


def titulo(texto):
    print("\n" + "=" * 70 + f"\n{texto}\n" + "=" * 70)


def fase_adquisicion(ciudad):
    """Fase 1: cada módulo descarga su fuente y devuelve una lista de diccionarios."""
    titulo(f"FASE 1 · ADQUISICIÓN ({ciudad})")

    print("\n[1/3] Conciertos.club (web scraping)")
    eventos_cc = conciertosclub.obtener(ciudad)
    print(f"      -> {len(eventos_cc)} eventos")

    print("\n[2/3] Ticketmaster Discovery API")
    eventos_tm = ticketmaster.obtener(ciudad)
    print(f"      -> {len(eventos_tm)} eventos")

    # Aquí se conectan las fuentes: los artistas de AMBAS se enriquecen con las APIs.
    artistas = sorted({e["artista"] for e in eventos_cc + eventos_tm if e.get("artista")})
    print(f"\n[3/3] Last.fm + MusicBrainz ({len(artistas)} artistas distintos)")
    info_artistas = enriquecimiento.obtener(artistas)
    print(f"      -> encontrados en Last.fm: {sum(1 for a in info_artistas.values() if a.get('lastfm_ok'))}"
          f" · en MusicBrainz: {sum(1 for a in info_artistas.values() if a.get('mb_ok'))}")

    guardar_json(eventos_cc, "eventos_conciertosclub.json")
    guardar_json(eventos_tm, "eventos_ticketmaster.json")
    guardar_json(info_artistas, "artistas.json")
    return eventos_cc, eventos_tm, info_artistas


def fase_limpieza(eventos_cc, eventos_tm, info_artistas, ciudad):
    """Fase 2: une las fuentes en el modelo común y aplica los filtros."""
    titulo("FASE 2 · LIMPIEZA Y NORMALIZACIÓN")
    df, informe = limpiar.ejecutar(eventos_cc, eventos_tm, info_artistas, ciudad)

    print("\nFiltros aplicados (filas antes -> después):")
    for paso in informe["pasos"]:
        print(f"  {paso['paso']:<45s} {paso['antes']:>5d} -> {paso['despues']:>5d}")
    print(f"\nDuplicados entre fuentes fusionados: {informe['duplicados_fusionados']}")
    print(f"Eventos finales: {len(df)} · con precio: {df['precio_min'].notna().sum()}"
          f" · con género: {(df['genero'] != 'Otros').sum()}")
    print(f"\nGuardado en {config.DIR_PROCESADO}")
    return df


def main():
    parser = argparse.ArgumentParser(description="ConcertFinder: adquisición y limpieza de conciertos")
    parser.add_argument("--ciudad", default=config.CIUDAD, help="ciudad a consultar (por defecto: Valencia)")
    parser.add_argument("--sin-descarga", action="store_true",
                        help="no descarga: reutiliza los datos de la última ejecución")
    args = parser.parse_args()

    config.crear_directorios()
    inicio = time.time()

    if args.sin_descarga:
        titulo("FASE 1 · ADQUISICIÓN (omitida: se reutiliza la última descarga)")
        eventos_cc = cargar_json("eventos_conciertosclub.json")
        eventos_tm = cargar_json("eventos_ticketmaster.json")
        info_artistas = cargar_json("artistas.json")
    else:
        eventos_cc, eventos_tm, info_artistas = fase_adquisicion(args.ciudad)

    fase_limpieza(eventos_cc, eventos_tm, info_artistas, args.ciudad)
    print(f"\nTerminado en {time.time() - inicio:.0f} s")


if __name__ == "__main__":
    main()
# FIN BLOQUE GENERADO CON IA
