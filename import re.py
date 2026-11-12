import re
import json
import requests
from bs4 import BeautifulSoup

URL = "https://conciertos.club/valencia"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/129.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-ES,es;q=0.9",
}


def limpiar_texto(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()


def scrapear_conciertos_club(url: str = URL) -> list[dict]:
    resp = requests.get(url, headers=HEADERS, timeout=20)
    resp.raise_for_status()

    tamano_mb = len(resp.content) / (1024 * 1024)
    print(f"GET {url} -> HTTP {resp.status_code} ({tamano_mb:.1f} MB)")

    soup = BeautifulSoup(resp.text, "html.parser")
    eventos = []

    # Conciertos.club estructura cada ficha de evento con metadatos Schema.org (MusicEvent)
    # o bloques de fila de concierto. Buscamos primero por itemtype MusicEvent:
    bloques = soup.find_all(attrs={"itemtype": re.compile(r"schema\.org/MusicEvent", re.I)})

    for bloque in bloques:
        # 1. Fecha y hora (ej. 2026-11-02T21:00)
        tag_fecha = bloque.find(attrs={"itemprop": "startDate"})
        fecha_iso = (
            tag_fecha.get("content") or limpiar_texto(tag_fecha.get_text())
            if tag_fecha
            else None
        )

        # 2. Artista / Nombre del evento
        tag_nombre = bloque.find(attrs={"itemprop": "name"})
        artista = limpiar_texto(tag_nombre.get_text()) if tag_nombre else None

        # 3. Sala y ciudad (location)
        tag_lugar = bloque.find(attrs={"itemprop": "location"})
        sala = limpiar_texto(tag_lugar.get_text()) if tag_lugar else None

        # 4. Estilo / Género musical (suele ir tras '/' en el encabezado del evento)
        estilo = None
        texto_bloque = limpiar_texto(bloque.get_text(" | "))
        # Si en el HTML el estilo aparece junto al artista separado por '/'
        if artista and "/" in texto_bloque:
            match_estilo = re.search(
                re.escape(artista) + r"\s*/\s*([^|€\d]+)", texto_bloque, re.I
            )
            if match_estilo:
                estilo = limpiar_texto(match_estilo.group(1))

        # 5. Precio (ej. 10€, 22€, Gratis / Entrada libre)
        precio = None
        tag_precio = bloque.find(attrs={"itemprop": "price"})
        if tag_precio:
            val = tag_precio.get("content") or limpiar_texto(tag_precio.get_text())
            if val:
                precio = val if "€" in val else f"{val}€"
        else:
            match_precio = re.search(r"(\d+(?:[.,]\d+)?\s*€|Gratis|Entrada libre)", texto_bloque, re.I)
            if match_precio:
                precio = match_precio.group(1).replace(" ", "")

        if artista:
            eventos.append(
                {
                    "fuente": "conciertos.club",
                    "ciudad": "Valencia",
                    "fecha_inicio": fecha_iso,
                    "artista": artista,
                    "estilo": estilo,
                    "sala": sala,
                    "precio_raw": precio,
                }
            )

    return eventos


if __name__ == "__main__":
    datos = scrapear_conciertos_club()
    con_precio = sum(1 for e in datos if e["precio_raw"])

    print(f"Eventos extraídos: {len(datos)} · con precio publicado: {con_precio}\n")
    print("Primeros 8 eventos:")
    for ev in datos[:8]:
        fecha = ev["fecha_inicio"] or "—"
        estilo = ev["estilo"] or "—"
        sala = ev["sala"] or "—"
        precio = ev["precio_raw"] or "—"
        print(f"  {fecha} | {ev['artista']} | {estilo} | {sala} | {precio}")

    # Guardar en JSON para la siguiente fase (limpieza + SQLite)
    with open("conciertos_valencia_raw.json", "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)