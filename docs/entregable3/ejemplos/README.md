# Ejemplos de la fase 1 (adquisición)

Cómo cambian los datos en cada paso, con dos conciertos reales descargados el 23/11/2026:
**Steve Wynn** (Conciertos.club) y **Bunbury** (Ticketmaster).

```
1_crudo/            lo que devuelve cada sitio, tal cual
      │
      ▼  extractores (adquisicion/*.py)
2_extractores/      lo que devuelve cada función obtener()
      │
      ▼  main.py junta las tres fuentes
3_resultado/        lo que tiene main.py al acabar la fase 1
```

## 1_crudo — lo que se trae de cada sitio

| Fichero | Fuente | Qué es |
|---|---|---|
| `conciertosclub_evento.html` | Conciertos.club (scraping) | El bloque HTML de **un** concierto. La página entera tiene 195 conciertos y unas 10.200 líneas |
| `ticketmaster_evento.json` | Ticketmaster Discovery API | **Un** evento del JSON (la respuesta trae los 30 de Valencia) |
| `lastfm_bunbury.json`, `lastfm_steve_wynn.json` | Last.fm `artist.getinfo` | La respuesta completa para cada artista |
| `musicbrainz_bunbury.json`, `musicbrainz_steve_wynn.json` | MusicBrainz (búsqueda de artistas) | La respuesta completa para cada artista (pedimos solo el mejor resultado: `limit=1`) |

## 2_extractores — lo que devuelven nuestros módulos

| Fichero | Función | De todo el crudo se queda con… |
|---|---|---|
| `conciertosclub.json` | `conciertosclub.obtener()` (un elemento de la lista) | artista, fecha, sala, ciudad, estilo, precio, url |
| `ticketmaster.json` | `ticketmaster.obtener()` → `convertir()` (un elemento) | artista, título, fecha, hora, sala, ciudad, género, precios, url |
| `enriquecimiento.json` | `enriquecimiento.obtener()` | por artista: oyentes y tags (Last.fm), MBID (MusicBrainz) |

Los datos todavía están **sin limpiar**, como llegan de la fuente: `"estilo": "/ Rock/Rock Alternativo"`,
`"precio": "25€"`, `"ciudad": "Valencia, Valencia"`, `"hora": "20:30:00"` aparte de la fecha… Se limpian en la fase 2.

## 3_resultado — el resultado de la fase 1

`fase1.json` es lo que tiene `main.py` al acabar la fase 1, recortado a estos dos conciertos:

```
{
  "ciudad": "Valencia",
  "eventos_cc":    [ ...conciertos de Conciertos.club... ],
  "eventos_tm":    [ ...conciertos de Ticketmaster... ],
  "info_artistas": { "Bunbury": {...}, "Steve Wynn": {...} }   ← artistas de las DOS fuentes
}
```

`info_artistas` lleva artistas de las dos fuentes. Así se conecta el scraping con las APIs.
Esto es lo que recibe la fase 2 (limpieza).
