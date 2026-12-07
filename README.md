# ConcertFinder (ATD-CCLH)

Proyecto de **Adquisición y Tratamiento de Datos** (UPV, curso 2026/27).
Reúne los conciertos de una ciudad desde varias fuentes (scraping de Conciertos.club, API de Ticketmaster) y los enriquece con Last.fm y MusicBrainz. Después los limpia y los une en un único dataset sin duplicados, y permite buscar en él mediante un cliente y un servidor TCP (sockets).

**Integrantes:** Héctor Sánchez Gómez · Candela Aparisi Franch · Candela Bonastre Godoy · Laura Monroig Morales

## Instalación

```bash
pip install -r requirements.txt
cp .env.example .env      # y rellenar TICKETMASTER_API_KEY y LASTFM_API_KEY
```

## Ejecución (cliente/servidor)

Dos terminales abiertas en la carpeta del proyecto:

```bash
python servidor.py      # terminal 1: escucha en el puerto 10000
python cliente.py       # terminal 2: pregunta la búsqueda, la manda al servidor y muestra la respuesta
```

El cliente pregunta con `input()` (como el cliente de la práctica L7); con Enter se salta cada pregunta:

- **Servidor:** Enter = `localhost`, o la IP del ordenador donde está el servidor.
- **Ciudad:** Enter = Valencia.
- **Filtros de limpieza:** se enseñan todos con lo que hace cada uno. Enter = todos, `ninguno`, o nombres separados por comas (`pasados`, `municipios`, `vip`, `repetidos`, `entre_fuentes`). Después escribe cuáles se van a aplicar.
- **Búsqueda:** género (texto en los tags de Last.fm), precio máximo en €, día o mes (`2026-12-12` o `2026-12`) y artista.

Las respuestas viajan al servidor en un mensaje JSON. Con cada petición el servidor ejecuta el flujo completo (scraping + APIs + limpieza) y responde con los conciertos que cumplen la búsqueda.

La primera petición para una ciudad tarda unos 15 minutos (MusicBrainz solo permite 1 petición por segundo); los datos de los artistas se guardan en una caché y las siguientes tardan unos segundos.

**Last.fm:** desde diciembre de 2026 la API responde con el error 33 («Pro Required») a nuestra clave. El proyecto funciona con los artistas que ya están en `data/raw/cache_artistas.json`; los nuevos se quedan sin tags, oyentes ni MBID. No quitéis la clave del `.env`: sin ella tampoco se lee la caché.

La tabla limpia queda en `data/processed/eventos_limpios.csv` y la última respuesta del servidor en `data/processed/respuesta_cliente.json`.
Para probar el flujo sin sockets: `python main.py` (Valencia con todos los filtros).

## Estructura

```
servidor.py        servidor TCP: recibe la búsqueda (JSON), ejecuta el flujo y responde con los conciertos
cliente.py         cliente TCP: pregunta la búsqueda (input), la manda en JSON y muestra la respuesta
main.py            ejecutar(ciudad, filtros): encadena las fases 1 y 2 (lo llama el servidor)
adquisicion/       fase 1: Conciertos.club (scraping), Ticketmaster, Last.fm + MusicBrainz
limpieza/          fase 2: limpieza y normalización
data/              raw/ (descargas y caché, no se suben), processed/ (resultado)
docs/              entregables, plan interno, plan y rúbrica de cada entrega
prototipos/        primeras pruebas del grupo (fuera del flujo principal)
material_clase/    prácticas y teoría de la asignatura (solo en local)
```
