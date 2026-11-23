"""Adquisición 3 — Ticketmaster Discovery API (conciertos de gran formato).

Pide los eventos de música de Valencia (país ES) y los guarda crudos y en CSV.
La clave se lee de la variable de entorno TICKETMASTER_API_KEY.
"""
import csv
import json
import os
import time
from datetime import datetime
from pathlib import Path

import requests

URL = "https://app.ticketmaster.com/discovery/v2/events.json"
DATOS = Path(__file__).resolve().parent.parent / "datos"


def main():
    clave = os.environ.get("TICKETMASTER_API_KEY")
    if not clave:
        raise SystemExit("Define TICKETMASTER_API_KEY en el entorno")
    DATOS.mkdir(exist_ok=True)
    (DATOS / "raw").mkdir(exist_ok=True)

    eventos, pagina = [], 0
    while True:
        r = requests.get(URL, params={"apikey": clave, "countryCode": "ES", "city": "Valencia",
                                      "classificationName": "music", "size": 100, "page": pagina,
                                      "sort": "date,asc", "locale": "*"}, timeout=30)
        print(f"GET página {pagina} -> HTTP {r.status_code}")
        r.raise_for_status()
        d = r.json()
        (DATOS / "raw" / f"ticketmaster_p{pagina}_{datetime.now():%Y%m%d_%H%M}.json").write_text(
            json.dumps(d, ensure_ascii=False), encoding="utf-8")
        eventos += d.get("_embedded", {}).get("events", [])
        info = d.get("page", {})
        pagina += 1
        if pagina >= info.get("totalPages", 0):
            break
        time.sleep(0.3)  # límite de 5 peticiones/s

    filas = []
    for e in eventos:
        cl = (e.get("classifications") or [{}])[0]
        pr = (e.get("priceRanges") or [{}])[0]
        v = (e.get("_embedded", {}).get("venues") or [{}])[0]
        filas.append({
            "artista": e["name"],
            "fecha_inicio": e["dates"]["start"].get("dateTime") or e["dates"]["start"].get("localDate"),
            "recinto": v.get("name"),
            "ciudad": v.get("city", {}).get("name"),
            "genero": cl.get("genre", {}).get("name"),
            "subgenero": cl.get("subGenre", {}).get("name"),
            "precio_min": pr.get("min"), "precio_max": pr.get("max"), "moneda": pr.get("currency"),
            "url": e.get("url"),
        })
    if filas:
        with open(DATOS / "ticketmaster_valencia.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(filas[0]))
            w.writeheader()
            w.writerows(filas)
    con_precio = sum(1 for f in filas if f["precio_min"] is not None)
    print(f"Eventos: {len(filas)} · con precio: {con_precio}")
    for f in filas[:8]:
        print(f"  {f['fecha_inicio']} | {f['artista']} | {f['recinto']} | {f['genero']} | {f['precio_min']}")


if __name__ == "__main__":
    main()
