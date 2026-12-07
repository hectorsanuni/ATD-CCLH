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
python servidor.py                               # terminal 1: escucha en el puerto 10000
python cliente.py genero=rock precio_max=20      # terminal 2: manda la búsqueda y muestra la respuesta
```

El cliente no pregunta nada: los parámetros se escriben como `clave=valor` y viajan al servidor en un mensaje JSON.
Con cada petición el servidor ejecuta el flujo completo (scraping + APIs + limpieza) y responde con los conciertos que cumplen la búsqueda.

| Parámetro | Ejemplo | Para qué |
|---|---|---|
| `ciudad` | `ciudad=Valencia` (por defecto) | ciudad que se descarga |
| `filtros` | `filtros=pasados,municipios` · `todos` (por defecto) · `ninguno` | filtros de limpieza: pasados, municipios, vip, repetidos, entre_fuentes |
| `genero` | `genero=jazz` | texto en los tags de Last.fm del artista |
| `precio_max` | `precio_max=20` | precio máximo (entrada más barata) |
| `fecha` | `fecha=2026-12-12` o `fecha=2026-12` | día o mes |
| `artista` | `artista=melendi` | texto en el nombre del artista |
| `servidor` | `servidor=192.168.1.20` | IP del servidor (por defecto `localhost`) |

La primera petición para una ciudad tarda unos 15 minutos (MusicBrainz solo permite 1 petición por segundo); los datos de los artistas se guardan en una caché y las siguientes tardan unos segundos.

La tabla limpia queda en `data/processed/eventos_limpios.csv` y la última respuesta del servidor en `data/processed/respuesta_cliente.json`.
Para probar el flujo sin sockets: `python main.py` (Valencia con todos los filtros).

## Estructura

```
servidor.py        servidor TCP: recibe la búsqueda (JSON), ejecuta el flujo y responde con los conciertos
cliente.py         cliente TCP: manda los parámetros clave=valor y muestra la respuesta
main.py            ejecutar(ciudad, filtros): encadena las fases 1 y 2 (lo llama el servidor)
adquisicion/       fase 1: Conciertos.club (scraping), Ticketmaster, Last.fm + MusicBrainz
limpieza/          fase 2: limpieza y normalización
data/              raw/ (descargas y caché, no se suben), processed/ (resultado)
docs/              entregables, plan interno, plan y rúbrica de cada entrega
prototipos/        primeras pruebas del grupo (fuera del flujo principal)
material_clase/    prácticas y teoría de la asignatura (solo en local)
```
