"""Fase 2: limpieza y normalización de los conciertos.

1. unir(): pasa las dos fuentes a UNA tabla de pandas con las mismas columnas y el mismo
   formato (fecha, hora, ciudad, precio) y le añade los datos de Last.fm y MusicBrainz.
2. Filtros: cada uno quita un tipo de fila. El cliente elige cuáles aplicar, y se anota
   cuántas filas había antes y después de cada uno.
3. guardar(): escribe el resultado en data/processed/.

Herramientas de clase (UD3): strip/split, expresiones regulares (re) y pandas
(columnas nuevas, filtrar con df[condición], drop_duplicates).
"""
# INICIO BLOQUE GENERADO CON IA (Claude Opus 5.5, Anthropic) — revisado por el grupo
import os
import re
import unicodedata
from datetime import date, datetime

import pandas as pd


# ---------- Funciones de apoyo ----------

def normalizar(texto):
    """'València ' -> 'valencia': minúsculas, sin tildes y sin espacios a los lados."""
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sin_tildes.lower().strip()


def leer_precio(texto):
    """Convierte el texto del precio de Conciertos.club en (precio_min, precio_max).

    '25€' -> (25, 25)      '19,80€' -> (19.8, 19.8)      '18/23€' -> (18, 23)
    '19-38€Comprar entradas' -> (19, 38)      'Entrada libre' -> (0, 0)
    '' / 'Entradas agotadas' / None -> (None, None)
    """
    if not texto:
        return None, None
    if "libre" in texto.lower():
        return 0.0, 0.0
    # Solo miramos lo que hay antes del '€' ('45€Abono 2 días' -> '45')
    numeros = re.findall(r"\d+(?:,\d+)?", texto.split("€")[0])
    if not numeros:
        return None, None
    precios = [float(n.replace(",", ".")) for n in numeros]
    return min(precios), max(precios)


def leer_fecha_cc(evento):
    """Devuelve (fecha, hora) de un concierto de Conciertos.club.

    Cuando un concierto tiene varias fechas (Melendi el 12 y el 13; una jam semanal), la web
    pone a todas la misma startDate. La fecha real de cada una va al final de la url como
    fecha POSIX (segundos desde el 1/1/1970): '.../111294-melendi/1797192000' -> 13/12/2026 21:00
    """
    final_url = evento["url"].rstrip("/").split("/")[-1]
    if final_url.isdigit():
        momento = datetime.fromtimestamp(int(final_url))   # en la hora local del ordenador (España)
        return momento.strftime("%Y-%m-%d"), momento.strftime("%H:%M")
    # Sin número en la url: '2026-11-24T20:00' -> ('2026-11-24', '20:00')
    return evento["fecha"][:10], evento["fecha"][11:16]


# ---------- 1. Unir las dos fuentes en una tabla ----------

def unir(eventos_cc, eventos_tm, info_artistas):
    """Devuelve un DataFrame con las mismas columnas para los conciertos de las dos fuentes."""
    filas = []

    for e in eventos_cc:
        precio_min, precio_max = leer_precio(e["precio"])
        fecha, hora = leer_fecha_cc(e)
        filas.append({
            "fuente": "conciertos_club",
            "artista": e["artista"],
            "titulo": e["artista"],                    # Conciertos.club no tiene un título aparte
            "fecha": fecha,
            "hora": hora,
            "sala": e["sala"],
            "ciudad": e["ciudad"].split(",")[0].strip(),   # 'Gandía, Valencia' -> 'Gandía'
            "precio_min": precio_min,
            "precio_max": precio_max,
            "url": e["url"],
        })

    for e in eventos_tm:
        filas.append({
            "fuente": "ticketmaster",
            "artista": e["artista"],
            "titulo": e["titulo"],
            "fecha": e["fecha"],
            "hora": e["hora"][:5] if e["hora"] else None,   # '20:30:00' -> '20:30'
            "sala": e["sala"],
            "ciudad": e["ciudad"],
            "precio_min": e["precio_min"],
            "precio_max": e["precio_max"],
            "url": e["url"],
        })

    # Datos de los artistas (fase 1, enriquecimiento): tags de Last.fm, oyentes y MBID
    for fila in filas:
        info = info_artistas.get(fila["artista"], {})
        fila["tags_lastfm"] = ", ".join(info.get("tags", [])) or None
        fila["oyentes"] = info.get("oyentes")
        fila["mbid"] = info.get("mbid")

    return pd.DataFrame(filas)


# ---------- 2. Filtros (cada uno recibe la tabla y devuelve la tabla filtrada) ----------

def quitar_pasados(df, ciudad):
    hoy = date.today().isoformat()          # '2026-11-23': las fechas en texto ISO se pueden comparar
    return df[df["fecha"] >= hoy]


def quitar_otras_ciudades(df, ciudad):
    return df[df["ciudad"].map(normalizar) == normalizar(ciudad)]


def quitar_vip(df, ciudad):
    # En Ticketmaster las entradas VIP salen como eventos aparte ('TINI - Paquetes VIP')
    return df[~df["titulo"].str.contains("VIP", case=False)]


def quitar_repetidos(df, ciudad):
    # El mismo concierto dos veces en la MISMA fuente (mismo artista, día, hora y sala)
    return df.drop_duplicates(subset=["fuente", "artista", "fecha", "hora", "sala"])


def quitar_repetidos_entre_fuentes(df, ciudad):
    """Si un concierto está en las dos fuentes (mismo artista y mismo día), se quita el de
    Ticketmaster y se queda el de Conciertos.club, que es el que trae el precio."""
    # Clave de cada concierto: artista normalizado + fecha  ->  'bunbury 2026-12-07'
    clave = df["artista"].map(normalizar) + " " + df["fecha"]

    claves_cc = set(clave[df["fuente"] == "conciertos_club"])
    repetido_en_tm = (df["fuente"] == "ticketmaster") & clave.isin(claves_cc)

    return df[~repetido_en_tm]


# Filtros en el orden en que se aplican. La clave es el nombre corto que manda el cliente.
FILTROS = {
    "pasados": ("Quitar conciertos ya pasados", quitar_pasados),
    "municipios": ("Quitar conciertos de otros municipios", quitar_otras_ciudades),
    "vip": ("Quitar entradas VIP de Ticketmaster", quitar_vip),
    "repetidos": ("Quitar repetidos dentro de cada fuente", quitar_repetidos),
    "entre_fuentes": ("Quitar los de Ticketmaster que ya están en Conciertos.club", quitar_repetidos_entre_fuentes),
}


def aplicar_filtros(df, filtros_elegidos, ciudad):
    """Aplica los filtros elegidos y anota cuántas filas había antes y después de cada uno."""
    informe = []
    for descripcion, filtro in filtros_elegidos:
        antes = len(df)
        df = filtro(df, ciudad)
        informe.append({"filtro": descripcion, "antes": antes, "despues": len(df)})
    return df, informe


# ---------- 3. Guardar ----------

def guardar(df, informe):
    os.makedirs("data/processed", exist_ok=True)
    df = df.sort_values(["fecha", "hora"])
    df.to_csv("data/processed/eventos_limpios.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(informe).to_csv("data/processed/informe_filtros.csv", index=False, encoding="utf-8-sig")
    print("Guardado en data/processed/eventos_limpios.csv y data/processed/informe_filtros.csv")
# FIN BLOQUE GENERADO CON IA
