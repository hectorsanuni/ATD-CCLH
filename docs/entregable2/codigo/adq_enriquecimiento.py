"""Adquisición 2 — Enriquecimiento de artistas con Last.fm y MusicBrainz.

Toma los artistas de la agenda de Conciertos.club y, para una muestra, consulta:
  · Last.fm  (artist.getInfo): género (tags) y popularidad (oyentes).
  · MusicBrainz (search): identificador único (MBID) y nombre canónico.
La clave de Last.fm se lee de la variable de entorno LASTFM_API_KEY.
"""
import csv
import json
import os
import time
from pathlib import Path

import requests

DATOS = Path(__file__).resolve().parent.parent / "datos"
LASTFM = "http://ws.audioscrobbler.com/2.0/"
MB = "https://musicbrainz.org/ws/2/artist/"
UA_MB = {"User-Agent": "ATD-UPV-ConcertFinder/0.1 (proyecto academico)"}
N_ARTISTAS = 25


def lastfm(artista: str, clave: str) -> dict:
    r = requests.get(LASTFM, params={"method": "artist.getinfo", "artist": artista,
                                     "api_key": clave, "format": "json", "autocorrect": 1},
                     timeout=30)
    d = r.json()
    if "artist" not in d:
        return {"lastfm_ok": False, "lastfm_error": d.get("message", f"HTTP {r.status_code}")}
    a = d["artist"]
    return {
        "lastfm_ok": True,
        "lastfm_nombre": a["name"],
        "lastfm_oyentes": int(a["stats"]["listeners"]),
        "lastfm_tags": ", ".join(t["name"] for t in a.get("tags", {}).get("tag", [])),
        "mbid_lastfm": a.get("mbid") or None,
    }


def musicbrainz(artista: str) -> dict:
    r = requests.get(MB, params={"query": f'artist:"{artista}"', "fmt": "json", "limit": 1},
                     headers=UA_MB, timeout=30)
    arts = r.json().get("artists", [])
    if not arts or arts[0].get("score", 0) < 90:
        return {"mb_ok": False}
    a = arts[0]
    return {"mb_ok": True, "mb_nombre": a["name"], "mbid": a["id"],
            "mb_pais": a.get("country"), "mb_score": a["score"]}


def main():
    clave = os.environ.get("LASTFM_API_KEY")
    if not clave:
        raise SystemExit("Define LASTFM_API_KEY en el entorno")
    eventos = json.loads((DATOS / "conciertosclub_valencia.json").read_text(encoding="utf-8"))
    artistas = list(dict.fromkeys(e["artista"] for e in eventos if e["artista"]))[:N_ARTISTAS]

    filas = []
    for i, art in enumerate(artistas, 1):
        fila = {"artista": art, **lastfm(art, clave)}
        time.sleep(0.3)
        fila.update(musicbrainz(art))
        time.sleep(1.1)  # MusicBrainz: máximo 1 petición/segundo
        filas.append(fila)
        print(f"[{i:2d}/{len(artistas)}] {art[:34]:34s} Last.fm: "
              f"{'%9s oyentes' % format(fila['lastfm_oyentes'], ',') if fila['lastfm_ok'] else 'no encontrado':>20s}"
              f" | MusicBrainz: {fila.get('mbid', 'no encontrado')}")

    campos = sorted({k for f in filas for k in f}, key=lambda k: (k != "artista", k))
    with open(DATOS / "enriquecimiento_artistas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    n = len(filas)
    print(f"\nResumen ({n} artistas): Last.fm encontró {sum(f['lastfm_ok'] for f in filas)}, "
          f"MusicBrainz encontró {sum(f.get('mb_ok', False) for f in filas)}")


if __name__ == "__main__":
    main()
