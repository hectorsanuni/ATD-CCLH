"""Adquisición 1 — Web scraping de Conciertos.club (agenda de Valencia).

Descarga la página de la agenda, guarda el HTML crudo con la fecha de descarga
y extrae cada evento a partir de los microdatos schema.org (MusicEvent) que
publica la propia web, más los campos visibles (estilo, precio).
"""
import csv
import json
import re
import time
from datetime import datetime
from pathlib import Path
from urllib import robotparser

import requests
from bs4 import BeautifulSoup

BASE = "https://conciertos.club"
RUTA = "/valencia"
HEADERS = {"User-Agent": "Mozilla/5.0 (proyecto academico ATD-UPV; contacto: alumno UPV)"}
DATOS = Path(__file__).resolve().parent.parent / "datos"
PAUSA_S = 2  # segundos entre peticiones


def permitido(ruta: str) -> bool:
    """Consulta robots.txt antes de pedir la página."""
    rp = robotparser.RobotFileParser(BASE + "/robots.txt")
    rp.read()
    return rp.can_fetch(HEADERS["User-Agent"], BASE + ruta)


def meta(nodo, prop):
    m = nodo.find("meta", itemprop=prop)
    return m["content"].strip() if m and m.has_attr("content") else None


def parsear(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    eventos = []
    for ev in soup.find_all(attrs={"itemtype": "http://schema.org/MusicEvent"}):
        estilo = ev.select_one("span.estilo")
        precio = ev.select_one("span.precio_wrap")
        sala = ev.select_one("a.local")
        eventos.append({
            "artista": meta(ev, "name"),
            "estilo": estilo.get_text(strip=True).lstrip("/ ").strip() if estilo else None,
            "sala": sala.get_text(strip=True) if sala else None,
            "ciudad": (meta(ev.find(attrs={"itemprop": "address"}) or ev, "addressLocality")),
            "fecha_inicio": meta(ev, "startDate"),
            "precio_texto": precio.get_text(" ", strip=True) if precio else None,
            "url": meta(ev, "url"),
        })
    return eventos


def main():
    DATOS.mkdir(exist_ok=True)
    (DATOS / "raw").mkdir(exist_ok=True)
    if not permitido(RUTA):
        raise SystemExit("robots.txt no permite descargar " + RUTA)

    resp = requests.get(BASE + RUTA, headers=HEADERS, timeout=30)
    print(f"GET {BASE + RUTA} -> HTTP {resp.status_code} ({len(resp.content) / 1e6:.1f} MB)")
    resp.raise_for_status()
    time.sleep(PAUSA_S)

    marca = datetime.now().strftime("%Y%m%d_%H%M")
    (DATOS / "raw" / f"conciertosclub_valencia_{marca}.html").write_bytes(resp.content)

    eventos = parsear(resp.text)
    con_precio = sum(1 for e in eventos if e["precio_texto"])
    print(f"Eventos extraídos: {len(eventos)} · con precio publicado: {con_precio}")

    with open(DATOS / "conciertosclub_valencia.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(eventos[0]))
        w.writeheader()
        w.writerows(eventos)
    (DATOS / "conciertosclub_valencia.json").write_text(
        json.dumps(eventos, ensure_ascii=False, indent=1), encoding="utf-8")

    print("\nPrimeros 8 eventos:")
    for e in eventos[:8]:
        print(f"  {e['fecha_inicio']} | {e['artista']} | {e['estilo']} | {e['sala']} | {e['precio_texto'] or '—'}")


if __name__ == "__main__":
    main()
